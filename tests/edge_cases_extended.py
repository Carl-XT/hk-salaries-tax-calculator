"""496 distinct hard cases, each checked for 2025/26 and 2026/27 (992 comparisons), plus earlier years, tenancy lists and
the year of marriage, each checked for the years it is about (section O).

Expected tax comes from the independent engine (engine3.py, written from IRD rules, brute-force
allocation). Tax-band and standard-rate boundary cases are also checked against a closed-form
formula, so the engine itself is cross-checked.

Usage (from the repo root):
  python3 tests/edge_cases_extended.py              # build cases, compare the page with engine3
  python3 tests/edge_cases_extended.py --write      # also save tests/edge-cases.json (frozen baseline for node)
  node tests/edge-cases.js                 # compare the page with the frozen baseline (no Python needed)
Needs numpy, node and jsdom (npm install jsdom).
"""
import json, math, multiprocessing, os, subprocess, sys, tempfile
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from engine3 import OLD_YEAR, YEAR, household_tax, page_state  # noqa: E402

CASES = []


def E(m=0, n=12, b=0, mpf=0, exp=0, edu=0, tvc=0, ars=0, don=0, qdap=0, jobs=()):
    """One earner. mpf=None means 'work it out from salary'; a number means typed in by hand."""
    return dict(monthly=m, months=n, bonus=b, mpf_manual=mpf, outgoings=exp, self_edu=edu, tvc=tvc, ars=ars,
                donation=don, qdap=qdap, extra_jobs=list(jobs))


def add(cat, label, me=None, sp=None, married=False, kids=0, newborn=0, p60=0, p60l=0, p55=0, p55l=0, sib=0, kidd=0, p60d=0, sibd=0,
        dis=False, spar=False, young=False, rent=None, hli=None, vhis=(), eld=(), years=tuple(YEAR), tenancies=None, wed=False):
    r = dict(on=False, amount=0, months=12, who='me', others=0)
    if rent: r.update(rent, on=True)
    h = dict(on=False, amount=0, who='me', others=0)
    if hli: h.update(hli, on=True)
    CASES.append(dict(cat=cat, label=label, years=years, case=dict(
        married=married, me=me or E(), sp=sp or E(), kids=kids, newborn=newborn, p60=p60, p60_live=p60l, p55=p55,
        p55_live=p55l, siblings=sib, disabled_kids=kidd, disabled_p60=p60d, disabled_sibs=sibd, disabled_self=dis, single_parent=spar, young_child=young,
        rent=r, hli=h, vhis=[tuple(v) for v in vhis], elderly=[tuple(v) for v in eld])))
    if tenancies: CASES[-1]['case']['rent']['tenancies'] = tenancies
    if wed: CASES[-1]['case']['wed'] = True


# ---------------------------------------------------------------- A. tax bands, standard rate, reduction (60)
for yr, basic in (('2025/26', 132000), ('2026/27', 145000)):
    for t in (0, 1, 49999, 50000, 50001, 99999, 100000, 100001, 149999, 150000, 150001, 199999, 200000, 200001):
        add('A 稅階邊界', f'{yr} 基本免稅額後 {t:,}', me=E(b=basic + t))
    # where progressive tax equals standard-rate tax: 0.17(NI-A) - 0.17*200000 + 16000 = 0.15 NI
    x = (0.17 * basic + 0.17 * 200000 - 16000) / 0.02
    for d in (-100, -1, 0, 1, 100):
        add('A 標準稅率交界', f'{yr} 交界點 {d:+}', me=E(b=round(x) + d))
    for ni in (4999999, 5000000, 5000001):
        add('A 500 萬分界', f'{yr} 入息淨額 {ni:,}', me=E(b=ni))
for nci in (62500, 83333, 83334, 83350):
    add('A 一次性寬減', f'2025/26 應課稅 {nci:,}（稅款約 3,000）', me=E(b=132000 + nci))
for b in (6000000, 100000000):
    add('A 超高收入', f'入息 {b:,}', me=E(b=b))

# ---------------------------------------------------------------- B. MPF (40)
for m in (7099, 7100, 7101, 29999, 30000, 30001, 60000):
    for n in (12, 1):
        add('B 強積金', f'月薪 {m:,} × {n} 個月，自動計', me=E(m=m, n=n, mpf=None))
for m, b in ((6000, 2000), (6000, 1100), (7000, 99), (25000, 10000), (0, 50000), (0, 7099)):
    add('B 強積金', f'月薪 {m:,} + 花紅 {b:,}（花紅令當月越過門檻）', me=E(m=m, n=12 if m else 0, b=b, mpf=None))
for jobs in (((30000, 12, 0),), ((8000, 12, 0), (8000, 12, 0)), ((7000, 6, 0),), ((50000, 6, 0),)):
    add('B 強積金', f'兩份工 {jobs}', me=E(m=30000, n=12, mpf=None, jobs=jobs))
for v in (0, 17999, 18000, 18001, 25000):
    add('B 強積金', f'手填強積金 {v:,}', me=E(m=40000, mpf=v))
for n in (0, 3, 11):
    add('B 強積金', f'月薪 40,000 × {n} 個月，自動計', me=E(m=40000, n=n, mpf=None))

# ---------------------------------------------------------------- C. deductions capped by own income (30)
for edu in (99999, 100000, 100001, 250000):
    add('C 進修上限', f'進修 {edu:,}', me=E(b=400000, edu=edu))
for inc, edu, exp in ((50000, 100000, 0), (30000, 0, 50000), (80000, 60000, 40000), (0, 100000, 0), (10000, 100000, 20000)):
    add('C 扣到 0 為止', f'入息 {inc:,}，進修 {edu:,}，開支 {exp:,}', me=E(b=inc, edu=edu, exp=exp))
for sinc, sedu in ((20000, 100000), (60000, 100000), (100000, 100000), (5000, 100000)):
    for meinc in (500000, 2000000):
        add('C 夫婦低收入進修', f'另一半入息 {sinc:,} 付進修 {sedu:,}；你 {meinc:,}', married=True,
            me=E(b=meinc), sp=E(b=sinc, edu=sedu))
for exp in (1, 500000):
    add('C 工作開支', f'開支 {exp:,}', me=E(b=400000, exp=exp))
for inc in (15000, 1000):
    add('C 手填強積金大於入息', f'入息 {inc:,}，強積金 18,000', me=E(b=inc, mpf=18000))
for meinc, sinc in ((300000, 10000), (10000, 300000), (250000, 250000)):
    add('C 夫婦開支大於入息', f'你 {meinc:,} 另一半 {sinc:,}，另一半開支 50,000', married=True,
        me=E(b=meinc), sp=E(b=sinc, exp=50000))
add('C 扣到 0 為止', '全部扣除項目都大過入息', me=E(b=20000, edu=100000, exp=30000, mpf=18000, tvc=60000))
add('C 扣到 0 為止', '入息 1 元', me=E(b=1, edu=100000))

# ---------------------------------------------------------------- D. donations (40)
for don in (99, 100, 101, 140000, 140001, 1000000):
    add('D 捐款', f'單身捐款 {don:,}（入息 400,000）', me=E(b=400000, don=don))
add('D 捐款', '35% 上限計算唔減進修', me=E(b=600000, edu=100000, don=250000))
add('D 捐款', '35% 上限要減工作開支', me=E(b=600000, exp=100000, don=250000))
for a, s in ((50, 0), (50, 49), (50, 50), (60, 60), (0, 100), (99, 0), (0, 99)):
    add('D 夫婦捐款門檻', f'你捐 {a} 另一半捐 {s}', married=True, me=E(b=400000, don=a), sp=E(b=300000, don=s))
for a, s, mi, si in ((300000, 0, 500000, 400000), (0, 300000, 500000, 400000), (500000, 500000, 600000, 100000),
                     (1000000, 0, 300000, 300000), (200000, 0, 200000, 900000), (0, 50000, 1000000, 30000)):
    add('D 捐款轉畀配偶', f'你捐 {a:,} 另一半捐 {s:,}；入息 {mi:,}/{si:,}', married=True,
        me=E(b=mi, don=a), sp=E(b=si, don=s))
for a, s in ((50000, 0), (0, 50000), (0, 200000)):
    add('D 一方冇收入', f'你捐 {a:,} 另一半（冇收入）捐 {s:,}', married=True, me=E(b=500000, don=a), sp=E(don=s))
    add('D 一方冇收入', f'你（冇收入）捐 {a:,} 另一半捐 {s:,}', married=True, me=E(don=a), sp=E(b=500000, don=s))
for a, s in ((100000, 100000), (400000, 0), (0, 400000)):
    add('D 合併評稅捐款', f'雙方高捐款 {a:,}/{s:,}', married=True, me=E(b=350000, don=a), sp=E(b=320000, don=s))
for don in (210000, 210001, 0):
    add('D 捐款', f'捐款 {don:,} 剛好 35%', me=E(b=600000, don=don))
add('D 捐款', '捐款 100 但入息 0', me=E(don=100))
add('D 捐款', '捐款大過入息', me=E(b=100000, don=500000))

# ---------------------------------------------------------------- E. assisted reproduction (20)
for a in (99999, 100000, 100001, 300000):
    add('E 輔助生育', f'單身 {a:,}', me=E(b=500000, ars=a))
for a, s, mi, si in ((60000, 60000, 500000, 400000), (150000, 0, 500000, 400000), (0, 150000, 500000, 400000),
                     (100000, 0, 30000, 600000), (0, 100000, 600000, 30000), (50000, 50000, 200000, 200000),
                     (80000, 80000, 2000000, 100000), (100000, 100000, 300000, 300000)):
    add('E 輔助生育', f'夫婦 {a:,}/{s:,}，入息 {mi:,}/{si:,}', married=True, me=E(b=mi, ars=a), sp=E(b=si, ars=s))
for a, s in ((0, 120000), (120000, 0), (70000, 70000)):
    add('E 輔助生育', f'一方冇收入 {a:,}/{s:,}', married=True, me=E(b=500000, ars=a), sp=E(ars=s))
    add('E 輔助生育', f'你冇收入 {a:,}/{s:,}', married=True, me=E(ars=a), sp=E(b=500000, ars=s))
for a in (100000, 0):
    add('E 輔助生育', f'雙方高收入 {a:,}', married=True, me=E(b=6000000, ars=a), sp=E(b=6000000, ars=100000 - a))

# ---------------------------------------------------------------- F. TVC and deferred annuity (30)
for t in (59999, 60000, 60001, 100000):
    add('F TVC', f'TVC {t:,}', me=E(b=500000, tvc=t))
for t, q in ((40000, 30000), (60000, 30000), (0, 60000), (0, 80000), (20000, 20000), (59999, 2)):
    add('F TVC + 年金', f'TVC {t:,} 年金 {q:,}', me=E(b=500000, tvc=t, qdap=q))
for tm, qm, ts, qs, mi, si in ((60000, 0, 60000, 50000, 500000, 400000), (0, 120000, 0, 0, 500000, 400000),
                               (0, 0, 0, 120000, 500000, 400000), (30000, 60000, 30000, 0, 500000, 400000),
                               (0, 60000, 0, 60000, 800000, 50000), (60000, 60000, 0, 0, 500000, 400000),
                               (10000, 0, 50000, 100000, 300000, 300000), (0, 40000, 0, 40000, 6000000, 200000)):
    add('F 夫婦年金分配', f'你 TVC {tm:,}/年金 {qm:,}；另一半 {ts:,}/{qs:,}', married=True,
        me=E(b=mi, tvc=tm, qdap=qm), sp=E(b=si, tvc=ts, qdap=qs))
for tm, qs in ((0, 60000), (60000, 60000), (30000, 100000)):
    add('F 一方冇收入', f'你 TVC {tm:,}；冇收入另一半付年金 {qs:,}', married=True, me=E(b=500000, tvc=tm), sp=E(tvc=20000, qdap=qs))
    add('F 一方冇收入', f'你（冇收入）TVC 20,000；另一半 TVC {tm:,} 你付年金 {qs:,}', married=True,
        me=E(tvc=20000, qdap=qs), sp=E(b=500000, tvc=tm))
for q in (1, 59999):
    add('F TVC + 年金', f'年金 {q:,}', me=E(b=300000, qdap=q))
add('F TVC + 年金', 'TVC 同年金都 60,000，入息 0', me=E(tvc=60000, qdap=60000))

# ---------------------------------------------------------------- G. VHIS (30)
for p in (7999, 8000, 8001, 16000, 16001, 30000):
    add('G 自願醫保', f'單身一位受保人 {p:,}', me=E(b=400000), vhis=[(p, 0)])
add('G 自願醫保', '單身五位受保人各 9,000', me=E(b=400000), vhis=[(9000, 0)] * 5)
add('G 自願醫保', '單身填咗配偶欄（應忽略）', me=E(b=400000), vhis=[(5000, 9000)])
for a, s in ((8000, 8000), (16000, 0), (0, 16000), (12000, 12000), (3000, 0), (0, 3000), (20000, 1)):
    add('G 自願醫保', f'夫婦同一受保人 {a:,}/{s:,}', married=True, me=E(b=500000), sp=E(b=300000), vhis=[(a, s)])
for rows in (((8000, 8000), (16000, 0), (0, 16000)), ((5000, 5000),) * 4, ((30000, 30000), (1, 1))):
    add('G 自願醫保', f'夫婦多位受保人 {rows}', married=True, me=E(b=700000), sp=E(b=60000), vhis=rows)
for a, s in ((0, 20000), (20000, 0), (10000, 10000)):
    add('G 自願醫保', f'另一半冇收入 {a:,}/{s:,}', married=True, me=E(b=500000), vhis=[(a, s)])
    add('G 自願醫保', f'你冇收入 {a:,}/{s:,}', married=True, sp=E(b=500000), vhis=[(a, s)])
add('G 自願醫保', '保費 1 元', me=E(b=400000), vhis=[(1, 0)])
add('G 自願醫保', '入息低過保費', me=E(b=5000), vhis=[(8000, 0)])

# ---------------------------------------------------------------- H. rent (40)
for months in (1, 3, 6, 11, 12):
    add('H 租金月數', f'單身租 {months} 個月 150,000', me=E(b=500000), rent=dict(amount=150000, months=months))
for others in (1, 2, 3):
    add('H 合租', f'單身合租 {others} 人 240,000', me=E(b=500000), rent=dict(amount=240000, others=others))
for amt in (1, 99999, 100000, 100001, 119999, 120000, 120001):
    add('H 租金上限', f'租金 {amt:,}（有幼童）', me=E(b=500000), young=True, rent=dict(amount=amt))
for who in ('me', 'spouse', 'both'):
    for mi, si in ((500000, 300000), (300000, 30000), (60000, 900000)):
        add('H 夫婦租金', f'租約 {who}；入息 {mi:,}/{si:,}', married=True, me=E(b=mi), sp=E(b=si),
            rent=dict(amount=180000, who=who))
for who, others in (('both', 1), ('me', 2)):
    add('H 夫婦合租', f'租約 {who} 加 {others} 位合租', married=True, me=E(b=500000), sp=E(b=400000),
        rent=dict(amount=300000, who=who, others=others))
add('H 夫婦租金', '另一半冇收入，租約係另一半', married=True, me=E(b=500000), rent=dict(amount=120000, who='spouse'))
add('H 夫婦租金', '你冇收入，租約係你', married=True, sp=E(b=500000), rent=dict(amount=120000, who='me'))
for months in (3, 9):
    add('H 年中由租轉供', f'租 {months} 個月 60,000，之後供樓利息 150,000', me=E(b=800000), young=True,
        rent=dict(amount=60000, months=months), hli=dict(amount=150000))
add('H 租金月數', '租 1 個月，上限 8,333', me=E(b=500000), rent=dict(amount=10000, months=1))
add('H 租金月數', '夫婦租 7 個月加幼童', married=True, me=E(b=500000), sp=E(b=500000), young=True,
    rent=dict(amount=140000, months=7, who='both'))
add('H 租金上限', '入息低過租金', me=E(b=30000), rent=dict(amount=100000))

# ---------------------------------------------------------------- I. home loan interest (30)
for amt in (1, 99999, 100000, 100001, 120000, 200000):
    add('I 供樓利息', f'利息 {amt:,}（有幼童）', me=E(b=600000), young=True, hli=dict(amount=amt))
for others in (1, 2, 3):
    add('I 聯名業主', f'另有 {others} 位業主，利息 300,000', me=E(b=600000), hli=dict(amount=300000, others=others))
for who in ('me', 'spouse', 'both'):
    for mi, si in ((600000, 400000), (600000, 50000), (100000, 800000)):
        add('I 夫婦供樓', f'業主 {who}；入息 {mi:,}/{si:,}', married=True, me=E(b=mi), sp=E(b=si),
            hli=dict(amount=150000, who=who))
add('I 提名配偶', '業主另一半冇收入（提名你）', married=True, me=E(b=600000), hli=dict(amount=150000, who='spouse'))
add('I 提名配偶', '業主你冇收入（提名另一半）', married=True, sp=E(b=600000), hli=dict(amount=150000, who='me'))
add('I 提名配偶', '雙方業主，另一半冇收入', married=True, me=E(b=600000), hli=dict(amount=150000, who='both'))
add('I 供樓利息', '入息低過利息', me=E(b=40000), hli=dict(amount=100000))
add('I 聯名業主', '夫婦加 1 位業主，有幼童', married=True, me=E(b=600000), sp=E(b=600000), young=True,
    hli=dict(amount=300000, who='both', others=1))
add('I 供樓利息', '利息 0', me=E(b=600000), hli=dict(amount=0))
add('I 聯名業主', '單身加 3 位業主，利息細', me=E(b=600000), hli=dict(amount=10000, others=3))

# ---------------------------------------------------------------- J. elderly residential care (25)
for fee in (99999, 100000, 100001, 110000, 110001, 200000):
    add('J 長者院費', f'一位長者 {fee:,}', me=E(b=600000), eld=[(fee, 0)])
for rows in (((60000, 60000),), ((0, 150000),), ((150000, 0), (0, 150000)), ((50000, 50000), (50000, 50000), (50000, 50000)),
             ((120000, 0), (30000, 0)), ((1, 1),)):
    for mi, si in ((500000, 400000), (900000, 60000)):
        add('J 夫婦長者院費', f'{rows}；入息 {mi:,}/{si:,}', married=True, me=E(b=mi), sp=E(b=si), eld=rows)
add('J 長者院費', '另一半冇收入，佢付院費', married=True, me=E(b=600000), eld=[(0, 120000)])
add('J 長者院費', '你冇收入，你付院費', married=True, sp=E(b=600000), eld=[(120000, 0)])
add('J 長者院費', '入息低過院費', me=E(b=50000), eld=[(100000, 0)])
add('J 長者院費', '三位長者單身', me=E(b=900000), eld=[(100000, 0)] * 3)
add('J 長者院費', '院費 1 元', me=E(b=400000), eld=[(1, 0)])

# ---------------------------------------------------------------- K. family allowances (40)
for kids in (1, 2, 5, 9):
    add('K 子女', f'單身 {kids} 名子女', me=E(b=600000), kids=kids)
for kids, nb in ((1, 1), (3, 2), (2, 2)):
    add('K 新生嬰兒', f'{kids} 名子女，其中 {nb} 名新生', me=E(b=600000), kids=kids, newborn=nb)
for p60, p60l, p55, p55l in ((1, 0, 0, 0), (1, 1, 0, 0), (4, 2, 0, 0), (0, 0, 2, 1), (2, 2, 2, 2), (8, 0, 0, 0)):
    add('K 供養父母', f'60+ {p60}（同住 {p60l}）55–59 {p55}（同住 {p55l}）', me=E(b=900000),
        p60=p60, p60l=p60l, p55=p55, p55l=p55l)
for sib, sibd in ((1, 0), (3, 0), (1, 1), (2, 2)):
    add('K 兄弟姊妹及傷殘受養人', f'兄弟姊妹 {sib}，其中傷殘 {sibd}', me=E(b=900000), sib=sib, sibd=sibd)
for kids in (0, 1, 3):
    add('K 單親', f'單親 {kids} 名子女', me=E(b=500000), kids=kids, spar=True)
# Single parent at incomes where the allowance changes the tax in both years, up to the standard-rate range.
for kids, nb, inc, p60 in ((1, 0, 800000, 0), (2, 1, 1200000, 0), (1, 0, 2500000, 0), (2, 0, 6000000, 0), (1, 0, 900000, 1)):
    add('K 單親', f'單親 {kids} 名子女（新生 {nb}）、60+ 父母 {p60}、入息 {inc:,}', me=E(b=inc), kids=kids, newborn=nb, p60=p60, spar=True)
add('K 傷殘', '本人傷殘', me=E(b=500000), dis=True)
add('K 傷殘', '本人傷殘、已婚另一半冇收入', married=True, me=E(b=500000), dis=True)
for mi, si in ((360000, 360000), (8000000, 300000), (300000, 8000000), (2000000, 200000)):
    add('K 夫婦分配父母', f'兩位 60+ 父母；入息 {mi:,}/{si:,}', married=True, me=E(b=mi), sp=E(b=si), p60=2)
    add('K 子女畀邊個', f'兩名子女；入息 {mi:,}/{si:,}', married=True, me=E(b=mi), sp=E(b=si), kids=2)
add('K 夫婦分配父母', '六位父母祖父母＋兄弟姊妹', married=True, me=E(b=500000), sp=E(b=450000), p60=4, p60l=2, p55=2, sib=2)
add('K 子女', '九名子女，其中兩名傷殘，入息 0', kids=9, kidd=2)
add('K 子女畀邊個', '一方用標準稅率，子女畀另一方', married=True, me=E(b=30000000), sp=E(b=600000), kids=3, newborn=1)

# ---------------------------------------------------------------- L. couples (40)
for mi, si in ((0, 0), (0, 500000), (500000, 0), (1, 1), (1, 500000), (132000, 132000), (264000, 0),
               (5000000, 5000000), (10000000, 1), (400000, 400000), (264001, 1), (300000, 299999)):
    add('L 夫婦收入組合', f'入息 {mi:,}/{si:,}', married=True, me=E(b=mi), sp=E(b=si))
for mi, si in ((0, 600000), (600000, 0)):
    add('L 一方冇收入', f'{mi:,}/{si:,}，冇收入嗰方有進修同 TVC', married=True,
        me=E(b=mi, edu=40000 if mi == 0 else 0, tvc=60000 if mi == 0 else 0),
        sp=E(b=si, edu=40000 if si == 0 else 0, tvc=60000 if si == 0 else 0))
for mi, si in ((200000, 200000), (500000, 100000), (1000000, 1000000), (150000, 600000)):
    add('L 合併 vs 分開', f'{mi:,}/{si:,} 加家庭負擔', married=True, me=E(b=mi), sp=E(b=si), kids=2, p60=2,
        rent=dict(amount=200000, who='both'))
    add('L 合併 vs 分開', f'{mi:,}/{si:,} 加大額捐款同院費', married=True, me=E(b=mi, don=150000), sp=E(b=si),
        eld=[(120000, 0)])
for mi, si in ((5000000, 5000000), (6000000, 50000), (50000, 6000000)):
    add('L 標準稅率夫婦', f'{mi:,}/{si:,}', married=True, me=E(b=mi), sp=E(b=si), kids=1, p55=1)
add('L 夫婦收入組合', '雙方入息剛好等於基本免稅額', married=True, me=E(b=132000), sp=E(b=145000))
add('L 夫婦收入組合', '雙方都只有 1 元', married=True, me=E(b=1, edu=1), sp=E(b=1))
for mi, si in ((300000, 300000), (700000, 50000)):
    add('L 全部扣除一齊用', f'{mi:,}/{si:,}', married=True, me=E(b=mi, edu=50000, tvc=30000, ars=40000, don=20000, qdap=20000),
        sp=E(b=si, edu=50000, tvc=30000, ars=40000, don=20000, qdap=20000), kids=2, newborn=1, p60=2, p60l=1,
        young=True, rent=dict(amount=150000, months=8, who='both'), hli=dict(amount=80000, who='both'),
        vhis=[(9000, 9000), (5000, 0)], eld=[(80000, 40000)])
for d in (-1, 0, 1):
    add('L 夫婦收入組合', f'雙方入息 = 已婚免稅額一半 {d:+}', married=True, me=E(b=132000 + d), sp=E(b=132000))

# ---------------------------------------------------------------- M. several jobs (30)
for jobs in (((40000, 6, 0),), ((20000, 12, 0),), ((7000, 12, 0), (7000, 12, 0)), ((0, 12, 80000),),
             ((100000, 1, 0),), ((30000, 0, 50000),), ((15000, 3, 0), (15000, 3, 0), (15000, 3, 0)),
             ((7100, 12, 0),), ((30000, 12, 30000),), ((6000, 12, 0),)):
    add('M 多份工', f'主要 30,000 × 6，另 {jobs}', me=E(m=30000, n=6, mpf=None, jobs=jobs))
for jobs in (((40000, 6, 0),), ((8000, 12, 0),), ((0, 12, 3000000),), ((25000, 12, 0), (25000, 12, 0))):
    add('M 夫婦多份工', f'另一半另有 {jobs}', married=True, me=E(m=35000, mpf=None), sp=E(m=20000, n=6, mpf=None, jobs=jobs))
    add('M 夫婦多份工', f'你另有 {jobs}', married=True, me=E(m=35000, n=6, mpf=None, jobs=jobs), sp=E(m=20000, mpf=None))
for jobs in (((50000, 12, 0), (50000, 12, 0), (50000, 12, 0)), ((7099, 12, 0), (7101, 12, 0))):
    add('M 多份工', f'三份工 {jobs}', me=E(m=50000, mpf=None, jobs=jobs))
add('M 多份工', '主要工 0 個月，第二份工全年', me=E(m=30000, n=0, mpf=None, jobs=((30000, 12, 0),)))
add('M 多份工', '只有兼職低過 7,100', me=E(m=5000, mpf=None, jobs=((5000, 12, 0),)))
add('M 多份工', '你冇主要工，只有第二份工', married=True, me=E(m=0, mpf=None, jobs=((40000, 12, 0),)), sp=E(m=30000, mpf=None))
add('M 多份工', '兩份工都係 0', me=E(m=0, mpf=None, jobs=((0, 12, 0),)))
add('M 多份工', '轉工，花紅喺第二份', me=E(m=30000, n=4, mpf=None, jobs=((45000, 8, 90000),)))
add('M 多份工', '同時兩份高薪', me=E(m=200000, mpf=None, jobs=((200000, 12, 0),)))

# ---------------------------------------------------------------- N. extremes and mixtures (to 500)
add('N 極端', '全部零', me=E())
add('N 極端', '入息 0，全部扣除都填滿', me=E(edu=100000, tvc=60000, qdap=60000, ars=100000, don=100000), young=True,
    rent=dict(amount=120000), vhis=[(8000, 0)], eld=[(110000, 0)], kids=9, p60=8)
add('N 極端', '入息 1 億，全部扣除都填滿', me=E(b=100000000, edu=100000, tvc=60000, qdap=60000, ars=100000, don=50000000),
    young=True, rent=dict(amount=120000), vhis=[(8000, 0)] * 5, eld=[(110000, 0)] * 3, kids=9, p60=8)
add('N 極端', '夫婦都 1 億', married=True, me=E(b=100000000, don=1000000), sp=E(b=100000000, don=1000000), kids=3, p60=4)
add('N 極端', '單身入息剛好等於全部免稅額', me=E(b=132000 + 130000 * 2), kids=2)
seed = 0
while len(CASES) < 500:   # deterministic mixtures to make up the count
    seed += 1
    k = seed
    add('N 綜合', f'綜合 #{seed}', married=bool(k % 2),
        me=E(b=50000 * (k % 23), edu=7000 * (k % 5), tvc=12000 * (k % 6), ars=30000 * (k % 4), don=9000 * (k % 7), qdap=15000 * (k % 5)),
        sp=E(b=40000 * (k % 19), edu=9000 * (k % 3), tvc=20000 * (k % 4), don=11000 * (k % 3), qdap=25000 * (k % 3)),
        kids=k % 4, newborn=min(k % 4, k % 2), p60=k % 3, p60l=(k % 3) // 2, p55=k % 2, sib=k % 2, young=bool(k % 3 == 0),
        rent=dict(amount=20000 * (k % 9), months=1 + k % 12, who=('me', 'spouse', 'both')[k % 3], others=k % 2) if k % 4 else None,
        hli=dict(amount=30000 * (k % 6), who=('both', 'me', 'spouse')[k % 3]) if k % 5 == 0 else None,
        vhis=[(4000 * (k % 5), 3000 * (k % 4))] if k % 3 else (), eld=[(50000 * (k % 3), 40000 * (k % 2))] if k % 6 == 0 else ())
assert len(CASES) == 500, len(CASES)
# Three year-labelled standard-rate boundary rows and one couple row are duplicates.
# Every case runs both years, so retaining the first occurrence preserves coverage.
unique = {}
for case in CASES:
    key = json.dumps(page_state(case['case']), sort_keys=True)
    unique.setdefault(key, case)
CASES[:] = list(unique.values())
assert len(CASES) == 496, len(CASES)

# ---------------------------------------------------------------- O. earlier years, tenancy lists, year of marriage
PAST = tuple(OLD_YEAR)
RENT_YEARS = tuple(y for y in PAST if OLD_YEAR[y]['rent']) + tuple(YEAR)   # domestic rent deduction from 2022/23
for nci in (0, 1, 50000, 50001, 100000, 150000, 200000, 200001, 83350, 105555, 133333, 164705, 164706, 164710, 400000):
    add('O 舊年度稅階', f'基本免稅額後 {nci:,}', me=E(b=132000 + nci), years=PAST)
for ni in (2021999, 2022000, 2022001, 4999999, 5000000, 5000100, 6000000):
    add('O 舊年度標準稅率', f'入息淨額 {ni:,}', me=E(b=ni), years=PAST)
for m in (7099, 7100, 25000, 45000):
    add('O 舊年度強積金', f'月薪 {m:,} × 12，自動計', me=E(m=m, mpf=None), years=PAST)
for kids, newb in ((1, 0), (1, 1), (3, 1)):
    add('O 舊年度子女', f'單親，{kids} 名子女，新生 {newb}', me=E(b=900000), kids=kids, newborn=newb, spar=True, years=PAST)
    add('O 舊年度子女', f'夫婦，{kids} 名子女，新生 {newb}', married=True, me=E(b=900000), sp=E(b=500000), kids=kids, newborn=newb, years=PAST)
add('O 舊年度父母', '同住同唔同住，60 歲同 55 歲', me=E(b=900000), p60=2, p60l=1, p55=2, p55l=1, sib=1, years=PAST)
add('O 舊年度長者院費', '院費 150,000', me=E(b=900000), eld=[(150000, 0)], years=PAST)
add('O 舊年度輔助生育', '輔助生育 80,000', me=E(b=900000, ars=80000), years=PAST)
add('O 舊年度租金', '租金 168,000', me=E(b=900000), rent=dict(amount=168000), years=PAST)
add('O 舊年度租金', '租金 168,000，同年幼子女住', me=E(b=900000), kids=1, young=True, rent=dict(amount=168000), years=PAST)
add('O 舊年度供樓利息', '利息 150,000，同年幼子女住', me=E(b=900000), kids=1, young=True, hli=dict(amount=150000), years=PAST)
add('O 舊年度夫婦', '一方冇收入', married=True, me=E(b=700000), years=PAST)
add('O 舊年度夫婦', '合併較平', married=True, me=E(b=500000), sp=E(b=60000), years=PAST)
add('O 舊年度夫婦', '標準稅率', married=True, me=E(b=7000000), sp=E(b=3000000), years=PAST)


def T(months, amount, who='me', others=0, before=0): return dict(months=months, amount=amount, who=who, others=others, before=before)


for label, ts in (('兩份租約，一份未到上限', [T(6, 30000), T(6, 60000)]), ('一份 9 個月', [T(9, 60000)]),
                  ('兩份都超過上限', [T(4, 80000), T(8, 200000)]), ('同一位租客分租', [T(5, 70000, others=1), T(7, 40000, others=2)]),
                  ('兩份合共 9 個月', [T(3, 21000), T(6, 54000)])):
    add('O 多份租約', '單身：' + label, me=E(b=900000), tenancies=ts, years=RENT_YEARS)
for label, ts in (('你簽一份，兩人簽一份', [T(6, 90000), T(6, 40000, 'both')]), ('兩人簽，另有租客', [T(6, 90000, 'both', 1), T(6, 30000, 'spouse')])):
    add('O 多份租約', '已婚：' + label, married=True, me=E(b=700000), sp=E(b=450000), tenancies=ts, years=RENT_YEARS)
    add('O 多份租約', '已婚同年幼子女住：' + label, married=True, me=E(b=700000), sp=E(b=450000), kids=1, young=True, tenancies=ts, years=RENT_YEARS)
for label, ts in (
        ('你嘅租約，婚前 6 個月', [T(12, 240000, before=6)]), ('另一半嘅租約，婚前 3 個月', [T(12, 90000, 'spouse', before=3)]),
        ('兩人簽，婚前 6 個月', [T(12, 240000, 'both', before=6)]), ('兩人各租，之後同住你嗰度', [T(12, 240000, before=6), T(6, 60000, 'spouse', before=6)]),
        ('兩人各租，婚後搬新屋', [T(4, 80000, before=4), T(4, 20000, 'spouse', before=4), T(8, 200000, 'both')]),
        ('婚前同人分租', [T(6, 150000, others=1, before=6), T(6, 48000, 'both')]), ('全部喺婚後', [T(8, 60000, 'both')])):
    for me, sp in ((700000, 450000), (450000, 1900000), (900000, 230000), (230000, 900000)):   # the last two: one on the low bands, so whose rent it is matters
        add('O 年中結婚', f'{label}；{me:,} 同 {sp:,}', married=True, me=E(b=me), sp=E(b=sp), tenancies=ts, wed=True, years=RENT_YEARS)


# ---------------------------------------------------------------- closed-form cross-check for section A
def closed_form(case, yr):
    Y = YEAR[yr]
    ni = case['me']['bonus']
    nci = max(0, ni - Y['basic'])
    prog, rest = 0.0, nci
    for r in (0.02, 0.06, 0.10, 0.14):
        part = min(rest, 50000); prog += part * r; rest -= part
    prog += rest * 0.17
    std = 0.15 * min(ni, 5e6) + 0.16 * max(0, ni - 5e6)
    g = math.floor(min(prog, std) + 1e-6)
    return g - min(g, Y['reduction_cap'])


def main():
    page_file = next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(HERE, '..', 'index.html'))
    states = [page_state(c['case']) for c in CASES]
    # The brute-force engine is the slow part; spread it over the machine's cores (results keep their order).
    with multiprocessing.Pool() as pool:
        flat = iter(pool.starmap(household_tax, [(c['case'], yr) for c in CASES for yr in c['years']]))
    expected = [{yr: next(flat) for yr in c['years']} for c in CASES]
    bad_formula = [(c['label'], yr) for c, e in zip(CASES, expected) if c['cat'].startswith('A') for yr in YEAR
                   if abs(e[yr][0] - closed_form(c['case'], yr)) > 1e-6]
    fd, tmp = tempfile.mkstemp(suffix='.json')  # a fresh file each run, so two runs never share one
    try:
        with os.fdopen(fd, 'w') as fh: json.dump(states, fh)
        page = json.loads(subprocess.check_output(['node', os.path.join(HERE, 'edge-cases.js'), '--states', tmp, page_file]))
    finally:
        os.unlink(tmp)
    assert len(page) == len(CASES), 'Incomplete page results'
    per = defaultdict(Counter); fails = []
    for c, e, o in zip(CASES, expected, page):
        for yr in c['years']:
            ok = abs(o[yr]['tax'] - e[yr][0]) < 1e-6
            per[c['cat']]['ok' if ok else 'bad'] += 1
            if not ok: fails.append((c['cat'], c['label'], yr, o[yr]['tax'], e[yr][0], o[yr]['way'], e[yr][1]))
    print(f'{len(CASES)} cases, {sum(len(c["years"]) for c in CASES)} comparisons')
    print(f'closed-form check of the engine on band / standard-rate cases: {"all agree" if not bad_formula else bad_formula}')
    for cat in sorted(per):
        print(f'  {cat:<14} {per[cat]["ok"]:>4} ok  {per[cat]["bad"]:>3} differ')
    for f in fails[:40]:
        print('  DIFF', f)
    print(f'TOTAL: {sum(p["ok"] for p in per.values())} agree, {len(fails)} differ')
    records = [dict(cat=c['cat'], label=c['label'], expected={yr: int(e[yr][0]) for yr in c['years']}, state=s)
               for c, s, e in zip(CASES, states, expected)]
    baseline = os.path.join(HERE, 'edge-cases.json')
    if '--write' not in sys.argv:
        with open(baseline, encoding='utf-8') as fh:
            if json.load(fh) != records:
                raise RuntimeError('Frozen baseline differs from independently regenerated cases')
    if '--write' in sys.argv and not (fails or bad_formula):
        rows = [json.dumps(r, ensure_ascii=False, separators=(',', ':')) for r in records]
        with open(os.path.join(HERE, 'edge-cases.json'), 'w', encoding='utf-8') as fh:
            fh.write('[\n' + ',\n'.join(rows) + '\n]\n')   # one case per line, easy to diff
        print('wrote tests/edge-cases.json')
    sys.exit(1 if fails or bad_formula else 0)


if __name__ == '__main__':
    main()
