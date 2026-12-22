"""Independent Hong Kong salaries tax engine (third version), written from the IRD rules only.

Not derived from the web page's code. Every couple allocation is brute-forced:
  * rent + VHIS pool: every whole dollar to "you" (numpy),
  * elderly residential care: every claimant assignment,
  * dependent parents / siblings / disabled dependants: every per-person assignment,
  * child allowances: all to one spouse (en bloc), both options.
Then the cheaper of separate taxation and joint assessment.

Rules used (IRO and IRD guidance):
  progressive bands 50,000 at 2/6/10/14%, rest 17%; standard rate 15% on first 5M of net income, 16% above;
  tax = lower of the two, cents dropped; one-off reduction 2025/26 = 100% capped 3,000; 2026/27 none.
  s.12(1) deductions (outgoings, self-education <=100,000) come off own income, floor 0; MPF <=18,000 is Part 4A.
  Joint assessment: outgoings beyond own income come off the spouse's net assessable income (s.12(3), DIPN 18
  para 18); self-education is never transferred.
  Concessionary deductions: TVC + qualifying deferred annuity premiums (QDAP) <=60,000 per person, TVC first;
  QDAP paid by either spouse may be claimed by either (GovHK annuity.htm), within each claimant's remaining room; VHIS <=8,000 per insured per taxpayer;
  donations: at least 100 in total (a married couple's donations counted together, DIPN 37 para 2(e)),
  <=35% of (income - outgoings) for each claimant; a spouse may claim donations the other
  spouse made but did not claim (GovHK approveddonation.htm, IRD FAQ acd.htm); elderly care <= cap per elderly person, one claimant;
  rent cap 100,000 (+20,000 with young child) x months/12 x share; HLI cap 100,000 (+20,000) x ownership share;
  assisted reproduction <=100,000 per taxpayer, and <=100,000 for a married couple in total, split freely (IRD ars.htm).
  Joint assessment: sum of each spouse's net assessable income, less all concessionary deductions
  (donations capped at 35% of the couple's combined income less outgoings), less married allowance + others.
"""
import itertools, json, math, multiprocessing, os, random, subprocess, sys, tempfile
import numpy as np

YEAR = {
    '2025/26': dict(basic=132000, married=264000, single_parent=132000, child=130000, newborn=130000,
                    parent60=50000, parent55=25000, elderly_cap=100000, reduction_cap=3000),
    '2026/27': dict(basic=145000, married=290000, single_parent=145000, child=140000, newborn=140000,
                    parent60=55000, parent55=27500, elderly_cap=110000, reduction_cap=0),
}
# Earlier years (IRD table of allowances and rates; budget reductions). Checked by edge_cases_extended.py only, so the random
# run below stays at the two current years. two_tier: 16% standard rate above 5M, from 2024/25. rent: domestic rent
# deduction, from 2022/23. young_extra: extra 20,000 of housing deduction with a young child, and assisted reproduction, from 2024/25.
OLD_YEAR = {
    yr: dict(basic=132000, married=264000, single_parent=132000, child=child, newborn=child, parent60=50000, parent55=25000,
             elderly_cap=100000, reduction_cap=red, two_tier=late, rent=rent, young_extra=late)
    for yr, child, red, rent, late in (
        ('2020/21', 120000, 10000, False, False), ('2021/22', 120000, 10000, False, False), ('2022/23', 120000, 6000, True, False),
        ('2023/24', 130000, 3000, True, False), ('2024/25', 130000, 1500, True, True))
}
SIBLING, DISABLED_DEP, DISABILITY = 37500, 75000, 75000
SELF_EDU, MPF_CAP, TVC_CAP, VHIS_CAP, HOUSING_CAP, HOUSING_KID, ARS_CAP = 100000, 18000, 60000, 8000, 100000, 20000, 100000


def tenancy_rent(tenancies, cap, married, wed):
    """Rent over several tenancies: (yours before the marriage, the spouse's before the marriage, the shared rest).
    Each tenancy counts up to the ceiling for its own months and is split between its tenants. In the year of marriage
    the months before it belong to whoever signed, each under a single person's own ceiling (IRD domestic rent FAQ Q22-Q23)."""
    before = {'me': 0.0, 'spouse': 0.0}; shared = 0.0
    for t in tenancies:
        signers = ('me', 'spouse') if married and t['who'] == 'both' else (t['who'] if married else 'me',)
        tenants = len(signers) + t.get('others', 0)
        first = t.get('before', 0) if married and wed else 0
        monthly = t['amount'] / t['months']
        for who in signers:
            before[who] += min(monthly * first, HOUSING_CAP / 12 * first) / tenants
        left = t['months'] - first
        shared += min(monthly * left, cap / 12 * left) * len(signers) / tenants
    return before['me'], before['spouse'], min(shared, cap)


def salaries_tax(net_income, allowances, red_cap, two_tier=True):
    """Vectorised: net_income may be an array. Returns tax after reduction (whole dollars)."""
    ni = np.maximum(0.0, np.asarray(net_income, dtype=float))
    nci = np.maximum(0.0, ni - allowances)
    prog = np.zeros_like(nci); rest = nci.copy()
    for rate in (0.02, 0.06, 0.10, 0.14):
        part = np.minimum(rest, 50000.0); prog += part * rate; rest -= part
    prog += rest * 0.17
    standard = np.where((ni <= 5e6) | (not two_tier), ni * 0.15, 5e6 * 0.15 + (ni - 5e6) * 0.16)
    gross = np.floor(np.minimum(prog, standard) + 1e-6)
    return gross - np.minimum(gross, red_cap), gross


def mpf_for_month(relevant_income):
    if relevant_income < 7100: return 0.0
    return min(relevant_income, 30000) * 0.05


def mpf_year(monthly, months, bonus):
    if monthly <= 0 and bonus <= 0: return 0
    if months == 0:
        return round(mpf_for_month(bonus)) if bonus > 0 else 0
    if bonus > 0:  # bonus paid together with one month's salary
        return round(mpf_for_month(monthly) * (months - 1) + mpf_for_month(monthly + bonus))
    return round(mpf_for_month(monthly) * months)


class Earner:
    def __init__(s, d):
        jobs = [(d['monthly'], d['months'], d['bonus'])] + list(d.get('extra_jobs', []))
        s.income = sum(m * n + b for m, n, b in jobs)
        # MPF: each employment separately; the 18,000 cap applies to the total deduction
        mpf = d['mpf_manual'] if d['mpf_manual'] is not None else sum(mpf_year(m, n, b) for m, n, b in jobs)
        s12 = d['outgoings'] + min(d['self_edu'], SELF_EDU)
        s.nai = max(0, s.income - s12)                     # net assessable income
        # s.12(1)(a) outgoings beyond own income: set off against the spouse under joint assessment (s.12(3), DIPN 18 para 18).
        # Self-education (s.12(1)(e)) is never transferred.
        s.excess_out = max(0, d['outgoings'] - s.income)
        s.mpf = min(mpf, MPF_CAP)  # s.26G: a Part 4A deduction, taken after s.12 and not capped at own income
        s.donation_base = max(0, s.income - d['outgoings'])
        s.donation_base_raw = s.income - d['outgoings']   # joint: 35% of the couple's combined figure (DIPN 37 para 16)
        s.donation = d['donation']
        s.own_conc = min(d['tvc'], TVC_CAP)  # deductions only this person can take
        s.qdap_room = TVC_CAP - s.own_conc      # what is left of the 60,000 for annuity premiums
        s.qdap_paid = d.get('qdap', 0)
        s.ars_paid = d['ars']


def family_amounts(c, Y):
    # A disabled-dependant allowance (IRO s.31A) goes to whoever claims the related allowance for that
    # dependant: with the children as a block, or with the particular parent or sibling.
    dk = min(c.get('disabled_kids', 0), c['kids'])
    dp = min(c.get('disabled_p60', 0), c['p60'])
    dpl = min(dp, c['p60_live']); dpn = min(dp - dpl, c['p60'] - c['p60_live'])
    ds = min(c.get('disabled_sibs', 0), c['siblings'])
    child_block = c['kids'] * Y['child'] + c['newborn'] * Y['newborn'] + dk * DISABLED_DEP
    per_person = ([2 * Y['parent60'] + DISABLED_DEP] * dpl + [2 * Y['parent60']] * (c['p60_live'] - dpl) +
                  [Y['parent60'] + DISABLED_DEP] * dpn + [Y['parent60']] * (c['p60'] - c['p60_live'] - dpn) +
                  [2 * Y['parent55']] * c['p55_live'] + [Y['parent55']] * (c['p55'] - c['p55_live']) +
                  [SIBLING + DISABLED_DEP] * ds + [SIBLING] * (c['siblings'] - ds))
    return child_block, per_person


def household_tax(c, yr):
    Y = YEAR.get(yr) or OLD_YEAR[yr]; red = Y['reduction_cap']; tier = Y.get('two_tier', True)
    me = Earner(c['me']); sp = Earner(c['sp'])
    married = c['married']
    # Joint assessment needs income on both sides (IRD annuity_qp FAQ Q3); otherwise the earner claims
    # the married person's allowance alone, and the other spouse's own TVC / self-education / MPF are lost.
    spouse_earns = married and sp.income > 0 and me.income > 0
    earner = sp if (married and me.income <= 0 and sp.income > 0) else me
    child_block, per_person = family_amounts(c, Y)
    fam_total = child_block + sum(per_person)
    own_disability = DISABILITY if c['disabled_self'] else 0
    cap_h = HOUSING_CAP + (HOUSING_KID if c['young_child'] and Y.get('young_extra', True) else 0)

    # rent: household amount for the couple (one cap), freely divisible between spouses
    rent = rent_me = rent_sp = 0.0     # rent_me / rent_sp: rent before a marriage in the year, not divisible
    if not Y.get('rent', True): pass
    elif c['rent'].get('tenancies'):
        rent_me, rent_sp, rent = tenancy_rent(c['rent']['tenancies'], cap_h, married, c.get('wed'))
    elif c['rent']['on']:
        r = c['rent']; mine = 2 if (married and r['who'] == 'both') else 1
        share = mine / (mine + r['others'])
        rent = min(r['amount'] * share, cap_h * r['months'] / 12 * share)
    # HLI: fixed by ownership (equal shares)
    hli_me = hli_sp = 0.0
    if c['hli']['on']:
        h = c['hli']; who = h['who'] if married else 'me'; mine = 2 if who == 'both' else 1
        per = min(h['amount'] / (mine + h['others']), cap_h / (mine + h['others']))
        hli_me = per if who in ('me', 'both') else 0.0
        hli_sp = per if who in ('spouse', 'both') else 0.0
    # VHIS rows: (paid by me, paid by spouse) per insured person
    vhis = [(a + (s if married else 0)) for a, s in c['vhis']]
    elderly = [(e[0] + (e[1] if married else 0), len(e) > 2 and bool(e[2])) for e in c['elderly']]
    eld_ded = [min(t, Y['elderly_cap']) for t, _ in elderly if t > 0]
    eld_dd = [DISABLED_DEP if d else 0 for t, d in elderly if t > 0]
    ars = min(me.ars_paid + (sp.ars_paid if married else 0), ARS_CAP) if Y.get('young_extra', True) else 0
    qdap_paid = me.qdap_paid + (sp.qdap_paid if married else 0)

    # donations: pooled between spouses (each claimant capped at 35% of own income less outgoings)
    don_paid = me.donation + (sp.donation if married else 0)
    if don_paid < 100: don_paid = 0

    if not spouse_earns:
        allow = (Y['married'] if married else Y['basic']) + fam_total + own_disability + sum(eld_dd)
        if not married and c['single_parent'] and c['kids'] > 0: allow += Y['single_parent']
        conc = (earner.mpf + earner.own_conc + min(qdap_paid, earner.qdap_room) + min(don_paid, 0.35 * earner.donation_base) + rent + rent_me + rent_sp + ars + hli_me + hli_sp +
                sum(min(t, VHIS_CAP) for t in vhis) + sum(eld_ded))
        tax, gross = salaries_tax(earner.nai - conc, allow, red, tier)
        return float(tax), 'single' if not married else 'mpa'

    # ---- both spouses have income
    vh_lo = sum(max(0, min(t, 2 * VHIS_CAP) - VHIS_CAP) for t in vhis)
    vh_hi = sum(min(t, VHIS_CAP) for t in vhis)
    vh_total = sum(min(t, 2 * VHIS_CAP) for t in vhis)
    cap_me, cap_sp = 0.35 * me.donation_base, 0.35 * sp.donation_base
    don_tot = min(don_paid, cap_me + cap_sp)
    don_lo, don_hi = max(0.0, don_tot - cap_sp), min(cap_me, don_tot)
    q_tot = min(qdap_paid, me.qdap_room + sp.qdap_room)
    q_lo, q_hi = max(0, q_tot - sp.qdap_room), min(me.qdap_room, q_tot)
    pool = rent + vh_total + ars + don_tot + q_tot
    lo, hi = vh_lo + don_lo + q_lo, rent + vh_hi + ars + don_hi + q_hi
    x = np.arange(math.ceil(lo - 1e-9), math.floor(hi + 1e-9) + 1, dtype=float)
    if x.size == 0: x = np.array([lo])
    base_me = me.nai - me.mpf - me.own_conc - hli_me - rent_me
    base_sp = sp.nai - sp.mpf - sp.own_conc - hli_sp - rent_sp

    fam_options = set()
    for child_to_me in ([True, False] if child_block else [True]):
        for assign in itertools.product((0, 1), repeat=len(per_person)):
            fam_options.add((child_block if child_to_me else 0) + sum(v for v, a in zip(per_person, assign) if a))
    best_sep = math.inf
    for eld_assign in itertools.product((0, 1), repeat=len(eld_ded)):
        e_me = sum(d for d, a in zip(eld_ded, eld_assign) if a); e_sp = sum(eld_ded) - e_me
        dd_me = sum(d for d, a in zip(eld_dd, eld_assign) if a); dd_sp = sum(eld_dd) - dd_me
        for fam_me in fam_options:
            t_me, _ = salaries_tax(base_me - e_me - x, Y['basic'] + fam_me + own_disability + dd_me, red, tier)
            t_sp, _ = salaries_tax(base_sp - e_sp - (pool - x), Y['basic'] + fam_total - fam_me + dd_sp, red, tier)
            best_sep = min(best_sep, float((t_me + t_sp).min()))

    don_joint = min(don_paid, 0.35 * max(0, me.donation_base_raw + sp.donation_base_raw))
    set_off = min(me.excess_out, sp.nai) + min(sp.excess_out, me.nai)
    joint_ni = (me.nai + sp.nai - set_off - me.mpf - sp.mpf - me.own_conc - sp.own_conc - q_tot - don_joint - rent - rent_me - rent_sp - ars - hli_me - hli_sp - vh_total - sum(eld_ded))
    t_joint, _ = salaries_tax(joint_ni, Y['married'] + fam_total + own_disability + sum(eld_dd), red, tier)
    t_joint = float(t_joint)
    return (t_joint, 'joint') if t_joint < best_sep else (best_sep, 'sep')


# ---------------- random cases and the page's state format
def rnd_earner(rng, works=True):
    monthly = rng.choice([0, 3000, 7000, 7100, 12000, 18000, 25000, 30000, 35000, 50000, 80000, 120000, 250000, 600000]) if works else 0
    months = rng.choice([12, 12, 12, 12, 9, 6, 1, 0])
    extra = [(rng.choice([0, 4000, 8000, 15000, 32000, 45000]), rng.choice([12, 6, 3, 9, 1]), rng.choice([0, 0, 8000, 50000]))
             for _ in range(rng.choice([0, 0, 0, 1, 1, 2]))] if works else []
    return dict(extra_jobs=extra, monthly=monthly, months=months,
                bonus=rng.choice([0, 0, 0, 5000, 20000, 60000, 300000, 3000000]) if works else 0,
                mpf_manual=rng.choice([None] * 6 + [0, 9000, 25000]),
                outgoings=rng.choice([0, 0, 0, 1500, 40000]), self_edu=rng.choice([0, 0, 0, 12000, 60000, 140000]),
                tvc=rng.choice([0, 0, 0, 24000, 60000, 90000]), ars=rng.choice([0, 0, 0, 0, 50000, 150000]),
                donation=rng.choice([0, 0, 0, 80, 3000, 60000, 400000, 2000000]))


def rnd_case(rng):
    married = rng.random() < 0.6
    kids = rng.choice([0, 0, 0, 1, 2, 3]); p60 = rng.choice([0, 0, 1, 2, 3]); p55 = rng.choice([0, 0, 0, 1, 2])
    n_v = rng.choice([0, 0, 1, 2, 3]); n_e = rng.choice([0, 0, 0, 1, 2, 3])
    rent_on = rng.random() < 0.4; hli_on = rng.random() < 0.3
    case = dict(
        married=married, me=rnd_earner(rng), sp=rnd_earner(rng, rng.random() < 0.8),
        kids=kids, newborn=rng.randint(0, min(kids, 2)), p60=p60, p60_live=rng.randint(0, p60), p55=p55, p55_live=rng.randint(0, p55),
        siblings=rng.choice([0, 0, 0, 1, 2]), disabled_self=rng.random() < 0.1,
        single_parent=rng.random() < 0.3, young_child=rng.random() < 0.25,
        rent=dict(on=rent_on, amount=rng.choice([30000, 96000, 180000, 360000]), months=rng.choice([12, 12, 12, 9, 3, 1]),
                  who=rng.choice(['me', 'spouse', 'both']) if married else 'me', others=rng.choice([0, 0, 0, 1, 2])),
        hli=dict(on=hli_on, amount=rng.choice([20000, 80000, 150000, 260000]), who=rng.choice(['me', 'spouse', 'both']) if married else 'me',
                 others=rng.choice([0, 0, 0, 1])),
        vhis=[(rng.choice([0, 3000, 6000, 9000, 20000]), rng.choice([0, 0, 4000, 9000])) for _ in range(n_v)],
        elderly=[(rng.choice([0, 40000, 90000, 130000]), rng.choice([0, 0, 30000, 120000]), rng.random() < 0.25) for _ in range(n_e)],
    )
    c = case
    c['disabled_kids'] = rng.choice([0, 0, 0, 1]) if c['kids'] else 0
    c['disabled_p60'] = rng.choice([0, 0, 0, 1]) if c['p60'] else 0
    c['disabled_sibs'] = rng.choice([0, 0, 1]) if c['siblings'] else 0
    return c


def to_yearly(c):
    """The same household entered the way the form asks for it: one annual total per person.
    The page spreads an annual total over 12 equal months (any remainder paid with one month), so
    MPF is worked out on that pattern here too."""
    c = json.loads(json.dumps(c))
    for k in ('me', 'sp'):
        e = c[k]; y = e['monthly'] * e['months'] + e['bonus'] + sum(m * n + b for m, n, b in e['extra_jobs'])
        e.update(monthly=y // 12, months=12, bonus=y - 12 * (y // 12), extra_jobs=[], annual=y)
    c['yearly'] = True
    return c


def page_state(c):
    W = {'me': 'a', 'spouse': 's', 'both': 'b'}
    st = dict(year='2025/26', mar='married' if c['married'] else 'single',
              a_kid=c['kids'], a_new=c['newborn'], a_p60=c['p60'], a_p60l=c['p60_live'], a_p55=c['p55'], a_p55l=c['p55_live'],
              a_sib=c['siblings'], a_kidd=c.get('disabled_kids', 0), a_p60d=c.get('disabled_p60', 0), a_sibd=c.get('disabled_sibs', 0),
              a_dis=c['disabled_self'], a_sp=c['single_parent'], d_kidlive=c['young_child'],
              on_rent=c['rent']['on'], d_rent=str(c['rent']['amount']), h_m=str(c['rent']['months']), h_rwho=W[c['rent']['who']], h_ro=c['rent']['others'],
              on_hli=c['hli']['on'], d_hli=str(c['hli']['amount']), h_hwho=W[c['hli']['who']], h_ho=c['hli']['others'],
              on_exp=True, on_edu=True, on_tvc=True, on_don=True, on_ars=True, on_vhis=bool(c['vhis']), on_eld=bool(c['elderly']),
              vh=[{'a': str(a) if a else '', 's': str(s) if s else ''} for a, s in c['vhis']] or [{'a': '', 's': ''}],
              el=[{'a': str(e[0]) if e[0] else '', 's': str(e[1]) if e[1] else '', 'dd': len(e) > 2 and bool(e[2])}
                  for e in c['elderly']] or [{'a': '', 's': ''}])
    n_extra = max(len(c['me']['extra_jobs']), len(c['sp']['extra_jobs']))
    jobs = []
    for i in range(n_extra):
        j = {}
        for e, x in ((c['me'], ''), (c['sp'], '_s')):
            m, n, b = e['extra_jobs'][i] if i < len(e['extra_jobs']) else (0, 12, 0)
            j.update({'m' + x: str(m) if m else '', 'n' + x: str(n), 'b' + x: str(b) if b else ''})
        jobs.append(j)
    st['jobs'] = jobs
    if c.get('yearly'): st['incMode'] = 'y'
    if c.get('wed'): st['partMarriage'] = True
    if c['rent'].get('tenancies'):
        st.update(on_rent=True, leaseMode='segments', leases=[
            {'n': str(t['months']), 'rent': str(t['amount']), 'others': str(t.get('others', 0)), 'who': W[t['who']], 'pre': str(t.get('before', 0))}
            for t in c['rent']['tenancies']])
    for e, x in ((c['me'], ''), (c['sp'], '_s')):
        if c.get('yearly'): st[f'inc_y{x}'] = str(e['annual'])
        st.update({f'inc_m{x}': str(e['monthly']), f'inc_n{x}': str(e['months']), f'inc_b{x}': str(e['bonus']),
                   f'd_exp{x}': str(e['outgoings']), f'd_edu{x}': str(e['self_edu']), f'd_tvc{x}': str(e['tvc']),
                   f'd_ars{x}': str(e['ars']), f'd_don{x}': str(e['donation']), f'd_qdap{x}': str(e.get('qdap', 0) or ''),
                   f'mpfMan{x}': e['mpf_manual'] is not None, f'd_mpf{x}': str(e['mpf_manual'] or 0)})
    return st


if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    rng = random.Random(77026)
    cases = [rnd_case(rng) for _ in range(n)]
    # Every fourth household again, entered as annual totals (the form's own way); the random draws above are unchanged.
    cases += [to_yearly(c) for c in cases[::4]]
    # Usage: python3 tests/engine3.py [cases] [path/to/index.html]   (default: ../index.html; needs node + jsdom, numpy)
    here = os.path.dirname(os.path.abspath(__file__))
    page_file = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, '..', 'index.html')
    fd, states = tempfile.mkstemp(suffix='.json')  # a fresh file each run, so two runs never share one
    try:
        with os.fdopen(fd, 'w') as fh: json.dump([page_state(c) for c in cases], fh)
        page = json.loads(subprocess.check_output(['node', os.path.join(here, 'edge-cases.js'), '--states', states, page_file]))
    finally:
        os.unlink(states)
    assert len(page) == len(cases), 'Incomplete page results'
    # The brute-force engine is the slow part; spread the cases over the machine's cores (results keep their order).
    jobs = [(c, yr) for c in cases for yr in YEAR]
    with multiprocessing.Pool() as pool:
        engine = pool.starmap(household_tax, jobs, chunksize=max(1, len(jobs) // (4 * (os.cpu_count() or 1))))
    engine = iter(engine)
    stats = dict(same=0, page_lower=0, page_higher=0); ways = {}; shown = 0
    for i, (c, o) in enumerate(zip(cases, page)):
        for yr in YEAR:
            t, way = next(engine); g = o[yr]['tax']
            ways[way] = ways.get(way, 0) + 1
            if abs(g - t) < 1e-6: stats['same'] += 1; continue
            stats['page_lower' if g < t else 'page_higher'] += 1
            if shown < 10:
                shown += 1; print(f'DIFF case {i} {yr}: page {g} ({o[yr]["way"]}) vs engine {t} ({way})\n   {json.dumps(c)[:600]}')
    print(f'{len(cases)} cases ({n} random + {len(cases) - n} entered as annual totals) x 2 years = {2 * len(cases)} comparisons: {stats}; ways: {ways}')
    sys.exit(int(stats['same'] != 2 * len(cases)))
