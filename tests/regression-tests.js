// Regression tests: runs the calculator's own engine against published worked answers.
// Usage: npm ci --prefix tests; node tests/regression-tests.js [path/to/index.html]  (default: ../index.html)
// Exits with code 1 if any check fails.
const fs=require('fs'),path=require('path');
let JSDOM,VirtualConsole;try{({JSDOM,VirtualConsole}=require('jsdom'))}catch(e){console.error('jsdom is missing. Run: npm ci --prefix tests');process.exit(2)}
const file=process.argv[2]||[path.join(__dirname,'..','index.html'),path.join(__dirname,'index.html')].find(f=>fs.existsSync(f));
const html=fs.readFileSync(file,'utf8');
// Any script error on the page fails the run.
const pageErrors=[],vc=new VirtualConsole();vc.on('jsdomError',e=>pageErrors.push(e.message));vc.on('error',m=>pageErrors.push(String(m)));
const w=new JSDOM(html,{runScripts:'dangerously',pretendToBeVisual:true,virtualConsole:vc}).window;
const {compute,Y,C,billCalc}=w.hkTax;

// Base state = a blank form. Income entered as one annual figure in "bonus" with months=12,
// MPF switched to manual where the source shows no MPF deduction.
const base={mar:'single',home:'none',inc_m:'0',inc_n:'12',inc_b:'0',inc_n_s:'12',d_vhisn:1,mpfMan:true,d_mpf:'0',mpfMan_s:true,d_mpf_s:'0'};
const st=o=>Object.assign({},base,o);

// Mirrors render(): 2027 bill = 2025/26 final − provisional paid + 2026/27 provisional
function bill(s,paid){const a=compute('2025/26',s),b=compute('2026/27',s);return{final:a.tax,gross:a.gross,bal:a.tax-paid,prov:b.gross,tot:a.tax-paid+b.gross,way:a.way,way27:b.way}}
const dsum=(r,k)=>[...r.D,...(r.spD||[])].filter(o=>o.k===k).reduce((t,o)=>t+o.a,0);

let pass=0,fail=0;
function check(name,src,got,exp){
  const rows=Object.keys(exp).map(k=>{const ok=Math.round(got[k])===exp[k]||got[k]===exp[k];ok?pass++:fail++;return `   ${ok?'✓':'✗'} ${k.padEnd(10)} expected ${String(exp[k]).padStart(10)}  got ${String(typeof got[k]==='number'?Math.round(got[k]):got[k]).padStart(10)}`});
  console.log(`\n${name}\n   source: ${src}\n`+rows.join('\n'));
}

// Opening a shared link selects its language for the new page.
for (const [query, expected] of [['en', 'en'], ['yue', 'zh-HK'], ['hans', 'zh-Hans'], ['invalid', 'zh-HK']]) {
  const page = new JSDOM(html, {url: 'https://calculator.test/?lang=' + query, runScripts: 'dangerously', pretendToBeVisual: true});
  check('Language link: ' + query, 'Page startup', {lang: page.window.document.documentElement.lang}, {lang: expected});
  page.window.close();
}

// Each language version names its own address as canonical, and the footer's date line carries the data date, the
// test record and the IRD calculator for that language.
// The date comes from DATA_AS_OF, because the weekly check moves it (tests/data_date.py). The wording is typed here.
const [asOfYear, asOfMonth, asOfDay] = html.match(/const DATA_AS_OF = '(\d{4}-\d{2}-\d{2})'/)[1].split('-').map(Number);
const asOfZh = `${asOfYear} 年 ${asOfMonth} 月 ${asOfDay} 日`;
const asOfEn = `${asOfDay} ${['January','February','March','April','May','June','July','August','September','October','November','December'][asOfMonth - 1]} ${asOfYear}`;
for (const [query, canonical, trust, ird] of [
  ['', 'https://hksalarytax.pages.dev/', `稅率及免稅額資料更新至 ${asOfZh} · 已用稅務局例子核對 · 用稅務局計算器對數`, 'https://www.ird.gov.hk/chi/ese/st_comp_2026_27/cstcfrm.htm'],
  ['?lang=yue', 'https://hksalarytax.pages.dev/', `稅率及免稅額資料更新至 ${asOfZh} · 已用稅務局例子核對 · 用稅務局計算器對數`, 'https://www.ird.gov.hk/chi/ese/st_comp_2026_27/cstcfrm.htm'],
  ['?lang=hans', 'https://hksalarytax.pages.dev/?lang=hans', `税率及免税额资料更新至 ${asOfZh} · 已用税务局例子核对 · 用税务局计算器核对`, 'https://www.ird.gov.hk/chi/ese/st_comp_2026_27/cstcfrm.htm'],
  ['?lang=en', 'https://hksalarytax.pages.dev/?lang=en', `Tax rates and allowances checked up to ${asOfEn} · Tested against IRD examples · Cross-check with the IRD calculator`, 'https://www.ird.gov.hk/eng/ese/st_comp_2026_27_budget/stc.htm']]) {
  const page = new JSDOM(html, {url: 'https://calculator.test/' + query, runScripts: 'dangerously', pretendToBeVisual: true}), d = page.window.document;
  check('Search tags and footer date line: ' + (query || 'no lang'), 'Page startup',
    {canonical: [...d.querySelectorAll('link[rel=canonical]')].map(l => l.href).join(), hreflang: d.querySelectorAll('link[rel=alternate][hreflang]').length, trust: d.getElementById('asOfLine').textContent.replace(/\s+/g, ' ').trim(), ird: d.getElementById('trustIrd').href},
    {canonical, hreflang: 4, trust, ird});
  page.window.close();
}

// With no ?lang= link the page opens in Traditional Chinese whatever the browser's language, which it never reads.
for (const [browser, expected] of [['zh-HK','zh-HK'],['zh-TW','zh-HK'],['zh-Hant','zh-HK'],['yue','zh-HK'],['zh-CN','zh-HK'],['zh','zh-HK'],['zh-Hans','zh-HK'],['en-US','zh-HK'],['ja-JP','zh-HK']]) {
  const page = new JSDOM(html, {url: 'https://calculator.test/', runScripts: 'dangerously', pretendToBeVisual: true,
    beforeParse: w => { Object.defineProperty(w.navigator, 'language', {value: browser}); Object.defineProperty(w.navigator, 'languages', {value: [browser]}); }});
  check('Default language: browser ' + browser, 'Page startup', {lang: page.window.document.documentElement.lang}, {lang: expected});
  page.window.close();
}

// ---------- IRD official examples, 2026-27 Budget (ird.gov.hk/eng/pdf/2026/example2627.pdf)
const IRD='IRD 2026-27 Budget illustrative examples';
check('IRD Ex.1  Mr Cheung, single, salary 380,000, provisional paid 10,000',IRD,
  bill(st({inc_b:'380000'}),10000),{gross:24160,final:21160,bal:11160,prov:21950,tot:33110});
check('IRD Ex.2  Ms Li, single parent, 1 child, salary 500,000, TVC 60,000, prov paid 800',IRD,
  bill(st({inc_b:'500000',a_sp:true,a_kid:1,on_tvc:true,d_tvc:'60000'}),800),{gross:920,final:0,bal:-800,prov:200,tot:-600});
const wong=st({mar:'married',inc_b:'800000',inc_b_s:'120000',on_vhis:true,vh:[{a:'8000',s:''}],home:'rent',d_home:'120000',d_kidlive:true,
  a_kid:1,a_new:1,a_p60:1,a_p60l:1,a_p55:1,a_p55l:1});
check('IRD Ex.3  Mr & Mrs Wong, 800,000 + 120,000, VHIS, rent 120,000 with child, newborn, 2 parents living with them, prov paid 12,000',IRD,
  bill(wong,12000),{way:'joint',gross:5800,final:2800,bal:-9200,way27:'joint',prov:1420,tot:-7780});
check('IRD Ex.4  Mr Ho, wife no income, salary 5,300,000, HLI 100,000, elderly care 110,000, prov paid 500,000',IRD,
  bill(st({mar:'married',inc_b:'5300000',home:'hli',d_home:'100000',on_eld:true,el:[{a:'110000',s:''}]}),500000),{gross:766000,final:763000,bal:263000,prov:764400,tot:1027400});
const chan=compute('2025/26',st({mar:'married',inc_b:'335000',inc_b_s:'180000',on_tvc:true,d_tvc:'60000',a_p60:1,a_p55:1}));
check('IRD Ex.5  Mr & Mrs Chan, salaries part only (rental income / personal assessment not modelled)',IRD+' — schedular basis',
  {way:chan.way,mr:chan.p.gross,mrs:chan.pp.gross,tax:chan.tax},{way:'sep',mr:2080,mrs:960,tax:0});

// ---------- Disabled dependant allowance follows its dependant (IRO s.31A). Hand computations.
{
  const couple = st({mar: 'married', inc_b: '400000', inc_b_s: '400000'});
  const both = s => ['2025/26', '2026/27'].map(y => compute(y, s));
  const [k25, k26] = both({...couple, a_kid: 1, a_kidd: 1});
  // 2025/26: one spouse 400,000 − 132,000 − 130,000 − 75,000 = 63,000 → 0 after the 3,000 reduction;
  // the other 268,000 → 27,560 − 3,000 = 24,560. Split claims (child one side, disabled one the other) would give 16,820.
  check('Disabled child: child and disabled dependant allowances go to the same spouse', 'IRO s.31A; hand computation',
    {way: k25.way, tax25: k25.tax, tax26: k26.tax}, {way: 'sep', tax25: 24560, tax26: 26150});
  check('Old form with one disabled-dependant count is read as a disabled child', 'Migration',
    {tax: compute('2025/26', {...couple, a_kid: 1, a_dd: 1}).tax}, {tax: 24560});
  const [e25, e26] = both({...couple, on_eld: true, el: [{a: '120000', s: '', dd: true}]});
  // Fees (capped 100,000 / 110,000) and the 75,000 allowance land on the same spouse.
  check('Care-home resident eligible for Disability Allowance: allowance follows the fees', 'IRO s.31A; hand computation',
    {tax25: e25.tax, tax26: e26.tax}, {tax25: 25140, tax26: 27550});
  const lone = st({inc_b: '900000', a_dd: 1});
  check('A disabled dependant with no related claim adds nothing', 'IRO s.31A; hand computation',
    {tax25: compute('2025/26', lone).tax, tax26: compute('2026/27', lone).tax}, {tax25: 109560, tax26: 110350});
}

// ---------- Joint assessment: one spouse's s.12(1)(a) outgoings beyond own income come off the other spouse's
// net assessable income (s.12(3); DIPN 18 para 18). Self-education (s.12(1)(e)) is not transferred (see the
// self-education check further down). Hand computation, 2024/25: 500,000 + 10,000 − 30,000 = 480,000 − MPA 264,000
// = 216,000 → 18,720 − 1,500 reduction = 17,220. Capping the outgoings at the low earner's income gives 20,620.
{
  const a = st({mar: 'married', inc_b: '500000', inc_b_s: '10000', on_exp: true, d_exp_s: '30000'});
  const b = st({mar: 'married', inc_b: '10000', inc_b_s: '500000', on_exp: true, d_exp: '30000'});
  const ra = compute('2024/25', a), rb = compute('2024/25', b);
  check('Joint: unabsorbed outgoings of the low earner come off the other spouse (spouse paid)', 'IRO s.12(3); DIPN 18 para 18; hand computation',
    {way: ra.way, tax: ra.tax, setOff: ra.setOff, shown: dsum(ra, 'exp')}, {way: 'joint', tax: 17220, setOff: 20000, shown: 30000});
  check('Joint: unabsorbed outgoings of the low earner come off the other spouse (you paid)', 'IRO s.12(3); DIPN 18 para 18; hand computation',
    {way: rb.way, tax: rb.tax, setOff: rb.setOff}, {way: 'joint', tax: 17220, setOff: 20000});
  // Outgoings larger than the couple's combined income: nothing negative, tax nil.
  const c = compute('2024/25', st({mar: 'married', inc_b: '40000', inc_b_s: '10000', on_exp: true, d_exp_s: '90000'}));
  check('Joint: set-off stops at the other spouse’s net assessable income', 'IRO s.12(3); hand computation',
    {tax: c.tax}, {tax: 0});
}

// ---------- MPF is a Part 4A deduction (s.26G): under joint assessment it is not lost when a spouse's
// s.12 outgoings use up their own income. Hand computation: you 600,000; spouse 120,000 with expenses 20,000,
// self-education 100,000 and automatic MPF 6,000. Joint NI 594,000 − MPA → 2025/26 38,100 − 3,000 = 35,100;
// 2026/27 33,680. (Treating MPF as an s.12 outgoing loses the 6,000: 36,120 / 34,700.)
{
  const j = st({mar: 'married', inc_b: '600000', inc_m_s: '10000', inc_n_s: '12', mpfMan_s: false,
    on_exp: true, d_exp_s: '20000', on_edu: true, d_edu_s: '100000'});
  const a = compute('2025/26', j), b = compute('2026/27', j);
  check('MPF still counts under joint assessment when outgoings use up the earner’s income', 'IRO s.26G (Part 4A); hand computation',
    {way: a.way, tax25: a.tax, tax26: b.tax}, {way: 'joint', tax25: 35100, tax26: 33680});
}

// ---------- One yearly income figure (the default). MPF is estimated on twelve equal months.
// 250,000: MPF 12 × 5% × 20,833 = 12,500; 2026/27 NI 237,500 − 145,000 = 92,500 → 3,550;
// 2025/26 NI 237,500 − 132,000 = 105,500 → 4,550 − 3,000 = 1,550.
{
  const y = st({incMode: 'y', inc_y: '250000', mpfMan: false});
  const a = compute('2025/26', y), b = compute('2026/27', y);
  check('Yearly income: MPF on twelve equal months, tax as by hand', 'Hand computation',
    {inc: b.inc, mpf: dsum(b, 'mpf'), tax25: a.tax, tax26: b.tax}, {inc: 250000, mpf: 12500, tax25: 1550, tax26: 3550});
  check('Yearly income keeps every dollar', 'Twelve months plus remainder',
    {inc: compute('2026/27', st({incMode: 'y', inc_y: '100001'})).inc}, {inc: 100001});
  check('A family group left unticked claims nothing', 'Step 2 boxes',
    {off: compute('2026/27', {...y, a_kid: 1, on_fk: false}).tax, none: b.tax, on: compute('2026/27', {...y, a_kid: 1, on_fk: true}).tax < b.tax},
    {off: 3550, none: 3550, on: true});
  // Provisional tax paid: not sure / no / yes. 2025/26 final 1,550; 2026/27 provisional 3,550.
  const bill = k => billCalc(a, {...y, c_paidK: k, c_paid: '1000'});
  check('Provisional tax paid: "not sure" gives the total before payments and no instalments', 'Step 4',
    {tot: bill('u').tot, unknown: bill('u').unknown, i1: bill('u').i1}, {tot: 5100, unknown: true, i1: null});
  check('Provisional tax paid: "no" counts nothing paid; "yes" takes the amount', 'Step 4',
    {no: bill('n').tot, i1: bill('n').i1, yes: bill('y').tot}, {no: 5100, i1: 4213, yes: 4100});
}

// ---------- Single parent allowance, hand calculations (IRO s.32; 2026/27 rates from the 2026-27 Budget, enacted May 2026)
// Each figure below is worked by hand from the published allowances and bands, independent of the page.
{
  const sp = (y, o) => { const r = compute(y, st({a_sp: true, ...o})); const a = k => (r.A.find(x => x.k === k) || {a: 0}).a; return {tax: r.tax, single: a('single'), child: a('child'), newb: a('newb')}; };
  // 600,000 − 145,000 basic − 145,000 single parent − 140,000 child = 170,000 → 1,000 + 3,000 + 5,000 + 20,000 × 14% = 11,800
  check('Single parent 2026/27: 1 child, income 600,000 → 11,800', 'Hand calculation, 2026/27 allowances',
    sp('2026/27', {inc_b: '600000', a_kid: 1}), {tax: 11800, single: 145000, child: 140000});
  // 600,000 − 132,000 − 132,000 − 130,000 = 206,000 → 16,000 + 6,000 × 17% = 17,020, less the 3,000 reduction = 14,020
  check('Single parent 2025/26: same case → 14,020 after the 3,000 reduction', 'Hand calculation, 2025/26 allowances',
    sp('2025/26', {inc_b: '600000', a_kid: 1}), {tax: 14020, single: 132000, child: 130000});
  // 1,000,000 − 145,000 − 145,000 − 2 × 140,000 − 140,000 newborn = 290,000 → 16,000 + 90,000 × 17% = 31,300
  check('Single parent 2026/27: 2 children, one born this year, income 1,000,000 → 31,300', 'Hand calculation, 2026/27 allowances',
    sp('2026/27', {inc_b: '1000000', a_kid: 2, a_new: 1}), {tax: 31300, single: 145000, child: 280000, newb: 140000});
  // Progressive 0.17 × 5,570,000 − 18,000 = 928,900 exceeds standard 15% × 5,000,000 + 16% × 1,000,000 = 910,000
  check('Single parent 2026/27: income 6,000,000 → standard rate 910,000, allowances do not reduce it', 'Hand calculation, 2026/27 standard rates',
    sp('2026/27', {inc_b: '6000000', a_kid: 1}), {tax: 910000, single: 145000});
  // No child, no single parent allowance: 600,000 − 145,000 = 455,000 → 16,000 + 255,000 × 17% = 59,350
  check('Single parent ticked with no child 2026/27 → no single parent allowance, 59,350', 'IRO s.32: the allowance needs a child the claimant has sole or main care of',
    sp('2026/27', {inc_b: '600000', a_kid: 0}), {tax: 59350, single: 0});
}

// ---------- PwC Worldwide Tax Summaries, HK sample computation (YA 2026/27)
const pwc=compute('2026/27',st({mar:'married',inc_b:'700000',d_mpf:'18000',a_kid:2,on_don:true,d_don:'3000'}));
check('PwC 2026/27  married, spouse no income, 2 children, 700,000, MPF 18,000, donations 3,000','taxsummaries.pwc.com — HK sample computation',
  {NI:pwc.NI,nci:pwc.p.nci,std:pwc.p.std,tax:pwc.gross},{NI:679000,nci:109000,std:101850,tax:4900});

// ---------- ACCA E1 Taxation (HKG) specimen, Q20(b) Raymond, YA 2025/26 (answer ignores the one-off reduction)
const ray=compute('2025/26',st({mar:'married',inc_b:'1406340',a_kid:2}));
check('ACCA E1 HKG specimen Q20(b)  Raymond, assessable income 1,406,340 (after time apportionment), MPA, 2 children','ACCA E1 (HKG) specimen suggested solution, draft July 2026',
  {nci:ray.p.nci,std:Math.round(ray.p.std),gross:ray.gross},{nci:882340,std:210951,gross:131997});

// ---------- HKICPA QP Module D (Dec 2017) Answer 4, Ms Chan, YA 2016/17 — run with that year's rates
Y['2016/17']=Object.assign({},Y['2025/26'],{married:264000,red:0,bw:40000,rates:[.02,.07,.12,.17]});
const oldEdu=C.edu;C.edu=80000;
const msChan=compute('2016/17',st({mar:'married',inc_m:'40000',inc_b:'40000',mpfMan:false,on_edu:true,d_edu:'80000',on_don:true,d_don:'7000'}));
C.edu=oldEdu;
check('HKICPA Module D Dec 2017 Q4  Ms Chan: 480,000 + PILON 40,000, self-ed 80,000, donations 7,000, MPF auto, MPA','hkicpa.org.hk Module D (Dec 2017) Answer — run with 2016/17 bands (40,000 at 2/7/12/17%), no reduction',
  {mpf:msChan.mpfA,NI:msChan.NI,nci:msChan.p.nci,std:msChan.p.std,tax:msChan.gross},{mpf:18000,NI:415000,nci:151000,std:62250,tax:13670});


// ---------- Regression cases from the external review + IRD domestic rent examples
const RENT='IRD domestic rent illustrative examples (ird.gov.hk/eng/tax/budget/eg_domestic_rent.htm)';
check('Review #1  couple, each 50,000/month, both tenants of one flat, total rent 200,000 → one 100,000 cap; 2026/27 tax','External review; IRD rent example 5/6 rule',
  (()=>{const r=compute('2026/27',st({mar:'married',inc_m:'50000',inc_m_s:'50000',mpfMan:false,mpfMan_s:false,home:'rent',d_home:'200000',h_who:'b'}));return{rent:dsum(r,'rent'),taxWithin1:Math.abs(r.gross-95580)<=1?'yes':String(r.gross)}})(),{rent:100000,taxWithin1:'yes'});
check('IRD rent Ex.2  sole tenant, 120,000 for 6 months → ceiling 50,000',RENT,
  {rent:dsum(compute('2025/26',st({inc_b:'500000',home:'rent',d_home:'120000',h_m:'6'})),'rent')},{rent:50000});
check('IRD rent Ex.4  two sibling co-tenants, 240,000 for 12 months → 50,000 each',RENT,
  {rent:dsum(compute('2025/26',st({inc_b:'500000',home:'rent',d_home:'240000',h_o:1})),'rent')},{rent:50000});
check('IRD rent Ex.5  married, husband sole tenant 240,000, both earn → couple capped at 100,000',RENT,
  {rent:dsum(compute('2025/26',st({mar:'married',inc_b:'600000',inc_b_s:'400000',home:'rent',d_home:'240000',h_who:'a'})),'rent')},{rent:100000});
check('Mortgage, married joint owners, interest 150,000, both earn → 50,000 each (cap split by share)','gov.hk / BIR60 HLI notes: ceiling apportioned between joint owners',
  (()=>{const r=compute('2025/26',st({mar:'married',inc_b:'600000',inc_b_s:'600000',home:'hli',d_home:'150000',h_who:'b'}));return{you:r.D.filter(o=>o.k==='hli').reduce((t,o)=>t+o.a,0),spouse:(r.spD||[]).filter(o=>o.k==='hli').reduce((t,o)=>t+o.a,0)}})(),{you:50000,spouse:50000});
const dflt=st({inc_m:'30000',inc_b:'30000',mpfMan:false});
check('Review #2  default case, provisional paid 40,000 → bill 390, instalments add up','External review',
  (()=>{const b=billCalc(compute('2025/26',dflt),Object.assign({},dflt,{c_paid:'40000'}));return{tot:b.tot,i1:b.i1,i2:b.i2,sum:b.i1+b.i2}})(),{tot:390,i1:0,i2:390,sum:390});
check('Review PDF  default single: instalments sum exactly to the bill (was off by 1)','External review',
  (()=>{const b=billCalc(compute('2025/26',dflt),dflt);return{tot:b.tot,sum:b.i1+b.i2}})(),{tot:40390,sum:40390});
check('Review #3  months = 0 with a bonus → income is the bonus only','External review',
  {inc:compute('2025/26',st({inc_m:'30000',inc_n:'0',inc_b:'30000'})).inc},{inc:30000});
check('Review #3b months = 13 is clamped to 12','External review',
  {inc:compute('2025/26',st({inc_m:'30000',inc_n:'13'})).inc},{inc:360000});
check('Review VHIS  premiums 12,000 and 2,000 for two insured people → 10,000','External review; per-insured cap',
  {vhis:dsum(compute('2025/26',st({inc_b:'500000',on_vhis:true,vh:[{a:'12000',s:''},{a:'2000',s:''}]})),'vhis')},{vhis:10000});
check('Review disability  lower-earning taxpayer keeps their own disability allowance under separate taxation','External review',
  (()=>{const r=compute('2025/26',st({mar:'married',inc_b:'300000',inc_b_s:'600000',a_dis:true}));return{way:r.way,youDis:r.A.some(o=>o.k==='dis')?'yes':'no',spDis:(r.spA||[]).some(o=>o.k==='dis')?'yes':'no',tax:r.tax}})(),{way:'sep',youDis:'yes',spDis:'no',tax:59140});

// ---------- Second review: elderly care per person, reset, Ctrl+P
check('Elderly care 2026/27: two parents, 80,000 each → 160,000 (cap per person)','gov.hk: annual deduction ceiling for each parent or grandparent',
  {eld:dsum(compute('2026/27',st({inc_b:'800000',on_eld:true,el:[{a:'80000',s:''},{a:'80000',s:''}]})),'eld')},{eld:160000});
check('Elderly care: couple both pay for the same parent, 80,000 each → one claimant, one 110,000 cap','GovHK/BIR60 guide: one claimant per dependant; expenses paid by you or your spouse count',
  (()=>{const r=compute('2026/27',st({mar:'married',inc_b:'800000',inc_b_s:'600000',on_eld:true,el:[{a:'80000',s:'80000'}]}));const y=r.D.filter(o=>o.k==='eld').length,s2=(r.spD||[]).filter(o=>o.k==='eld').length;return{eld:dsum(r,'eld'),claimants:y+s2}})(),{eld:110000,claimants:1});
check('Child allowance goes to the spouse not on the standard rate','GovHK allowances page: if one spouse is on the standard rate, the other claims',
  (()=>{const r=compute('2025/26',st({mar:'married',inc_b:'6000000',inc_b_s:'300000',a_kid:2}));return{way:r.way,tax:r.tax,kidsWithSpouse:(r.spA||[]).some(o=>o.k==='child')?'yes':'no'}})(),{way:'sep',tax:907000,kidsWithSpouse:'yes'});
const doc=w.document,$=id=>doc.getElementById(id),fire=(el,t)=>el.dispatchEvent(new w.Event(t,{bubbles:true}));
doc.querySelector('.tg[data-on="vhis"]').click();const vi=doc.querySelector('#vhList input');vi.value='5000';fire(vi,'input');
$('reset').click();doc.querySelector('.tg[data-on="vhis"]').click();
check('Reset clears VHIS rows (no shared default array)','Second review',
  {afterReset:doc.querySelector('#vhList input').value||'(empty)',rows:doc.querySelectorAll('#vhList .row').length},{afterReset:'(empty)',rows:1});
$('printArea').innerHTML='';w.dispatchEvent(new w.Event('beforeprint'));
check('Ctrl+P fills the print sheet before printing','Second review',
  {filled:$('printArea').textContent.length>100?'yes':'no'},{filled:'yes'});

// ---------- Third review: joint aggregation, continuous rent split, per-elderly claimant, VHIS pooling
check('Joint assessment keeps the low earner\'s unused TVC (20,000 + 500,000, TVC 60,000 on the low earner)','IRD DIPN 18: aggregate, then concessionary deductions',
  (()=>{const r=compute('2025/26',st({mar:'married',inc_b:'20000',inc_b_s:'500000',on_tvc:true,d_tvc:'60000'}));return{way:r.way,tax:r.tax}})(),{way:'joint',tax:12440});
check('Rent split can be uneven (284,000 + 242,000, rent 100,000 both tenants) → 0','IRD rent examples: couple may agree the split',
  {tax:compute('2025/26',st({mar:'married',inc_b:'284000',inc_b_s:'242000',home:'rent',d_home:'100000',h_who:'b'})).tax},{tax:0});
check('Two elderly people, each claimed by a different spouse (each 500,000, 100,000 each) 2026/27 → 50,700','GovHK: one claimant per elderly person',
  {tax:compute('2026/27',st({mar:'married',inc_b:'500000',inc_b_s:'500000',on_eld:true,el:[{a:'100000',s:''},{a:'',s:'100000'}]})).tax},{tax:50700});
check('VHIS: spouse with no income paid 14,000 for one child → you claim 8,000','IRD VHIS FAQ scenario 1',
  {vhis:dsum(compute('2025/26',st({mar:'married',inc_b:'500000',on_vhis:true,vh:[{a:'',s:'14000'}]})),'vhis')},{vhis:8000});
check('VHIS: both spouses earn, 14,000 paid for one child → 14,000 in total, each ≤ 8,000','IRD VHIS FAQ scenario 2',
  (()=>{const r=compute('2025/26',st({mar:'married',inc_b:'600000',inc_b_s:'600000',on_vhis:true,vh:[{a:'14000',s:''}]}));const y=r.D.filter(o=>o.k==='vhis').reduce((t,o)=>t+o.a,0),z=(r.spD||[]).filter(o=>o.k==='vhis').reduce((t,o)=>t+o.a,0);return{total:Math.round(y+z),eachOK:(y<=8000&&z<=8000)?'yes':'no'}})(),{total:14000,eachOK:'yes'});

// ---------- Fourth review: IRD 2026/27 salaries tax computation form (ird.gov.hk/eng/ese/st_comp_2026_27_budget)
check('Self-education stops at the payer\'s own income under joint assessment (20,000 + 500,000; low earner paid 100,000) → 17,700','IRD 2026/27 computation form; s.12(1)(e) self-education cannot exceed own income and is not transferred (only s.12(1)(a) outgoings are, s.12(3))',
  (()=>{const r=compute('2026/27',st({mar:'married',inc_b:'20000',inc_b_s:'500000',on_edu:true,d_edu:'100000'}));return{way:r.way,tax:r.tax}})(),{way:'joint',tax:17700});
check('Donation cap is 35% of income before self-education (600,000; course 100,000; donations 250,000) → 8,500','IRD 2026/27 computation form; DIPN 37 para 15',
  (()=>{const r=compute('2026/27',st({inc_b:'600000',on_edu:true,d_edu:'100000',on_don:true,d_don:'250000'}));return{don:dsum(r,'don'),tax:r.tax}})(),{don:210000,tax:8500});
check('Each spouse claims one dependent parent 60+ (360,000 each) → 10,400 + 10,400 = 20,800','IRD 2026/27 computation form; one claimant per dependant',
  (()=>{const r=compute('2026/27',st({mar:'married',inc_b:'360000',inc_b_s:'360000',a_p60:2}));return{way:r.way,tax:r.tax}})(),{way:'sep',tax:20800});
check('Child allowances still go to one spouse en bloc (360,000 each, 2 children) 2026/27','GovHK: all child allowances claimed by one spouse',
  (()=>{const r=compute('2026/27',st({mar:'married',inc_b:'360000',inc_b_s:'360000',a_kid:2}));const kidsY=r.A.filter(o=>o.k==='child').length,kidsS=(r.spA||[]).filter(o=>o.k==='child').length;return{claimants:kidsY+kidsS}})(),{claimants:1});
{const el=$('inc_y'),big=()=>$('rBig').textContent,before=big();
 const typ=v=>{el.value=v;el.dispatchEvent(new w.Event('input',{bubbles:true}))};
 const res={};for(const v of['-1000','1e6','1.2.3']){typ(v);res[v]=(el.getAttribute('aria-invalid')==='true'&&big()===before&&doc.body.classList.contains('stale'))?'held':'changed'}
 typ('１２０，０００');res.fullwidth=(el.getAttribute('aria-invalid')==='false'&&!doc.body.classList.contains('stale'))?'ok':'bad';
 check('Invalid numbers are flagged and the tax is held until fixed','Fourth review',res,{'-1000':'held','1e6':'held','1.2.3':'held',fullwidth:'ok'});
 $('reset').click();}

// ---------- Rent and mortgage interest in the same year
check('IRD Example 5: rent Apr–Jun (60,000) then mortgage interest (150,000), living with a young child → 30,000 + 120,000','ird.gov.hk/eng/tax/eg_ahli.htm Example 5',
  (()=>{const r=compute('2025/26',st({inc_b:'800000',on_rent:true,d_rent:'60000',h_m:'3',on_hli:true,d_hli:'150000',d_kidlive:true}));return{rent:dsum(r,'rent'),hli:dsum(r,'hli')}})(),{rent:30000,hli:120000});
check('Old saved form (home = rent) still works','Migration',
  {rent:dsum(compute('2025/26',st({inc_b:'500000',home:'rent',d_home:'80000'})),'rent'),hli:dsum(compute('2025/26',st({inc_b:'500000',home:'hli',d_home:'80000'})),'hli')},{rent:80000,hli:80000});
{const tg=k=>doc.querySelector('.tg[data-on="'+k+'"]');tg('rent').click();tg('hli').click();
 check('Both housing boxes can be ticked; the rent box then explains the months',' UI',
  {rent:tg('rent').getAttribute('aria-pressed'),hli:tg('hli').getAttribute('aria-pressed'),note:$('b_rent').querySelector('.bothOnly').classList.contains('hide')?'hidden':'shown',more:$('rMore').closest('[hidden],.hide,.modeOff')?'closed':'open'},
  {rent:'true',hli:'true',note:'shown',more:'open'});
 $('reset').click();}

// ---------- Several jobs (job change, part-time)
check('Changed jobs: 30,000 × 6 months then 40,000 × 6 months, single, 2025/26 → income 420,000, MPF 18,000, tax 24,900','Hand computation from IRD rates',
  (()=>{const r=compute('2025/26',st({inc_m:'30000',inc_n:'6',mpfMan:false,jobs:[{m:'40000',n:'6',b:''}]}));return{inc:r.inc,mpf:dsum(r,'mpf'),tax:r.tax}})(),{inc:420000,mpf:18000,tax:24900});
check('Full-time 30,000 plus part-time 8,000 all year: MPF 18,000 + 4,800 paid, deduction capped at 18,000','MPF: each employment separately; tax cap 18,000',
  (()=>{const r=compute('2025/26',st({inc_m:'30000',inc_n:'12',mpfMan:false,jobs:[{m:'8000',n:'12',b:''}]}));return{inc:r.inc,mpfPaid:r.mpfA,mpf:dsum(r,'mpf')}})(),{inc:456000,mpfPaid:22800,mpf:18000});
// The public form now takes annual totals only; legacy job cases above remain numerical tests.

// A known value is already net for this job and period. The dates still govern rent eligibility.
{
  const housing = {type: 0.1, months: 6, start: 0, own: '1000', rv: '5000'};
  const state = st({inc_m: '20000', mpfMan: false, home: 'rent', d_home: '100000', h_m: '12'});
  const calc = extra => compute('2025/26', {...state, hb: {0: {...housing, ...extra}}});
  const known = calc({knownValue: '9876'}), estimated = calc({knownValue: ''}), zero = calc({knownValue: '0'});
  check('Known rental value replaces period estimate; zero and blank differ', 'Per-job override',
    {known: known.rv, income: known.inc, mpf: known.mpfA, zero: zero.rv, estimate: estimated.rv,
     rent: dsum(zero, 'rent'), disabled: calc({knownValue: '9876', type: 0}).rv},
    {known: 9876, income: 249876, mpf: 12000, zero: 0, estimate: 4000, rent: 50000, disabled: 0});
  const couple = compute('2026/27', {...state, mar: 'married', inc_m_s: '18000', jobs: [{m: '8000', n: '12'}],
    hb: {0: housing, 1: {type: 0.04, knownValue: '9000'}, '0_s': {type: 0.08, knownValue: '7000'}}});
  check('Independent known values for an extra job and spouse', 'Per-job override',
    {self: couple.rv, spouse: couple.spRv}, {self: 13000, spouse: 7000});
}

 // ---------- Optional assessable income excluded from rental value and MPF
check('Share option gain: taxable, excluded from rental value and automatic MPF','IRD IR56B; MPFA relevant income',
  (()=>{const r=compute('2025/26',st({inc_m:'20000',inc_other:'100000',mpfMan:false,hb:{'0':{type:0.1,months:12}}}));return{inc:r.inc,other:r.other,rv:r.rv,mpf:r.mpfA,NI:r.NI,nci:r.p.nci,tax:r.tax}})(),{inc:364000,other:100000,rv:24000,mpf:12000,NI:352000,nci:220000,tax:16400});
check('Other income only: no automatic MPF','Independent non-employment director fee',
  (()=>{const r=compute('2025/26',st({inc_other:'300000',mpfMan:false}));return{inc:r.inc,mpf:r.mpfA,tax:r.tax}})(),{inc:300000,mpf:0,tax:8520});
check('Other income increases charitable donation cap','IRD donation ceiling',
  (()=>{const r=compute('2025/26',st({inc_b:'100000',inc_other:'100000',on_don:true,d_don:'100000'}));return{don:dsum(r,'don'),NI:r.NI}})(),{don:70000,NI:130000});
check('Other income earned by spouse is included in household assessment','Married couple',
  (()=>{const r=compute('2025/26',st({mar:'married',inc_b:'400000',inc_other_s:'100000'}));return{total:r.inc+r.si,sp:r.si,way:r.way}})(),{total:500000,sp:100000,way:'joint'});
check('Forecast independently includes optional other income','Provisional scenario',
  (()=>{const a=st({inc_b:'300000',inc_other:'100000',nextInputs:st({inc_b:'300000',inc_other:'0'})}),r=billCalc(compute('2025/26',a),a);return{baseline:r.prov,forecast:r.forecast.prov}})(),{baseline:25350,forecast:9700});
{const el=$('inc_other');$('otherMore').open=true;el.value='100000';fire(el,'input');
 check('Optional income input updates and reset clears it','UI',{entered:el.value.replace(/,/g,'')},{entered:'100000'});
 $('reset').click();check('Optional income reset','UI',{value:el.value,open:$('otherMore').open?'open':'closed'},{value:'',open:'closed'});}
{
  const lease = {inc_m: 50000, on_rent: true, hb: {0: {type: 0.1, months: 6}}};
  for (const [months, rent, expected] of [[12, 60000, 30000], [6, 36000, 36000], [0, 0, 0]]) {
    const result = compute('2025/26', {...lease, h_m: months, d_rent: rent});
    check('Rent paid over ' + months + ' months', 'Actual eligible rent and period ceiling',
      {deduction: dsum(result, 'rent')}, {deduction: expected});
    if (months === 12) check('Half-year employer refund', '2025/26 final tax', {tax: result.tax}, {tax: 55500});
  }
  doc.querySelector('#langSeg [data-v="en"]').click();
  const enter = (id, value) => { $(id).value = value; fire($(id), 'input'); };
  enter('inc_y', '3000000'); // the yearly field is the default way in
  check('MPF starts as an estimate from pay', 'UI', {value: $('d_mpf').value, chip: $('mpfChip').textContent},
    {value: '18,000', chip: '✓ Auto-filled'});
  check('Standard-rate chart shows net income', 'UI',
    {base: $('rLeg').textContent.includes('Standard rate 2,982,000')}, {base: true});
  doc.querySelector('#mSeg [data-v="married"]').click();
  enter('inc_y_s', '480000');
  check('Separate assessment shows both rates', 'UI', {method: $('rWay').textContent},
    {method: 'Separate / You · Standard rate / Spouse · Progressive'});
}
{
  // A child born in 2025/26 still has the additional allowance in 2026/27 (two-year rule),
  // so the next-year forecast must start from the same newborn count as the baseline estimate.
  w.scrollTo = () => {}; // jsdom has no scrolling; the forecast button scrolls to the form
  $('reset').click();
  const plus = k => doc.querySelector('.step[data-k="' + k + '"] [data-d="1"]').click();
  plus('a_kid'); plus('a_new');
  $('forecastMore').open = true; $('forecastEdit').click();
  check('Next-year forecast keeps the newborn count', 'IRD: born on or after 1 April 2025, first two years',
    {year: $('yearSelect').value, newborn: $('a_new').textContent},
    {year: '2026/27', newborn: '1'});
  $('forecastBack').click(); $('reset').click();
}
{
  // A what-if that ticks a box must not revive amounts left in it while it was unticked.
  $('reset').click();
  doc.querySelector('#langSeg [data-v="en"]').click();
  doc.querySelector('#mSeg [data-v="married"]').click();
  const put = (id, value) => { $(id).value = value; fire($(id), 'input'); };
  put('inc_y', '720000'); put('inc_y_s', '720000');
  const edu = doc.querySelector('.tg[data-on="edu"]');
  edu.click(); put('d_edu_s', '100000'); edu.click();
  // Use up the TVC room and tick rent so the self-education tip is among those shown.
  // Both spouses' TVC room used up, so the tips stay with you (they follow whichever spouse saves more).
  doc.querySelector('.tg[data-on="tvc"]').click(); put('d_tvc', '60000'); put('d_tvc_s', '60000');
  doc.querySelector('.tg[data-on="rent"]').click();
  const saving = +(($('rAdv').textContent.match(/An extra HK\$10,000 deduction could save about HK\$([\d,]+)/) || [])[1] || '0').replace(/,/g, '');
  check('Self-education tip ignores an unticked spouse amount', 'At most 17% of 10,000',
    {within: saving > 0 && saving <= 1700}, {within: true});
  $('reset').click();
}
{
  const couple = {mar: 'married', inc_m: 50000, inc_m_s: 50000, c_paid: 120000};
  const bill = billCalc(compute('2025/26', couple), couple);
  check('Separate bills with combined provisional payments', 'Household balance only',
    {total: bill.tot, suppressInstalments: bill.i1 === null && bill.i2 === null},
    {total: 103580, suppressInstalments: true});
  const lease = {inc_m: 50000, on_rent: true, h_m: 6, d_rent: 30000,
    hb: {0: {type: 0.1, months: 6}}, rentEligible: 15000, monthsEligible: 3};
  const actual = compute('2025/26', lease);
  check('Three eligible months within a six-month lease', 'Actual rent for eligible months',
    {rent: dsum(actual, 'rent'), tax: actual.tax}, {rent: 15000, tax: 58050});
  check('An explicit zero overrides the rent estimate', 'No eligible rent',
    {rent: dsum(compute('2025/26', {...lease, rentEligible: 0}), 'rent')}, {rent: 0});
}
// Annual entry, short marital labels, preserved spouse inputs and manual MPF.
{
  $('reset').click();doc.querySelector('#langSeg [data-v="en"]').click();
  const put=(id,v)=>{$(id).value=v;fire($(id),'input');};
  put('inc_y','360000');put('d_mpf','9000');
  check('Annual-only income form uses actual MPF when entered','UI',{tax:$('rBig').textContent,monthly:!!$('inc_m'),helper:!!$('incHelp'),labels:[...$('mSeg').querySelectorAll('button')].map(e=>e.textContent).join('/')},{tax:'HK$ 17,020',monthly:false,helper:false,labels:'Single/Married'});
  doc.querySelector('#mSeg [data-v="married"]').click();put('inc_y_s','480000');
  $('partMarriageMore').open=true;$('partMarriage').click();
  doc.querySelector('#mSeg [data-v="single"]').click();
  check('Individual mode excludes inactive spouse income','UI',{tax:$('rBig').textContent,partHidden:$('partMarriageMore').classList.contains('hide')},{tax:'HK$ 17,020',partHidden:true});
  doc.querySelector('#mSeg [data-v="married"]').click();
  check('Switching marital mode retains valid annual inputs','UI',{income:$('inc_y_s').value,part:$('partMarriage').checked},{income:'480,000',part:true});
  $('reset').click();
}
check('Part months: 20,000 for 2.5 months is 50,000 with MPF 2,500', 'Pro rata',
  (()=>{const r=compute('2026/27',st({inc_m:'20000',inc_n:'2.5',mpfMan:false}));return{inc:r.inc,mpf:dsum(r,'mpf')}})(),{inc:50000,mpf:2500});

// Check the year containing both a qualifying tenancy and the subsequent purchased home.
{
  const r = compute('2025/26', st({inc_b:'600000', on_rent:true, d_rent:'60000', h_m:'3',
    on_hli:true, d_hli:'150000', d_kidlive:true}));
  check('Rent followed by home ownership', 'IRD additional HLI worked example 5',
    {rent:dsum(r,'rent'), interest:dsum(r,'hli')}, {rent:30000, interest:120000});
}
{
  const half = (salary, bonus) => compute('2025/26', st({inc_m:salary, inc_n:'0.5', inc_b:bonus, mpfMan:false})).mpfA;
  check('Partial-month MPF estimate with bonus','Prorated estimate',
    {base:half('10000','0'), bonus:half('10000','1000'), cap:half('30000','10000')}, {base:250,bonus:300,cap:750});
  const rent = start => compute('2025/26',st({inc_n:'2.5', on_rent:true, d_rent:'120000',hb:{0:{type:0.1,start}}})).home.rent;
  check('Part month of employer housing occupies the same calendar months with or without a start month',
    'Rent eligibility', {known:rent(0).availableMonths, estimated:rent('').availableMonths}, {known:9,estimated:9});
}
{
  const tax = (parent, care, fee) => compute('2025/26',st({inc_b:'800000', a_p60:1, a_p60d:parent,
    on_eld:true, el:[{overlap:1, dd:care, a:fee}]})).tax;
  for(const fee of ['1000','100000']) check('Same disabled parent in both alternatives: '+fee, 'Overlap comparison',
    {onlyParent:tax(1,undefined,fee), onlyCare:tax(0,true,fee)}, {onlyParent:tax(1,true,fee),onlyCare:tax(1,true,fee)});
}

{
  const r = compute('2025/26', st({mar:'married', inc_b:'800000', inc_b_s:'750000',
    on_vhis:true, vh:[{a:'28000',s:'0'}], on_tvc:true,d_qdap:'130000',on_ars:true,d_ars:'110000',
    on_don:true,d_don:'600000'}));
  const caps = Object.fromEntries((r.cappedClaims || []).map(row => [row.k,row.allowed]));
  check('Separate assessment reports each household limit once','Shared allocation caps',
    {way:r.way,...caps}, {way:'sep',vhis:16000,qdap:120000,ars:100000,don:542500});
}

{
  const base=st({incMode:'y',inc_y:800000,a_p60:2,a_p60d:1,on_eld:true});
  const rows=[{overlap:1,a:110000},{overlap:1,a:110000}];
  check('Partially disabled overlapping parents require identity confirmation','IRO s.31A',
    {ambiguous:compute('2026/27',{...base,el:rows}).careAmbiguous,
     resolved:compute('2026/27',{...base,el:[{...rows[0],dd:true},{...rows[1],dd:false}]}).tax},
    {ambiguous:true,resolved:43200});
  const r=compute('2026/27',st({inc_m:10000,inc_n:0.5,hb:{0:{type:0.1}}}));
  check('Housing provided for whole partial employment period','IRD housing benefits',{rv:r.rv},{rv:500});
  const rent=st({incMode:'y',inc_y:800000,on_rent:true,d_rent:120000,h_m:3,hb:{0:{type:0.1,months:3}},monthsEligible:9,rentEligible:90000});
  check('Eligible period cannot exceed contract; contractual ceiling is not reduced twice','IRO s.26Y, s.26ZA',
    {short:dsum(compute('2026/27',rent),'rent'),full:dsum(compute('2026/27',{...rent,h_m:12}),'rent'),zero:dsum(compute('2026/27',{...rent,monthsEligible:0}),'rent'),actual:dsum(compute('2026/27',{...rent,h_m:12,d_rent:20000}),'rent')},
    {short:25000,full:90000,zero:0,actual:20000});
  check('Sample figures are identified in report notes','Export', {sample:w.hkSheet.sheet().notes.includes('Sample figures')},{sample:true});
}


// Income entry must never silently mix the demo salary into a real household.
{
  const enter=(id,v)=>{const el=$(id);el.value=v;fire(el,'input');fire(el,'focusout');};
  const tax=()=>$('rBig').textContent.replace(/[^\d]/g,'');
  for(const [id,v] of [['inc_other','10000'],['inc_y_s','25000*12'],['inc_other_s','10000']]){
    $('reset').click();
    if(id.endsWith('_s'))doc.querySelector('#mSeg [data-v="married"]').click();
    enter(id,v);
    check('First real entry replaces example: '+id,'UI and report',
      {own:$('inc_y').value,tax:tax(),sample:w.hkSheet.sheet().notes.includes('Sample figures'),blocked:$('pdf').disabled},
      {own:'',tax:'0',sample:false,blocked:false});
  }
  $('reset').click();
  enter('inc_y','390000');enter('inc_other','10000');
  check('Explicit salary equal to demo survives other income','UI',{salary:$('inc_y').value,tax:tax()},{salary:'390,000',tax:'22290'});
  for(const v of ['30,000 5,000+0','30000,50*12','1,,2+3','1$2+3','12,34','100,','30 000+1']){
    const before=tax();
    enter('inc_y',v);
    check('Ambiguous income blocked on blur: '+v,'UI',
      {invalid:$('inc_y').getAttribute('aria-invalid'),held:before===tax(),blocked:['pdf','csv','copy'].every(id=>$(id).disabled)},
      {invalid:'true',held:true,blocked:true});
  }
  enter('inc_y',' ( HK$ 30,000 + $5,000 ) × 12 ');
  check('Valid grouped expression recovers','UI',{salary:$('inc_y').value,blocked:$('pdf').disabled},{salary:'420,000',blocked:false});
  $('reset').click();
  for(const [salary,other] of [['390005.50','0'],['390000','5.50'],['390005.999','0']]){
    const r=compute('2026/27',{incMode:'y',mar:'single',inc_y:salary,inc_other:other});
    check('Omit income cents '+salary+' + '+other,'BIR60',{income:r.inc,tax:r.tax},{income:390005,tax:20590});
  }
  enter('inc_y','0.29*100');
  check('Floating point error does not drop a whole dollar','UI',{salary:$('inc_y').value},{salary:'29'});
  enter('inc_y','390004.75+0.75');
  check('Drop cents after completing the sum','UI',{salary:$('inc_y').value,tax:tax()},{salary:'390,005',tax:'20590'});
  $('reset').click();
}

 // ---------- HKICPA Module 14: independently published historical exam answer benchmarks.
 // Historical rules are now part of the public calculator; test the production rule table directly.
 // Input amounts are paraphrased numerical fixtures, not reproduced examination papers.
 {
   // Use the production historical parameters without replacing them.
   const b=st({incMode:'y',d_mpf:18000,d_mpf_s:18000});
   const p=compute('2022/23',{...b,inc_y:584000,inc_other:12500,on_exp:true,d_exp:2500,a_p55:1,a_p55l:1});
   check('HKICPA Dec 2024 Q7(c): employment benefits and 55+ dependant','HKICPA M14 Dec 2024 suggested answer',{inc:p.inc,NI:p.p.NI,nci:p.p.nci,gross:p.gross,tax:p.tax},{inc:596500,NI:576000,nci:394000,gross:48980,tax:42980});
   // Q8: segment the pre-marriage and married periods, including individual agreed claims.
   const rentPeriod=(months,paid)=>dsum(compute('2022/23',{...b,inc_y:1000000,on_rent:true,h_m:months,d_rent:paid}),'rent');
   const before=rentPeriod(9,198000),after=rentPeriod(3,66000);
   check('HKICPA Dec 2024 Q8(c): period ceilings and agreed half-share after marriage','HKICPA M14 Dec 2024 suggested answer; period components, not end-to-end marriage UI',{before,after,first:before+after/2,second:after/2},{before:75000,after:25000,first:87500,second:12500});
   const h={...b,on_hli:true,d_hli:40000,on_rent:true,d_rent:25000,h_m:6};
   const a=compute('2023/24',{...h,inc_y:910000,on_don:true,d_don:30000,on_eld:true,el:[{a:120000}],a_p60:1,a_p60l:1,on_tvc:true,d_tvc:24000});
   const c=compute('2023/24',{...h,inc_y:720000,on_vhis:true,vh:[{jointTotal:10000,jointHolders:2}]});
   check('HKICPA Jun 2025 Q6(b): stated individual claims','HKICPA M14 Jun 2025 suggested answer; independently entered agreed deductions',{first:a.tax,second:c.tax,firstNCI:a.p.nci,secondNCI:c.p.nci,vhis:dsum(c,'vhis')},{first:53970,second:64000,firstNCI:441000,secondNCI:500000,vhis:5000});
   const couple={...b,mar:'married',inc_y:910000,inc_y_s:720000,on_hli:true,d_hli:80000,h_hwho:'b',on_rent:true,d_rent:96000,h_m:6,h_rwho:'b',on_don:true,d_don:30000,on_eld:true,el:[{a:120000}],a_p60:1,a_p60l:1,on_tvc:true,d_tvc:24000,on_vhis:true,vh:[{jointTotal:10000,jointHolders:2,jointFamily:1}]};
   const opt=compute('2023/24',couple);
   check('HKICPA Jun 2025 Q6(b): default optimisation must not exceed specified lawful claims','HKICPA M14 Jun 2025; optimiser may save an extra dollar due to individual tax rounding',{noWorse:opt.tax<=117970,vhis:dsum(opt,'vhis'),rent:dsum(opt,'rent'),hli:dsum(opt,'hli'),eld:dsum(opt,'eld')},{noWorse:true,vhis:5000,rent:50000,hli:80000,eld:100000});
   const au={...b,mar:'married',inc_y:2000000,d_mpf_s:0,on_exp:true,d_exp:2300,hb:{0:{type:.1,months:12,exp:2300,own:108000}},a_kid:1,a_new:1};
   const ar=compute('2023/24',au), pr=compute('2024/25',au);
   check('HKICPA Dec 2025 Q6(a)-(b): rental refund, married allowance and provisional tax','HKICPA M14 Dec 2025 suggested answer',{rv:ar.rv,inc:ar.inc,nci:ar.p.nci,tax:ar.tax,provisional:pr.gross},{rv:91770,inc:2091770,nci:1547470,tax:242069,provisional:245069});
   const ch={...b,mar:'married',inc_y:1111000,on_rent:true,d_rent:276000,h_m:12,d_kidlive:true,kidElection:'self',on_eld:true,el:[{a:96000,dd:true}],on_don:true,d_don:800,a_kid:1,a_new:1};
   const cap=compute('2024/25',ch).home.rent.hh;
   // Spouse income absent in question: check actual claimant separately using statutory rent ceiling
   // computed from the married facts, with no invented spouse salary or married-person allowance.
   const cr=compute('2024/25',{...ch,mar:'single',d_rent:cap,d_kidlive:true});
   check('HKICPA Jun 2026 Q5: one additional rent election and claimant tax','HKICPA M14 Jun 2026 suggested answer',{cap,nci:cr.p.nci,tax:cr.tax},{cap:110000,nci:419200,tax:51764});
   check('Default maximum legal housing deduction, opt-out cases and pre-2024/25 law','IRD adc and eg_adrd examples 3,4,6,7,8; actual election is required',{both:compute('2025/26',{...ch,kidElection:'both'}).home.rent.hh,one:compute('2025/26',ch).home.rent.hh,spouse:compute('2025/26',{...ch,kidElection:'spouse'}).home.rent.hh,halfYear:compute('2025/26',{...ch,h_m:6}).home.rent.hh,thirdParty:compute('2025/26',{...ch,h_m:9,h_rwho:'b',h_ro:1}).home.rent.hh,prior:compute('2023/24',ch).home.rent.hh},{both:120000,one:110000,spouse:110000,halfYear:55000,thirdParty:55000,prior:100000});
   const hi={...ch,on_rent:false,on_hli:true,d_hli:200000,h_hwho:'b'};
   check('Home loan additional deduction follows ownership and election','IRD adc; separate elections',{both:compute('2025/26',{...hi,kidElection:'both'}).home.hli.hh,one:compute('2025/26',hi).home.hli.hh},{both:120000,one:110000});
   check('Joint VHIS: third-party co-holders and two family co-holders','IRO s.26K(2); IRD VHIS FAQ',{outside:dsum(compute('2025/26',{...b,inc_y:1000000,on_vhis:true,vh:[{jointTotal:12000,jointHolders:2}]}),'vhis'),family:dsum(compute('2025/26',{...couple,vh:[{jointTotal:18000,jointHolders:3,jointFamily:2}]}),'vhis')},{outside:6000,family:12000});
   // Added from the 2023 sitting and the 2026 question bank: figures only.
   const alone=st({incMode:'y',d_mpf:0});
   const ray=compute('2024/25',{...alone,inc_y:1020000});
   check('HKICPA PQB 2026 Q19(b): single employee, one-off reduction','HKICPA M14 question bank 2026',{nci:ray.p.nci,gross:ray.gross,tax:ray.tax},{nci:888000,gross:132960,tax:131460});
   const rayLess=compute('2024/25',{...alone,inc_y:1020000,on_exp:true,d_exp:265});
   check('HKICPA PQB 2026 Q19(c): foreign tax that gets no credit is deducted','HKICPA M14 question bank 2026; tax before any credit',{nci:rayLess.p.nci,gross:rayLess.gross,tax:rayLess.tax},{nci:887735,gross:132914,tax:131414});
   const flat=compute('2021/22',{...alone,inc_y:1400000,hb:{0:{type:.1,months:7,income:900000}}});
   check('HKICPA Jun 2023 Q6(b): employer flat for 7 months','HKICPA M14 Jun 2023 suggested answer; rental value on that period only',{rv:flat.rv,inc:flat.inc},{rv:90000,inc:1490000});
   // Keep the production historical rule table intact.
 }

{
  $('reset').click(); $('mSeg').querySelector('[data-v="married"]').click();
  doc.querySelector('.tg[data-on="rent"]').click();
  $('d_kidlive').click();
  check('Additional housing election defaults to both when eligibility confirmed','UI',{choice:$('kidElectionRent').value,visible:!$('kidElectionRent').closest('.row').hidden},{choice:'both',visible:true});
  $('kidElectionRent').value='self';fire($('kidElectionRent'),'change');
  check('Rent and mortgage election inputs share one state','UI',{choice:$('kidElectionHli').value},{choice:'self'});
  doc.querySelector('.tg[data-on="vhis"]').click();
  const joint=doc.querySelector('#vhList input[data-w="jointTotal"]');
  joint.value='10000';fire(joint,'input');
  check('Joint VHIS input uses statutory 50% share in report','UI',{shown:w.hkSheet.sheet().left.some(o=>String(o.a).includes('5,000')) || w.hkSheet.sheet().right.some(o=>String(o.a).includes('5,000'))},{shown:true});
  $('reset').click();
  check('New controls reset to maximum eligible default and empty policy','UI',{choice:$('kidElectionRent').value,joint:doc.querySelector('#vhList input[data-w="jointTotal"]').value},{choice:'both',joint:''});
}
// Independent exhaustive family allocation benchmark: do not use engine person() or its allocation logic.
{
  const tax=(income,allow)=>{let n=Math.max(0,income-allow),p=0;
    for(const rate of [.02,.06,.10,.14]){const band=Math.min(n,50000);p+=band*rate;n-=band;}
    return Math.max(0,Math.floor(Math.min(p+n*.17,income*.15)+1e-6)-3000);
  };
  let tested=0,failures=0;
  for(let a=150000;a<=800000;a+=10000)for(let b=150000;b<=800000;b+=10000){
    const expected=Math.min(...[0,100000,125000,225000].map(x=>tax(a,132000+x)+tax(b,132000+225000-x)),tax(a+b,489000));
    const result=compute('2025/26',st({mar:'married',incMode:'y',inc_y:a,inc_y_s:b,a_p60:2,a_p60l:1,a_p60d:1,a_p60ld:0}));
    tested++; if(result.tax!==expected||result.careAmbiguous) failures++;
  }
  check('Exhaustive 4,356 mixed-parent disability cases','Independent legal allocation enumeration',{tested,failures},{tested:4356,failures:0});
  const b=st({mar:'married',incMode:'y',inc_y:270000,inc_y_s:390000,a_p60:2,a_p60l:1,a_p60d:1});
  check('Unspecified identity cannot be silently optimised','IRO s.31A',{ambiguous:compute('2025/26',b).parentAmbiguous,nonresident:compute('2025/26',{...b,a_p60ld:0}).tax,clear:!!compute('2025/26',{...b,a_p60ld:0}).careAmbiguous},{ambiguous:true,nonresident:4300,clear:false});
  const h=st({incMode:'y',inc_y:800000,on_rent:true,d_rent:120000,h_m:12,hb:{0:{type:.1,months:6}},monthsEligible:6,rentEligible:60000});
  // Exact signature of the original entered period.
  const confirmed={...h,rentConfirmedContext:JSON.stringify(['single',120000,12,6,[['',6,'']]])};
  const changed={...confirmed,hb:{0:{type:.1,months:9}}};
  check('Manual rent requires confirmation when housing periods change','Input context regression',{initial:compute('2025/26',confirmed).home.rent.needsConfirmation,changed:compute('2025/26',changed).home.rent.needsConfirmation,estimate:compute('2025/26',{...changed,rentEligible:''}).home.rent.hh},{initial:false,changed:true,estimate:30000});
  const v=st({incMode:'y',inc_y:1000000,on_vhis:true,vh:[{jointTotal:10000,jointHolders:2,jointOwner:'s'}]});
  check('Spouse-only VHIS does not transfer on marital-status change','IRO s.26K',{single:dsum(compute('2025/26',v),'vhis'),married:dsum(compute('2025/26',{...v,mar:'married',inc_y_s:500000}),'vhis'),both:dsum(compute('2025/26',{...v,mar:'married',inc_y_s:500000,vh:[{...v.vh[0],jointOwner:'b'}]}),'vhis')},{single:0,married:5000,both:10000});
}
{
  $('reset').click();
  doc.querySelector('#langSeg [data-v="en"]').click();
  $('yearSelect').value='2025/26';fire($('yearSelect'),'change');
  const put=(id,v)=>{$(id).value=v;fire($(id),'input');};
  put('inc_y','584005');put('d_mpf','18000');
  const rows=w.hkSheet.sheet().left;
  check('Report displays raw tax cents and adopted whole-dollar tax','Report model',{raw:rows.some(o=>o.a==='55,780.85'),rounded:rows.some(o=>o.a==='55,780'),tax:rows.some(o=>o.a==='52,780')},{raw:true,rounded:true,tax:true});
  doc.querySelector('.tg[data-on="fp"]').click();
  for(const k of ['a_p60','a_p60','a_p60l','a_p60d']) doc.querySelector('.step[data-k="'+k+'"] [data-d="1"]').click();
  // One claimant, no care-home fees: where the disabled parent lives gives the same total
  // (2×p60 + dd for the co-resident or p60 + dd for the other), so the export is not held up.
  const single=$('pdf').disabled, singleTax=w.hkTax.compute('2025/26',{incMode:'y',inc_y:'584005',mpfMan:true,d_mpf:'18000',a_p60:2,a_p60l:1,a_p60d:1});
  const asLive=w.hkTax.compute('2025/26',{incMode:'y',inc_y:'584005',mpfMan:true,d_mpf:'18000',a_p60:2,a_p60l:1,a_p60d:1,a_p60ld:1}).tax,
    asAway=w.hkTax.compute('2025/26',{incMode:'y',inc_y:'584005',mpfMan:true,d_mpf:'18000',a_p60:2,a_p60l:1,a_p60d:1,a_p60ld:0}).tax;
  check('Single claimant: unspecified disabled-parent split does not block export','UI; allowance totals identical',{blocked:single,shown:!$('disabledParentSplit').hidden,same:asLive===asAway,tax:singleTax.tax===asLive},{blocked:false,shown:false,same:true,tax:true});
  doc.querySelector('#mSeg [data-v="married"]').click();put('inc_y_s','390000');
  check('Ambiguous parent identity blocks exports (married: the split moves allowances between spouses)','UI',{blocked:$('pdf').disabled,shown:!$('disabledParentSplit').hidden},{blocked:true,shown:true});
  $('a_p60ld').value='0';fire($('a_p60ld'),'change');
  check('Explicit parent disability split enables export','UI',{blocked:$('pdf').disabled},{blocked:false});
  $('reset').click();
  check('Reset clears parent identity','UI',{hidden:$('disabledParentSplit').hidden,selection:$('a_p60ld').value},{hidden:true,selection:''});
  doc.querySelector('.tg[data-on="rent"]').click();
  const hb=$('hb-0-type');hb.value='0.1';fire(hb,'input');
  put('hb-0-months','6');put('d_rent','120000');put('rentEligible','60000');
  check('Manual eligible rent initially confirmed','UI',{blocked:$('pdf').disabled},{blocked:false});
  put('hb-0-months','9');
  check('Changed housing requires reconfirming rent','UI',{blocked:$('pdf').disabled,button:!$('rentReconfirm').hidden},{blocked:true,button:true});
  put('rentEligible','30000');
  check('Re-entering eligible rent resolves stale state','UI',{blocked:$('pdf').disabled,button:$('rentReconfirm').hidden},{blocked:false,button:true});
  $('reset').click();
}
{
  const b=st({incMode:'y',inc_y:1000000});
  // Independent historical benchmark, deliberately not derived from production Y.
  let n=0,failures=0;
  for(const [yr,red,tier] of [['2020/21',10000,false],['2021/22',10000,false],['2022/23',6000,false],['2023/24',3000,false],['2024/25',1500,true]]){
    for(let i=0;i<1000;i++){
      const income=i*10007,mpf=Math.min(18000,i*79%20000),ni=Math.max(0,income-mpf),nci=Math.max(0,ni-132000);
      let x=nci,p=0;for(const rate of [.02,.06,.1,.14]){const a=Math.min(x,50000);x-=a;p+=rate*a;}
      p+=x*.17;const std=tier?.15*Math.min(ni,5000000)+.16*Math.max(0,ni-5000000):.15*ni;
      const expected=Math.max(0,Math.floor(Math.min(p,std)+1e-6)-red);
      const got=compute(yr,{...b,inc_y:income,d_mpf:mpf}).tax;
      n++;if(got!==expected)failures++;
    }
  }
  check('5,000 independent historical tax comparisons','IRD allowance, rate and reduction table',{n,failures},{n:5000,failures:0});
  const old={...b,on_rent:true,d_rent:120000,h_m:12,on_ars:true,d_ars:100000,d_kidlive:true,a_kid:1,a_new:1};
  check('Historical deductions use their statutory commencement years','IRD domestic rent 2022/23; AR and additional housing 2024/25',{rent21:dsum(compute('2021/22',old),'rent'),rent22:dsum(compute('2022/23',old),'rent'),ars23:dsum(compute('2023/24',old),'ars'),ars24:dsum(compute('2024/25',old),'ars'),rent24:dsum(compute('2024/25',old),'rent'),child22:compute('2022/23',old).A.find(o=>o.k==='child').a,child23:compute('2023/24',old).A.find(o=>o.k==='child').a},{rent21:0,rent22:100000,ars23:0,ars24:100000,rent24:120000,child22:120000,child23:130000});
  const rent={...b,on_rent:true,leaseMode:'segments',leases:[{n:3,rent:21000,others:0},{n:6,rent:54000,others:0}]};
  check('IRD domestic rent example 3: sequential tenancies','IRD eg_domestic_rent',{rent:dsum(compute('2025/26',rent),'rent'),invalid:compute('2025/26',rent).home.rent.needsConfirmation},{rent:71000,invalid:false});
  const married={...rent,mar:'married',inc_y_s:500000,leases:[{n:3,rent:60000,others:0,who:'b'},{n:6,rent:180000,others:0,who:'b'}]};
  check('IRD domestic rent example 6: two household tenancies','IRD eg_domestic_rent',{rent:dsum(compute('2025/26',married),'rent')},{rent:75000});
  const partial={...rent,marChange:'marry',leases:[{n:9,rent:198000,others:0,claim:100},{n:3,rent:66000,others:0,claim:50}]};
  check('HKICPA Dec 2024 Q8(c): actual segmented individual claims','HKICPA suggested answer',{first:dsum(compute('2022/23',partial),'rent'),second:dsum(compute('2022/23',{...partial,leases:[partial.leases[1]]}),'rent')},{first:87500,second:12500});
  check('Year of marriage, divorce or separation: confirmed MPA, no single parent allowance','IRD FAQ allowances',{mpa:compute('2025/26',{...b,marChange:'marry',partialMpa:true}).A[0].a,basic:compute('2025/26',{...b,marChange:'divorce'}).A[0].a,single:compute('2025/26',{...b,marChange:'separate',a_sp:true,a_kid:1}).A.some(o=>o.k==='single')},{mpa:264000,basic:132000,single:false});
  check('Incomplete and overlapping segment totals prevent export','Input validation',{tooLong:compute('2025/26',{...rent,leases:[{n:7,rent:100000},{n:7,rent:100000}]}).home.rent.needsConfirmation,missing:compute('2025/26',{...partial,leases:[{n:3,rent:66000}]}).home.rent.needsConfirmation,actual:dsum(compute('2025/26',{...rent,leaseMode:'actual',rentActual:71000}),'rent')},{tooLong:true,missing:true,actual:71000});
}
{
  $('reset').click();
  doc.querySelector('#langSeg [data-v="en"]').click();
  const select=(id,v)=>{$(id).value=v;fire($(id),'change');};
  const put=(el,v)=>{el.value=v;fire(el,'input');};
  select('yearSelect','2021/22');
  check('Historical selection hides not-yet-enacted deductions','UI',{year:w.hkSheet.sheet().year,rentHidden:doc.querySelector('.tg[data-on="rent"]').closest('.it').hidden},{year:'2021/22',rentHidden:true});
  select('yearSelect','2024/25');
  check('Historical selection restores applicable deductions','UI',{year:w.hkSheet.sheet().year,rentHidden:doc.querySelector('.tg[data-on="rent"]').closest('.it').hidden},{year:'2024/25',rentHidden:false});
  doc.querySelector('.tg[data-on="rent"]').click();put($('d_rent'),'21000');put($('h_m'),'3');$('leaseAdd').click();
  const v=(i,k)=>doc.querySelector('[data-lease="'+i+'"][data-field="'+k+'"]');
  check('"+ Add another tenancy" makes the tenancy above tenancy 1','UI',{n:v(0,'n').value,rent:v(0,'rent').value,rows:doc.querySelectorAll('#leaseList [data-lease-del]').length,above:!!$('d_rent').closest('.modeOff')},{n:'3',rent:'21,000',rows:2,above:true});
  put(v(1,'n'),'6');put(v(1,'rent'),'54000');
  check('Segmented rent reaches shared report','UI',{allowed:w.hkSheet.sheet().left.some(o=>o.a==='(71,000)'),blocked:$('pdf').disabled},{allowed:true,blocked:false});
  select('marChange','marry');
  check('Marital change requires individual rent shares','UI',{blocked:$('pdf').disabled,claim:!!v(0,'claim')},{blocked:true,claim:true});
  put(v(0,'claim'),'100');put(v(1,'claim'),'50');
  check('Explicit individual shares enable export','UI',{blocked:$('pdf').disabled},{blocked:false});
  $('reset').click();
  check('Reset clears historical and advanced data','UI',{year:w.hkSheet.sheet().year,lease:$('leaseFields').hidden&&!$('rentManual').checked?'simple':'other',mar:$('marChange').value},{year:'2026/27',lease:'simple',mar:'none'});
}
// Official form parity: verified housing claims preserve the actual claimant.
{
  const b=st({mar:'married',incMode:'y',inc_y:910000,inc_y_s:720000,d_mpf:18000,d_mpf_s:18000,on_rent:true,leaseMode:'actual',rentActual:50000,rentFixed:true,rentActualSelf:25000,on_hli:true,hliDirect:true,hliActual:40000,hliActual_s:40000});
  const a=compute('2025/26',b);
  const amt=(r,side,k)=>(r[side]||[]).filter(o=>o.k===k).reduce((t,o)=>t+o.a,0);
  check('Verified individual housing claims preserve the claimant','HKICPA Jun 2025 Q6 and IRD direct fields',{rentSelf:amt(a,'D','rent'),rentSpouse:amt(a,'spD','rent'),hliSelf:amt(a,'D','hli'),hliSpouse:amt(a,'spD','hli')},{rentSelf:25000,rentSpouse:25000,hliSelf:40000,hliSpouse:40000});
  const part={...b,partMarriage:true,on_hli:false,rentActual:175000,rentActualSelf:87500};
  check('Part-year marriage permits verified pre-marriage individual rent claims above the full-year household ceiling','IRO s.26Y/26ZA, IRD eg_domestic_rent',{allowed:compute('2025/26',part).home.rent.hh,invalid:compute('2025/26',part).home.rent.needsConfirmation,fullYearInvalid:compute('2025/26',{...part,partMarriage:false}).home.rent.needsConfirmation,individualCap:compute('2025/26',{...part,rentActualSelf:110000}).home.rent.needsConfirmation,simpleHh:compute('2025/26',{...part,leaseMode:'simple',d_rent:100000}).home.rent.hh,simpleFlag:compute('2025/26',{...part,leaseMode:'simple',d_rent:100000}).home.rent.needsConfirmation},{allowed:175000,invalid:false,fullYearInvalid:true,individualCap:true,simpleHh:100000,simpleFlag:false});
  const a2=st({incMode:'y',inc_y:800000,marChange:'marry',partialMpa:true,partialSpouseDd:true});
  check('Disabled spouse with confirmed married person allowance','IRD BIR60 part 12, s.31A',{married:compute('2025/26',a2).A.find(x=>x.k==='married').a,dd:compute('2025/26',a2).A.find(x=>x.k==='dd').a,noMPA:compute('2025/26',{...a2,partialMpa:false}).A.some(x=>x.k==='dd')},{married:264000,dd:75000,noMPA:false});
  const h=st({incMode:'y',inc_y:1000000,on_hli:true,hliDirect:true,hliActual:48000});
  check('Verified home loan interest is not reduced by ownership twice','IRD HLI additional deduction example 2',{hli:dsum(compute('2025/26',{...h,d_kidlive:true,h_ho:1}),'hli'),over:compute('2025/26',{...h,hliActual:120001,d_kidlive:true}).home.hli.needsConfirmation},{hli:48000,over:true});
  const overlap=compute('2025/26',st({incMode:'y',inc_y:800000,a_p60:1,a_p60l:0,on_eld:true,el:[{a:50000,overlap:2,dd:false}]}));
  check('Mismatched care-home identity must be resolved','IRO s.31A',{adjusted:overlap.careAdjusted,blocked:overlap.careAmbiguous},{adjusted:true,blocked:true});
}
{
  $('reset').click();doc.querySelector('#langSeg [data-v="en"]').click();
  doc.querySelector('#mSeg [data-v="married"]').click();
  doc.querySelector('.tg[data-on="hli"]').click();
  $('hliDirect').click();
  const put=(id,v)=>{$(id).value=v;fire($(id),'input');};
  put('hliActual','40000');put('hliActual_s','40000');
  check('Verified mortgage mode is optional and visible','UI',{shown:!$('hliDirectFields').hidden,oldHidden:$('d_hli').closest('.row').classList.contains('modeOff'),blocked:$('pdf').disabled},{shown:true,oldHidden:true,blocked:false});
  put('hliActual','100001');
  check('Excess verified amount blocks export','UI',{blocked:$('pdf').disabled},{blocked:true});
  put('hliActual','40000');$('hliDirect').click();
  check('Switching back restores original mortgage inputs','UI',{hidden:$('hliDirectFields').hidden,oldHidden:$('d_hli').closest('.row').classList.contains('modeOff')},{hidden:true,oldHidden:false});
  $('reset').click();
  check('Reset clears new direct controls','UI',{direct:$('hliDirect').checked,part:$('partMarriage').checked,amount:$('hliActual').value,spouse:$('partialSpouseDd').checked},{direct:false,part:false,amount:'',spouse:false});
}
// Home partly let: only the residential part of the interest counts; the ceiling is not reduced
// (s.26E(2)(a)(i)(B); DIPN 35 para 14 example 8; IRD HLI scenario 3: 120,000 interest, half let → 60,000).
{
  const h = o => dsum(compute('2025/26', st({inc_b: '900000', on_hli: true, ...o})), 'hli');
  check('Home half let: interest apportioned to the residential part', 'IRD HLI scenario 3; DIPN 35 example 8',
    {half: h({d_hli: '120000', h_res: '50'}), blank: h({d_hli: '120000', h_res: ''}), full: h({d_hli: '120000', h_res: '100'})},
    {half: 60000, blank: 100000, full: 100000});
  check('Home half let: ceiling applied after apportioning, not halved', 'DIPN 35 para 14; hand computation',
    {big: h({d_hli: '250000', h_res: '50'}), joint: dsum(compute('2025/26', st({mar: 'married', inc_b: '900000', inc_b_s: '900000', on_hli: true, d_hli: '120000', h_res: '50', h_hwho: 'b'})), 'hli')},
    {big: 100000, joint: 60000});
}
{
  $('reset').click();
  doc.querySelector('.tg[data-on="hli"]').click();
  const put=(id,v)=>{$(id).value=v;fire($(id),'input');};
  put('d_hli','120000');
  put('h_res','150');
  check('Residence share above 100% is rejected', 'UI', {blocked: $('pdf').disabled, invalid: $('h_res').getAttribute('aria-invalid')}, {blocked: true, invalid: 'true'});
  put('h_res','50');
  // Sample income 390,000 (2026/27): 390,000 − MPF 18,000 − interest 60,000 − 145,000 = 167,000 → 11,380.
  // Guards against the field being treated as a month count (capped at 12).
  check('Residence share of 50% is accepted and used as entered', 'UI; hand computation', {blocked: $('pdf').disabled, invalid: $('h_res').getAttribute('aria-invalid'), tax: $('rBig').textContent.replace(/[^\d]/g, '')}, {blocked: false, invalid: 'false', tax: '11380'});
  put('h_res','12.5');
  check('Residence share accepts decimals', 'UI; hand computation 390,000 − 18,000 − 15,000 − 145,000 = 212,000 → 18,040', {tax: $('rBig').textContent.replace(/[^\d]/g, '')}, {tax: '18040'});
  $('reset').click();
  check('Reset clears the residence share', 'UI', {value: $('h_res').value}, {value: ''});
}
// ---------- Review fixes (Dec 2026) ----------
// A1: one spouse elects the rent additional ceiling. The couple's ceiling is 110,000 (IRD eg_adrd), and the
// extra 10,000 belongs to the electing spouse only (IR1121 note), so the other spouse is held to 100,000.
{
  const r = compute('2025/26', st({mar: 'married', inc_b: '200000', inc_b_s: '1000000', on_rent: true, d_rent: '120000', h_rwho: 'a', d_kidlive: true, kidElection: 'self', a_kid: 1}));
  const you = (r.D || []).filter(d => d.k === 'rent').reduce((t, d) => t + d.a, 0), sp = (r.spD || []).filter(d => d.k === 'rent').reduce((t, d) => t + d.a, 0);
  check('Non-electing spouse limited to the basic rent ceiling', 'IRD eg_adrd; IR1121 note on the spouse’s share', {way: r.way, you, sp}, {way: 'sep', you: 10000, sp: 100000});
}
// A3: joint donation cap below the separate caps; the schedule must still add up.
// 10,000 + 500,000 − outgoings 30,000 = 480,000; donations capped at 35% = 168,000 → 312,000.
{
  const r = compute('2025/26', st({mar: 'married', inc_b: '10000', inc_b_s: '500000', on_exp: true, d_exp: '30000', on_don: true, d_don_s: '200000'}));
  const sum = a => (a || []).reduce((t, d) => t + d.a, 0);
  check('Joint schedule balances when the joint donation cap is lower', 'DIPN 37; hand computation', {way: r.way, net: r.inc + r.si - sum(r.D) - sum(r.spD), don: [...(r.D || []), ...(r.spD || [])].filter(d => d.k === 'don').reduce((t, d) => t + d.a, 0)}, {way: 'joint', net: 312000, don: 168000});
}
// A4: a mid-year marital change does not carry into next year's provisional tax.
{
  const div = st({inc_b: '600000', marChange: 'divorce', partialMpa: true});
  const b = w.hkTax.billCalc(compute('2025/26', div), div);
  const single = compute('2026/27', st({inc_b: '600000'})).gross;
  const wed = st({mar: 'married', inc_b: '600000', inc_b_s: '0', partMarriage: true});
  const bw = w.hkTax.billCalc(compute('2025/26', wed), wed), married = compute('2026/27', st({mar: 'married', inc_b: '600000', inc_b_s: '0'})).gross;
  check('Provisional tax after a mid-year divorce uses single status', 'IRO s.63B; status at year end', {prov: b.prov, nonZero: single > 0}, {prov: single, nonZero: true});
  check('Provisional tax after a mid-year marriage uses married status for the full year', 'IRO s.63B; status at year end', {prov: bw.prov, nonZero: married > 0}, {prov: married, nonZero: true});
}
// C1: one claimant without care-home fees: the disabled parent's household does not change the total.
{
  const base = {inc_b: '584005', a_p60: 2, a_p60l: 1, a_p60d: 1};
  check('Single claimant: disabled-parent split is not required', 'Allowance totals identical', {ambiguous: !!compute('2025/26', st(base)).parentAmbiguous, taxed: compute('2025/26', st(base)).tax > 0, same: compute('2025/26', st({...base, a_p60ld: 1})).tax === compute('2025/26', st({...base, a_p60ld: 0})).tax}, {ambiguous: false, taxed: true, same: true});
}
// C5: one disabled-dependant line for the earning spouse.
{
  const r = compute('2025/26', st({mar: 'married', inc_b: '800000', inc_b_s: '0', a_dis_s: true, a_kid: 1, a_kidd: 1}));
  const dd = (r.A || []).filter(a => a.k === 'dd');
  check('Disabled dependants shown on one line', 'Report model', {lines: dd.length, n: dd[0] && dd[0].n, a: dd[0] && dd[0].a}, {lines: 1, n: 2, a: 150000});
}
// Follow-up review (PR #30 regressions)
{
  // A lawful mid-year-marriage verified rent above one ceiling must not lock this year through next year's estimate.
  const wed = st({mar: 'married', inc_b: '600000', inc_b_s: '400000', partMarriage: true, on_rent: true, leaseMode: 'actual', rentActual: '150000', rentActualSelf: '75000'});
  const r = compute('2025/26', wed), b = billCalc(r, wed);
  check('Mid-year marriage verified rent: next-year estimate does not lock this year', 'Regression from PR #30', {current: !!r.home.rent.needsConfirmation, bill: !!b.invalid, prov: b.prov > 0}, {current: false, bill: false, prov: true});
  // A next-year scenario the user entered is used as entered.
  const next = st({inc_b: '600000', marChange: 'divorce', partialMpa: true});
  const cur = st({inc_b: '600000', nextInputs: next});
  check('Custom next-year scenario is not rewritten', 'Regression from PR #30', {forecast: billCalc(compute('2025/26', cur), cur).forecast.prov}, {forecast: compute('2026/27', next).gross});
  // A former spouse's care-fee column does not count for a single claimant.
  const sp = compute('2025/26', st({inc_b: '584005', a_p60: 2, a_p60l: 1, a_p60d: 1, on_eld: true, el: [{a: '', s: '50000'}]}));
  check('Single claimant: spouse care-fee column ignored for the parent split', 'IRO s.26D', {ambiguous: !!sp.parentAmbiguous}, {ambiguous: false});
}
{
  // Verified interest over the ceiling after unticking the child: report the error, not "still correct".
  const put=(id,v)=>{$(id).value=v;fire($(id),'input');};
  $('reset').click();
  doc.querySelector('.tg[data-on="hli"]').click();
  $('d_kidlive').checked=true;fire($('d_kidlive'),'change');
  $('hliDirect').checked=true;fire($('hliDirect'),'change');
  put('hliActual','120000');
  const ok120 = $('pdf').disabled;
  $('d_kidlive').checked=false;fire($('d_kidlive'),'change');
  check('Verified interest now over the ceiling: no "still correct" button', 'UI', {before: ok120, blocked: $('pdf').disabled, button: !$('actualReconfirm').hidden}, {before: false, blocked: true, button: false});
  $('reset').click();
}
// UI: B1, B2, B3, B4, C2, C3, C4
{
  const put=(id,v)=>{$(id).value=v;fire($(id),'input');};
  const shown = e => { for (let n = e; n; n = n.parentElement) if (n.hidden || n.classList.contains('hide')) return false; return true; };
  $('reset').click();
  doc.querySelector('.tg[data-on="vhis"]').click();
  doc.querySelector('#vhAdd').click();
  check('Single: adding an insured person keeps married-only fields hidden', 'UI', {visible: [...doc.querySelectorAll('#c3 .mOnly')].filter(shown).length}, {visible: 0});
  $('reset').click();
  // B2: segmented lease set to "both of you" while married, then back to single
  doc.querySelector('#mSeg [data-v="married"]').click();
  doc.querySelector('.tg[data-on="rent"]').click();
  $('leaseAdd').click();
  w.hkTax._S && 0;
  const seg = {mar: 'single', on_rent: true, leaseMode: 'segments', leases: [{n: '12', rent: '120000', others: 0, who: 'b'}]};
  check('Single: a lease row last set to "both" while married is not an error', 'UI state', {invalid: !!compute('2025/26', st(seg)).home.rent.needsConfirmation, rent: dsum(compute('2025/26', st(seg)), 'rent')}, {invalid: false, rent: 100000});
  $('reset').click();
  // B3: historical year shows no 2026/27 provisional-tax text or note; its tax-bill section only offers the notice check.
  $('yearSelect').value='2022/23';fire($('yearSelect'),'change');
  const sh = w.hkSheet.sheet();
  check('Historical year: no 2026/27 provisional text or note', 'UI', {prov: /2026\/27/.test($('rCash').textContent), check: !!$('goCheck'), estimate: !!$('goFinal'), note: (sh.notes || []).some(n => /2026\/27/.test(n))}, {prov: false, check: true, estimate: false, note: false});
  $('yearSelect').value='2025/26';fire($('yearSelect'),'change');
  check('Final year keeps the provisional-tax note', 'UI', {note: (w.hkSheet.sheet().notes || []).some(n => /2026\/27/.test(n))}, {note: true});
  $('reset').click();
  // B4: verified HLI with only the spouse's figure; then a stale context; then one-click confirmation
  doc.querySelector('#mSeg [data-v="married"]').click();put('inc_y_s','300000');
  doc.querySelector('.tg[data-on="hli"]').click();
  $('hliDirect').checked=true;fire($('hliDirect'),'change');
  put('hliActual_s','80000');
  check('Verified interest: own field blank, spouse filled is accepted', 'UI', {blocked: $('pdf').disabled}, {blocked: false});
  doc.querySelector('.tg[data-on="kids"]') && 0;
  $('d_kidlive').checked=true;fire($('d_kidlive'),'change');
  const staleShown = !$('actualReconfirm').hidden, staleBlocked = $('pdf').disabled;
  $('actualReconfirm').click();
  check('Changed situation: verified figure confirmed in one click', 'UI', {staleShown, staleBlocked, after: $('pdf').disabled, hidden: $('actualReconfirm').hidden}, {staleShown: true, staleBlocked: true, after: false, hidden: true});
  $('reset').click();
  // B4: year of marriage keeps the one-tenancy fields, adds months before the marriage, and blank fields raise no warning
  doc.querySelector('#mSeg [data-v="married"]').click();
  $('partMarriage').checked=true;fire($('partMarriage'),'change');
  doc.querySelector('.tg[data-on="rent"]').click();
  const lease=(i,k)=>doc.querySelector('#leaseList input[data-lease="'+i+'"][data-field="'+k+'"]'),lput=(i,k,v)=>{const e=lease(i,k);e.value=v;fire(e,'input');};
  check('Year of marriage keeps the one-tenancy layout', 'UI', {list: !$('leaseFields').hidden, months: $('h_m').value, stepper: !$('d_rent').closest('.row').classList.contains('modeOff')&&!!doc.querySelector('.step[data-k="h_ro"] button'), signer: !$('rWhoSeg').closest('.row').classList.contains('modeOff'), pre: !$('preRow').hidden}, {list: false, months: '12', stepper: true, signer: true, pre: true});
  check('Blank rent in the year of marriage is not a warning', 'UI', {blocked: $('pdf').disabled, stale: doc.body.classList.contains('stale')}, {blocked: false, stale: false});
  put('d_rent','240000');
  check('Year of marriage, months before left blank: one shared cap all year', 'IRD FAQ Q22', {blocked: $('pdf').disabled, hint: $('rentHint').textContent.includes('100,000')}, {blocked: false, hint: true});
  put('h_pre','6');
  $('leaseAdd').click();
  check('Adding a tenancy carries the first one into the list', 'UI', {list: !$('leaseFields').hidden, rent: lease(0,'rent').value, pre: lease(0,'pre').value, months: lease(0,'n').value}, {list: true, rent: '240,000', pre: '6', months: '12'});
  check('A new blank tenancy names Rent and says why', 'UI', {blocked: $('pdf').disabled, named: /Rent/.test($('mLab').textContent), reason: /no rent entered/.test($('rSub').textContent)}, {blocked: true, named: true, reason: true});
  $('mbar').click();
  check('Tapping the warning bar goes to the field to fix', 'UI', {field: doc.activeElement?.dataset?.field || '', row: doc.activeElement?.dataset?.lease || ''}, {field: 'rent', row: '1'});
  lput(1,'n','6');lput(1,'rent','120000');lput(1,'pre','0');lput(0,'n','6');lput(0,'rent','120000');lput(0,'pre','6');
  check('Year of marriage: moved at the marriage (6 months each side)', 'IRD FAQ Q22-23; hand computation 50,000 + 50,000', {blocked: $('pdf').disabled, hint: $('leaseResult').textContent.includes('100,000')}, {blocked: false, hint: true});
  doc.querySelector('#leaseList [data-lease-del="1"]').click();
  check('Back to one tenancy returns to the simple fields', 'UI', {list: !$('leaseFields').hidden, pre: $('h_pre').value}, {list: false, pre: '6'});
  $('reset').click();
  // C2, C3
  $('resMore').open=true;$('reset').click();
  check('Reset folds the residence-share panel', 'UI', {open: $('resMore').open}, {open: false});
  doc.querySelector('.tg[data-on="fp"]') && 0;
  const kidStep = doc.querySelector('.step[data-k="a_kid"] [data-d="1"]'); kidStep && kidStep.click();
  $('a_sp') && ($('a_sp').checked = true, fire($('a_sp'), 'change'));
  const before = $('st2').textContent;
  $('marChange').value='divorce';fire($('marChange'),'change');
  check('Hidden single-parent tick not counted during a marital change', 'UI', {before: /2/.test(before), after: /1/.test($('st2').textContent)}, {before: true, after: true});
  $('reset').click();
  // C4
  doc.querySelector('#langSeg [data-v="en"]').click();
  check('English copy describes the annual form', 'UI copy', {monthly: /month by month/i.test(doc.body.textContent)}, {monthly: false});
  doc.querySelector('#langSeg [data-v="yue"]').click();
  $('reset').click();
}
// Round-3 UX
{
  const put=(id,v)=>{$(id).value=v;fire($(id),'input');};
  const blur=id=>fire($(id),'focusout');
  $('reset').click();
  $('yearSelect').value='2026/27';fire($('yearSelect'),'change');
  // Sums in the income field: 35000*13 = 455,000 → 2026/27: 455,000 − 18,000 − 145,000 = 292,000 → 31,640.
  put('inc_y','35000*13');blur('inc_y');
  check('Income field takes a simple sum', 'UI; hand computation', {value: $('inc_y').value, tax: $('rBig').textContent.replace(/[^\d]/g, '')}, {value: '455,000', tax: '31640'});
  put('inc_y','30000*12+50000');blur('inc_y');
  check('Income field: salary × 12 + bonus', 'UI', {value: $('inc_y').value}, {value: '410,000'});
  put('inc_y','35000*');
  const typing = $('inc_y').getAttribute('aria-invalid');
  blur('inc_y');
  check('Unfinished sum: quiet while typing, flagged on leaving', 'UI', {typing, left: $('inc_y').getAttribute('aria-invalid')}, {typing: 'false', left: 'true'});
  $('reset').click();
  // 2026/27 offers the way to the next tax bill.
  $('yearSelect').value='2026/27';fire($('yearSelect'),'change');
  $('goFinal').click();
  check('2026/27: button opens the next tax bill without switching year', 'UI',
    {year: $('yearSelect').value, open: $('billDemo').hasAttribute('open'), estimate: !$('bdEst').hidden, total: /40,390/.test($('bdTotal').textContent)},
    {year: '2026/27', open: true, estimate: true, total: true});
  $('bdDone').click();
  $('yearSelect').value='2026/27';fire($('yearSelect'),'change');
  // Historical year: legend names the compared years; empty tips block hidden.
  $('yearSelect').value='2022/23';fire($('yearSelect'),'change');
  check('Reference legend names the compared years', 'UI', {legend: /2025\/26/.test($('rtLeg').textContent) && /2022\/23/.test($('rtLeg').textContent)}, {legend: true});
  check('Empty tips block is hidden', 'UI', {hidden: $('rAdv').innerHTML === '' ? $('rAdv').closest('.adv').hidden : true}, {hidden: true});
  // Separate assessment: tips follow the spouse who saves more.
  $('reset').click();
  $('yearSelect').value='2025/26';fire($('yearSelect'),'change');
  doc.querySelector('#langSeg [data-v="en"]').click();
  doc.querySelector('#mSeg [data-v="married"]').click();
  put('inc_y','400000');put('inc_y_s','900000');
  doc.querySelector('.tg[data-on="tvc"]').click(); put('d_tvc','60000');
  check('Tips follow the spouse who saves more', 'UI', {tvcTip: /TVC/.test($('rAdv').textContent)}, {tvcTip: true});
  doc.querySelector('#langSeg [data-v="yue"]').click();
  // Something to check: the mobile bar says so.
  $('reset').click();
  put('inc_y','abc');
  check('Mobile bar flags items to check', 'UI', {warn: $('mbar').classList.contains('warn')}, {warn: true});
  $('reset').click();
}
// Round-4: wording, grouping and sums
{
  // Employer housing: blank period expenses are the annual expenses pro rata. 600,000 − 30,000 = 570,000 × 10% = 57,000.
  const r = compute('2025/26', st({inc_b: '600000', on_exp: true, d_exp: '30000', hb: {0: {type: 0.1}}}));
  check('Housing period expenses default to the annual figure pro rata', 'IRO s.9(2); hand computation', {rv: r.rv}, {rv: 57000});
  const r6 = compute('2025/26', st({inc_b: '600000', on_exp: true, d_exp: '30000', hb: {0: {type: 0.1, months: 6}}}));
  check('… and for six months: (300,000 − 15,000) × 10%', 'IRO s.9(2); hand computation', {rv: r6.rv}, {rv: 28500});
}
{
  const put=(id,v)=>{$(id).value=v;fire($(id),'input');};
  const blur=id=>fire($(id),'focusout');
  $('reset').click();
  // Start month only for couples
  doc.querySelector('#housingMore summary') && ($('housingMore').open = true);
  $('hb-0-type').value='0.1';fire($('hb-0-type'),'input');
  const single = !!$('hb-0-start');
  doc.querySelector('#mSeg [data-v="married"]').click();
  check('Housing start month asked only of couples', 'UI', {single, married: !!$('hb-0-start')}, {single: false, married: true});
  $('reset').click();
  // Marital-change note only once a change is chosen
  check('Marital-change note hidden with no change', 'UI', {hidden: $('marChangeHint').hidden}, {hidden: true});
  $('marChange').value='divorce';fire($('marChange'),'change');
  check('Marital-change note shown after a change', 'UI', {hidden: $('marChangeHint').hidden, mpaRow: $('partialMpaRow').hidden}, {hidden: false, mpaRow: false});
  $('reset').click();
  // Rare housing options live in one group that opens with its contents
  doc.querySelector('.tg[data-on="hli"]').click();
  check('Home loan: rare options grouped', 'UI', {grouped: ['shareMore','resMore','hliDirectMore'].every(id => $(id).parentElement.id === 'hliOther') && !!$('hliOther').querySelector('.step[data-k="h_ho"]'), folded: !$('hliOther').open}, {grouped: true, folded: true});
  $('reset').click();
  doc.querySelector('#mSeg [data-v="married"]').click();
  $('partMarriage').checked=true;fire($('partMarriage'),'change');
  $('d_kidlive').checked=true;fire($('d_kidlive'),'change');
  doc.querySelector('.tg[data-on="rent"]').click();
  put('d_rent','60000');
  check('Opening an inner panel opens its group', 'UI', {group: $('rentOther').open, reason: /同仔女住|child at home/.test($('rSub').textContent)}, {group: true, reason: true});
  $('reset').click();
  // Sums: full-width characters, unfinished "x", messages
  $('yearSelect').value='2026/27';fire($('yearSelect'),'change');
  put('inc_y','３５０００＊１３');blur('inc_y');
  check('Full-width sum from a Chinese keyboard', 'UI', {value: $('inc_y').value}, {value: '455,000'});
  put('inc_y','35000x');
  check('Typing "35000x" is not flagged', 'UI', {invalid: $('inc_y').getAttribute('aria-invalid')}, {invalid: 'false'});
  put('inc_y','100000-500000');blur('inc_y');
  const note = $('inc_y').closest('.money').querySelector('.field-error');
  check('A negative sum gets the sum message, not the size limit', 'UI', {flagged: $('inc_y').getAttribute('aria-invalid'), msg: !!note && /35000\*13/.test(note.textContent)}, {flagged: 'true', msg: true});
  put('inc_y','35000+(');
  // The red error clears; the unfinished sum holds the result (dimmed, no export) until it is finished.
  check('Retyping a sum clears the old error', 'UI', {invalid: $('inc_y').getAttribute('aria-invalid'), red: $('inc_y').closest('.money').classList.contains('bad'), held: doc.body.classList.contains('stale'), pdf: $('pdf').disabled}, {invalid: 'false', red: false, held: true, pdf: true});
  put('inc_y','35000+(1000)');
  check('Finishing the sum releases the result', 'UI', {held: doc.body.classList.contains('stale'), pdf: $('pdf').disabled}, {held: false, pdf: false});
  $('reset').click();
  // Separately taxed: tips say whose they are
  $('yearSelect').value='2025/26';fire($('yearSelect'),'change');
  doc.querySelector('#mSeg [data-v="married"]').click();
  put('inc_y','400000');put('inc_y_s','900000');
  check('Separate assessment tips name the person', 'UI', {named: /另一半：|你：/.test($('rAdv').textContent)}, {named: true});
  $('reset').click();
}
// Large household: independent enumeration, no calls to production tax or allocation helpers.
{
  const yr='2026/27',base=st({mar:'married',incMode:'y',d_mpf:18000,d_mpf_s:18000,a_kid:5,a_new:1,a_kidd:1,a_p60:4,a_p60l:2,a_p60d:1,a_p60ld:0,a_p55:2,a_p55l:1,a_sib:2,a_sibd:1,on_eld:true,el:[{a:90000,dd:false},{a:110000,dd:true},{a:65000,dd:false},{a:78000,dd:false},{a:100000,dd:true},{a:55000,dd:false}],on_tvc:true,d_tvc:60000,d_tvc_s:40000,on_edu:true,d_edu:40000,d_edu_s:20000,on_vhis:true,vh:Array.from({length:7},()=>({a:8000,s:8000})),on_rent:true,leaseMode:'actual',rentActual:100000,rentFixed:true,rentActualSelf:50000});
  const units=[110000,110000,130000,55000,55000,27500,112500,37500,915000];
  let amounts=new Set([0]);for(const u of units)amounts=new Set([...amounts,...[...amounts].map(a=>a+u)]);
  const F=units.reduce((a,b)=>a+b,0),care=base.el.map(e=>({a:Math.min(e.a,110000),d:e.dd?75000:0})),ec=care.reduce((t,e)=>t+e.a,0),ed=150000;
  const allocations=[];
  for(let m=0;m<64;m++){let a=0,d=0;care.forEach((e,i)=>{if(m>>i&1){a+=e.a;d+=e.d;}});for(const v of amounts)allocations.push({a,d,v});}
  const tax=(i,a)=>{i=Math.max(0,i);let n=Math.max(0,i-a),p=0;for(const q of [.02,.06,.10,.14]){const k=Math.min(n,50000);n-=k;p+=k*q;}return Math.floor(Math.min(p+n*.17,.15*Math.min(i,5000000)+.16*Math.max(0,i-5000000))+1e-6);};
  let failures=0,example;
  for(let k=0;k<50;k++){const y=700000+k*37000,sp=650000+(k*173)%1800*1000;let expected=tax(y+sp-224000-184000-ec,290000+F+ed);for(const {a,d,v} of allocations)expected=Math.min(expected,tax(y-224000-a,145000+d+v)+tax(sp-184000-ec+a,145000+ed-d+F-v));const result=compute(yr,{...base,inc_y:y,inc_y_s:sp});if(result.tax!==expected||result.approx)failures++;if(y===1625000)example=result.tax;}
  check('50 large households: exhaustive independent legal allocation comparison','Independent 12,800 discrete combinations per case',{failures,example},{failures:0,example:2090});
  const overlap=compute(yr,{...base,a_p60:6,a_p60l:0,a_p60d:0,a_p60ld:0,el:base.el.map(e=>({...e,dd:false,overlap:1})),inc_y:1400000,inc_y_s:1500000});
  check('Six overlapping care claims with deductions at least equal to allowances','Dominance reduction',{tax:overlap.tax,limited:!!overlap.careLimit,approx:overlap.approx},{tax:58605,limited:false,approx:false});
}
{
  $('reset').click();
  const select=$('yearSelect'), years=[...select.options].map(o=>o.value);
  check('One assessment-year selector, newest first','UI',{years:years.join(','),selected:select.value,old:!!$('historicalYear')},{years:'2026/27,2025/26,2024/25,2023/24,2022/23,2021/22,2020/21',selected:'2026/27',old:false});
  select.value='2022/23';fire(select,'change');
  for(const lg of ['yue','hans','en'])doc.querySelector('#langSeg [data-v="'+lg+'"]').click();
  check('Language switches preserve historical year and selector options','UI',{selected:select.value,year:w.hkSheet.sheet().year,count:select.options.length},{selected:'2022/23',year:'2022/23',count:7});
  $('reset').click();
}
// Input-state review: drafts survive re-rendering, strict numbers, exact input display, bounded sums.
{
  const put=(el,v)=>{el.value=v;fire(el,'input');};
  const lang=v=>doc.querySelector('#langSeg [data-v="'+v+'"]').click();
  $('reset').click();
  $('yearSelect').value='2025/26';fire($('yearSelect'),'change');
  doc.querySelector('.tg[data-on="vhis"]').click();
  const vh=()=>doc.querySelector('#vhList input[data-i="0"][data-w="a"]');
  put(vh(),'5000');put(vh(),'abc');
  lang('hans');
  check('A bad list entry survives a language switch','UI',{value:vh().value,invalid:vh().getAttribute('aria-invalid'),pdf:$('pdf').disabled},{value:'abc',invalid:'true',pdf:true});
  lang('yue');
  doc.querySelector('#mSeg [data-v="married"]').click();doc.querySelector('#mSeg [data-v="single"]').click();
  check('…and a marital switch','UI',{value:vh().value,pdf:$('pdf').disabled},{value:'abc',pdf:true});
  doc.querySelector('.tg[data-on="eld"]').click();
  const el0=()=>doc.querySelector('#elList input[data-i="0"][data-w="a"]');
  put(el0(),'30000');lang('hans');lang('yue');
  check('A draft in one list never lands in another list with the same row and field','UI',{vh:vh().value,el:el0().value,elBad:el0().getAttribute('aria-invalid')==='true'},{vh:'abc',el:'30,000',elBad:false});
  doc.querySelector('.tg[data-on="eld"]').click();
  $('vhAdd').click();
  check('Adding a row keeps the draft','UI',{value:vh().value},{value:'abc'});
  doc.querySelector('#vhList [data-del="0"]').click();
  check('Deleting the row drops its error','UI',{pdf:$('pdf').disabled,bad:!!doc.querySelector('#vhList [aria-invalid="true"]'),moved:vh().value},{pdf:false,bad:false,moved:''});
  $('reset').click();
  const inc=$('inc_b')||$('inc_y');
  for(const [v,ok] of [['1 2',false],['1,,2',false],['$',false],['12,34',true],['39,00',true],['100,',true],['HK$',false],['1,234',true],['HK$ 1,234.5',true],['$1234',true],['.5',true],['',true],['12345',true]]){
    put(inc,v);
    check('Number format '+JSON.stringify(v),'UI',{invalid:inc.getAttribute('aria-invalid')},{invalid:String(!ok)});
  }
  $('reset').click();
  put($('inc_y'),'240000');
  doc.querySelector('.tg[data-on="edu"]').click();
  put($('d_edu'),'0.49');fire($('d_edu'),'focusout');lang('en');lang('yue');
  let differs=false;for(let y=240000;y<240100&&!differs;y++)differs=compute('2026/27',st({incMode:'y',inc_y:y,on_edu:true,d_edu:'0.49'})).tax!==compute('2026/27',st({incMode:'y',inc_y:y,on_edu:true,d_edu:'0'})).tax;
  check('A cents amount is shown as entered','UI',{shown:$('d_edu').value},{shown:'0.49'});
  check('…because it is the amount used','engine',{differs},{differs:true});
  $('reset').click();
  const deep='('.repeat(5000)+'1'+')'.repeat(5000);
  put($('inc_y'),deep);fire($('inc_y'),'focusout');
  check('Deeply nested sum is rejected without a crash','UI',{invalid:$('inc_y').getAttribute('aria-invalid'),errors:pageErrors.length},{invalid:'true',errors:0});
  put($('inc_y'),'('.repeat(20)+'1000'+')'.repeat(20));fire($('inc_y'),'focusout');
  check('20 levels of brackets still work','UI',{value:$('inc_y').value},{value:'1,000'});
  put($('inc_y'),'1+'.repeat(150)+'1');fire($('inc_y'),'focusout');
  check('Sums over 200 characters are rejected','UI',{invalid:$('inc_y').getAttribute('aria-invalid')},{invalid:'true'});
  $('reset').click();
}
// Parents and grandparents tip: shown with its conditions only while nothing is entered for them.
{
  const put=(id,v)=>{$(id).value=v;fire($(id),'input');};
  $('reset').click();
  $('yearSelect').value='2026/27';fire($('yearSelect'),'change');
  put('inc_y','400000');
  const adv=()=>$('rAdv').textContent;
  check('Elderly tip: saving and its conditions, in plain words','UI',{one:/少交 8,810 元稅/.test(adv()),all:/符合全年同住條件，就約慳 15,590/.test(adv()),hk:/平時住喺香港（長住內地或者外國就唔計）/.test(adv()),six:/連續住滿 6 個月，而佢冇負擔足額住宿生活費/.test(adv()),money:/最少 12,000 元家用（平均每月 1,000）/.test(adv()),age:/60 歲或以上/.test(adv().split('申索條件同免稅額')[0])&&/55–59 歲就係一半（27,500 元）/.test(adv().split('申索條件同免稅額')[0]),once:/每位長者只可以一個人報/.test(adv()),care:/最多扣 110,000/.test(adv())},{one:true,all:true,hk:true,six:true,money:true,age:true,once:true,care:true});
  const tax=y=>{let n=Math.max(0,y),p=0;for(const q of [.02,.06,.10,.14]){const k=Math.min(n,50000);n-=k;p+=k*q;}return p+n*.17;};
  check('…saving is the allowance at the marginal rate','independent',{one:tax(400000-18000-145000)-tax(400000-18000-145000-55000),all:tax(237000)-tax(237000-110000)},{one:8810,all:15590});
  const yr=$('yearSelect');yr.value='2025/26';fire(yr,'change');
  check('Elderly tip uses the year shown (2025/26: 50,000, care cap 100,000)','UI',{amt:/申索 50,000 元免稅額/.test(adv()),cap:/最多扣 100,000/.test(adv())},{amt:true,cap:true});
  yr.value='2026/27';fire(yr,'change');
  const st0=w.hkTax.compute('2026/27',st({incMode:'y',inc_y:400000,on_fp:true,a_p60:1}));
  check('Engine: one parent 60+ in 2026/27 (no MPF in the test base)','engine',{tax:st0.tax},{tax:tax(400000-145000-55000)});
  doc.querySelector('.tg[data-on="fp"]').click();
  check('Opening the parents section alone keeps the tip','UI',{shown:/供養一位合資格嘅 60 歲或以上長者/.test(adv())},{shown:true});
  doc.querySelector('.step[data-k="a_p60"] button:last-of-type').click();
  check('No elderly tip once a parent is entered','UI',{shown:/供養一位合資格嘅 60 歲或以上長者/.test(adv()),a_p60:doc.querySelector('.step[data-k="a_p60"]').textContent.includes('1')},{shown:false,a_p60:true});
  doc.querySelector('.tg[data-on="fp"]').click();
  check('Turning the section off again brings the tip back','UI',{shown:/供養一位合資格嘅 60 歲或以上長者/.test(adv())},{shown:true});
  doc.querySelector('.tg[data-on="eld"]').click();
  check('No elderly tip once care-home fees are being claimed','UI',{shown:/供養一位合資格嘅 60 歲或以上長者/.test(adv())},{shown:false});
  doc.querySelector('.tg[data-on="eld"]').click();
  doc.querySelector('#langSeg [data-v="en"]').click();
  check('Elderly tip in English','UI',{en:/Disability Allowance counts as 60\+/.test(adv())&&/HK\$12,000/.test(adv())},{en:true});
  doc.querySelector('#langSeg [data-v="hans"]').click();
  check('Elderly tip in Simplified Chinese','UI',{hans:/12,000 元生活费/.test(adv())},{hans:true});
  doc.querySelector('#langSeg [data-v="yue"]').click();
  $('reset').click();
  put('inc_y','100000');
  check('No elderly tip when no tax is payable','UI',{shown:/供養一位合資格嘅 60 歲或以上長者/.test(adv())},{shown:false});
  $('reset').click();
}
// Data date: shown on the page and in exports; copies outside the live site say they do not update.
{
  $('reset').click();
  const asOf=$('asOf').textContent, m=/(\d{4}) 年 (\d{1,2}) 月 (\d{1,2}) 日/.exec(asOf);
  check('Data date shown at the top','UI',{shown:!!m},{shown:true});
  const when=m?new Date(Date.UTC(+m[1],+m[2]-1,+m[3])):null; // compared with the date in Hong Kong
  check('Data date is a real date, not in the future','UI',{ok:!!when&&when.getTime()<=Date.now()+8*3600e3&&when.getUTCDate()===+m[3]},{ok:true});
  check('Data date is the last export note','UI',{last:w.hkSheet.sheet().notes.at(-1)},{last:asOf});
  check('Test copy says it does not update','UI',{hidden:$('offlineNote').hidden,text:/唔會自動更新/.test($('offlineNote').textContent)&&/hksalarytax\.pages\.dev/.test($('offlineNote').textContent)},{hidden:false,text:true});
  doc.querySelector('#langSeg [data-v="en"]').click();
  check('Data date and offline note in English','UI',{date:/^Tax rates and allowances checked up to \d{1,2} [A-Z][a-z]+ \d{4}$/.test($('asOf').textContent),off:/does not update itself/.test($('offlineNote').textContent)},{date:true,off:true});
  doc.querySelector('#langSeg [data-v="hans"]').click();
  check('Data date in Simplified Chinese','UI',{date:/^税率及免税额资料更新至/.test($('asOf').textContent)},{date:true});
  doc.querySelector('#langSeg [data-v="yue"]').click();
  const live=new JSDOM(html,{url:'https://hksalarytax.pages.dev/?lang=yue',runScripts:'dangerously',pretendToBeVisual:true});
  check('Live site has no offline note','UI',{hidden:live.window.document.getElementById('offlineNote').hidden,date:live.window.document.getElementById('asOf').textContent},{hidden:true,date:asOf});
  live.window.close();
}
// Rent: no calculation-method menu; one tenancy by default, more added as needed, a confirmed amount under special cases.
{
  const put=(el,v)=>{el.value=v;fire(el,'input');};
  const v=(i,k)=>doc.querySelector('[data-lease="'+i+'"][data-field="'+k+'"]');
  $('reset').click();
  $('yearSelect').value='2026/27';fire($('yearSelect'),'change');
  doc.querySelector('.tg[data-on="rent"]').click();
  check('Rent: no calculation-method menu; months and tenants on the first level','UI',{menu:!!$('leaseMode'),months:!$('rMore').closest('details.more'),tenants:!doc.querySelector('.step[data-k="h_ro"]').closest('details.more'),manual:$('rentManual').closest('details')?.id},{menu:false,months:true,tenants:true,manual:'rentOther'});
  put($('d_rent'),'96000');put($('h_m'),'6');
  const one=w.hkSheet.sheet().left.map(o=>o.a).join('|');
  $('leaseAdd').click();put(v(1,'n'),'6');put(v(1,'rent'),'60000');
  check('Two tenancies of 6 months: each capped at half, then added','UI',{allowed:w.hkSheet.sheet().left.some(o=>o.a==='(100,000)'),who:!!v(0,'who')},{allowed:true,who:false});
  doc.querySelector('#leaseList [data-lease-del="1"]').click();
  check('Removing back to one tenancy returns it to the fields above','UI',{list:$('leaseFields').hidden,rent:$('d_rent').value,months:$('h_m').value,same:w.hkSheet.sheet().left.map(o=>o.a).join('|')===one},{list:true,rent:'96,000',months:'6',same:true});
  $('leaseAdd').click();put(v(1,'n'),'6');put(v(1,'rent'),'60000');
  $('rentManual').checked=true;fire($('rentManual'),'change');
  check('A confirmed amount replaces the tenancies','UI',{list:$('leaseFields').hidden,add:$('leaseAddRow').hidden,field:$('rentActualRow').hidden},{list:true,add:true,field:false});
  $('rentManual').checked=false;fire($('rentManual'),'change');
  check('Unticking brings the two tenancies back','UI',{rows:doc.querySelectorAll('#leaseList [data-lease-del]').length,list:$('leaseFields').hidden},{rows:2,list:false});
  $('reset').click();
  doc.querySelector('#mSeg [data-v="married"]').click();
  doc.querySelector('.tg[data-on="rent"]').click();
  doc.querySelector('#rWhoSeg [data-v="b"]').click();
  $('leaseAdd').click();
  check('Married: each tenancy asks who signed, starting from the answer above','UI',{who:v(0,'who')?.value,who2:v(1,'who')?.value},{who:'b',who2:'b'});
  $('reset').click();
}
// One tenancy in the fields above and the same tenancy as a one-row list give the same result, so "+ Add another
// tenancy" and removing back to one never change the figures.
{
  let seed=20261210;const rnd=n=>{seed=(seed*1103515245+12345)%2147483648;return seed%n;};
  let diffs=0,checked=0,example='';
  for(let k=0;k<600;k++){
    const mar=rnd(2)?'married':'single',who=['a','s','b'][rnd(3)],h_ro=rnd(4),h_m=1+rnd(12),d_rent=rnd(30)*6000,yr=rnd(2)?'2026/27':'2025/26';
    const s0=st({mar,incMode:'y',inc_y:150000+rnd(40)*25000,inc_y_s:mar==='married'?rnd(30)*30000:0,on_rent:true,h_rwho:who,h_ro,h_m:String(h_m),d_rent:String(d_rent),d_kidlive:!!rnd(2),kidElection:['both','self','spouse'][rnd(3)]});
    const a=compute(yr,s0),b=compute(yr,{...s0,leaseMode:'segments',leases:[{n:String(h_m),rent:String(d_rent),others:String(h_ro),who:mar==='married'?who:'a'}]});
    checked++;
    if(a.tax!==b.tax||Math.abs((a.home?.rent?.hh||0)-(b.home?.rent?.hh||0))>1e-6||!!b.home?.rent?.needsConfirmation){diffs++;if(!example)example=JSON.stringify({mar,who,h_ro,h_m,d_rent,yr,a:a.tax,b:b.tax});}
  }
  check('600 random single tenancies: fields above = one-row tenancy list','Equivalence (UI change only)',{checked,diffs,example},{checked:600,diffs:0,example:''});
}
// Review round 5
{
  const put=(el,v)=>{el.value=v;fire(el,'input');};
  $('reset').click();
  $('yearSelect').value='2026/27';fire($('yearSelect'),'change');
  doc.querySelector('.tg[data-on="edu"]').click();
  put($('d_edu'),'39,00');
  check('Editing a formatted figure ("39,00") is not flagged while typing','UI',{invalid:$('d_edu').getAttribute('aria-invalid'),pdf:$('pdf').disabled},{invalid:'false',pdf:false});
  fire($('d_edu'),'focusout');
  check('…and leaving the field shows the figure used','UI',{shown:$('d_edu').value},{shown:'3,900'});
  doc.querySelector('.tg[data-on="vhis"]').click();
  const vh0=doc.querySelector('#vhList input[data-i="0"][data-w="a"]');put(vh0,'1234,5');fire(vh0,'focusout');
  check('List figures are tidied on leaving too','UI',{shown:vh0.value},{shown:'12,345'});
  $('reset').click();
  check('Home-loan co-owner hint is its own text','UI',{ho:doc.querySelector('[data-t="h_hoOth"]')?.textContent,ro:doc.querySelector('[data-t="h_oth"]').textContent.includes('租約')},{ho:'唔計你同另一半；冇就 0',ro:true});
  for(const lg of ['hans','en']){doc.querySelector('#langSeg [data-v="'+lg+'"]').click();check('Co-owner hint ('+lg+') mentions no tenancy','UI',{rent:/租约|agreement/.test(doc.querySelector('[data-t="h_hoOth"]').textContent)},{rent:false});}
  doc.querySelector('#langSeg [data-v="yue"]').click();
  $('yearSelect').value='2025/26';fire($('yearSelect'),'change');
  put($('inc_y'),'220000');
  check('2025/26: no elderly saving promised when the reduction already takes tax to 0','UI',{tax:$('rBig').textContent.replace(/\s/g,''),tip:/供養一位合資格嘅 60 歲或以上長者/.test($('rAdv').textContent)},{tax:'HK$0',tip:false});
  put($('inc_y'),'240000');
  const payable=+$('rBig').textContent.replace(/[^\d]/g,''),m=/符合全年同住條件，就約慳 ([\d,]+)/.exec($('rAdv').textContent);
  check('2025/26: elderly saving never exceeds the tax payable','UI',{payable,within:!!m&&+m[1].replace(/,/g,'')<=payable},{payable:760,within:true});
  check('Elderly conditions fold under "申索條件同免稅額"','UI',{folded:!!$('rAdv').querySelector('details.advMore')&&!$('rAdv').querySelector('details.advMore').open},{folded:true});
  $('reset').click();
  put($('inc_y'),'10000000000000*2');fire($('inc_y'),'focusout');
  check('A sum over one trillion says so','UI',{msg:$('inc_y').closest('.money').querySelector('.field-error')?.textContent},{msg:'請填一萬億或以下嘅數字。'});
  $('reset').click();
}
// Separate assessment, VHIS: one household pool, so the tip names no one and the room left is the couple's.
{
  const vc=r=>[...(r.D||[]),...(r.spD||[])].filter(d=>d.k==='vhis').reduce((t,d)=>t+d.a,0);
  const s0=st({mar:'married',incMode:'y',inc_y:900000,inc_y_s:150000,on_vhis:true,vh:[{a:'0',s:'10000'}]});
  const now=compute('2026/27',s0),full=compute('2026/27',{...s0,vh:[{a:'8000',s:'10000'}]});
  check('VHIS pool: wife paid 10,000, room left is 6,000 for the couple','engine',{now:vc(now),room:vc(full)-vc(now)},{now:10000,room:6000});
  $('reset').click();
  doc.querySelector('#mSeg [data-v="married"]').click();
  const put=(id,v)=>{$(id).value=v;fire($(id),'input');};
  put('inc_y','900000');put('inc_y_s','150000');
  doc.querySelector('.tg[data-on="vhis"]').click();
  const sp=doc.querySelector('#vhList input[data-i="0"][data-w="s"]');sp.value='10000';fire(sp,'input');
  // TVC already full and a home loan ticked, so the VHIS tip is among the top two.
  doc.querySelector('.tg[data-on="tvc"]').click();put('d_tvc','60000');put('d_tvc_s','60000');doc.querySelector('.tg[data-on="hli"]').click();
  const tip=[...$('rAdv').querySelectorAll('li')].map(li=>li.textContent).find(t=>/VHIS/.test(t))||'';
  check('VHIS tip: room left 6,000, no "you" label','UI',{room:/餘下 6,000/.test(tip),named:/^(你|另一半)：/.test(tip)},{room:true,named:false});
  $('reset').click();
}
// Review round 6: earlier rows keep their drafts when a later row is removed; confirmed amounts keep separators;
// the VHIS tip quotes only premiums that actually save tax.
{
  const put=(el,v)=>{el.value=v;fire(el,'input');};
  $('reset').click();
  doc.querySelector('.tg[data-on="vhis"]').click();$('vhAdd').click();
  const r0=()=>doc.querySelector('#vhList input[data-i="0"][data-w="a"]');
  put(r0(),'abc');doc.querySelector('#vhList [data-del="1"]').click();
  check('Removing row 2 keeps row 1\'s uncorrected entry','UI',{value:r0().value,invalid:r0().getAttribute('aria-invalid'),pdf:$('pdf').disabled},{value:'abc',invalid:'true',pdf:true});
  $('reset').click();
  doc.querySelector('.tg[data-on="rent"]').click();put($('d_rent'),'60000');$('leaseAdd').click();$('leaseAdd').click();
  const lv=(i,k)=>doc.querySelector('#leaseList input[data-lease="'+i+'"][data-field="'+k+'"]');
  put(lv(0,'rent'),'abc');doc.querySelector('#leaseList [data-lease-del="2"]').click();
  check('Removing tenancy 3 keeps tenancy 1\'s uncorrected entry','UI',{value:lv(0,'rent').value,invalid:lv(0,'rent').getAttribute('aria-invalid')},{value:'abc',invalid:'true'});
  doc.querySelector('#leaseList [data-lease-del="1"]').click();
  check('Folding back to one tenancy carries its uncorrected entry to the field above','UI',{value:$('d_rent').value,invalid:$('d_rent').getAttribute('aria-invalid'),list:$('leaseFields').hidden},{value:'abc',invalid:'true',list:true});
  $('reset').click();
  doc.querySelector('.tg[data-on="rent"]').click();$('rentManual').checked=true;fire($('rentManual'),'change');
  put($('rentActual'),'100000');fire($('rentActual'),'focusout');
  doc.querySelector('.tg[data-on="edu"]').click();
  check('A confirmed amount keeps its separators after other changes','UI',{shown:$('rentActual').value},{shown:'100,000'});
  $('reset').click();
  // 2,800,000 at the standard rate, spouse 200,000: filling both sides claims 16,000 but saves no more than filling one.
  doc.querySelector('#mSeg [data-v="married"]').click();
  put($('inc_y'),'2700000');put($('inc_y_s'),'200000');
  doc.querySelector('.tg[data-on="tvc"]').click();put($('d_tvc'),'60000');put($('d_tvc_s'),'60000');doc.querySelector('.tg[data-on="hli"]').click();
  const tip=[...$('rAdv').querySelectorAll('li')].map(li=>li.textContent).find(t=>/VHIS/.test(t))||'';
  check('VHIS tip quotes only premium that saves tax: 8,000 and 1,200, not 16,000','UI',{way:compute('2026/27',st({mar:'married',incMode:'y',inc_y:2700000,inc_y_s:200000,on_tvc:true,d_tvc:60000,d_tvc_s:60000})).way,room:/餘下 8,000 元扣除額/.test(tip),save:/少交 1,200 元/.test(tip),couple:/兩個人合計/.test(tip)},{way:'sep',room:true,save:true,couple:false});
  $('reset').click();
}
// Married, only one spouse earns: the VHIS tip quotes one person's room and says nothing about the two of you.
{
  const put=(id,v)=>{$(id).value=v;fire($(id),'input');};
  $('reset').click();
  doc.querySelector('#mSeg [data-v="married"]').click();
  put('inc_y','900000');put('inc_y_s','0');
  doc.querySelector('.tg[data-on="tvc"]').click();put('d_tvc','60000');doc.querySelector('.tg[data-on="hli"]').click();
  const tip=[...$('rAdv').querySelectorAll('li')].map(li=>li.textContent).find(t=>/VHIS/.test(t))||'';
  check('One earner: VHIS tip has no couple wording','UI',{shown:!!tip,couple:/兩個人合計|16,000/.test(tip)},{shown:true,couple:false});
  $('reset').click();
}
{const csp=doc.querySelector('meta[http-equiv="Content-Security-Policy"]').content;
 const crypto=require('crypto'),body=/<script>([\s\S]*?)<\/script>/.exec(html)[1],want="'sha256-"+crypto.createHash('sha256').update(body,'utf8').digest('base64')+"'";
 check('CSP: only the page\'s own script may run (hash, no unsafe-inline)','HTML',{hash:csp.includes('script-src '+want),inline:/script-src[^;]*unsafe-inline/.test(csp)},{hash:true,inline:false});}
// Link previews: the share image is fetched by the sharing app, not the page, so it needs no change to img-src.
{const meta=n=>(doc.querySelector('meta[property="'+n+'"],meta[name="'+n+'"]')||{}).content;
 const img=meta('og:image')||'',local=path.join(path.dirname(file),img.replace(/^https:\/\/hksalarytax\.pages\.dev\//,''));
 const png=fs.existsSync(local)?fs.readFileSync(local):Buffer.alloc(0),size=png.length>24?[png.readUInt32BE(16),png.readUInt32BE(20)]:[];
 check('Share preview: absolute image on the site, 1200×630 PNG under 300 KB, large card','HTML',
  {url:/^https:\/\/hksalarytax\.pages\.dev\/[\w-]+\.png$/.test(img),png:png.slice(1,4).toString()==='PNG',size:size.join('x'),small:png.length<300000,
   w:meta('og:image:width'),h:meta('og:image:height'),card:meta('twitter:card')},
  {url:true,png:true,size:'1200x630',small:true,w:'1200',h:'630',card:'summary_large_image'});}
// iPhone home screen: an opaque 180×180 PNG on the same site (iOS fills transparent parts with black) and a short name.
{const head=html.slice(0,html.indexOf('</head>')),local=path.join(path.dirname(file),'apple-touch-icon.png');
 const png=fs.existsSync(local)?fs.readFileSync(local):Buffer.alloc(0);
 check('Home-screen icon: same-site 180×180 opaque PNG under 20 KB, short name','HTML',
  {link:head.includes('<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">'),
   name:(doc.querySelector('meta[name="apple-mobile-web-app-title"]')||{}).content,
   png:png.slice(1,4).toString()==='PNG',size:png.length>25?[png.readUInt32BE(16),png.readUInt32BE(20)].join('x'):'',
   opaque:png.length>25&&[0,2,3].includes(png[25])&&!png.includes(Buffer.from('tRNS')),small:png.length<20000},
  {link:true,name:'薪俸稅計算',png:true,size:'180x180',opaque:true,small:true});}
// Android home screen: a same-site manifest with the short name and opaque 192 and 512 PNG icons. No service worker.
// The link is added by the script on the site only; a file opened from disk (as here) has none, so Safari logs no error.
{const head=html.slice(0,html.indexOf('</head>')),dir=path.dirname(file),read=f=>fs.existsSync(path.join(dir,f))?fs.readFileSync(path.join(dir,f)):Buffer.alloc(0);
 let man={};try{man=JSON.parse(read('manifest.webmanifest').toString('utf8'))}catch(e){}
 const png=f=>{const b=read(f.replace(/^\//,''));return b.slice(1,4).toString()==='PNG'&&[0,2,3].includes(b[25])&&!b.includes(Buffer.from('tRNS'))?[b.readUInt32BE(16),b.readUInt32BE(20)].join('x'):'bad'};
 check('Manifest: linked on the site only, short name, opaque 192 and 512 PNG icons, no service worker','HTML',
  {link:html.includes("if(location.hostname===ONLINE_HOST){const m=document.createElement('link');m.rel='manifest';m.href='/manifest.webmanifest';"),
   offline:doc.querySelectorAll('link[rel="manifest"]').length,static:/<link rel="manifest"/.test(head),name:man.name,short:man.short_name,start:man.start_url,display:man.display,over:(man.display_override||[]).join(),
   icons:(man.icons||[]).map(i=>i.src+' '+i.sizes+' '+png(i.src)+' '+i.purpose).join('; '),sw:/serviceWorker/.test(html)},
  {link:true,offline:0,static:false,name:'薪俸稅計算',short:'薪俸稅計算',start:'/',display:'browser',over:'minimal-ui',
   icons:'/icon-192.png 192x192 192x192 any; /icon-512.png 512x512 512x512 any; /icon-512.png 512x512 512x512 maskable',sw:false});}
// "Add to desktop": opens the browser's own prompt where there is one, and otherwise shows that browser's steps.
{
  const UA={
    ios:'Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.0 Mobile/15E148 Safari/604.1',
    mac:'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.0 Safari/605.1.15',
    app:'Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 MicroMessenger/8.0.60',
    android:'Mozilla/5.0 (Android 16; Mobile; rv:140.0) Gecko/140.0 Firefox/140.0',
    chromium:'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36',
    other:'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:140.0) Gecko/20100101 Firefox/140.0'};
  const open=(ua,o={})=>{const p=new JSDOM(html,{url:o.url||'https://calculator.test/?lang='+(o.lang||'yue'),runScripts:'dangerously',pretendToBeVisual:true,beforeParse:w=>{
      Object.defineProperty(w.navigator,'userAgent',{value:ua});Object.defineProperty(w.navigator,'maxTouchPoints',{value:o.touch||0});
      if(o.standalone)Object.defineProperty(w.navigator,'standalone',{value:true});
      if(o.mode)w.matchMedia=q=>({matches:q.includes('display-mode: '+o.mode),addEventListener(){},addListener(){}});}});
    const d=p.window.document;return{p,b:d.getElementById('addToDesktop'),s:d.getElementById('shareStatus'),w:p.window};};
  const want={ios:/加至主畫面/,mac:/加至 Dock/,app:/App 入面加唔到/,android:/加到主畫面/,chromium:/「安裝」/,other:/呢個瀏覽器加唔到/};
  for(const k in UA){
    const {p,b,s}=open(UA[k]),quiet=s.textContent==='';b.click();const shown=want[k].test(s.textContent);b.click();
    check('Add to desktop, '+k+': steps on a press, gone on the next','Page startup',{label:b.textContent,visible:!b.hidden,quiet,shown,after:s.textContent},{label:'加到桌面',visible:true,quiet:true,shown:true,after:''});p.window.close();
  }
  {const {p,b,s}=open(UA.mac,{touch:5});b.click();check('Add to desktop: an iPad that reports itself as a Mac gets the iPad steps','Page startup',{ok:want.ios.test(s.textContent)},{ok:true});p.window.close();}
  for(const [lang,label,re] of [['hans','添加到桌面',/添加到主屏幕/],['en','Add to home screen',/Add to Home Screen/]]){const {p,b,s}=open(UA.ios,{lang});b.click();
    check('Add to desktop: '+lang,'Page startup',{label:b.textContent,steps:re.test(s.textContent)},{label,steps:true});p.window.close();}
  {const {p,b,s,w:pw}=open(UA.chromium);let n=0;const e=new pw.Event('beforeinstallprompt',{cancelable:true});e.prompt=()=>{n++;return Promise.resolve({outcome:'dismissed'})};
    pw.dispatchEvent(e);b.click();const first=n,text=s.textContent;b.click();
    check('Add to desktop: the browser prompt opens once, then the steps','Page startup',{first,text,total:n,steps:want.chromium.test(s.textContent)},{first:1,text:'',total:1,steps:true});
    pw.dispatchEvent(new pw.Event('appinstalled'));check('Add to desktop: hidden once added','Page startup',{hidden:b.hidden,text:s.textContent},{hidden:true,text:''});p.window.close();}
  for(const [name,o] of [['from an iPhone icon',{standalone:true}],['from a desktop icon',{mode:'minimal-ui'}],['from a saved file',{url:'file:///HK-Salaries-Tax-Calculator.html'}]]){const {p,b}=open(UA.chromium,o);
    check('Add to desktop: not shown when opened '+name,'Page startup',{hidden:b.hidden},{hidden:true});p.window.close();}
}
// Safari cancels a click when the text node under the pointer is replaced between press and release; leaving a
// field re-renders in that gap. A re-render with nothing changed must keep the same nodes (button labels, step
// headers, bottom bar, advice and comparison panels).
{
  $('reset').click();
  $('d_mpf').value='9000';fire($('d_mpf'),'input');
  const ids=['mpfChip','sn2','st2','sn3','st3','mBig','mLab','rAdv','rCmp','rCash'],before=ids.map(id=>$(id).firstChild);
  fire($('d_mpf'),'change');fire($('d_mpf'),'focusout');
  const kept={};ids.forEach((id,k)=>kept[id]=$(id).firstChild===before[k]);
  check('Leaving a field keeps unchanged text as the same nodes (Safari click)','UI',kept,Object.fromEntries(ids.map(id=>[id,true])));
  $('mpfChip').click();
  check('MPF: back to estimate after typing','UI',{auto:$('mpfChip').disabled},{auto:true});
  $('reset').click();
}
// With JavaScript off the form still shows but nothing is calculated, so a <noscript> notice says why, in all three languages.
{const ns=(/<noscript>(<div class="notice">[\s\S]*?)<\/noscript>/.exec(html)||['',''])[1];
 check('No JavaScript: a notice in Cantonese, Simplified Chinese and English','HTML',
  {yue:/開啟 JavaScript/.test(ns),hans:/启用 JavaScript/.test(ns),en:/JavaScript is needed/.test(ns),script:/<script/i.test(ns)},
  {yue:true,hans:true,en:true,script:false});}
// The markup is Cantonese and the script switches language, so the page stays hidden until the script marks it
// ready (no flash of Chinese before English); without JavaScript, or if the script never finishes, it still shows.
{const head=html.slice(0,html.indexOf('</head>'));
 check('No flash of the markup language before the script sets it','HTML / startup',
  {ready:doc.documentElement.classList.contains('ready'),hidden:/html:not\(\.ready\) body\{visibility:hidden;animation:reveal 0s 3s forwards!important\}/.test(head),
   noscript:/<noscript><style>html:not\(\.ready\) body\{visibility:visible;animation:none!important\}<\/style><\/noscript>/.test(head),
   title:/<title>香港薪俸稅傻瓜式計算器 · Hong Kong Salaries Tax Calculator<\/title>/.test(head)},
  {ready:true,hidden:true,noscript:true,title:true});}
check('CSP: images from this site and data: only (downloads use links, not images)','HTML',{img:/img-src 'self' data:;/.test(doc.querySelector('meta[http-equiv="Content-Security-Policy"]').content),blob:/blob:/.test(doc.querySelector('meta[http-equiv="Content-Security-Policy"]').content)},{img:true,blob:false});
// A marital change this year: next-year tips are withheld, but the panel says why and keeps this year's elderly tip.
{
  const put=(id,v)=>{$(id).value=v;fire($(id),'input');};
  $('reset').click();
  $('yearSelect').value='2025/26';fire($('yearSelect'),'change');
  put('inc_y','900000');
  $('marChange').value='marry';fire($('marChange'),'change');
  $('partialMpa').checked=true;fire($('partialMpa'),'change');
  const adv=$('rAdv').textContent;
  check('Marital change: tips panel explains instead of disappearing','UI',{shown:!$('rAdv').closest('.adv').hidden,why:/婚姻狀況有變/.test(adv),elder:/供養一位合資格嘅 60 歲或以上長者/.test(adv),tvc:/TVC\) 60,000/.test(adv)},{shown:true,why:true,elder:true,tvc:false});
  $('reset').click();
}
// Provisional tax holdover hint (IRD FAQ hpt.htm, 90% test on net chargeable income), from the user's own forecast.
{
  const put=(id,v)=>{$(id).value=v;fire($(id),'input');};
  const ho=(married,now,nxt)=>{
    $('reset').click();$('yearSelect').value='2025/26';fire($('yearSelect'),'change');
    if(married){doc.querySelector('#mSeg [data-v="married"]').click();put('inc_y_s','0');}
    put('inc_y',now);$('forecastEdit').click();put('inc_y',nxt);$('forecastBack').click();
    return [...$('rAdv').querySelectorAll('li')].map(li=>li.textContent).find(t=>/緩繳暫繳稅/.test(t))||'';
  };
  check('Holdover: IRD single example (650k to 620k) does not qualify','IRD FAQ hpt.htm',{tip:!!ho(false,'650000','620000')},{tip:false});
  const t1=ho(false,'650000','580000');
  check('Holdover: 650k to 580k qualifies (417,000 vs 500,000, 17% lower)','IRD FAQ hpt.htm',{tip:/417,000/.test(t1)&&/500,000/.test(t1)&&/17%/.test(t1),link:/hpt\.htm/.test($('rAdv').innerHTML)},{tip:true,link:true});
  check('Holdover: hint gives the IRD example deadlines, second instalment included','IRD FAQ hpt.htm',{first:/2026 年 12 月 7 日/.test(t1),second:/2027 年 3 月 4 日/.test(t1)},{first:true,second:true});
  check('Holdover: IRD married example (no-income spouse, 650k to 620k) qualifies','IRD FAQ hpt.htm',{tip:/312,000/.test(ho(true,'650000','620000'))},{tip:true});
  check('Holdover: 200k to 205k meets the 90% test but forecast tax (995) exceeds provisional tax (900), so no hint','IRD FAQ hpt.htm',{tip:!!ho(false,'200000','205000')},{tip:false});
  $('reset').click();$('yearSelect').value='2025/26';fire($('yearSelect'),'change');put('inc_y','650000');
  check('Holdover: no hint without a forecast','UI',{tip:/緩繳暫繳稅/.test($('rAdv').textContent)},{tip:false});
  $('reset').click();
}
// Counter buttons name their field for screen readers.
{
  const lab=(k,d)=>doc.querySelector('.step[data-k="'+k+'"] [data-d="'+d+'"]').getAttribute('aria-label');
  check('Counters: buttons are labelled with the field name','a11y',{plus:/^增加：.*仔女人數/.test(lab('a_kid','1')),minus:/^減少：.*仔女人數/.test(lab('a_kid','-1')),group:doc.querySelector('.step[data-k="a_kid"]').getAttribute('role')},{plus:true,minus:true,group:'group'});
}
// Marital change while viewing 2026/27: no advice to switch to the year already shown.
{
  $('reset').click();
  $('marChange').value='marry';fire($('marChange'),'change');
  const t=$('rAdv').textContent;
  check('Marital change in 2026/27: note does not ask to switch to 2026/27','UI',{switch:/轉做 2026\/27/.test(t),note:/照樣可以申索/.test(t)},{switch:false,note:true});
  $('reset').click();
}
// VHIS: own 8,000 already entered, the spouse's room is what is left, so the tip keeps the couple context.
{
  const put=(id,v)=>{$(id).value=v;fire($(id),'input');};
  $('reset').click();
  doc.querySelector('#mSeg [data-v="married"]').click();
  put('inc_y','1500000');put('inc_y_s','1200000');
  doc.querySelector('.tg[data-on="tvc"]').click();put('d_tvc','60000');put('d_tvc_s','60000');doc.querySelector('.tg[data-on="hli"]').click();
  doc.querySelector('.tg[data-on="vhis"]').click();
  const a=doc.querySelector('#vhList input[data-i="0"][data-w="a"]');a.value='8000';fire(a,'input');
  const tip=[...$('rAdv').querySelectorAll('li')].map(li=>li.textContent).find(t=>/VHIS/.test(t))||'';
  check('VHIS: own 8,000 entered, tip keeps the couple context','UI',{shown:!!tip,couple:/兩個人合計/.test(tip),room:/餘下 8,000/.test(tip)},{shown:true,couple:true,room:true});
  $('reset').click();
}
// Share of the home used as your residence: a percentage message, not the general number message.
{
  $('reset').click();
  doc.querySelector('.tg[data-on="hli"]').click();
  for(const v of ['0','120']){$('h_res').value=v;fire($('h_res'),'input');
    check('Residence share '+v+'%: percentage message','UI',{msg:$('h_res').closest('.money').querySelector('.field-error')?.textContent},{msg:'請填大過 0、最多 100 嘅百分比，例如 50。'});}
  $('reset').click();
}
// Year data: every year states its feature flags, and a cap set for one year changes only that year.
{
  const flags=['standardTier','adc','rentEnabled','arsEnabled'],
    missing=Object.keys(Y).filter(y=>flags.some(f=>typeof Y[y][f]!=='boolean')||!Y[y].cap||Y[y].cap.home!==C.home);
  check('Year data: every year sets its four flags and caps','Y',{missing:missing.join(', ')||'none'},{missing:'none'});
  const s0=st({inc_b:'900000',on_rent:true,d_rent:'200000',h_m:'12',h_rwho:'a',h_ro:0}),
    before={a:compute('2025/26',s0).tax,b:compute('2026/27',s0).tax};
  Y['2026/27'].cap.home=C.home+50000;
  const after={a:compute('2025/26',s0).tax,b:compute('2026/27',s0).tax};
  delete Y['2026/27'].cap.home;
  check('Year data: a 2026/27 rent cap change leaves 2025/26 alone','Y',
    {same2025:after.a===before.a,lower2026:after.b<before.b,restored:compute('2026/27',s0).tax===before.b,sharedC:C.home},
    {same2025:true,lower2026:true,restored:true,sharedC:100000});
}
// The footer's data date is also typed into the HTML, so pages read without JavaScript (crawlers) see it. It must match DATA_AS_OF.
{
  const [, y, m, d] = html.match(/const DATA_AS_OF = '(\d{4})-(\d{2})-(\d{2})'/);
  const typed = (html.match(/<span id="asOf">([^<]*)<\/span>/) || [])[1];
  check('Footer data date in the HTML matches DATA_AS_OF', 'source', {typed}, {typed: `稅率及免稅額資料更新至 ${y} 年 ${+m} 月 ${+d} 日`});
}
// Years in page text: written as FINAL/PROV/PROV_END, never typed, so switching years in TAX RULES updates the page.
{
  const [,FINAL,PROV]=html.match(/const FINAL = '([^']+)',\s*PROV = '([^']+)'/), END=String(+PROV.slice(0,4)+1);
  const rulesEnd=html.indexOf('2. TEXT IN THREE LANGUAGES'), rulesStart=html.indexOf('1. TAX RULES');
  // Dated rule history and links to one year's IRD pages are kept as typed; UPDATING.md lists them.
  const keep=[/name="description"|og:description|application\/ld\+json/,/id="trustIrd"|\$\('trustIrd'\)\.href/,/data-h="t_new"|出生年度额外一份|one extra child allowance in the year of birth/,/data-t="k6"|k6: /];
  const typed=(html.slice(0,rulesStart)+html.slice(rulesEnd)).split('\n')
    .filter(l=>!keep.some(r=>r.test(l)))
    .filter(l=>l.includes(FINAL)||l.includes(PROV)||new RegExp(END+' 年|(January|February|March) '+END).test(l))
    .map(l=>l.trim().slice(0,60));
  check('Years in page text come from TAX RULES','source',{typed:typed.join(' | ')||'none'},{typed:'none'});
  const was=doc.querySelector('#langSeg [aria-pressed="true"]').dataset.v, seen={};
  for(const lg of ['yue','hans','en']){
    doc.querySelector('#langSeg [data-v="'+lg+'"]').click();
    const page=doc.body.cloneNode(true);page.querySelectorAll('script').forEach(e=>e.remove());
    seen[lg+'Tokens']=/\{(FINAL|PROV|PROV_END)\}/.test(page.innerHTML);
    seen[lg+'Bill']=doc.querySelector('[data-t="s4h"]').textContent.includes(FINAL+(lg==='en'?' final':''))&&
      doc.querySelector('[data-t="n4"]').textContent.includes(END);
  }
  doc.querySelector('#langSeg [data-v="'+was+'"]').click();
  check('Years in page text are filled in for each language','UI',seen,
    {yueTokens:false,hansTokens:false,enTokens:false,yueBill:true,hansBill:true,enBill:true});
}
// ---------- 對照稅單: work back from the figures on a tax notice. Hand computations.
// Hin: single, 489,935 income, 18,000 MPF, one parent 60+ living with him.
// 2025/26: 489,935 − 18,000 − 132,000 − 100,000 = 239,935 net chargeable → 22,788 − 3,000 reduction = 19,788.
// Without the parent allowances: 339,935 → 39,788 − 3,000 = 36,788. 2026/27 provisional without them: 326,935 → 37,578.
{
  const {noticeCheck}=w.hkTax;
  const hin=st({inc_b:'489935',d_mpf:'18000',a_p60:1,a_p60l:1});
  const ks=a=>a.map(x=>x.ks.map(k=>k.k).join('+')).join(',');
  let c=noticeCheck(hin,36789,37579);
  check('Tax notice: parent allowances missing, provisional tax separates the causes','Hand computation',
    {gap:c.gap,causes:ks(c.causes),weak:ks(c.weak),pairs:c.pairs.length,nci25:c.nci[0].notice-c.nci[0].you,nci26:c.nci[1].notice-c.nci[1].you},
    {gap:17001,causes:'p60l',weak:'inc',pairs:0,nci25:100000,nci26:110000});
  c=noticeCheck(hin,36789,null);
  check('Tax notice: final tax only, both causes listed','Hand computation',{causes:ks(c.causes)},{causes:'p60l,inc'});
  c=noticeCheck(hin,19788,18878);
  check('Tax notice: matches the entries','Hand computation',{match:c.match,matchP:c.matchP},{match:true,matchP:true});
  // Parent allowances and the 18,000 MPF both missing: 357,935 → 39,848; 2026/27 344,935 → 40,638.
  // No single item gives both figures, so pairs are tried; MPF and 18,000 more income look the same.
  c=noticeCheck(hin,39848,40638);
  check('Tax notice: two items together, only when no single item fits','Hand computation',
    {causes:c.causes.length,pairs:ks(c.pairs)},{causes:0,pairs:'p60l+mpf,p60l+inc'});
  c=noticeCheck(hin,25000,26000);
  check('Tax notice: no one or two items fit','Hand computation',{causes:c.causes.length,pairs:c.pairs.length},{causes:0,pairs:0});
  c=noticeCheck(hin,15000,null);
  check('Tax notice: IRD charged less','Hand computation',{gap:c.gap,causes:c.causes.length},{gap:-4788,causes:0});
  // The same entries worked out for 2024/25 (1,500 reduction cap) give a different figure; a notice for that year is flagged.
  const y24=compute('2024/25',hin).tax;
  c=noticeCheck(hin,y24,null);
  check('Tax notice: figure matches another year','Engine',{years:c.years.join(',')},{years:'2024/25'});
  // More mistakes a notice can hold. Engine-only calls, no page loads.
  const ev=s=>noticeCheck(s,0,0).base;
  // Standard rate: 8,000,000 → 15% × 5,000,000 + 16% × 3,000,000 = 1,230,000 − 3,000 = 1,227,000; 2026/27 provisional 1,230,000.
  // A notice HK$1,000 higher is a real gap. Allowances change nothing at the standard rate, so only income can explain it.
  const rich=st({inc_b:'8000000',a_p60:1});
  c=noticeCheck(rich,1228000,1231000);
  check('Tax notice: standard rate, allowances not named','Hand computation',
    {base:c.base.fin,match:c.match,causes:ks(c.causes),nci:c.nci.length},{base:1227000,match:false,causes:'inc',nci:0});
  // Home loan interest: 700,000 − 18,000 − 100,000 − 132,000 = 450,000 → 58,500 − 3,000 = 55,500.
  // Without it 550,000 → 72,500; 2026/27 437,000 → 56,290, without it 73,290. 100,000 more income looks the same.
  const hli=st({inc_b:'700000',d_mpf:'18000',on_hli:true,d_hli:'100000'});
  c=noticeCheck(hli,72500,73290);
  check('Tax notice: home loan interest deduction missing','Hand computation',{base:c.base.fin,causes:ks(c.causes)},{base:55500,causes:'hli,inc'});
  // Child: 600,000 − 18,000 − 132,000 − 130,000 = 320,000 → 36,400 − 3,000 = 33,400; without it 55,500.
  // 2026/27 child allowance is 140,000, so 130,000 more income misses the provisional tax (54,590 against 56,290).
  const kid=st({inc_b:'600000',d_mpf:'18000',a_kid:1});
  c=noticeCheck(kid,55500,56290);
  check('Tax notice: child allowance missing, income ruled out by provisional tax','Hand computation',
    {base:c.base.fin,causes:ks(c.causes),weak:ks(c.weak)},{base:33400,causes:'kid',weak:'inc'});
  // Married, separate assessment: one of two child allowances missing. No worked-back table for a couple.
  const two=st({mar:'married',inc_b:'700000',inc_b_s:'300000',d_mpf:'18000',d_mpf_s:'15000',a_kid:2}),one=ev(Object.assign({},two,{a_kid:1}));
  c=noticeCheck(two,one.fin,one.prov);
  check('Tax notice: married couple, child allowance missing','Engine',{way:c.base.a.way,causes:ks(c.causes),nci:c.nci.length},{way:'sep',causes:'kid',nci:0});
  // Rounding: a dollar either way matches; HK$15 does not.
  check('Tax notice: HK$1 either way matches, HK$15 does not','Hand computation',
    {up:noticeCheck(hin,19789,18877).match,down:noticeCheck(hin,19787,18878).match,off:noticeCheck(hin,19803,18878).match},{up:true,down:true,off:false});
  // On the page, in each language.
  $('reset').click();
  const put=(id,v)=>{$(id).value=v;fire($(id),'input')};
  put('inc_y','489935');put('d_mpf','18000');
  doc.querySelector('.tg[data-on="fp"]').click();
  doc.querySelector('.step[data-k="a_p60"] [data-d="1"]').click();doc.querySelector('.step[data-k="a_p60l"] [data-d="1"]').click();
  // The notice check lives in the tax-bill dialog's second tab and uses the dialog's figures.
  const openCheck=()=>{($('goFinal')||$('goCheck')).click();doc.querySelector('#bdTabs [data-tab="chk"]').click();};
  const seen={};
  for(const lg of ['yue','hans','en']){doc.querySelector('#langSeg [data-v="'+lg+'"]').click();openCheck();put('nbFin','36,789');put('nbProv','37579');const o=$('nbOut').textContent;seen[lg]=o.slice(0,o.indexOf('。')>0?o.indexOf('。')+1:o.indexOf('.')+1);}
  seen.link=!!doc.querySelector('#nbOut a[href="https://www.ird.gov.hk/eng/pdf/ind_obje.pdf"]');$('bdDone').click();
  check('Tax notice panel in three languages','UI',seen,
    {yue:'稅局多收咗 HK$17,001（相比你填嘅資料）。',hans:'税局多收了 HK$17,001（相比你填写的资料）。',en:'The IRD charged HK$17,001 more than your entries give.',link:true});
  put('nbFin','');put('nbProv','');$('bdDone').click();
  $('reset').click();
}
// ---------- The next tax bill window works from the final year's own inputs (review of Dec 2026).
{
  const put=(id,v)=>{$(id).value=v;fire($(id),'input')},year=v=>{$('yearSelect').value=v;fire($('yearSelect'),'change')};
  const click=q=>doc.querySelector(q).click(),plus=k=>click('.step[data-k="'+k+'"] [data-d="1"]');
  const total=()=>($('bdTotal').querySelector('b')?.textContent||'none').replace(/[^\da-z]/g,''),answers=()=>[...$('bdBirthA').children].map(b=>b.textContent.trim()).join('/');
  // The report behind the PDF, CSV, print and copy: its bill section, and the total in it.
  const bill=()=>{const s=w.hkSheet.sheet(),rows=[...(s.left||[]),...(s.right||[]),...(s.br||[])],i=rows.findIndex(r=>r.k==='h2'&&/稅單/.test(r.t));return i<0?[]:rows.slice(i)};
  const billTotal=()=>(bill().find(r=>r.k==='tot')?.a||'none').replace(/,/g,'');

  click('#langSeg [data-v="yue"]');
  click('#langSeg [data-v="yue"]');
  // 1. Forecast editing: 2025/26 income 600,000, 2026/27 forecast 300,000. The January bill is on the 600,000:
  // 600,000 − 18,000 − 132,000 = 450,000 → 58,500 − 3,000; 600,000 − 18,000 − 145,000 = 437,000 → 56,290.
  $('reset').click();year('2025/26');put('inc_y','600000');
  $('forecastEdit').click();put('inc_y','300000');
  $('goFinal').click();
  check('Next bill while editing the forecast: uses the 2025/26 income','Hand computation: 55,500 + 56,290',
    {income:$('bdSalary').textContent.replace(/[^\d]/g,''),total:total(),says:/2025\/26/.test($('bdNote').textContent)},{income:'600000',total:'111790',says:true});
  $('bdDone').click();
  check('Exports while editing the forecast: the bill section uses the 2025/26 income','Hand computation',{total:billTotal()},{total:'111790'});
  $('forecastBack').click();
  check('The forecast and this year keep their own incomes','UI',{now:$('inc_y').value.replace(/,/g,''),forecast:!!$('forecastClear')&&!$('forecastClear').classList.contains('hide')},{now:'600000',forecast:true});

  // 2. A newborn in 2026/27 may have been born in either year. Married, 900,000.
  // Born in 2025/26: 900,000 − 18,000 − 264,000 − 260,000 = 358,000 → 42,860 − 3,000; 2026/27: − 290,000 − 280,000 = 312,000 → 35,040.
  // Born in 2026/27: no child in the 2025/26 year: 618,000 → 87,060 − 3,000 = 84,060; 592,000 → 82,640.
  $('reset').click();year('2026/27');click('#mSeg [data-v="married"]');put('inc_y','900000');put('inc_y_s','0');plus('a_kid');
  $('goFinal').click();
  check('Next bill: no birth question without a newborn','UI',{hidden:$('bdBirth').hidden},{hidden:true});
  $('bdDone').click();plus('a_new');
  check('Exports: no bill figure until the birth year is chosen','UI',{total:billTotal(),note:bill().some(r=>r.k==='note'&&/BB/.test(r.t))},{total:'none',note:true});
  $('goFinal').click();
  check('Next bill: a newborn brings up the question, with no answer assumed','UI',
    {hidden:$('bdBirth').hidden,answers:answers(),picked:$('bdBirthA').querySelectorAll('[aria-pressed="true"]').length,total:total(),pdf:$('bdPdf').disabled},
    {hidden:false,answers:'唔係/係',picked:0,total:'none',pdf:true});
  click('#bdBirthA [data-late="0"]');
  check('Next bill: born in 2025/26','Hand computation: 39,860 + 35,040',{total:total(),pdf:$('bdPdf').disabled},{total:'74900',pdf:false});
  click('#bdBirthA [data-late="1"]');
  check('Next bill: born on or after 1 April 2026','Hand computation: 84,060 + 82,640',{total:total(),picked:$('bdBirthA').querySelector('[aria-pressed="true"]').textContent},{total:'166700',picked:'係'});
  click('#bdTabs [data-tab="chk"]');put('nbFin','84060');put('nbProv','82640');
  check('Tax notice check follows the same answer','Hand computation',{match:!!$('nbOut').querySelector('.nbHead')&&!/多收/.test($('nbOut').textContent),question:$('bdBirth').hidden},{match:true,question:false});
  click('#bdTabs [data-tab="est"]');$('bdDone').click();
  check('Exports follow the same answer','Hand computation',{total:billTotal()},{total:'166700'});
  check('The 2026/27 result itself still counts the newborn','Hand computation: 35,040 before any reduction',{tax:$('rBig').textContent.replace(/[^\d]/g,'')},{tax:'35040'});
  // Two newborns, one born in each year: the 2025/26 year has one of them.
  plus('a_kid');plus('a_new');$('goFinal').click();
  check('A changed newborn count asks again, by number','UI',{answers:answers(),total:total()},{answers:'0/1/2',total:'none'});
  click('#bdBirthA [data-late="1"]');
  check('Next bill: two newborns, one born in each year','Hand computation: 39,860 + 35,040',{total:total()},{total:'74900'});
  $('bdReset').click();
  check('Reset clears the answer','UI',{picked:$('bdBirthA').querySelectorAll('[aria-pressed="true"]').length,total:total()},{picked:0,total:'none'});
  click('#bdTabs [data-tab="chk"]');const waiting=$('nbOut').textContent.length>0;click('#bdBirthA [data-late="0"]');
  check('Notice tab: says to choose first, and clears that once chosen','UI',{waiting,after:$('nbOut').textContent},{waiting:true,after:''});
  click('#bdTabs [data-tab="est"]');$('bdDone').click();
  // A newborn of an earlier year is an ordinary child in 2025/26: 900,000 − 18,000 − 264,000 − 130,000 = 488,000 → 64,960 − 3,000.
  $('reset').click();year('2024/25');click('#mSeg [data-v="married"]');put('inc_y','900000');put('inc_y_s','0');plus('a_kid');plus('a_new');
  $('goCheck').click();put('nbFin','61960');
  check('Tax notice check from an earlier year: its newborn is an ordinary child in 2025/26','Hand computation',{match:!!$('nbOut').querySelector('.nbHead')&&!/多收/.test($('nbOut').textContent),question:$('bdBirth').hidden},{match:true,question:true});
  $('bdDone').click();
  for(const [lg,re] of [['hans',/1 日或之后出生/],['en',/on or after 1 April/]]){
    $('reset').click();click('#langSeg [data-v="'+lg+'"]');year('2026/27');plus('a_kid');plus('a_new');$('goFinal').click();
    check('Birth question: '+lg,'UI',{asked:re.test($('bdBirthQ').textContent)},{asked:true});$('bdDone').click();
  }
  click('#langSeg [data-v="yue"]');

  // 3. Decimals: 412,345.60 counts as 412,345, as on the main page.
  // 412,345 − 18,000 − 132,000 = 262,345 → 26,598.65 → 26,598 − 3,000; − 145,000 = 249,345 → 24,388.65 → 24,388.
  $('reset').click();year('2026/27');put('inc_y','412345.60');
  const main=$('rBig').textContent.replace(/[^\d]/g,'');
  $('goFinal').click();
  check('Next bill: an income with cents works as on the main page','Hand computation: 23,598 + 24,388',{main,total:total()},{main:'24388',total:'47986'});
  put('bdIncome','HK$ 412,345.60');click('#bdChoices [data-paid="y"]');put('bdPaid','1,000.00');
  check('Next bill: cents typed in the window','Hand computation: 47,986 − 1,000',{total:total()},{total:'46986'});
  put('bdPaid','12.3.4');const badPaid=total();put('bdPaid','');const blank=$('bdTotal').textContent;put('bdPaid','0');put('bdIncome','abc');const badIncome=total();
  check('Next bill: what is not an amount is still refused','UI',{badPaid,blank:/已繳暫繳稅/.test(blank),badIncome},{badPaid:'none',blank:true,badIncome:'none'});
  put('bdIncome','412345.60');click('#bdTabs [data-tab="chk"]');put('nbFin','23598');put('nbProv','24388');
  check('Tax notice check: an income with cents','Hand computation',{match:!!$('nbOut').querySelector('.nbHead')&&!/多收/.test($('nbOut').textContent)},{match:true});
  click('#bdTabs [data-tab="est"]');$('bdDone').click();
  $('reset').click();year('2026/27');click('#mSeg [data-v="married"]');put('inc_y','600000');put('inc_y_s','300000.50');$('goFinal').click();
  check('Next bill: a spouse income with cents','UI',{income:$('bdSalary').textContent.replace(/[^\d]/g,''),worked:total()!=='none'},{income:'900000',worked:true});
  $('bdDone').click();

  // 4. The single parent row is for single people only.
  $('reset').click();plus('a_kid');const row=$('a_sp').closest('.row'),single=!row.classList.contains('hide');
  click('#mSeg [data-v="married"]');
  check('Single parent row: shown when single with a child, hidden when married','UI',{single,married:!row.classList.contains('hide')},{single:true,married:false});
  $('reset').click();click('#langSeg [data-v="en"]');click('#langSeg [data-v="en"]');
}
// ---------- Small fixes of v1.1.1.
{
  const put=(id,v)=>{const e=typeof id==='string'?$(id):id;e.value=v;fire(e,'input')},year=v=>{$('yearSelect').value=v;fire($('yearSelect'),'change')};
  const click=q=>doc.querySelector(q).click(),digits=id=>$(id).textContent.replace(/[^\d]/g,'');
  const total=()=>($('bdTotal').querySelector('b')?.textContent||'none').replace(/[^\da-z]/g,''),picked=()=>[...$('bdChoices').children].filter(b=>b.getAttribute('aria-pressed')==='true').map(b=>b.dataset.paid).join();
  click('#langSeg [data-v="yue"]');

  // 1. Notice check: what is not an amount gets the input message. 412,345 → 23,598 and 24,388, as in the block above.
  $('reset').click();year('2026/27');put('inc_y','412345');$('goFinal').click();click('#bdTabs [data-tab="chk"]');
  const out=()=>$('nbOut').textContent,BADNUM='請輸入有效嘅金額。',matched=()=>!!$('nbOut').querySelector('.nbHead')&&!/多收|少收/.test(out());
  const refused={};for(const v of ['36.789.00','-23598','23598-','abc','1e5']){put('nbFin',v);refused[v]=out();}
  check('Notice check: a malformed final tax is refused, not read as another figure','UI',refused,Object.fromEntries(Object.keys(refused).map(v=>[v,BADNUM])));
  put('nbFin','23598');const good=matched();put('nbProv','24.388.00');const prov=out();put('nbProv','-24388');const minus=out();put('nbProv','24,388.00');
  check('Notice check: the provisional tax box is read the same way','UI',{good,prov,minus,fixed:matched()},{good:true,prov:BADNUM,minus:BADNUM,fixed:true});
  put('nbFin','HK$ 23,598.00');const written=matched();put('nbFin','');put('nbProv','');
  check('Notice check: HK$, commas and cents still work, and blanks show nothing','UI',{written,blank:out()},{written:true,blank:''});
  $('bdDone').click();
  for(const [lg,msg] of [['hans','请输入有效的金额。'],['en','Enter a valid amount.']]){
    click('#langSeg [data-v="'+lg+'"]');$('goFinal').click();click('#bdTabs [data-tab="chk"]');put('nbFin','36.789.00');
    check('Notice check: the message in '+lg,'UI',{msg:out()},{msg});put('nbFin','');click('#bdTabs [data-tab="est"]');$('bdDone').click();
  }
  click('#langSeg [data-v="yue"]');

  // 2. Provisional tax paid for 2025/26, answered on the main page, is already filled in. 47,986 − 20,000 = 27,986.
  $('reset').click();year('2025/26');put('inc_y','412345');
  const open=()=>{($('goFinal')||$('goCheck')).click();click('#bdTabs [data-tab="est"]')},paid=()=>$('bdPaid').value.replace(/,/g,'');
  open();check('Next bill: unanswered on the main page stays Not sure','UI',{picked:picked(),paid:paid(),total:total()},{picked:'u',paid:'',total:'47986'});$('bdDone').click();
  click('#paidSeg [data-v="y"]');open();
  check('Next bill: Yes without an amount on the main page asks for the amount','UI',{picked:picked(),asks:/請填已繳暫繳稅金額/.test($('bdTotal').textContent),pdf:$('bdPdf').disabled},{picked:'y',asks:true,pdf:true});$('bdDone').click();
  put('c_paid','20,000');open();
  check('Next bill: Yes and the amount carry over from the main page','Hand computation: 47,986 − 20,000',{picked:picked(),paid:paid(),shown:!$('bdPaidRow').hidden,total:total()},{picked:'y',paid:'20000',shown:true,total:'27986'});
  click('#bdChoices [data-paid="n"]');const changed=total();$('bdReset').click();
  check('Next bill: Reset goes back to the main page\'s answer','UI',{changed,picked:picked(),paid:paid(),total:total()},{changed:'47986',picked:'y',paid:'20000',total:'27986'});
  put('bdPaid','21000');const own=total();$('bdDone').click();
  check('Next bill: an amount changed in the window stays in the window','UI',{own,main:$('c_paid').value.replace(/,/g,'')},{own:'26986',main:'20000'});
  $('forecastEdit').click();put('inc_y','300000');open();
  check('Next bill while editing the forecast: the 2025/26 payment, not the blank forecast one','Hand computation',{picked:picked(),paid:paid(),total:total()},{picked:'y',paid:'20000',total:'27986'});
  $('bdDone').click();$('forecastBack').click();$('forecastClear').click();
  year('2026/27');open();
  check('Next bill from 2026/27: the 2025/26 answer still applies','Hand computation',{picked:picked(),paid:paid(),total:total()},{picked:'y',paid:'20000',total:'27986'});
  $('bdDone').click();year('2025/26');click('#paidSeg [data-v="n"]');open();
  check('Next bill: No carries over, without an amount','UI',{picked:picked(),paid:paid(),total:total()},{picked:'n',paid:'',total:'47986'});
  $('bdDone').click();$('reset').click();year('2026/27');open();
  check('Next bill: Clear all inputs clears the answer','UI',{picked:picked(),paid:paid()},{picked:'u',paid:''});$('bdDone').click();

  // 3. Sums in the rent boxes. 600,000 − 18,000 − 132,000 = 450,000 before rent; 2025/26 reduction 3,000.
  const lease=(i,k)=>doc.querySelector('#leaseList input[data-lease="'+i+'"][data-field="'+k+'"]'),note=e=>e.closest('.money').querySelector('.field-error')?.textContent||'none';
  $('reset').click();year('2025/26');put('inc_y','600000');click('.tg[data-on="rent"]');
  put('d_rent','5000*12');fire($('d_rent'),'focusout');
  check('Rent takes a sum: 5000*12','Hand computation: 390,000 → 48,300 − 3,000',{value:$('d_rent').value,tax:digits('rBig')},{value:'60,000',tax:'45300'});
  put('d_rent','14000x12');fire($('d_rent'),'focusout');
  check('Rent takes a sum: 14000x12, held at the ceiling','Hand computation: 350,000 → 41,500 − 3,000',{value:$('d_rent').value,tax:digits('rBig')},{value:'168,000',tax:'38500'});
  put('d_rent','14000*');const typing={invalid:$('d_rent').getAttribute('aria-invalid'),held:doc.body.classList.contains('stale')};fire($('d_rent'),'focusout');
  check('An unfinished rent sum: quiet while typing, flagged on leaving','UI',{...typing,left:$('d_rent').getAttribute('aria-invalid'),msg:/14000\*12/.test(note($('d_rent')))},{invalid:'false',held:true,left:'true',msg:true});
  put('d_rent','1000-5000');
  check('A negative rent sum is refused','UI',{invalid:$('d_rent').getAttribute('aria-invalid'),held:doc.body.classList.contains('stale')},{invalid:'true',held:true});
  put('d_rent','60000');
  check('A plain rent amount still works','UI',{invalid:$('d_rent').getAttribute('aria-invalid'),held:doc.body.classList.contains('stale'),tax:digits('rBig')},{invalid:'false',held:false,tax:'45300'});
  // Two tenancies of six months: 30,000 in full and 60,000 held at 50,000. 450,000 − 80,000 = 370,000 → 44,900 − 3,000.
  $('leaseAdd').click();put(lease(0,'n'),'6');put(lease(0,'rent'),'5000*6');fire(lease(0,'rent'),'focusout');put(lease(1,'n'),'6');put(lease(1,'rent'),'10000*6');fire(lease(1,'rent'),'focusout');
  check('Rent in the tenancy list takes sums','Hand computation',{first:lease(0,'rent').value,second:lease(1,'rent').value,tax:digits('rBig')},{first:'30,000',second:'60,000',tax:'41900'});
  put(lease(1,'rent'),'10000*');const quiet={invalid:lease(1,'rent').getAttribute('aria-invalid'),held:doc.body.classList.contains('stale')};fire(lease(1,'rent'),'focusout');
  check('An unfinished sum in the list: quiet while typing, flagged on leaving','UI',{...quiet,left:lease(1,'rent').getAttribute('aria-invalid'),msg:/14000\*12/.test(note(lease(1,'rent')))},{invalid:'false',held:true,left:'true',msg:true});
  put(lease(1,'n'),'2*3');
  check('Months take no sums','UI',{invalid:lease(1,'n').getAttribute('aria-invalid')},{invalid:'true'});
  // Employer housing all year with 3,000 a month paid: 600,000 + 60,000 − 36,000 − 150,000 = 474,000 → 62,580 − 3,000.
  $('reset').click();year('2025/26');put('inc_y','600000');$('housingMore').open=true;put('hb-0-type','0.1');put('hb-0-own','3000*12');fire($('hb-0-own'),'focusout');
  check('Rent paid for employer housing takes a sum','IRO s.9(1); hand computation',{value:$('hb-0-own').value,tax:digits('rBig')},{value:'36,000',tax:'59580'});
  // Employer housing for six months, then own rent: 600,000 + 30,000 − 150,000 − 48,000 = 432,000 → 55,440 − 3,000.
  put('hb-0-own','');put('hb-0-months','6');click('.tg[data-on="rent"]');put('d_rent','12000*12');put('rentEligible','8000*6');fire($('rentEligible'),'focusout');
  check('Rent for the eligible months takes a sum','IRO s.26ZA; hand computation',{value:$('rentEligible').value,tax:digits('rBig')},{value:'48,000',tax:'52440'});
  // The "?" help says so, in each language.
  const tips={};for(const lg of ['hans','en','yue']){click('#langSeg [data-v="'+lg+'"]');tips[lg]=/14000\*12/.test(doc.querySelector('[data-h="t_rent"]').textContent);}
  check('The rent help mentions sums','UI copy',tips,{hans:true,en:true,yue:true});
  $('reset').click();
  // The README's version is a badge that follows the latest release; a version typed beside it would go stale.
  const readmeTop=fs.readFileSync(path.join(__dirname,'..','README.md'),'utf8').split('\n## ')[0];
  check('The footer version is the newest one in the changelog','Release',{version:(/v\d+\.\d+\.\d+/.exec($('releaseVersion').textContent)||[])[0],readme:/github\/v\/release\/Carl-XT\/hk-salaries-tax-calculator/.test(readmeTop)&&!/v\d+\.\d+/.test(readmeTop)},
    {version:/^## (v\d+\.\d+\.\d+)/m.exec(fs.readFileSync(path.join(__dirname,'..','CHANGELOG.md'),'utf8'))[1],readme:true});
  click('#langSeg [data-v="en"]');
}
// ---------- Monthly income after tax: annual income less mandatory MPF and salaries tax, over 12.
{
  const page=new JSDOM(html,{url:'https://calculator.test/',runScripts:'dangerously',pretendToBeVisual:true}),doc=page.window.document,$=id=>doc.getElementById(id);
  const fire=(el,t)=>el.dispatchEvent(new page.window.Event(t,{bubbles:true})),put=(id,v)=>{const e=$(id);e.value=v;fire(e,'input');fire(e,'change');};
  const click=q=>doc.querySelector(q).click(),year=y=>{const e=$('yearSelect');e.value=y;fire(e,'change');};
  const got=()=>({label:$('rNet').firstChild.textContent.trim(),month:$('rNet').querySelector('b').textContent.replace(/\D/g,''),tax:$('rBig').textContent.replace(/\D/g,'')});
  year('2026/27');put('inc_y','360000');
  check('Monthly after tax: single, 360,000','Hand computation: (360,000 - 18,000 - 15,580) / 12 = 27,201.67',got(),{label:'每月稅後收入約',month:'27202',tax:'15580'});
  check('Monthly after tax: the breakdown spells the sum out','UI',{why:$('rNetWhy').textContent},{why:'每月稅後收入約 27,202：全年收入 360,000，減強積金 18,000 同薪俸稅 15,580，再除 12。租金、TVC 等開支未扣。'});
  put('d_mpf','12000');
  check('Monthly after tax: MPF typed in replaces the estimate','Hand computation: 360,000 - 12,000 - 145,000 = 203,000: 16,000 + 3,000 x 17% = 16,510; (360,000 - 12,000 - 16,510) / 12 = 27,624.17',got(),{month:'27624',tax:'16510'});
  $('reset').click();year('2025/26');put('inc_y','360000');
  check('Monthly after tax: tax after the one-off reduction','IRD 2025/26 reduction, cap 3,000: (360,000 - 18,000 - 14,700) / 12 = 27,275',got(),{month:'27275',tax:'14700'});
  $('reset').click();year('2026/27');click('#mSeg [data-v="married"]');put('inc_y','600000');put('inc_y_s','100000');
  check('Monthly after tax: a couple with two incomes, together','Hand computation: (700,000 - 18,000 - 5,000 - 47,790) / 12 = 52,434.17',got(),{label:'兩人每月稅後收入約',month:'52434',tax:'47790'});
  put('inc_y','');put('inc_y_s','600000');
  // 600,000 - 18,000 - 290,000 = 292,000: 16,000 + 92,000 x 17% = 31,640.
  check('Monthly after tax: married, only the spouse has income','Hand computation: (600,000 - 18,000 - 31,640) / 12 = 45,863.33',got(),{label:'每月稅後收入約',month:'45863',tax:'31640'});
  $('reset').click();year('2026/27');put('inc_y','600000');$('housingMore').open=true;put('hb-0-type','0.1');
  // Rental value 60,000 is taxed but is not money: 660,000 - 18,000 - 145,000 = 497,000: 16,000 + 297,000 x 17% = 66,490.
  check('Monthly after tax: rental value is taxed but not counted as money','IRO s.9(2); hand computation: (600,000 - 18,000 - 66,490) / 12 = 42,959.17',{...got(),said:/公司住所/.test($('rNetWhy').textContent)},{month:'42959',tax:'66490',said:true});
  $('reset').click();year('2026/27');put('inc_y','600000');put('inc_other','120000');
  // 720,000 - 18,000 - 145,000 = 557,000: 16,000 + 357,000 x 17% = 76,690.
  check('Monthly after tax: other income counts once','Hand computation: (720,000 - 18,000 - 76,690) / 12 = 52,109.17',got(),{month:'52109',tax:'76690'});
  put('inc_other','');put('inc_y','0');
  check('Monthly after tax: no income','UI',{line:$('rNet').hidden,why:$('rNetWhy').hidden},{line:true,why:true});
  put('inc_y','360000');const labels={};for(const lg of ['hans','en','yue']){click('#langSeg [data-v="'+lg+'"]');labels[lg]=$('rNet').textContent;}
  check('Monthly after tax: all three languages','UI copy',labels,{hans:'每月税后收入约 HK$ 27,202（已扣强积金）',en:'Monthly after tax and MPF: ~HK$ 27,202',yue:'每月稅後收入約 HK$ 27,202（已扣強積金）'});
  page.window.close();
}
// ---------- Year of marriage: each tenancy is split at the marriage. Before it, whoever signed claims as a single person
// with their own ceiling; after it the couple shares one (IRD FAQ on domestic rent Q22-Q23; LegCo brief on the 2022 bill, part D(d)).
{
  const M={mar:'married',incMode:'y',inc_y:'600000',inc_y_s:'400000',partMarriage:true,on_rent:true,leaseMode:'segments'};
  const side=(x,k)=>Math.round((x[k]||[]).filter(o=>o.k==='rent').reduce((t,o)=>t+o.a,0));
  const r=(leases,extra)=>{const x=compute('2025/26',st({...M,...extra,leases})),h=x.home.rent;return{total:side(x,'D')+side(x,'spD'),you:side(x,'D'),spouse:side(x,'spD'),why:h.why||'none'};};
  const L=(n,rent,who,pre,others='0')=>({n:String(n),rent:String(rent),others,who,pre:pre==null?'':String(pre)});
  const ex7=r([L(12,240000,'a',6),L(6,60000,'s',6)]);
  check('Year of marriage: IRD example 7 (married 1 Oct; his tenancy 20,000 a month, hers 10,000 until 30 Sep)','IRD eg_domestic_rent example 7: 150,000 in total, each between 50,000 and 100,000',
    {total:ex7.total,you:ex7.you>=50000&&ex7.you<=100000,spouse:ex7.spouse>=50000&&ex7.spouse<=100000,why:ex7.why},{total:150000,you:true,spouse:true,why:'none'});
  const one=r([L(12,240000,'a',6)]);
  check('Year of marriage: one tenancy signed by you, 6 months before','Hand computation: 50,000 single + 50,000 shared',{total:one.total,spouse:one.spouse<=50000},{total:100000,spouse:true});
  const both=r([L(12,240000,'b',6)]);
  check('Year of marriage: one tenancy signed by both, 6 months before','IRD example 4 (co-tenants halve the ceiling) + example 7',{total:both.total,you:both.you>=25000,spouse:both.spouse>=25000},{total:100000,you:true,spouse:true});
  check('Year of marriage: each moved in for 4 months, then a new home together for 8','Hand computation: 33,333 + 33,333 + 66,667',
    {total:r([L(4,80000,'a',4),L(4,40000,'s',4),L(8,200000,'b',0)]).total},{total:133333});
  check('Year of marriage: months before the marriage left blank means one shared cap','IRD FAQ Q22',{why:r([L(12,240000,'a')]).why,total:r([L(12,240000,'a')]).total},{why:'none',total:100000});
  check('Year of marriage: one person\'s tenancies overlap','Engine',{why:r([L(12,240000,'a',6),L(6,60000,'a',6)]).why},{why:'months'});
  check('Year of marriage with a child at home keeps the confirmed-amount route','No IRD guidance on the additional deduction election',{why:r([L(12,240000,'a',6)],{d_kidlive:true}).why},{why:'kid'});
  check('Without the marriage tick, the months-before field is ignored','Engine',{total:r([L(12,240000,'a',6)],{partMarriage:false}).total},{total:100000});
}
// ---------- Branches no other suite reached (coverage review, Dec 2026). Hand computations, 2025/26 rules:
// basic 132,000, married 264,000, bands 50,000 at 2/6/10/14% then 17%, reduction 100% up to 3,000.
{
  const Y25='2025/26';
  const y=(o)=>st({incMode:'y',...o});
  // Annual income with a payslip MPF figure: 600,000 − 9,000 − 132,000 = 459,000 → 16,000 + 17% × 259,000 = 60,030 − 3,000.
  const typed=compute(Y25,y({inc_y:'600000',mpfMan:false,monthlyMpf:9000}));
  check('Annual income: an MPF figure carried with the income is used as is','Hand computation',{mpf:dsum(typed,'mpf'),tax:typed.tax},{mpf:9000,tax:57030});
  // Without it, 50,000 a month gives 1,500 × 12 = 18,000: 450,000 → 58,500 − 3,000.
  const auto=compute(Y25,y({inc_y:'600000',mpfMan:false}));
  check('Annual income: MPF worked out from the annual figure','MPFA: 5% of income capped at 30,000 a month',{mpf:dsum(auto,'mpf'),tax:auto.tax},{mpf:18000,tax:55500});

  // Home loan interest 80,000, owned by both spouses. A blank share takes an even part of what is left.
  const own=o=>compute(Y25,y({mar:'married',inc_y:'800000',inc_y_s:'800000',on_hli:true,d_hli:'80000',h_hwho:'b',...o})).home.hli;
  const shares=h=>({you:Math.round(h.you),sp:Math.round(h.sp)});
  check('Ownership: only the spouse\'s share filled (30%), yours takes the rest','DIPN 35; hand computation',shares(own({h_share_s:'30'})),{you:56000,sp:24000});
  check('Ownership: your 60% with one other owner, spouse blank takes half of the other 40%','Hand computation',shares(own({h_share:'60',h_ho:1})),{you:48000,sp:16000});
  check('Ownership: shares over 100% fall back to equal parts','Engine',shares(own({h_share:'80',h_share_s:'40'})),{you:40000,sp:40000});

  // Tenancy list problems are named, not silently accepted.
  const seg=o=>compute(Y25,y({inc_y:'600000',on_rent:true,leaseMode:'segments',...o})).home.rent;
  const T=(n,rent)=>({n:String(n),rent:String(rent),others:'0',who:'a',pre:''});
  check('Tenancy list: no tenancy entered','Engine',{why:seg({leases:[]}).why,hh:seg({leases:[]}).hh},{why:'blank',hh:0});
  check('Tenancy list: more than 12 months','Engine',{why:seg({leases:[T(13,130000)]}).why,confirm:seg({leases:[T(13,130000)]}).needsConfirmation},{why:'months',confirm:true});
  check('Tenancy list: also provided with a place to live by the employer','IRO s.26ZA',{why:seg({leases:[T(12,120000)],hb:{'0':{type:0.1,months:6,start:0}}}).why},{why:'housing'});

  // Employer housing for 6 months; total rent blank, eligible rent typed as 50,000.
  // Income 600,000 + rental value 10% × 300,000 = 630,000 − 50,000 − 132,000 = 448,000 → 58,160 − 3,000.
  const elig=compute(Y25,y({inc_y:'600000',on_rent:true,d_rent:'',h_m:'12',rentEligible:'50000',hb:{'0':{type:0.1,months:6,start:0}}}));
  check('Rent: eligible rent typed while the total is blank','IRO s.26ZA; hand computation',{rent:dsum(elig,'rent'),months:elig.home.rent.eligibleMonths,tax:elig.tax},{rent:50000,months:6,tax:55160});

  // Year of marriage, interest typed for each spouse: the ceiling is two single ceilings.
  const hm=o=>compute(Y25,y({mar:'married',inc_y:'800000',inc_y_s:'800000',partMarriage:true,on_hli:true,hliDirect:true,...o})).home.hli;
  const h1=hm({hliActual:'100000',hliActual_s:'100000'});
  check('Year of marriage: interest typed for each spouse up to 100,000 each','IRD home loan interest FAQ (year of marriage)',{hh:h1.hh,you:h1.you,sp:h1.sp,confirm:h1.needsConfirmation},{hh:200000,you:100000,sp:100000,confirm:false});
  check('Year of marriage: a typed figure over the ceiling asks to be checked','Engine',{confirm:hm({hliActual:'100000',hliActual_s:'100001'}).needsConfirmation},{confirm:true});
  // One tenancy in the year of marriage while the employer also housed you: the rent needs a confirmed figure.
  const mh=compute(Y25,y({mar:'married',inc_y:'600000',inc_y_s:'400000',partMarriage:true,on_rent:true,d_rent:'120000',h_m:'12',hb:{'0':{type:0.1,months:6,start:0}}})).home.rent;
  check('Year of marriage: rent with employer housing names the reason','Engine',{why:mh.why,confirm:mh.needsConfirmation},{why:'housing',confirm:true});

  // Joint assessment when the spouse made no donation of their own: 500,000 − 80,000 − 264,000 = 156,000
  // → 1,000 + 3,000 + 5,000 + 840 = 9,840 − 3,000. Separately: 0 + (400,000 − 80,000 − 132,000 → 14,320 − 3,000).
  const jd=compute(Y25,y({mar:'married',inc_y:'100000',inc_y_s:'400000',on_don:true,d_don:'80000'}));
  check('Joint assessment: the donation moves to the joint return when the spouse gave nothing','IRO s.16D; hand computation',{way:jd.way,tax:jd.tax,sep:jd.sep,don:dsum(jd,'don')},{way:'joint',tax:6840,sep:11320,don:80000});

  // Elderly care rows marked as the same parents.
  const care=(rows,o)=>compute(Y25,st({inc_b:'900000',on_eld:true,el:rows,...o}));
  // Two rows for one parent: one is left out and the result is flagged; the 50,000 allowance beats 40,000 of fees.
  // 900,000 − 50,000 − 132,000 = 718,000 → 104,060 − 3,000.
  const om=care([{a:'40000',overlap:1},{a:'40000',overlap:1}],{a_p60:1});
  check('Elderly care: more marked rows than parents','Engine; hand computation',{omitted:!!om.careOmitted,tax:om.tax},{omitted:true,tax:101060});
  // Eight different fees for eight parents give 256 combinations: the search stops and keeps every fee.
  const lim=care(Array.from({length:8},(_,i)=>({a:String(10000+i*1000),overlap:1})),{a_p60:8});
  check('Elderly care: more than 128 combinations are not searched','Engine',{limit:!!lim.careLimit,fees:dsum(lim,'eld')},{limit:true,fees:108000});
  const amb=care([{a:'40000',overlap:1,dd:true}],{a_p60:2,a_p60l:1,a_p60d:1});
  check('Elderly care: a disabled parent who could be either one','Engine',{ambiguous:!!amb.careAmbiguous,parent:!!amb.parentAmbiguous},{ambiguous:true,parent:true});
  // Fees equal to the allowance are simply claimed: 900,000 − 100,000 − 132,000 = 668,000 → 95,560 − 3,000.
  const eq=care([{a:'50000',overlap:1},{a:'50000',overlap:1}],{a_p60:2});
  check('Elderly care: fees equal to the parent allowance are claimed without a search','Hand computation',{fees:dsum(eq,'eld'),tax:eq.tax},{fees:100000,tax:92560});
  // Fees paid by the spouse for a disabled parent: 50,000 allowance + 75,000 disabled dependant to one spouse.
  // 600,000 − 125,000 − 132,000 = 343,000 → 37,310; the other 468,000 → 58,560.
  const sf=compute(Y25,st({mar:'married',inc_b:'600000',inc_b_s:'600000',on_eld:true,el:[{a:'',s:'40000',overlap:1,dd:true}],a_p60:1,a_p60d:1}));
  check('Elderly care: fee paid by the spouse for a disabled parent','IRO s.31A; hand computation',{way:sf.way,tax:sf.tax},{way:'sep',tax:95870});

  // A parent's row compared with the allowance next to another elderly person's fees, which are simply claimed:
  // 50,000 allowance beats 40,000 of fees, plus 60,000 → 900,000 − 110,000 − 132,000 = 658,000 → 93,860 − 3,000.
  const mix=care([{a:'40000',overlap:1},{a:'60000'}],{a_p60:1});
  check('Elderly care: one row compared with the allowance, another simply claimed','Hand computation',{fees:dsum(mix,'eld'),tax:mix.tax},{fees:60000,tax:90860});
  // Two care-home rows marked disabled but only one disabled parent declared.
  check('Elderly care: more disabled care rows than disabled parents declared','Engine',
    {ambiguous:!!care([{a:'40000',overlap:1,dd:true},{a:'45000',overlap:1,dd:true}],{a_p60:2,a_p60d:1}).careAmbiguous},{ambiguous:true});
  // Next year's estimate is marked unusable when a housing figure there still needs confirming.
  const now=y({inc_y:'600000'}), r0=compute(Y25,now);
  const fc=n=>billCalc(r0,{...now,nextInputs:n}).forecast;
  check('Next year estimate: interest in the year of marriage marks it as needing a check','Engine',
    {bad:fc(y({mar:'married',inc_y:'600000',inc_y_s:'400000',partMarriage:true,on_hli:true,d_hli:'60000'})).invalid,good:fc(y({inc_y:'600000'})).invalid},{bad:true,good:false});
  check('Next year estimate: rent with employer housing in the year of marriage marks it as needing a check','Engine',
    {bad:fc(y({mar:'married',inc_y:'600000',inc_y_s:'400000',partMarriage:true,on_rent:true,d_rent:'120000',h_m:'12',hb:{'0':{type:0.1,months:6,start:0}}})).invalid},{bad:true});
}
// One earner claims the rent paid by both spouses; an agreed split only applies when both claim.
// 2025/26, rent 90,000, your agreed share 30,000. One earner on 600,000 less 18,000 MPF and 264,000 MPA:
// NCI 600,000-18,000-264,000-90,000 = 228,000, tax 20,760 less the 3,000 reduction = 17,760.
{
  const amt=(r,side,k)=>(r[side]||[]).filter(o=>o.k===k).reduce((t,o)=>t+o.a,0),
    c={mar:'married',incMode:'y',on_rent:true,leaseMode:'actual',rentActual:90000,rentFixed:true,rentActualSelf:30000},
    one=s=>{const r=compute('2025/26',st(s));return{way:r.way,tax:r.tax,rent:amt(r,'D','rent')+amt(r,'spD','rent')};};
  check('Only the spouse earns: the spouse claims the rent you paid too','IRD domestic rent FAQ Q3, BIR60 guide 8.5',one({...c,inc_y:0,inc_y_s:600000,d_mpf_s:18000}),{way:'mpa',tax:17760,rent:90000});
  check('Only you earn: you claim the rent your spouse paid too','IRD domestic rent FAQ Q3, BIR60 guide 8.5',one({...c,inc_y:600000,inc_y_s:0,d_mpf:18000}),{way:'mpa',tax:17760,rent:90000});
  check('Only you earn with an agreed share of 0: the split is not used','IRD domestic rent FAQ Q3',one({...c,inc_y:600000,inc_y_s:0,d_mpf:18000,rentActualSelf:0}),{way:'mpa',tax:17760,rent:90000});
  // Rent paid before a mid-year marriage stays with whoever paid it: 30,000 claimed, NCI 288,000, tax 30,960-3,000.
  check('Mid-year marriage keeps the agreed split with one earner','IRD eg_domestic_rent example 7',one({...c,inc_y:600000,inc_y_s:0,d_mpf:18000,partMarriage:true}),{way:'mpa',tax:27960,rent:30000});
  const b=compute('2025/26',st({...c,inc_y:600000,inc_y_s:400000,d_mpf:18000,d_mpf_s:18000}));
  check('Both earn: the agreed split still applies','IRD domestic rent FAQ Q25',{you:amt(b,'D','rent'),spouse:amt(b,'spD','rent')},{you:30000,spouse:60000});
}
// ---------- Every warning names the item and says why
{
  const put=(id,v)=>{$(id).value=v;fire($(id),'input')};
  const state=()=>({stale:doc.body.classList.contains('stale'),label:$('mLab').textContent,reason:$('rSub').textContent});
  const seen=[];
  const expect=(name,item)=>{const s=state();seen.push(s);check('Warning names its item: '+name,'UI',{stale:s.stale,named:s.label.includes(item),reason:s.reason.length>10},{stale:true,named:true,reason:true});};
  $('reset').click();put('inc_y','-1000');
  expect('invalid number',doc.querySelector('label[for="inc_y"] > span').textContent.trim());
  $('reset').click();doc.querySelector('#mSeg [data-v="married"]').click();$('partMarriage').checked=true;fire($('partMarriage'),'change');
  doc.querySelector('.tg[data-on="hli"]').click();put('d_hli','80000');
  expect('home loan interest in the year of marriage','Home loan interest');
  doc.querySelector('#langSeg [data-v="yue"]').click();
  expect('in Cantonese','供樓利息');
  doc.querySelector('#langSeg [data-v="en"]').click();
  check('No warning shows the old unnamed text','UI',{old:seen.some(s=>/有項目要核對|有项目要核对|needs checking/.test(s.label))},{old:false});
  $('reset').click();
}
// ---------- Caps in the text come from the tax rules
{
  const money=n=>Number(n).toLocaleString('en-US');
  // Everything a reader can see or be shown: the page and its texts, without styles, comments and the rules themselves.
  const text=html.replace(/<style>[\s\S]*?<\/style>/g,'').replace(/1\. TAX RULES[\s\S]*?2\. TEXT IN THREE LANGUAGES/,'')
    .replace(/\/\*[\s\S]*?\*\//g,'').replace(/(^|\s)\/\/ .*$/gm,'');
  const caps=[...new Set([...Object.keys(C).filter(k=>k!=='donPct').map(k=>C[k]),C.home+C.homeKid,C.vhis*2,7100,1500].map(money))];
  const typed=t=>[...caps.filter(n=>new RegExp('(?<![\\d,])'+n+'(?![\\d,])').test(t)),...(t.includes(C.donPct*100+'%')?['donPct']:[])].join(' ')||'none';
  check('No cap from the tax rules is typed in a sentence','Source',{typed:typed(text)},{typed:'none'});
  check('The check above finds a typed cap, whatever is around it','Source',{plain:typed("h_edu: '上限 100,000',"),inHtml:typed('<small>Cap HK$8,000 per person</small>'),percent:typed('上限係入息嘅 35%'),other:typed('10,000 or 1,100,000')},{plain:'100,000',inHtml:'8,000',percent:'donPct',other:'none'});
  const lang=l=>doc.querySelector('#langSeg [data-v="'+l+'"]').click(),year=y=>{$('yearSelect').value=y;fire($('yearSelect'),'change')};
  const words=()=>{const c=doc.body.cloneNode(true);c.querySelectorAll('script,style').forEach(e=>e.remove());return c.textContent;};
  const at=k=>doc.querySelector('[data-t="'+k+'"]').textContent.match(/\d[\d,]*\d%?|\d%?/g)?.at(-1),tip=(k,n)=>doc.querySelector('[data-h="'+k+'"]').textContent.includes(n);
  $('reset').click();
  for(const l of ['yue','hans','en']) for(const y of Object.keys(Y)) {
    lang(l);year(y);
    check('Every placeholder is filled: '+l+' '+y,'UI',{left:(words().match(/\{\w+\}/g)||['none']).join(' ')},{left:'none'});
  }
  for(const l of ['yue','hans','en']) {
    lang(l);year('2025/26');
    check('Caps shown beside the boxes: '+l,'IRD rates table',{dis:at('h_ddsub'),vhis:at('h_vhper'),tvc:at('h_tvc'),don:at('h_don'),edu:at('h_edu'),ars:at('h_ars'),kid:at('h_kidlive')},{dis:'75,000',vhis:'8,000',tvc:'60,000',don:'35%',edu:'100,000',ars:'100,000',kid:'20,000'});
    check('Caps shown in the explanations: '+l,'IRD rates table',{mpf:tip('t_mpf','1,500')&&tip('t_mpf','18,000')&&tip('t_mpf','7,100'),sib:tip('t_sib','37,500'),dis:tip('t_dis','75,000'),vhis:tip('t_vhis','8,000'),hli:tip('t_hli','20,000'),rent:tip('t_rent','100,000')&&tip('t_rent','20,000'),tvc:tip('t_tvc','60,000'),don:tip('t_don','35%'),ars:tip('t_ars','100,000')},{mpf:true,sib:true,dis:true,vhis:true,hli:true,rent:true,tvc:true,don:true,ars:true});
    // A cap that changes from one year shows its own figure in that year and the old one before it.
    Y['2026/27'].cap.tvc=70000;
    year('2026/27');const next={beside:at('h_tvc'),tip:tip('t_tvc','70,000'),old:tip('t_tvc','60,000')};
    year('2025/26');const now={beside:at('h_tvc'),tip:tip('t_tvc','60,000'),old:tip('t_tvc','70,000')};
    delete Y['2026/27'].cap.tvc;
    check('A cap changed for one year reaches that year\'s text only: '+l,'UPDATING.md',{next:JSON.stringify(next),now:JSON.stringify(now)},{next:'{"beside":"70,000","tip":true,"old":false}',now:'{"beside":"60,000","tip":true,"old":false}'});
  }
  // The advice speaks about next year, so it shows next year's caps.
  // TVC is used up here, so rent and VHIS are the two pieces of advice.
  $('reset').click();year('2025/26');$('inc_y').value='600000';fire($('inc_y'),'input');
  doc.querySelector('.tg[data-on="tvc"]').click();$('d_tvc').value='60000';fire($('d_tvc'),'input');
  Y['2026/27'].cap.vhis=9000;Y['2026/27'].cap.home=110000;
  for(const l of ['yue','hans','en']) { lang(l);const t=doc.querySelector('.adv').textContent;
    check('Advice quotes next year\'s caps: '+l,'UPDATING.md',{vhis:t.includes('9,000'),rent:t.includes('110,000')&&t.includes('130,000'),filled:!/\{\w+\}/.test(t)},{vhis:true,rent:true,filled:true}); }
  delete Y['2026/27'].cap.vhis;delete Y['2026/27'].cap.home;
  $('reset').click();
}
// ---------- A couple's two notices, tidy claim splits, and three places where the page read or said the wrong thing (review of 22 Dec 2026).
// Hand computations. Bands 50,000 at 2/6/10/14% then 17%. 2025/26: basic 132,000, married 264,000, child 130,000, parent 60+ 50,000, reduction up to
// 3,000 for each notice. 2026/27: 145,000, 290,000, 140,000, 55,000, no reduction. Disabled dependant 75,000 in both. MPF 18,000 unless stated.
{
  const {noticeCheck}=w.hkTax;
  const put=(id,v)=>{$(id).value=v;fire($(id),'input')},year=v=>{$('yearSelect').value=v;fire($('yearSelect'),'change')};
  const click=q=>doc.querySelector(q).click(),plus=k=>click('.step[data-k="'+k+'"] [data-d="1"]'),lang=l=>click('#langSeg [data-v="'+l+'"]');
  const two=(a,b,o)=>st({mar:'married',inc_b:String(a),inc_b_s:String(b),d_mpf:'18000',d_mpf_s:'18000',...o});
  const ks=a=>a.map(x=>x.ks.map(k=>k.k+(k.to?' to '+k.to:'')+(k.amt&&k.k!=='inc'?' '+k.amt:'')).join(' + ')).join(', ')||'none';
  const seen=c=>({base:c.base.fin,prov:c.base.prov,gap:c.gap,causes:ks(c.causes),weak:ks(c.weak)});

  // 1. Each spouse has a notice of their own under separate assessment; the two are added up.
  // 700,000 with the parent: 500,000 → 67,000 − 3,000 = 64,000; 500,000 → 350,000 → 41,500 − 3,000 = 38,500. 2026/27: 482,000 → 63,940 and 337,000 → 39,290.
  // Parent refused: 550,000 → 72,500 and 537,000 → 73,290, both 8,500 / 9,350 more.
  const parent=two(700000,500000,{a_p60:1});
  let c=noticeCheck(parent,64000+38500,63940+39290);
  check('Couple, two notices: they add up to the page\'s figure','Hand computation',{match:c.match,matchP:c.matchP},{match:true,matchP:true});
  check('Couple, two notices: parent allowance refused','Hand computation: 111,000 and 112,580',seen(noticeCheck(parent,72500+38500,73290+39290)),
    {base:102500,prov:103230,gap:8500,causes:'p60 50000',weak:'inc'});
  // 800,000 and 100,000 (MPF 5,000). Joint: 900,000 − 23,000 − 264,000 = 613,000 → 86,210 − 3,000; 587,000 → 81,790.
  // Joint assessment not chosen: 650,000 → 92,500 − 3,000 and nil; 637,000 → 90,290 and nil.
  const joint=two(800000,100000,{d_mpf_s:'5000'});
  c=noticeCheck(joint,83210,81790);
  check('Couple jointly assessed: one notice, nothing for the other spouse','Hand computation',{way:c.base.a.way,match:c.match,matchP:c.matchP},{way:'joint',match:true,matchP:true});
  check('Couple: joint assessment not chosen','Hand computation: 89,500 and 90,290',seen(noticeCheck(joint,89500,90290)),{base:83210,prov:81790,gap:6290,causes:'joint',weak:'inc'});
  // 900,000 and 400,000, one child. With you: 620,000 → 84,400 and 250,000 → 21,500; 597,000 → 83,490 and 237,000 → 22,290.
  // With your spouse: 750,000 → 106,500 and 120,000 → 3,000; 737,000 → 107,290 and 97,000 → 3,820. The incomes swapped, the other way round.
  check('Couple: child allowance claimed by the spouse who saves less','Hand computation: 109,500 and 111,110',seen(noticeCheck(two(900000,400000,{a_kid:1}),109500,111110)),
    {base:105900,prov:105780,gap:3600,causes:'kids to spouse 130000',weak:'inc'});
  check('Couple: the same with the two incomes swapped','Hand computation',{causes:ks(noticeCheck(two(400000,900000,{a_kid:1}),109500,111110).causes)},{causes:'kids to you 130000'});
  // Two children, one newborn, go together: 390,000 / 420,000. With you: 360,000 → 40,200 and 21,500; 317,000 → 35,890 and 22,290.
  // With your spouse: 106,500 and nil; 107,290 and nil.
  check('Couple: all the children move together','GovHK: all child allowances claimed by one spouse; hand computation: 106,500 and 107,290',seen(noticeCheck(two(900000,400000,{a_kid:2,a_new:1}),106500,107290)),
    {base:61700,prov:58180,gap:44800,causes:'kids to spouse 390000',weak:'inc'});
  // A parent who lives with them, 100,000 / 110,000. With you: 650,000 → 89,500 and 21,500. With your spouse: 106,500 and 150,000 → 6,000; 107,290 and 127,000 → 6,700.
  check('Couple: a parent living with them claimed by the other spouse','Hand computation: 112,500 and 113,990',seen(noticeCheck(two(900000,400000,{a_p60:1,a_p60l:1}),112500,113990)),
    {base:111000,prov:88590+22290,gap:1500,causes:'p60l to spouse 100000',weak:'inc'});
  // A disabled parent, 50,000 + 75,000 / 55,000 + 75,000. With you: 625,000 → 85,250 and 21,500. With your spouse: 106,500 and 125,000 → 3,500; 107,290 and 107,000 → 4,700.
  check('Couple: a disabled parent\'s extra allowance goes with the claim','IRO s.31A; hand computation: 110,000 and 111,990',seen(noticeCheck(two(900000,400000,{a_p60:1,a_p60d:1}),110000,111990)),
    {base:106750,prov:85190+22290,gap:3250,causes:'p60 to spouse 125000',weak:'inc'});

  // On the page: a box for each spouse when both earn, one box for anyone else.
  const boxes=()=>['nbFin','nbFin_s','nbProv','nbProv_s'].filter(id=>!$(id).closest('[hidden]:not(#bdChk)')).length,out=()=>$('nbOut').textContent,open=()=>{$('goCheck').click();return boxes();};
  lang('yue');$('reset').click();year('2025/26');put('inc_y','600000');
  const count={single:open()};$('bdDone').click();
  click('#mSeg [data-v="married"]');put('inc_y_s','0');count.oneEarner=open();$('bdDone').click();
  put('inc_y','700000');put('inc_y_s','500000');click('.tg[data-on="fp"]');plus('a_p60');count.bothEarn=open();
  put('nbFin','72500');put('nbFin_s','38500');put('bdSpouse','0');count.spouseIncomeRemoved=boxes();$('bdReset').click();count.reset=boxes();
  check('Notice check: two boxes only when both spouses have income','UI',{...count,cleared:$('nbFin').value+$('nbFin_s').value},{single:2,oneEarner:2,bothEarn:4,spouseIncomeRemoved:2,reset:4,cleared:''});
  $('bdDone').click();
  const say={
    yue:{hint:'分開評稅每人有一張評稅通知書，兩張都要填；合併評稅得一張，另一格填 0。',half:'兩格都要填先對到。唔使交稅嗰位填 0；合併評稅得一張通知書，另一格填 0。計算器計出：你 HK$64,000，另一半 HK$38,500。',
      more:'兩格加埋，比你填嘅資料計出嚟多 HK$8,500。計算器計出：你 HK$64,000，另一半 HK$38,500。',less:'兩格加埋，比你填嘅資料計出嚟少 HK$1,000。',own:'唔一定係稅局計錯',same:'✓',caption:'你/另一半'},
    hans:{hint:'分开评税是每人一张评税通知书，两张都要填；合并评税只有一张，另一格填 0。',half:'两格都填写后才能核对。不用交税的一方填 0；合并评税只有一张通知书，另一格填 0。计算器算出：你 HK$64,000，配偶 HK$38,500。',
      more:'两格合计，比按你填写的资料计算多 HK$8,500。计算器算出：你 HK$64,000，配偶 HK$38,500。',less:'两格合计，比按你填写的资料计算少 HK$1,000。',own:'不一定是税务局计错',same:'✓',caption:'你/配偶'},
    en:{hint:'Taxed separately, each of you has a notice of assessment: enter both. Joint assessment has one notice: enter 0 in the other box.',half:'Fill in both boxes to compare. Enter 0 for a spouse with no tax to pay, or in the other box if one notice covers you both.The calculator gives HK$64,000 for you and HK$38,500 for your spouse.',
      more:'The two boxes together are HK$8,500 more than your entries give.The calculator gives HK$64,000 for you and HK$38,500 for your spouse.',less:'The two boxes together are HK$1,000 less than your entries give.',own:'without any mistake by the IRD',same:'✓',caption:'You/Spouse'}};
  for(const l of ['yue','hans','en']){
    lang(l);open();const t=say[l],got={hint:$('nbHint').textContent.includes(t.hint),caption:[...doc.querySelectorAll('.nbTwo')].map(e=>[...e.querySelectorAll('small')].map(x=>x.textContent).join('/')).join()===t.caption+','+t.caption,
      named:$('nbFin_s').getAttribute('aria-label')===$('nbFinL').textContent+' · '+t.caption.split('/')[1]};
    put('nbFin','72500');got.half=out()===t.half;
    put('nbFin_s','38,500');got.more=out().startsWith(t.more);got.own=out().includes(t.own);
    put('nbProv','73290');got.halfProv=out()===t.half;put('nbProv_s','39290');got.both=out().startsWith(t.more);
    put('nbFin_s','abc');got.bad=out().length<30&&out()!==t.half;
    put('nbProv','');put('nbProv_s','');put('nbFin','64000');put('nbFin_s','37500');got.less=out().startsWith(t.less);
    put('nbFin_s','38500');got.same=out().startsWith(t.same);put('nbFin','');put('nbFin_s','');got.blank=out()==='';
    check('Notice check for a couple who both earn: '+l,'Hand computation',got,Object.fromEntries(Object.keys(got).map(k=>[k,true])));$('bdDone').click();
  }
  // Joint assessment not chosen: named first, with the way to choose it now and the GovHK page in the same language.
  for(const [l,re,site] of [['yue',/可能未揀合併評稅/,'/tc/'],['hans',/可能没有选择合并评税/,'/sc/'],['en',/Joint assessment possibly not chosen/,'/en/']]){
    lang(l);$('reset').click();year('2025/26');click('#mSeg [data-v="married"]');put('inc_y','800000');put('inc_y_s','100000');open();
    put('nbFin','89500');put('nbFin_s','0');put('nbProv','90290');put('nbProv_s','0');
    check('Notice check: joint assessment not chosen, '+l,'IRD PAM39(e)',{first:re.test($('nbOut').querySelector('li').textContent),link:!!$('nbOut').querySelector('li a[href="https://www.gov.hk'+site+'residents/taxes/salaries/salariestax/jointassessment.htm"]')},{first:true,link:true});$('bdDone').click();
  }

  // 2. Rent, then a home bought in the same year: the ceiling follows the tenancy period, not the months before completion.
  // IRD domestic rent FAQ Q38: 10,000 a month, tenancy all year, completion on 1 July. 30,000 is under the full 100,000.
  const moved=n=>dsum(compute('2025/26',st({inc_b:'600000',on_rent:true,d_rent:'30000',h_m:String(n),on_hli:true,d_hli:'40000'})),'rent');
  check('Rent then mortgage: a tenancy that ran all year, and one ended at completion','IRD domestic rent FAQ Q38; 100,000 × 3/12',{allYear:moved(12),ended:moved(3)},{allYear:30000,ended:25000});
  for(const [l,re] of [['yue',/月數就填租約今年有效嘅月數，成交之後未完約嘅月份都計/],['hans',/月数填租约本年度有效的月数，成交之后租约未到期的月份也算/],['en',/how long the tenancy ran this tax year, including any months after completion/]]){
    lang(l);$('reset').click();const note=doc.querySelector('[data-t="n_both"]');if(l==='yue'){click('.tg[data-on="rent"]');click('.tg[data-on="hli"]');}
    check('Rent then mortgage: the page asks for the months of the tenancy, '+l,'IRD domestic rent FAQ Q38',{asks:re.test(note.textContent),shown:l!=='yue'||!note.classList.contains('hide')},{asks:true,shown:true});
  }

  // 3. Claims a couple can share are split tidily. The least tax to the dollar is kept as r.least.
  const share=(r,k)=>({you:dsum({D:r.D},k),spouse:dsum({D:r.spD},k)});
  // 300,000 and 400,000, rent 120,000 (100,000 allowed), 2026/27: 140,000 → 8,000 and 137,000 → 7,700.
  // Claims of 1 and 99,999 leave 139,999 → 7,999.90 and 137,001 → 7,700.10: HK$1 less once the cents are dropped.
  let r=compute('2026/27',two(300000,400000,{d_mpf:'15000',on_rent:true,d_rent:'120000'}));
  check('Tidy split: the rent goes to one spouse, not 1 and 99,999','Hand computation',{tax:r.tax,least:r.least,...share(r,'rent')},{tax:15700,least:15699,you:0,spouse:100000});
  // 370,900 each, VHIS 8,000: 207,900 before it. All to one spouse takes the last 100 at 14%, HK$3 more, so it is shared in whole thousands:
  // 200,900 → 16,153 and 206,900 → 17,173. Claims of 7,899 and 101 drop 0.17 and 0.83: HK$1 less.
  r=compute('2026/27',two(370900,370900,{on_vhis:true,vh:[{a:'8000',s:''}]}));let v=share(r,'vhis');
  check('Tidy split: whole thousands when one spouse alone would pay HK$3 more','Hand computation',{tax:r.tax,least:r.least,whole:v.you%1000===0&&v.spouse%1000===0,shared:v.you>0&&v.spouse>0},{tax:33326,least:33325,whole:true,shared:true});
  // 2025/26, no MPF: 91,000 and 83,350 before 8,000 of VHIS. Tax up to 3,000 is waived, so 83,333 or less is nil. All to you leaves your spouse 3,001 − 3,000.
  r=compute('2025/26',two(223000,215350,{d_mpf:'0',d_mpf_s:'0',on_vhis:true,vh:[{a:'8000',s:''}]}));v=share(r,'vhis');
  check('Tidy split: nil tax stays nil, shared in whole hundreds','Hand computation: 83,300 and 83,050',{tax:r.tax,least:r.least,...v},{tax:0,least:0,you:7700,spouse:300});
  let odd=0,over=0,n=0;
  for(const yr of ['2025/26','2026/27']) for(let a=250;a<=850;a+=50) for(let b=a;b<=850;b+=50){
    r=compute(yr,two(a*1000,b*1000,{d_mpf:String(Math.min(18000,a*50)),d_mpf_s:String(Math.min(18000,b*50)),on_rent:true,d_rent:'120000',on_don:true,d_don:'5000'}));n++;
    for(const k of ['rent','don']) for(const x of Object.values(share(r,k))) if(x%1000) odd++;
    if(r.tax<r.least||r.tax>r.least+(r.least?1:0)) over++;
  }
  check('Tidy split: round incomes give round claims, HK$1 more at most','182 couples',{couples:n,odd,over},{couples:182,odd:0,over:0});

  // 4. The TVC tip stops where chargeable income runs out. 160,000 − 8,000 − 145,000 = 7,000 → 140. 390,000 → 227,000 → 20,590; 167,000 → 11,380.
  const tvc=inc=>{$('reset').click();year('2026/27');put('inc_y',inc);const t=[...doc.querySelectorAll('.adv li,.adv p,.adv div')].map(e=>e.textContent).find(x=>/TVC/.test(x))||'';return (t.match(/\d[\d,]{2,}|\b\d+\b/g)||[]).filter(x=>!/^(2027|2026|27|31|3|65)$/.test(x)).slice(0,2).join(' saves ');};
  lang('yue');
  check('TVC tip: no more than brings the tax to nil','Hand computation',{small:tvc('160000'),large:tvc('390000')},{small:'7,000 saves 140',large:'60,000 saves 9,210'});

  // 5. Provisional tax "Yes" with no amount yet: not a payment of nil. 55,500 + 56,290 = 111,790.
  const bill=()=>{const s=w.hkSheet.sheet(),rows=[...(s.left||[]),...(s.right||[]),...(s.br||[])],i=rows.findIndex(x=>x.k==='h2'&&/稅單/.test(x.t));return i<0?[]:rows.slice(i)};
  const asks=/請填已繳暫繳稅金額/,cash=()=>{const t=$('rCash').textContent,b=bill();return{total:t.includes('111,790')?111790:t.includes('71,790')?71790:0,instalments:/第一期/.test(t),asks:asks.test(t),
    exported:Number((b.find(x=>x.k==='tot')?.a||'0').replace(/,/g,'')),exportAsks:b.some(x=>asks.test(x.t||'')),exportInstalments:b.some(x=>/第一期/.test(x.t||''))};};
  $('reset').click();year('2025/26');put('inc_y','600000');click('#paidSeg [data-v="y"]');
  check('Provisional tax paid, amount blank: the total before payments, and the amount is asked for','Hand computation',cash(),{total:111790,instalments:false,asks:true,exported:111790,exportAsks:true,exportInstalments:false});
  put('c_paid','40000');
  check('Provisional tax paid: 40,000 typed','Hand computation: 71,790 = 57,718 + 14,072',{...cash(),first:$('rCash').textContent.includes('57,718'),second:$('rCash').textContent.includes('14,072')},{total:71790,instalments:true,asks:false,exported:71790,exportAsks:false,exportInstalments:true,first:true,second:true});
  put('c_paid','0');
  check('Provisional tax paid: a typed 0 is an amount','Hand computation: 111,790 = 97,718 + 14,072',{instalments:/第一期/.test($('rCash').textContent),first:$('rCash').textContent.includes('97,718'),asks:asks.test($('rCash').textContent)},{instalments:true,first:true,asks:false});
  $('reset').click();lang('en');
}
check('Warnings come from one list (the result is held back in one place only)','Source',{places:(html.match(/classList\.toggle\('stale'/g)||[]).length},{places:1});
check('Links in the dark result panel are styled for it','CSS',{rule:/\.panel a\{color:#fff/.test(html)},{rule:true});
check('No script errors on the page','jsdom',{errors:pageErrors.length?pageErrors.join(' | '):'none'},{errors:'none'});
console.log(`\n${pass} checks passed, ${fail} failed`);
if(fail)process.exitCode=1;
