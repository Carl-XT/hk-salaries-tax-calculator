"""500 deterministic synthetic HK salaries-tax edge cases, each run in both years.
Run: python3 tests/edge_cases.py [path/to/index.html]
Requires numpy and playwright + Chromium. CHROMIUM_PATH may override browser binary.
All expenses/allowances assume legal eligibility unless specifically testing a cap.
The oracle is independent of the page; married allocations exhaust whole dollars.
Official rules: IRD budget2026_27.htm, ere_house.htm, annuity_qp.htm, acd.htm,
ars.htm, hli_basic.htm, domestic_rent.htm, erc.htm, vhis_qp.htm, all.htm; MPFA employees.
These are constructed cases, not 500 published IRD examples.
"""
import itertools as it
import json
import os
import sys
from pathlib import Path
import numpy as np
from playwright.sync_api import sync_playwright

YEARS = {'2025/26': (132000, 3000, 130000, 50000, 100000),
         '2026/27': (145000, 0, 140000, 55000, 110000)}


def tax(net, allowance, reduction):
    net = np.maximum(0, np.asarray(net, dtype=float))
    z = np.maximum(net - allowance, 0)
    progressive = sum(np.clip(z - 50000*i, 0, 50000)*rate
                      for i, rate in enumerate((.02, .06, .10, .14)))
    progressive += np.maximum(z-200000, 0)*.17
    standard = np.minimum(net, 5000000)*.15 + np.maximum(net-5000000, 0)*.16
    return np.maximum(0, np.floor(np.minimum(progressive, standard)+1e-7)-reduction)


def household(a, b, yr, pool=0, lo=0, hi=None, fixed_a=0, fixed_b=0,
              allowance_a=0, allowance_b=0):
    basic, red, *_ = YEARS[yr]
    if not a or not b:
        return int(tax(a+b-(fixed_a if a else fixed_b)-pool,
                       2*basic+allowance_a+allowance_b, red))
    hi = pool if hi is None else hi
    x = np.arange(np.ceil(lo), np.floor(hi)+1, dtype=float)
    if not len(x):
        x = np.array([lo])
    separate = (tax(a-fixed_a-x, basic+allowance_a, red) +
                tax(b-fixed_b-pool+x, basic+allowance_b, red)).min()
    joint = tax(a+b-fixed_a-fixed_b-pool, 2*basic+allowance_a+allowance_b, red)
    return int(min(separate, joint))


def cases():
    base = dict(mar='single', inc_m='0', inc_n='12', inc_b='0', inc_n_s='12',
                mpfMan=True, d_mpf='0', mpfMan_s=True, d_mpf_s='0')
    rows = []
    def add(group, label, st, oracle):
        state = {**base, **st}
        rows.append(dict(id=f'{group}-{1+sum(r["group"]==group for r in rows):02}',
                         group=group, label=label, state=state,
                         expected={y: oracle(y) for y in YEARS}))
    def single(y, income, deduct=0, extra=0):
        basic, red, *_ = YEARS[y]
        return int(tax(income-deduct, basic+extra, red))
    def married(a,b):
        return dict(mar='married', inc_b=str(a), inc_b_s=str(b))

    # 50 employer-housing cases: accommodation types, period, expenses, rent suffered,
    # and optional rateable value. Actual period income is explicitly supplied.
    for (rate,n,rv_cap), i in it.product(((.04,3,None),(.08,6,None),(.10,12,None),(.10,6,24000),(.10,3,6000)), range(10)):
        monthly=25000+i*5000; annual=monthly*12; period=monthly*n
        exp=i*1000; own=i*1500
        rv=max(0, min((period-exp)*rate, rv_cap if rv_cap is not None else float('inf'))-own)
        h=dict(type=rate, months=n, start=0, income=period, exp=exp, own=own)
        if rv_cap is not None: h['rv']=rv_cap
        add('housing',f'{rate:.0%}, {n} months, rent suffered {own}',
            dict(inc_m=monthly, hb={'0':h}, on_exp=True,d_exp=exp),
            lambda y: dict(rv=rv, inc=annual+rv, tax=single(y,annual+rv,exp)))

    # 50 MPF cases. Month counts are supplied, not inferred from dates. The page estimates a
    # contribution in every month worked (new joiners type their payslip figure instead).
    # Bonuses, where present, are assumed paid in a contributory wage period.
    for m,(n,holiday,bonus,extra) in it.product((7099,7100,29999,30000,45000),
            ((12,0,0,0),(11,0,0,0),(10,0,0,0),(4,0,0,0),(2,0,0,0),
             (1,0,0,0),(8,0,20000,0),(12,0,40000,8000),(6,0,0,30000),(10,0,50000,12000))):
        def monthly_mpf(x): return 0 if x<7100 else min(30000,x)*.05
        paid=n-holiday
        p=0 if paid==0 else monthly_mpf(m)*(paid-1)+monthly_mpf(m+bonus)
        p=int(np.floor(p+.5))+int(np.floor(monthly_mpf(extra)*12+.5))
        inc=m*n+bonus+extra*12; d=min(p,18000,inc)
        st=dict(inc_m=m,inc_n=n,inc_b=bonus,mpfMan=False)
        if extra: st['jobs']=[dict(m=extra,n=12,b=0)]
        add('mpf',f'{m}/month, {n} months, extra {extra}, bonus {bonus}',st,
            lambda y:dict(inc=inc,mpfA=p,mpf=d,tax=single(y,inc,d)))

    # 50 unequal ownership cases including IRD scenario 6 (25% of $180,000).
    for share,(interest,child) in it.product((25,40,50,75,100),
            it.product((20000,99999,100000,120000,180000),(False,True))):
        d=min(interest,120000 if child else 100000)*share/100
        add('hli',f'{share}% ownership, interest {interest}, enhanced cap {child}',
            dict(inc_b=1000000,on_hli=True,d_hli=interest,h_hwho='a',h_ho=int(share<100),h_share=share,d_kidlive=child),
            lambda y:dict(hli=d,tax=single(y,1000000,d)))

    profiles=((650000,0),(0,650000),(200000,650000),(450000,450000),(6000000,350000))
    amounts=((0,0,0,0),(0,0,60000,0),(0,0,0,120000),(40000,0,50000,0),
             (60000,60000,80000,80000),(59999,0,2,0),(0,60000,60001,0),
             (30000,45000,60000,30000),(70000,1000,99999,100),(0,0,1,99999))
    for (a,b),(ta,tb,qa,qb) in it.product(profiles,amounts):
        fa=min(ta,60000) if a else 0; fb=min(tb,60000) if b else 0
        ca=60000-fa if a else 0; cb=60000-fb if b else 0
        pool=min(qa+qb,ca+cb); lo=max(0,pool-cb); hi=min(ca,pool)
        add('qdap',f'income {a}/{b}, TVC {ta}/{tb}, QDAP {qa}/{qb}',
            {**married(a,b),'on_tvc':True,'d_tvc':ta,'d_tvc_s':tb,'d_qdap':qa,'d_qdap_s':qb},
            lambda y:dict(tvc=fa+fb,qdap=pool,tax=household(a,b,y,pool,lo,hi,fa,fb)))

    # 50 disability cases with single earner; distinguish self vs dependent spouse.
    for income,(mode,da,db,kids) in it.product((210000,300000,420000,700000,6000000),
            (('single',False,False,0),('single',True,False,0),('single',True,False,1),
             ('me',False,True,0),('me',True,False,0),('me',True,True,0),
             ('sp',False,True,0),('sp',True,False,0),('sp',True,True,0),('sp',True,False,1))):
        st=dict(inc_b=income) if mode=='single' else married(income if mode=='me' else 0,income if mode=='sp' else 0)
        st.update(a_dis=da,a_dis_s=db,a_kid=kids)
        def expect(y):
            basic,red,child,*_=YEARS[y]; allowance=basic*(1 if mode=='single' else 2)+75000*(da+db)+kids*child
            return dict(tax=int(tax(income,allowance,red)))
        add('disability',f'{mode}, income {income}, disabilities {da}/{db}, children {kids}',st,expect)

    for (a,b),(da,db) in it.product(profiles,((0,0),(99,0),(50,49),(50,50),(60,60),(0,100),(100,0),(200000,0),(0,400000),(900000,200000))):
        pool=min(da+db,.35*(a+b)) if da+db>=100 else 0
        lo=max(0,pool-.35*b); hi=min(.35*a,pool)
        add('donation',f'income {a}/{b}, donations {da}/{db}',
            {**married(a,b),'on_don':True,'d_don':da,'d_don_s':db},
            lambda y:dict(don=pool,tax=household(a,b,y,pool,lo,hi)))

    for (a,b),(da,db) in it.product(profiles,((0,0),(1,0),(99999,0),(100000,0),(100001,0),(60000,60000),(0,100000),(90000,10000),(100000,100000),(1,99999))):
        pool=min(100000,da+db)
        add('ars',f'income {a}/{b}, AR expenses {da}/{db}',
            {**married(a,b),'on_ars':True,'d_ars':da,'d_ars_s':db},
            lambda y:dict(ars=pool,tax=household(a,b,y,pool)))

    # 50 rent cases: two concurrent jobs, explicit housing start months and union of periods.
    for (n1,s1,n2,s2),(rent,others) in it.product(((0,0,0,0),(3,0,0,0),(6,0,3,3),(3,0,3,6),(6,0,6,6)),
            it.product((60000,100000,120000,180000,300000),(0,1))):
        occupied=len(set(range(s1,s1+n1))|set(range(s2,s2+n2)))
        eligible_fraction = (12 - occupied) / 12
        d = min(rent * eligible_fraction, 100000) / (1 + others)  # s.26Y contractual ceiling; s.26ZA excludes rent
        rv=30000*n1*.1+20000*n2*.1; inc=600000+rv
        st=dict(inc_m=30000,jobs=[dict(m=20000,n=12,b=0)],on_rent=True,d_rent=rent,h_m=12,h_ro=others,
                hb={'0':dict(type=.1,months=n1,start=s1),'1':dict(type=.1,months=n2,start=s2)})
        add('rent-overlap',f'housing {n1}@{s1} + {n2}@{s2}, rent {rent}, co-tenants {others}',st,
            lambda y:dict(rent=d,rv=rv,tax=single(y,inc,d)))

    # 50 boundary cases with tax-band edges, 5M standard-rate tier and provisional credit.
    for threshold,offset in it.product((132000,182000,245000,345000,5000000),(-100,-2,-1,0,1,2,9,10,99,100)):
        inc=threshold+offset; paid=40000 if offset%2 else 1000000
        add('boundary',f'income {inc}, provisional credit {paid}',dict(inc_b=inc,c_paid=paid),
            lambda y:dict(tax=single(y,inc),gross=single('2026/27',inc) if y=='2026/27' else int(tax(inc,132000,0))))
        rows[-1]['expected']['2025/26']['bill_total']=single('2025/26',inc)-paid+single('2026/27',inc)

    # 50 elderly care / dependent-parent alternatives combined with per-person VHIS cap.
    for premium,(fee,live) in it.product((0,7999,8000,8001,20000),it.product((1000,50000,55000,100000,150000),(False,True))):
        def expect(y):
            _,_,_,parent,cap=YEARS[y]; v=min(premium,8000)+2000
            return dict(vhis=v,tax=min(single(y,900000,v+min(fee,cap)),single(y,900000,v,parent*(2 if live else 1))))
        add('elder-vhis',f'premium {premium}, care fee {fee}, full-year co-residence {live}',
            dict(inc_b=900000,a_p60=1,a_p60l=int(live),on_eld=True,el=[dict(a=fee,overlap=2 if live else 1)],
                 on_vhis=True,vh=[dict(a=premium),dict(a=2000)]),expect)
    assert len(rows)==500 and len({json.dumps(r['state'],sort_keys=True) for r in rows})==500
    return rows


def main():
    html=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
    rows=cases(); errors=[]
    with sync_playwright() as p:
        opts={'args':['--no-sandbox']}
        if os.environ.get('CHROMIUM_PATH'): opts['executable_path']=os.environ['CHROMIUM_PATH']
        browser=p.chromium.launch(**opts); page=browser.new_page()
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('**/fonts.googleapis.com/**',lambda r:r.abort())
        page.route('**/fonts.gstatic.com/**',lambda r:r.abort())
        page.set_content(html.read_text(encoding='utf-8'),wait_until='domcontentloaded')
        actual=page.evaluate('''rows=>rows.map(({state})=>Object.fromEntries(['2025/26','2026/27'].map(y=>{
          const r=hkTax.compute(y,state), d=[...r.D,...(r.spD||[])];
          const o={tax:r.tax,gross:r.gross,inc:r.inc,rv:r.rv||0,mpfA:r.mpfA,
            bill_total:hkTax.billCalc(r,state).tot};
          for(const k of ['mpf','hli','tvc','qdap','don','ars','rent','vhis'])
            o[k]=d.filter(x=>x.k===k).reduce((s,x)=>s+x.a,0);
          return [y,o];
        })))''',rows)
        browser.close()
    stats={}; failures=[]; assertions=0
    for row,result in zip(rows,actual):
        st=stats.setdefault(row['group'],[0,0]);
        for y,expected in row['expected'].items():
            assertions+=len(expected)
            mismatches={k:{'expected':v,'actual':result[y].get(k)} for k,v in expected.items()
                        if result[y].get(k) is None or abs(result[y][k]-v)>1e-6}
            st[bool(mismatches)]+=1
            if mismatches: failures.append(dict(id=row['id'],year=y,label=row['label'],state=row['state'],diff=mismatches))
    print(json.dumps(dict(cases=len(rows),year_comparisons=2*len(rows),assertions=assertions,groups=stats,
                          failed=len(failures),page_errors=errors,failures=failures),indent=2))
    return int(bool(failures or errors))

if __name__=='__main__': sys.exit(main())
