# 香港薪俸稅傻瓜式計算器

Hong Kong Salaries Tax Calculator, Made Easy

2025/26 · 2026/27 | Public Beta v0.1.0-beta.1 · [MIT License](LICENSE)

**[開啟計算器](https://hksalarytax.pages.dev/?lang=yue)** · **[下載 HTML 離線版](https://hksalarytax.pages.dev/download)** · [GitHub 提出建議／報告問題](https://github.com/Carl-XT/hk-salaries-tax-calculator/issues) · [電郵](mailto:carl.xutao@outlook.com) · [已知問題](#已知問題及適用範圍) · [官方資料](#官方資料--official-references) · [English](#english)

## 為甚麼做這個工具？

嫌香港稅務局的薪俸稅計算器太難用，索性自己做了一個。

原本只是想知道自己要交多少稅，結果先要搞懂一堆免稅額、扣除項目和評稅方式（官方介面頗有千禧年互聯網的美感）。於是借助 AI 做了個自己也願意用的版本，順便讓幾個 AI 互相挑錯。

除了算稅，我還想知道有哪些合資格的扣除可以申索、下一張稅單大概要交多少錢，免得收到稅單才發現沒有預留現金。

**免費、開源、無廣告、毋須註冊，手機和電腦都能用。** 計算在自己的瀏覽器完成，不設收集稅務資料的後端（一來沒錢，二來不想碰大家的私隱）。

<!-- 上傳本項目真實截圖 docs/images/project-home-2026-27.png 後，取消下一行註解即可顯示。 -->
<!-- ![本項目介面 / Calculator screenshot](docs/images/project-home-2026-27.png) -->

## 有甚麼功能？

- 支援 2025/26、2026/27 課稅年度，自動比較累進稅率與標準稅率。
- 支援多份工作、花紅、強積金供款估算，以及僱主提供住所或合資格租金報銷的租值估算；可選填其他應評稅入息（例如已實現股份期權收益及合適的獨立董事袍金），不計入租值或自動 MPF 基數。
- 家庭免稅額、夫婦分開及合併評稅比較。
- 住宅租金、居所貸款利息、自願醫保、TVC、合資格延期年金、慈善捐款、個人進修、工作開支、長者住宿照顧及合資格輔助生育服務開支等扣除。
- 估算暫繳稅、下一張稅單及可能的退稅；支援獨立設定下一年度入息、免稅額及扣除，比較暫繳稅調整情境，並提供有條件的節稅建議。
- 支援繁體粵語、簡體中文及英文介面，淺色及深色模式。
- 匯出 PDF、CSV，或直接複製計算明細。

## 使用方式與私隱

[打開計算器](https://hksalarytax.pages.dev/?lang=yue)，選擇課稅年度，填寫全年總入息（不知道全年總額，可用按月輔助計算器，支援小數工作月數），再剔適用的免稅額和扣除項目，即可查看結果。也可以[下載 HTML 離線版](https://hksalarytax.pages.dev/download)，直接在現代瀏覽器中離線使用（下載的檔案為 `HK-Salaries-Tax-Calculator.html`）；使用裝置字型，毋須連接任何第三方服務。

**不保存填寫資料。** 表格只在目前頁面的記憶體內處理；計算器不會把稅務資料寫入 `localStorage`、`sessionStorage`、Cookie 或資料庫。重新整理、關閉頁面後重新開啟，均由示例數字開始；舊版在同一網站留下的計算器儲存資料會在開啟新版時移除。語言及主題選擇也不會保存。瀏覽器或作業系統的快取、記憶體交換、擴充套件及工作階段恢復並非本工具可完全控制；自行下載的 PDF／CSV 或複製的資料須自行刪除。 

線上版本的 Cloudflare Pages 及 GitHub Pages 等託管服務仍可能處理一般網站存取資訊（例如 IP 位址）；計算器本身不載入第三方資源。

## 與稅務局官方計算器有甚麼不同？

這不是要取代[稅務局官方計算器](https://www.ird.gov.hk/eng/ese/st_comp_2026_27_budget/stc.htm)，而是把稅務表格變成比較容易理解的填寫流程。官方工具仍是重要的核對依據，亦支援本項目尚未涵蓋的情況。

| | 稅務局官方計算器 | 本項目 |
| --- | --- | --- |
| 填寫方式 | 按入息、扣除及免稅額的專業表格填寫 | 預設填全年總入息、按生活情況展開相關項目 |
| 強積金 | 輸入符合資格的供款金額 | 自動估算，可按糧單修正 |
| 結果 | 按表格提交計算 | 即時更新稅款、實際稅率、月均稅款及分項明細 |
| 夫婦評稅 | 支援夫婦資料及評稅計算 | 自動比較分開及合併評稅；複雜分配可能是近似值 |
| 稅務規劃 | 官方計算及適用的追溯評稅工具 | 暫繳稅、下年度情境試算及有條件的節稅提示 |
| 使用體驗 | 傳統稅務表格 | 手機及桌面版、三語、深色模式、本機匯出 PDF/CSV |
| 特殊情況與權威性 | 官方工具，包括部分本項目尚未支援的情況 | 非官方估算，不代替正式評稅或專業判斷 |

## 已知問題及適用範圍

目前仍是測試版。一般受僱人士可用本工具估算薪俸稅，但以下情況需要額外核對，部分則尚未支援。未有具代表性的納稅人樣本驗證，不能保證實際覆蓋率或所有個案的準確性。

| 情況 | 現有限制／建議做法 |
| --- | --- |
| 不規則入息及 MPF | 全年模式假設 12 個相同月份；按月模式支援小數月數，MPF 按比例估算，花紅假設集中於一個月。月中入職離職、供款假期、收入波動、免供款及 ORSO 等，請以實際合資格雇員供款為準，手動輸入。 |
| 多份租約或租客人數變化 | 現有單一租約資料不足以精確反映年中搬家、租客人數變動及不同租期；須逐份租約核對法定扣除及上限。預付租金須按合資格租住期間核對。若同時有僱主住所，合約期及合資格期間分開輸入；不足一個月可按日數折算為小數月，實際扣除仍須核對。 |
| 年中結婚、離婚、分居或喪偶 | 單身／已婚選項不能完整表達婚姻狀態變動及其對申索資格、租金與評稅方式的影響。 |
| 一次性入息追溯評稅（Lump sum relating back） | 尚未自動計算合資格補發薪金、約滿酬金、離職／退休酬金追溯至相關期間的稅負；可參考官方計算工具（一般最多 36 個月，須符合條件）。 |
| 股份期權、RSU、股份獎勵 | 可輸入已確定的應評稅金額，但不自動判斷納稅時點、估值、成本、歸屬或跨境分攤。 |
| 遣散費、長期服務金、其他離職補償 | 不自動判斷免稅與應課稅部分；先確定應評稅金額再輸入。 |
| 認可退休計劃 | 強制供款欄主要以 MPF 為名；其他認可退休計劃須按實際合資格金額手動輸入。 |
| 僱主提供住所／報銷租金 | 每份工作可直接輸入該年度已確定的應評稅租值（包括零），留空則自動估算。部分年度、非平均薪金、多份工作及複雜住宿情況的估算需要核對。若入息已包含住所租值（例如 IR56B），避免重複計算。 |
| 傷殘父母身份 | 同住與非全年同住長者均有傷殘身份可能時，須確認實際全年同住傷殘人數；未確認的結果不可匯出。 |
| 合資格住宅租金 | 如曾手動輸入合資格租金，改動租約或僱主住所期間後須重新確認金額才可匯出。 |
| 複雜夫婦扣除及免稅額分配 | 未保證全局最優；多名受養人、院費及多種共同扣除並存時尤其需要核對。若重疊長者的傷殘身份無法確認，或超過四位重疊長者未完整比較，結果只供預覽，暫停匯出；可按實際申索分別填寫免稅額和院費，避免重複。 |
| 跨境／海外入息 | 不支援受僱性質判斷、按日數分攤、海外入息豁免、雙重課稅寬免及其他特殊來源規則。 |
| 個人入息課稅（Personal Assessment） | 暫不支援薪俸稅、物業稅及利得稅的綜合評稅。 |
| 聯名自願醫保保單 | 如與第三方共同持有保單，按法例以相等份額分攤合資格保費；可使用每名受保人的選填聯名保單輔助欄。多份保單請先合計家庭法定份額，避免重複填寫。 |
| 額外住宅扣除 | 確認符合資格後，預設以夫婦均選擇額外扣除計算當年度最高合法扣除；如只有一方符合資格或選擇，請修改選項。須核對 19 年累計年限及實際書面選擇；當年最低稅款不一定是跨年度最優。 |
| 其他申索資格 | 不自動核實法定資格、申索期限、供樓利息或額外住宅扣除的累計申索年限，以及其他納稅人是否已申索同一受養人。 |
| 未公布／未立法的政策 | 2025/26 寬減已計入（100%，上限 HK$3,000）；2026/27 寬減未公布，暫按 0 計。2026 年施政報告提出的合資格第二名及其後子女免稅額、額外新生子女免稅額各增至 HK$160,000 的建議，在確認立法生效前不納入。 |
| 暫繳稅及稅單 | 只屬估算；年中入職等情況可能須按全年入息折算，現有基準並不自動處理。實際已評稅、已繳金額、寬減、緩繳及到期日均以稅務局通知書為準。 |
| 瀏覽器及安全 | 真實 Safari／微信內置瀏覽器兼容性與完整安全審計尚待驗證；自動化測試不等同全面驗證。 |

以上是一般薪俸稅工具的適用邊界，不代表所有情況都需要在下一版本新增功能。對於複雜個案，建議參考[稅務局官方計算器](https://www.ird.gov.hk/eng/ese/st_comp_2026_27_budget/stc.htm)及相關指引。

本工具僅供一般估算及教育用途，不構成個人稅務、法律或財務意見，亦不能代替正式報稅表或稅務局評稅。如有疑問，請向稅務局或合資格專業人士查詢。

## 聯絡我

目前還是測試版，有錯就改（暫時沒有客服部）。歡迎透過 [GitHub Issues](https://github.com/Carl-XT/hk-salaries-tax-calculator/issues) 留言，或直接電郵給我：[carl.xutao@outlook.com](mailto:carl.xutao@outlook.com)。

中文、英文，甚麼語言都可以。若發現計算錯誤，最好附上課稅年度、匿名測試數字、預期結果及官方依據（方便我和 AI 一起找出到底哪裏算錯了）。請不要附上身份證、真實稅單、薪金紀錄或其他任何敏感資料。

---

## English

**Hong Kong Salaries Tax Calculator**

Estimate your salaries tax and see how much to set aside for your next bill. Covers 2025/26 and 2026/27, including provisional tax.

**[Open calculator in English](https://hksalarytax.pages.dev/?lang=en)** · **[Download offline HTML](https://hksalarytax.pages.dev/download)**

![Example bill in HK dollars. Final tax of 21,160 less 10,000 already paid, plus provisional tax of 21,950, gives an estimated bill of 33,110.](docs/images/next-tax-bill.svg)

*Why can my next bill be higher than this year’s tax?* In this example, the bill settles the balance for 2025/26 and includes a provisional payment for 2026/27. [IRD worked example 1](https://www.ird.gov.hk/eng/pdf/2026/example2627.pdf)

### Why did I make this?

I found Hong Kong's official salaries tax calculator awkward to use, so I built my own.

I just wanted to know how much tax I owed, but first I had to work my way through allowances, deductions and assessment rules (the official interface has a certain early-2000s internet charm). With some help from AI, I built a version I would actually want to use, then got a few AIs to check one another's work.

I also wanted to understand which deductions might apply and how much cash to set aside for the next tax bill.

**Free, open source, ad-free, no account required, on phones and computers.** Calculations run in your own browser, with no backend collecting tax figures (partly because I have no budget for one, and partly because I'd rather not handle your private data).

### Features

- Supports the 2025/26 and 2026/27 years of assessment, comparing progressive and standard rates.
- Multiple jobs, bonuses, estimated mandatory MPF contributions, rental value estimates for employer-provided accommodation or qualifying rent reimbursement, and optional other assessable income (e.g. realised share option gains or qualifying independent director fees) excluded from rental value and automatic MPF.
- Single and married taxpayers, family allowances, and separate versus joint assessment; complex household allocations may be approximate.
- Domestic rent, home loan interest, VHIS (actual qualifying premiums, capped at HK$8,000 per insured person per year, subject to separate married-couple rules), TVC, qualifying deferred annuity premiums, charitable donations, self-education, employment expenses, elderly residential care and qualifying assisted reproductive service expenses.
- Provisional tax, estimated next tax bill and potential refunds; independent next-year income, allowance and deduction inputs for an adjusted provisional tax scenario, with conditional tax-saving tips.
- Cantonese (Traditional Chinese), Simplified Chinese and English; light and dark themes; phone and desktop layouts.
- Export to PDF or CSV (generated locally), or copy the computation details.

The test suite checks published IRD examples and independently recalculates test cases. [CI results](https://github.com/Carl-XT/hk-salaries-tax-calculator/actions/workflows/ci.yml) · [Known limitations](#known-limitations-and-scope) · [Official references](#官方資料--official-references)

### How to use

[Open the calculator](https://hksalarytax.pages.dev/?lang=en), select the year of assessment, enter your total income for the year (or use the monthly helper, which supports fractional working months), and tick the allowances and deductions that apply. Download a PDF or CSV to save your results. Alternatively, [download the offline HTML file](https://hksalarytax.pages.dev/download) and open it in a modern browser. The downloaded file is named `HK-Salaries-Tax-Calculator.html`. No Node.js, Python or server required. Device fonts are used; the calculator does not load third-party resources.

### Privacy

**No form data is saved.** The calculator keeps your entries only in the current page's memory and does not write tax data to `localStorage`, `sessionStorage`, cookies or a database. Reloading or reopening starts with sample figures. Legacy calculator storage on the same origin is removed when the new version opens. Language and theme preferences are not persisted either. Browser or OS caches, memory swapping, extensions and session restoration are outside the calculator's full control; downloaded PDFs/CSVs and clipboard copies must be managed separately. 

Hosting providers such as Cloudflare Pages and GitHub Pages may still process standard access data (e.g. IP addresses). The calculator itself loads no third-party resources.

### Interface comparison

This project is meant to make tax rules easier to navigate, not to replace the [official IRD calculator](https://www.ird.gov.hk/eng/ese/st_comp_2026_27_budget/stc.htm), which remains an important reference and supports some cases not covered here.

| | Official IRD calculator | This project |
| --- | --- | --- |
| Inputs | Tax-form categories and fields | Annual income first; relevant sections expand on demand |
| MPF | Enter eligible contributions | Estimate automatically; override from payslips |
| Results | Submit form for computation | Live tax estimate, effective rate, monthly average and breakdown |
| Married couples | Household inputs and assessment calculations | Compares separate and joint assessment; complex allocations may be approximate |
| Planning | Official computation, including applicable relating-back tools | Provisional tax scenarios and conditional tax-saving tips |
| Interface | Traditional tax form | Responsive layout, three languages, dark mode, local PDF/CSV exports |
| Authority and special cases | Official tool, including some cases not supported here | Unofficial estimate, not a substitute for assessment or professional judgement |

### Known limitations and scope

This is still a beta. It is intended for general salaries tax estimates; the following cases need extra care or are not supported. No representative taxpayer dataset has established a coverage rate or guaranteed accuracy for every case.

| Situation | Current limitation / recommended action |
| --- | --- |
| Irregular income and MPF | Annual mode assumes twelve equal months; monthly mode supports fractional months and prorates estimated MPF, assuming a single bonus month. Use actual eligible employee contributions for partial months, contribution holidays, variable pay, exempt employees or ORSO. |
| Multiple tenancies or changing co-tenants | A single tenancy entry cannot precisely represent moves, changes in co-tenants or differing tenancy periods. Check each qualifying tenancy and the statutory ceilings separately; check prepaid rent against the qualifying rental period. With employer housing, the contractual and eligible periods are entered separately; prorate incomplete months using actual days. |
| Changes in marital status during the year | Single/married inputs cannot fully represent marriage, divorce, separation or widowhood and their effects on eligibility, rent and assessment method. |
| Lump sum relating back | Does not automatically calculate qualifying back pay, gratuities or termination/retirement awards related back to earlier periods; see the official tool (normally up to 36 months, subject to eligibility). |
| Share options, RSUs and stock awards | Enter taxable amounts already determined; the tool does not establish taxable timing, valuation, costs, vesting or cross-border allocation. |
| Severance, long-service and termination payments | Does not determine which components are exempt or taxable. Determine taxable amounts before entering them. |
| Recognised retirement schemes | The mandatory contribution field is labelled MPF; enter actual eligible contributions for other recognised schemes manually. |
| Employer-provided housing or rent reimbursement | Enter a known final taxable rental value for each job and year (including zero), or leave it blank for an estimate. Estimates need checking for part-year benefits, irregular pay, multiple jobs or complex accommodation. Avoid double-counting a rental value already included in assessable income (e.g. IR56B). |
| Joint VHIS policies | Equal statutory shares apply to jointly held policies; use the optional helper per insured person. For multiple policies, combine the household's statutory shares and avoid duplication. |
| Additional housing deduction | Once eligibility is confirmed, both spouses elect by default for maximum current-year relief; change the selection if only one qualifies or elects. Check the cumulative 19-year limit and actual written elections. Current-year minimisation is not lifetime optimisation. |
| Disabled parent identity | Where disability could belong to either co-resident or other qualifying parents, confirm the actual number who lived with you all year. Unresolved cases cannot be exported. |
| Eligible domestic rent | If the eligible rent was entered manually, changes to the tenancy or employer-housing periods require confirmation before export. |
| Complex married-couple allocations | Global optimality is not guaranteed, particularly with overlapping dependant allowances, care fees and multiple shared deductions. Unresolved disability identity or more than four overlapping care-home claims block export; enter the actual non-overlapping claims instead. |
| Cross-border / offshore employment income | No employment-source determination, time apportionment, offshore exemptions, double-tax relief or other special source rules. |
| Personal assessment | No combined assessment of salaries tax, property tax and profits tax. |
| Eligibility and claim history | Statutory eligibility, deadlines, lifetime claim limits for home loan interest and additional housing deductions, and claims by other taxpayers must be checked independently. |
| Unannounced or unenacted measures | The 2025/26 reduction is included (100%, capped at HK$3,000); the 2026/27 reduction is not yet announced and is assumed nil. The 2026 Policy Address proposal to raise both the child allowance and the additional newborn allowance to HK$160,000 each for eligible second and subsequent children is excluded pending confirmation of enactment and commencement. |
| Provisional tax and tax bills | Estimates only. The baseline does not automatically annualise part-year earnings where required. Actual assessments, payments, reductions, holdovers and due dates depend on the IRD notice. |
| Browser and security assurance | Real-device Safari/WeChat compatibility and a comprehensive security audit remain to be verified; automated tests are not exhaustive. |

These are scope boundaries, not a promise to implement every special case. For complex cases, refer to the [official IRD calculator](https://www.ird.gov.hk/eng/ese/st_comp_2026_27_budget/stc.htm) and guidance.

**Disclaimer:** For general estimation and educational purposes only. This is not personal tax, legal or financial advice, nor a substitute for an official tax return or IRD assessment. Check your eligibility, inputs and results, and consult the IRD or a qualified professional if needed.

### Contact

Still in beta; bugs, criticism and suggestions are welcome (there is no customer service department yet) via [GitHub Issues](https://github.com/Carl-XT/hk-salaries-tax-calculator/issues) or email: [carl.xutao@outlook.com](mailto:carl.xutao@outlook.com). Feel free to write in Chinese, English or any other language. For calculation errors, please include the year of assessment, anonymised test inputs, expected result and official reference if available (so the AIs and I can work out what went wrong). Please do not share HKID numbers, actual tax bills, salary records or any other sensitive information.

---

## 測試與維護 · Testing & maintenance

這個項目不是算出幾個看似合理的數字就算完成。測試包括官方例子、HKICPA M14（2024 年 12 月至 2026 年 6 月）歷屆試題的數值基準、邊界個案、獨立引擎重算、故意植入錯誤的變異測試，以及瀏覽器介面和匯出檢查。另有 4,356 組夫妻收入及傷殘父母身份的獨立枚舉測試。歷屆試題的指定申索分配與自動慳稅方案分開測試；年中婚姻變化只驗證分段租金公式，未支援整體個案。

Testing includes official worked examples, numerical benchmarks derived from HKICPA M14 exam answers (Dec 2024–Jun 2026), boundary cases, independent-engine comparisons, mutation checks, and browser and export checks. A further 4,356 combinations independently enumerate lawful family allocations for mixed co-resident and non-co-resident disabled parents. Specified claims are tested separately from automatic tax optimisation. For a mid-year marriage, only the period-specific rent components are tested; the full scenario is not supported. Passing these tests is not a guarantee of correctness for every taxpayer.

[最新 CI 紀錄 / CI results](https://github.com/Carl-XT/hk-salaries-tax-calculator/actions/workflows/ci.yml) · [更新紀錄 / Changelog](CHANGELOG.md) · [維護指南 / Maintenance guide](UPDATING.md) · [測試源碼 / Test suite](tests/)

<details>
<summary>歷史驗收紀錄及本機測試指令 / Historical test records and local test commands</summary>

測試腳本位於 [tests/](tests/)。既有測試報告記錄版本 `1c620a8` 執行了 103 項回歸斷言、1,000 個隨機個案（兩個年度共 2,000 個結果）及 Playwright 介面與匯出掃描，全部通過。另新增 [500 個疑難案例](tests/edge_cases.py)，兩個年度共 1,000 組計算、2,450 項數值斷言全部通過（HTML Git blob `15111afb090464545b9ed0f377ddab4a535d1b91`）。另曾納入 500 筆延伸邊界及綜合個案（496 種不同原始輸入狀態），以獨立引擎重算 1,000 個凍結稅額，並在 Chromium 核對網頁引擎；全部一致。23 個逐一植入的計算錯誤全部被偵測。驗證版本為 HTML Git blob `2f1b0f57be74627492edd432d58f67e6fb509bcd`。不同版本的驗收紀錄及尚未覆蓋的情境見 [CHANGELOG.md](CHANGELOG.md) 及 [UPDATING.md](UPDATING.md)。

The test suite is available in [tests/](tests/). The recorded test run passed all 103 regression assertions, 2,000 tax comparisons and the UI/export scan on revision `1c620a8`. A separate [500-case edge suite](tests/edge_cases.py) passed all 1,000 year-specific comparisons and 2,450 numerical assertions on HTML Git blob `15111afb090464545b9ed0f377ddab4a535d1b91`. An additional 500-record extended boundary and mixed-case suite (496 distinct raw input states) was independently recalculated and checked against the browser engine: all 1,000 frozen tax amounts matched, and all 23 injected calculation mutations were detected in Chromium on HTML Git blob `2f1b0f57be74627492edd432d58f67e6fb509bcd`. See the [changelog](CHANGELOG.md) and [maintenance guide](UPDATING.md) for version-specific results and remaining coverage gaps.

```sh
npm install --no-save --package-lock=false jsdom@26.1.0
python3 -m pip install numpy==2.3.5 playwright==1.57.0
python3 -m playwright install chromium
node tests/regression-tests.js
python3 tests/engine3.py 1000
python3 tests/ui_scan.py
python3 tests/edge_cases.py
node tests/edge-cases.js
python3 tests/edge_cases_extended.py
python3 tests/mutation_check.py
```

UI testing also requires `pdfinfo` (poppler-utils).

目前測試目錄已整理為 8 個文件：保留 500 個專項案例；[延伸案例基準](tests/edge-cases.json) 移除 4 筆完全重複的輸入及預期答案，保留 496 種情境（兩年度共 992 次比對）。獨立引擎及變異測試共用同一 Node 執行器，介面、暫繳稅、停用欄位及匯出檢查合併至 `ui_scan.py`。歷史驗收紀錄仍按當時版本及案例數記載。

The suite now contains eight files. All 500 specialised cases remain; the [extended frozen baseline](tests/edge-cases.json) removes four identical input/expected-result records, retaining 496 distinct cases (992 year-specific comparisons). The independent engine and mutation checks share one Node runner; UI, provisional-tax, inactive-input and export checks run through `ui_scan.py`. Historical results retain their original revisions and counts.

已修正停用扣除項目後殘留錯誤輸入阻止匯出的問題；保留最後有效數值，摺疊但仍適用的欄位仍須通過驗證。HTML Git blob `d022d22f15a22d84cfaaab1547121da3d6115752` 的 Chromium 驗證：123/123 回歸斷言、兩套案例共 2,000/2,000 次稅額比對及 2,450/2,450 項專項斷言通過，並通過停用欄位及 PDF/CSV 下載測試。

Fixed export blocking caused by invalid drafts in disabled fields. The last valid value is retained; collapsed but applicable inputs still require validation. Chromium verification of HTML Git blob `d022d22f15a22d84cfaaab1547121da3d6115752`: 123/123 regression assertions, 2,000/2,000 tax comparisons across both case suites, 2,450/2,450 specialised assertions, and inactive-field and PDF/CSV download checks passed.

[Calculator CI](.github/workflows/ci.yml) 會在推送至 main、提出 PR 時執行測試；UI 掃描發現問題會以非零退出碼結束。main 已設強制 PR 及狀態檢查（`Tax calculator checks`），並限制強制推送、刪除及繞過；測試通過並不等同正式稅務或安全認證。

[Calculator CI](.github/workflows/ci.yml) runs checks on pushes to main and pull requests; the UI scan exits nonzero when defects are reported. The main branch requires pull requests and the `Tax calculator checks` status check, and restricts force-pushes, deletion and bypass. Passing tests is not formal tax or security certification.

</details>

## 官方資料 · Official references

以下按主題集中列出計算器、維護文件及測試所引用的官方資料，另附重要資格及特殊個案指引。法例與稅務局最新公布為準。  
Official sources cited by the calculator, maintenance guide and tests, together with related eligibility and special-case guidance. The legislation and latest IRD guidance prevail.

### 稅率、免稅額及官方計算器 · Rates, allowances and official calculators

- [香港法例第112章《稅務條例》 / Inland Revenue Ordinance (Cap. 112)](https://www.elegislation.gov.hk/hk/cap112)
- [稅務局：個人稅務資料 / IRD individual tax information](https://www.ird.gov.hk/eng/tax/ind.htm)
- [免稅額、扣除及稅率表 / Allowances, deductions and tax rate table (PAM 61(e))](https://www.ird.gov.hk/eng/pdf/pam61e.pdf)
- [GovHK：基本及其他免稅額 / Basic and other allowances](https://www.gov.hk/tc/residents/taxes/salaries/allowances/allowances/allowances.htm)
- [傷殘受養人免稅額 / Disabled dependant allowance](https://www.gov.hk/tc/residents/taxes/salaries/allowances/allowances/allowances.htm#dpa)
- [GovHK：分開及合併評稅 / Separate and joint assessment](https://www.gov.hk/tc/residents/taxes/salaries/salariestax/jointassessment.htm)
- [2025/26 官方薪俸稅計算器 / Official salaries tax calculator](https://www.ird.gov.hk/eng/ese/st_comp_2025_26/stc.htm)
- [2026/27 官方薪俸稅計算器（英文） / Official salaries tax calculator (English)](https://www.ird.gov.hk/eng/ese/st_comp_2026_27_budget/stc.htm)
- [2026/27 官方薪俸稅計算器（中文） / Official salaries tax calculator (Chinese)](https://www.ird.gov.hk/chi/ese/st_comp_2026_27/cstcfrm.htm)
- [2026/27 預算案稅務措施 FAQ / Budget tax measures FAQ](https://www.ird.gov.hk/eng/faq/budget2026_27.htm)
- [2026/27 預算案計算例子（回歸測試依據） / Budget worked examples (regression test source)](https://www.ird.gov.hk/eng/pdf/2026/example2627.pdf)
- [2025 年施政報告稅務措施 / 2025 Policy Address tax measures](https://www.ird.gov.hk/eng/tax/policyaddress2025.htm)
- [2026 年施政報告稅務建議 / 2026 Policy Address tax proposals](https://www.ird.gov.hk/eng/tax/policyaddress2026.htm)
- [2026 年施政報告稅務建議 FAQ / Policy proposals FAQ](https://www.ird.gov.hk/eng/faq/policyaddress2026.htm)

### 入息、住所福利及特殊情況 · Income, housing benefits and special cases

- [稅務局：應評稅入息 / Assessable income](https://www.ird.gov.hk/eng/tax/ere_inc.htm)
- [稅務局：僱主提供住所（中文） / Employer-provided residence (Chinese)](https://www.ird.gov.hk/chi/tax/ere_house.htm)
- [稅務局：僱主提供住所（英文） / Employer-provided residence (English)](https://www.ird.gov.hk/eng/tax/ere_house.htm)
- [稅務局小冊子 / IRD pamphlet PAM 40(e)](https://www.ird.gov.hk/eng/pdf/pam40e.pdf)
- [稅務局小冊子 / IRD pamphlet PAM 39(e)](https://www.ird.gov.hk/eng/pdf/pam39e.pdf)
- [來港工作人士薪俸稅指南 / Salaries tax guide for people coming to work in Hong Kong](https://www.ird.gov.hk/eng/pdf/pam42e.pdf)
- [取消退休計劃對沖安排涉及的薪俸稅問題 / Tax issues arising from abolition of the offsetting arrangement](https://www.ird.gov.hk/eng/tax/abo_offset.htm)
- [薪俸稅報稅指引 / Salaries tax return guidance](https://www.ird.gov.hk/eng/pdf/bir60_st_e.pdf)

### 強積金及退休計劃 · MPF and retirement schemes

- [積金局：僱員強制性供款 / MPFA mandatory contributions for employees](https://www.mpfa.org.hk/en/MPF-system/mandatory-contributions/employees)
- [合資格年金保費及可扣稅強積金自願性供款 FAQ / QDAP and TVC FAQ](https://www.ird.gov.hk/eng/faq/annuity_qp.htm)
- [稅務局小冊子索引（包括認可退休計劃供款扣除指引） / IRD pamphlets, including retirement scheme contribution deductions](https://www.ird.gov.hk/eng/paf/pam.htm)

### 住宅租金及居所貸款利息 · Domestic rent and home loan interest

- [住宅租金扣除 FAQ / Domestic rent deduction FAQ](https://www.ird.gov.hk/eng/faq/domestic_rent.htm)
- [住宅租金扣除例子 / Domestic rent worked examples](https://www.ird.gov.hk/eng/tax/budget/eg_domestic_rent.htm)
- [GovHK：居所貸款利息 / Home loan interest](https://www.gov.hk/tc/residents/taxes/salaries/allowances/deductions/homeloan.htm)
- [居所貸款利息 FAQ / Home loan interest FAQ](https://www.ird.gov.hk/eng/faq/hli_basic.htm)
- [居所貸款利息不同情況例子 / Home loan interest scenarios](https://www.ird.gov.hk/eng/tax/ind_hli_scen.htm)
- [額外居所貸款利息及住宅租金扣除例子 / Additional housing deduction examples](https://www.ird.gov.hk/eng/tax/eg_ahli.htm)

### 其他扣除 · Other deductions

- [認可慈善捐款（中文 FAQ） / Approved charitable donations (Chinese FAQ)](https://www.ird.gov.hk/chi/faq/adc.htm)
- [認可慈善捐款（英文） / Approved charitable donations (English)](https://www.ird.gov.hk/eng/tax/adc.htm)
- [稅務條例釋義及執行指引第37號：認可慈善捐款 / DIPN 37: Approved charitable donations](https://www.ird.gov.hk/eng/pdf/dipn37.pdf)
- [獲豁免繳稅慈善機構名單 / List of tax-exempt charities](https://www.ird.gov.hk/eng/pdf/s88list_emb.pdf)
- [GovHK：個人進修開支 / Self-education expenses](https://www.gov.hk/tc/residents/taxes/salaries/allowances/deductions/selfeducation.htm)
- [個人進修開支 FAQ / Self-education expenses FAQ](https://www.ird.gov.hk/eng/faq/see.htm)
- [自願醫保保費扣除 FAQ / VHIS qualifying premiums FAQ](https://www.ird.gov.hk/eng/faq/vhis_qp.htm)
- [個人稅務網站：自願醫保 / Individual Tax Portal: VHIS](https://itp.etax.ird.gov.hk/fe/pw/ntp/static/itp/en_us/vhis.htm)
- [自願醫保認可產品名單 / Certified VHIS plans](https://www.vhis.gov.hk/en/consumer_corner/list-plans.html)
- [GovHK：長者住宿照顧開支 / Elderly residential care expenses](https://www.gov.hk/tc/residents/taxes/salaries/allowances/deductions/elderly.htm)
- [輔助生育服務開支 / Assisted reproductive service expenses](https://www.ird.gov.hk/eng/tax/ars.htm)

### 暫繳稅、稅單及一般指引 · Provisional tax, bills and general guidance

- [GovHK：暫繳稅緩繳 / Holding over provisional tax](https://www.gov.hk/tc/residents/taxes/taxfiling/object/provisional.htm)
- [稅務局：暫繳稅緩繳 FAQ / Holding over provisional tax FAQ](https://www.ird.gov.hk/chi/faq/hpt.htm)
- [稅務局常見問題索引 / IRD FAQ index](https://www.ird.gov.hk/eng/faq/all.htm)
- [GovHK 稅務資料（簡體） / GovHK tax information (Simplified Chinese)](https://www.gov.hk/sc/residents/taxes/)
- [GovHK 稅務資料（英文） / GovHK tax information (English)](https://www.gov.hk/en/residents/taxes/)

## 開源授權 · License

本項目免費及開源，採用 [MIT License](LICENSE)。歡迎使用、修改及分享，包括商業用途，惟須遵守原版權及許可聲明的保留要求（如果改得比我好，記得通知我）。

This project is free and open source under the [MIT License](LICENSE). Feel free to use, modify and share it, including commercially, subject to the copyright and license notice requirements (and let me know if you make it better).

Copyright © 2026 Carl Xu.
