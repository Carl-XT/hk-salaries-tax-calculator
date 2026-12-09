// Regression tests: runs the calculator's own engine against published worked answers.
// Usage: put this file next to index.html, run `npm install jsdom` once, then `node regression-tests.js`.
// Exits with code 1 if any check fails.
const fs=require('fs'),path=require('path');
let JSDOM;try{({JSDOM}=require('jsdom'))}catch(e){console.error('jsdom is missing. Run: npm install jsdom');process.exit(2)}
const file=process.argv[2]||path.join(__dirname,'index.html');
const html=fs.readFileSync(file,'utf8');
const w=new JSDOM(html,{runScripts:'dangerously',pretendToBeVisual:true}).window;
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

console.log(`\n${pass} checks passed, ${fail} failed`);
if(fail)process.exitCode=1;
