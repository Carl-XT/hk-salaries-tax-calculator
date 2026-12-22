"""Mutation check: plant one small, realistic bug at a time in a copy of index.html and confirm that
the frozen edge cases (edge-cases.js) notice it. A test suite that never fails proves little; this shows
how sensitive it is.

Usage (from the repo root): python3 tests/mutation_check.py
"""
import json, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, '..', 'index.html'), encoding='utf-8').read()
with open(os.path.join(HERE, 'edge-cases.json'), encoding='utf-8') as fh:
    TOTAL = sum(len(row['expected']) for row in json.load(fh))

MUTANTS = [
    ('Tax band width 50,000 → 49,999', 'bw: 50000,', 'bw: 49999,'),
    ('Top rate 17% → 16%', 'rates: [0.02, 0.06, 0.1, 0.14, 0.17]', 'rates: [0.02, 0.06, 0.1, 0.14, 0.16]'),
    ('Standard rate 15% → 14.9%', 'std: 0.15,', 'std: 0.149,'),
    ('Second standard rate 16% → 15%', 'std2: 0.16,', 'std2: 0.15,'),
    ('Standard-rate cut-off 5M → 5.1M', 'stdCut: 5e6,', 'stdCut: 5.1e6,'),
    ('MPF threshold 7,100 → 7,000', 'mpfMin: 7100,', 'mpfMin: 7000,'),
    ('MPF ceiling income 30,000 → 31,000', 'mpfMax: 30000,', 'mpfMax: 31000,'),
    ('MPF deduction cap 18,000 → 18,500', 'mpf: 18000,', 'mpf: 18500,'),
    ('TVC cap 60,000 → 61,000', 'tvc: 60000,', 'tvc: 61000,'),
    ('VHIS cap 8,000 → 8,100', 'vhis: 8000,', 'vhis: 8100,'),
    ('Self-education cap 100,000 → 100,500', 'edu: 100000,', 'edu: 100500,'),
    ('Housing extra for young child 20,000 → 0', 'homeKid: 20000,', 'homeKid: 0,'),
    ('Assisted reproduction cap 100,000 → 120,000', 'ars: 100000,', 'ars: 120000,'),
    ('Donation cap 35% → 34%', 'donPct: 0.35', 'donPct: 0.34'),
    ('Sibling allowance 37,500 → 37,000', 'sib: 37500,', 'sib: 37000,'),
    ('Disabled dependant 75,000 → 70,000', 'dis: 75000,', 'dis: 70000,'),
    ('2025/26 reduction cap 3,000 → 2,999', 'red: 3000,', 'red: 2999,'),
    ('2025/26 elderly cap 100,000 → 110,000', 'eld: 100000,', 'eld: 110000,'),
    ('Self-education etc. no longer stop at own income', 'const u = Math.min(a, room);', 'const u = a;'),
    ('Donation threshold 100 → 101', ">= 100) ? v('don') : 0", ">= 101) ? v('don') : 0"),
    ('Couple assisted-reproduction cap per person', "arsPool=st.on_ars?Math.min(R.cap.ars,num(st,'d_ars')+num(st,'d_ars_s')):0",
     "arsPool=st.on_ars?Math.min(R.cap.ars,num(st,'d_ars'))+Math.min(R.cap.ars,num(st,'d_ars_s')):0"),
    ('Rent cap not pro-rated by months', 'ceiling = cap * rentedMonths / 12', 'ceiling = cap'),
    ('Rent shared tenants ignored', "sh = k(w) / (k(w) + cn(st, 'h_ro')),", 'sh = 1,'),
    ('2026/27 basic allowance 145,000 → 144,000', 'basic: 145000,', 'basic: 144000,'),
    ('2026/27 married allowance 290,000 → 289,000', 'married: 290000,', 'married: 289000,'),
    ('2026/27 single parent allowance 145,000 → 144,000', 'single: 145000,', 'single: 144000,'),
    ('2026/27 child allowance 140,000 → 139,000', 'child: 140000,', 'child: 139000,'),
    ('2026/27 parent allowance (60+) 55,000 → 54,000', 'p60: 55000,', 'p60: 54000,'),
    ('2026/27 elderly cap 110,000 → 100,000', 'eld: 110000,', 'eld: 100000,'),
    ('Standard rate never used (progressive only)', 'gross = Math.floor(Math.min(prog, std) + 1e-6),', 'gross = Math.floor(prog + 1e-6),'),
    ('Joint assessment never chosen', 'if (pj.net < sep) {', 'if (false) {'),
    ('Couple: the tidy split passes for the least tax', 'least: Math.min(best.cost, pj.net)', 'least: Math.min(sep, pj.net)'),
    # Earlier years
    ('Earlier years: basic allowance 132,000 → 131,000', '({basic:132000,', '({basic:131000,'),
    ('Earlier years: married allowance 264,000 → 263,000', ',married:264000,', ',married:263000,'),
    ('Earlier years: parent allowance (60+) 50,000 → 46,000', 'p60:50000,', 'p60:46000,'),
    ('Earlier years: elderly cap 100,000 → 92,000', 'eld:100000,red,', 'eld:92000,red,'),
    ("2020/21 reduction cap 10,000 → 9,000", "'2020/21': oldYear(120000,10000,", "'2020/21': oldYear(120000,9000,"),
    ("2021/22 rent deduction one year early", "'2021/22': oldYear(120000,10000,false,false,false)", "'2021/22': oldYear(120000,10000,false,false,true)"),
    ("2022/23 reduction cap 6,000 → 3,000", "'2022/23': oldYear(120000,6000,", "'2022/23': oldYear(120000,3000,"),
    ("2022/23 rent deduction missing", "'2022/23': oldYear(120000,6000,false,false,true)", "'2022/23': oldYear(120000,6000,false,false,false)"),
    ("2023/24 child allowance 130,000 → 120,000", "'2023/24': oldYear(130000,", "'2023/24': oldYear(120000,"),
    ("2023/24 16% standard rate one year early", "'2023/24': oldYear(130000,3000,false,", "'2023/24': oldYear(130000,3000,true,"),
    ("2023/24 extra housing and assisted reproduction one year early", "'2023/24': oldYear(130000,3000,false,false,", "'2023/24': oldYear(130000,3000,false,true,"),
    ("2024/25 reduction cap 1,500 → 3,000", "'2024/25': oldYear(130000,1500,", "'2024/25': oldYear(130000,3000,"),
    ("2024/25 single 15% standard rate", "'2024/25': oldYear(130000,1500,true,", "'2024/25': oldYear(130000,1500,false,"),
    ("2024/25 extra housing and assisted reproduction missing", "'2024/25': oldYear(130000,1500,true,true,", "'2024/25': oldYear(130000,1500,true,false,"),
    # Tenancy lists and the year of marriage
    ('Tenancy list: ceiling not pro-rated by months', 'cap*q/12)*count', 'cap)*count'),
    ('Tenancy list: other tenants ignored', '*count/(count+others)*claim', '*claim'),
    ('Tenancy list: only the first tenancy counts', 'rows=Array.isArray(st.leases)?st.leases:[], pre=', 'rows=Array.isArray(st.leases)?st.leases.slice(0,1):[], pre='),
    ('Year of marriage: months before the marriage ignored', "p0=split?num(row,'pre'):0", 'p0=0'),
    ('Year of marriage: no ceiling before the marriage', 'Math.min(perMonth*p,R.cap.home*p/12)', '(perMonth*p)'),
    ('Year of marriage: other tenants ignored before the marriage', '/(count+others);preMonths', '/count;preMonths'),
    ('Year of marriage: earlier rent goes to the wrong spouse', 'split?{a:pre.a,s:pre.s,post}', 'split?{a:pre.s,s:pre.a,post}'),
    ('Year of marriage: earlier rent shared freely', 'split?{a:pre.a,s:pre.s,post}', 'split?{a:0,s:0,post:post+pre.a+pre.s}'),
    ('Year of marriage: whole rent counted again after the marriage', 'p>0?perMonth*q:amount', 'amount'),
]


def run(path):
    p = subprocess.run(['node', os.path.join(HERE, 'edge-cases.js'), path], capture_output=True, text=True)
    m = re.search(r'TOTAL: (\d+) agree, (\d+) differ', p.stdout)
    if not m: raise RuntimeError(p.stderr or p.stdout or 'No test results')
    ok, bad = int(m.group(1)), int(m.group(2))
    if ok + bad != TOTAL or p.returncode != int(bad > 0):
        raise RuntimeError('Incomplete or invalid test run')
    return ok, bad


def main():
    if run(os.path.join(HERE, '..', 'index.html')) != (TOTAL, 0):
        raise RuntimeError('Unmodified baseline must pass before mutation testing')
    def try_one(mutant):
        name, old, new = mutant
        if SRC.count(old) != 1:
            return name, None
        fd, path = tempfile.mkstemp(suffix='.html')
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(SRC.replace(old, new))
        try:
            return name, run(path)[1]
        finally:
            os.unlink(path)

    # Each mutant is a separate node run, so several run at once; results print in list order.
    caught = 0
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 2) as pool:
        for name, bad in pool.map(try_one, MUTANTS):
            if bad is None:
                print(f'  SKIP (pattern not found once): {name}')
                continue
            caught += bad > 0
            print(f'  {"caught" if bad > 0 else "MISSED"}  {name}: {bad} of {TOTAL:,} comparisons changed')
    print(f'{caught} of {len(MUTANTS)} planted bugs caught')
    sys.exit(0 if caught == len(MUTANTS) else 1)


if __name__ == '__main__':
    main()
