# 香港薪俸稅傻瓜式計算器

Hong Kong Salaries Tax Calculator, Made Easy

2025/26 · 2026/27 | Public Beta v0.1.0-beta.1 · [MIT License](LICENSE)

**[開啟計算器](https://hksalarytax.pages.dev/)** · **[下載 HTML 離線版](https://hksalarytax.pages.dev/download)** · [意見及建議](https://github.com/Carl-XT/hk-salaries-tax-calculator/issues) · [電郵](mailto:carl.xutao@outlook.com) · [已知問題](#已知問題及適用範圍) · [更新紀錄](CHANGELOG.md) · [English](#english)

**[Open calculator](https://hksalarytax.pages.dev/)** · **[Download offline HTML](https://hksalarytax.pages.dev/download)** · [Feedback](https://github.com/Carl-XT/hk-salaries-tax-calculator/issues) · [Email](mailto:carl.xutao@outlook.com) · [Known limitations](#known-limitations-and-scope) · [Changelog](CHANGELOG.md)

## 已知問題及適用範圍

- **暫未支援：** 個人入息課稅、跨境受僱入息按日數比例分攤（time apportionment）、海外入息豁免及雙重課稅寬免。本工具僅估算香港薪俸稅；累進及標準稅率已支援。
- 已計入 2025/26 一次性稅務寬減（100%，上限 $3,000）；2026/27 寬減尚未公布（預計 2027 年 2 月預算案），暫按 0 計。基本暫繳稅估算沿用 2025/26 入息及扣除。可在「下一張稅單」的進階選項獨立試算下年度入息及扣除，並比較調整後的稅單情境；正式暫繳稅仍以稅務局評稅為準。
- 所有免稅額及扣除均須符合實際法定資格、金額及申索期限。其他應評稅入息須先自行確定應課稅金額及是否應排除於租值和 MPF 基數；不支援自動計算期權收益。
- 強積金自動估算，可按糧單直接修改：直接填全年總入息時按 12 個相同月份計；用「按月幫我計」時按每份工每月計，並假設花紅集中於一個月發放。新入職免供款等情況請按糧單填寫。部分年度租住及僱主住所亦須按實際日期及文件核對。
- 複雜夫婦扣除分配未保證全局最優；部分新功能仍待補充獨立測試，真實 Safari 兼容性仍待驗證。

本工具僅供一般估算及教育用途，不構成個人稅務、法律或財務意見，亦不能代替正式報稅表或稅務局評稅。如有疑問，請向稅務局或合資格專業人士查詢。

## 為甚麼做這個工具？

原因其實很簡單：我個人覺得香港稅務局的官方薪俸稅計算器實在太古老了，用起來不太方便，UI 也不好看（有種穿越回二十年前的感覺）。

明明只是想知道自己要交多少稅，卻要先搞懂一堆免稅額、扣除項目和評稅方式。於是我就借助 AI 做了一個自己也願意用的版本（順便讓幾個 AI 互相挑錯）。

除了計稅，我也希望大家能看懂有哪些合資格的扣除可以申索，以及下一張稅單大概要交多少錢（免得收到稅單才發現自己沒有預留現金）。

這是一個免費的個人小項目，手機和電腦都能用，不需要註冊，也沒有收集薪金資料的後端（一來沒錢，二來不想碰大家的私隱）。

目前仍是測試版。有任何錯誤、批評、建議，或者單純覺得哪裏不好用，都歡迎聯絡我（有錯就改，暫時沒有客服部）。

### 功能

- 支援 2025/26、2026/27 課稅年度，自動比較累進稅率與標準稅率。
- 支援多份工作、花紅、強積金供款估算，以及僱主提供住所或合資格租金報銷的租值估算；可選填其他應評稅入息（例如已實現股份期權收益及合適的獨立董事袍金），不計入租值或自動 MPF 基數。
- 家庭免稅額、夫婦分開及合併評稅比較。
- 住宅租金、居所貸款利息、自願醫保、TVC、合資格延期年金、慈善捐款、個人進修、工作開支、長者住宿照顧及合資格輔助生育服務開支等扣除。
- 估算暫繳稅、下一張稅單及可能的退稅；支援獨立設定下一年度入息、免稅額及扣除，比較暫繳稅調整情境，並提供有條件的節稅建議。
- 支援繁體粵語、簡體中文及英文介面，淺色及深色模式。
- 匯出 PDF、CSV，或直接複製計算明細。

### 使用方式與私隱

[打開計算器](https://hksalarytax.pages.dev/)，選擇課稅年度，填寫全年總入息（唔知可以按月計），再剔適用的免稅額和扣除項目，即可查看結果。也可以[下載 HTML 離線版](https://hksalarytax.pages.dev/download)，直接在現代瀏覽器中離線使用（下載的檔案為 `HK-Salaries-Tax-Calculator.html`）；外部字型無法載入時會使用系統字型。

稅務計算在瀏覽器內完成，沒有專門收集稅務資料的後端或登入系統。表格資料透過 `localStorage` 保存在本機，可以重設表格或清除網站資料。共用裝置時請留意。Google Fonts、Cloudflare Pages 及 GitHub Pages 等服務仍可能處理一般網站存取資訊。

### 聯絡我

歡迎透過 [GitHub Issues](https://github.com/Carl-XT/hk-salaries-tax-calculator/issues) 留言，或直接電郵給我：[carl.xutao@outlook.com](mailto:carl.xutao@outlook.com)。

中文、英文，甚麼語言都可以。若發現計算錯誤，最好附上課稅年度、匿名測試數字、預期結果及官方依據（方便我和 AI 一起找出到底哪裏算錯了）。請不要附上身份證、真實稅單、薪金紀錄或其他任何敏感資料。

---

## English

**[Open calculator](https://hksalarytax.pages.dev/)** · **[Download offline HTML](https://hksalarytax.pages.dev/download)** · [Feedback](https://github.com/Carl-XT/hk-salaries-tax-calculator/issues) · [Email](mailto:carl.xutao@outlook.com) · [Known limitations](#known-limitations-and-scope) · [Changelog](CHANGELOG.md) · [中文](#香港薪俸稅傻瓜式計算器)

### Known limitations and scope

- **Not yet supported:** personal assessment, cross-border time apportionment of employment income, offshore income exemptions and double taxation relief. The calculator estimates Hong Kong salaries tax only; both progressive and standard rates are supported.
- The one-off 2025/26 reduction (100% of final tax, capped at HK$3,000) is applied. Any reduction for 2026/27 has not been announced yet (expected in the February 2027 Budget) and is taken as nil. The baseline provisional tax estimate reuses 2025/26 income and deductions; under the advanced options in **Next tax bill**, you can enter separate next-year figures and compare an adjusted scenario. Actual provisional tax is determined by the IRD.
- Allowances and deductions remain subject to actual statutory eligibility, amounts and claim deadlines. The calculator cannot determine eligibility on its own. For other assessable income, work out the taxable amount yourself, and whether it should be excluded from the rental value and MPF bases, before entering it. Share option gains are not calculated automatically.
- MPF is estimated and can be typed over from payslips: from a yearly total it assumes twelve equal months; with "Work it out by month" it follows each job's months and assumes the bonus is paid in one month. New employees exempt from early contributions should enter their payslip figure. Check actual dates and documents for part-year tenancy and employer housing.
- Global optimality is not guaranteed for very complex married-couple allocations. Some newer features still lack independent test coverage, and Safari compatibility has not yet been tested on real devices.

**Disclaimer:** For general estimation and educational purposes only. This is not personal tax, legal or financial advice, nor a substitute for an official tax return or IRD assessment. Check your eligibility, inputs and results, and consult the IRD or a qualified professional if needed.

### Why did I make this?

The reason is quite simple: I find the official Hong Kong salaries tax calculator rather dated, awkward to use, and not particularly nice to look at (a bit like travelling back twenty years).

All I wanted was to know how much tax I owed, but first I had to figure out a pile of allowances, deductions and assessment rules. So I used AI to build a version I would actually want to use (and got a few AIs to check each other's work along the way).

Besides calculating tax, I wanted it to explain which deductions might apply and roughly how much the next tax bill could be, so you aren't caught short of cash when the bill arrives.

It works on phones and computers, requires no account, and has no backend collecting your salary figures (partly because I have no budget for one, and partly because I'd rather not handle your private data).

It's a free personal project and still in beta. Bugs, criticism, suggestions, or complaints about awkward design are all welcome (I'll fix what I can; there is no customer service department yet).

### Features

- Supports the 2025/26 and 2026/27 years of assessment, comparing progressive and standard rates.
- Multiple jobs, bonuses, estimated mandatory MPF contributions, rental value estimates for employer-provided accommodation or qualifying rent reimbursement, and optional other assessable income (e.g. realised share option gains or qualifying independent director fees) excluded from rental value and automatic MPF.
- Single and married taxpayers, family allowances, and separate versus joint assessment; complex household allocations may be approximate.
- Domestic rent, home loan interest, VHIS (actual qualifying premiums, capped at HK$8,000 per insured person per year, subject to separate married-couple rules), TVC, qualifying deferred annuity premiums, charitable donations, self-education, employment expenses, elderly residential care and qualifying assisted reproductive service expenses.
- Provisional tax, estimated next tax bill and potential refunds; independent next-year income, allowance and deduction inputs for an adjusted provisional tax scenario, with conditional tax-saving tips.
- Cantonese (Traditional Chinese), Simplified Chinese and English; light and dark themes; phone and desktop layouts.
- Export to PDF or CSV (generated locally), or copy the computation details.

### How to use

[Open the calculator](https://hksalarytax.pages.dev/), select the year of assessment, enter your total income for the year (or work it out by month), and tick the allowances and deductions that apply. Download a PDF or CSV to save your results. Alternatively, [download the offline HTML file](https://hksalarytax.pages.dev/download) and open it in a modern browser. The downloaded file is named `HK-Salaries-Tax-Calculator.html`. No Node.js, Python or server required. Web fonts load from Google Fonts when online; offline, system fonts are used instead.

### Privacy

Tax calculations run in your browser, with no dedicated tax-data collection backend or login system. Form data is saved locally using `localStorage`; reset the form or clear site data to remove saved figures. Take care when using a shared device. Third-party services such as Google Fonts, Cloudflare Pages and GitHub Pages may still process standard access data (e.g. IP addresses).

### Contact

Criticism and suggestions are welcome via [GitHub Issues](https://github.com/Carl-XT/hk-salaries-tax-calculator/issues) or email: [carl.xutao@outlook.com](mailto:carl.xutao@outlook.com). Feel free to write in Chinese, English or any other language. For calculation errors, please include the year of assessment, anonymised test inputs, expected result and official reference if available (so the AIs and I can work out what went wrong). Please do not share HKID numbers, actual tax bills, salary records or any other sensitive information.

---

## 測試與維護 · Testing & maintenance

測試腳本位於 [tests/](tests/)。既有測試報告記錄版本 `1c620a8` 執行了 103 項回歸斷言、1,000 個隨機個案（兩個年度共 2,000 個結果）及 Playwright 介面與匯出掃描，全部通過。另新增 [500 個疑難案例](tests/edge_cases.py)，兩個年度共 1,000 組計算、2,450 項數值斷言全部通過（HTML Git blob `15111afb090464545b9ed0f377ddab4a535d1b91`）。另曾納入 500 筆延伸邊界及綜合個案（496 種不同原始輸入狀態），以獨立引擎重算 1,000 個凍結稅額，並在 Chromium 核對網頁引擎；全部一致。23 個逐一植入的計算錯誤全部被偵測。驗證版本為 HTML Git blob `2f1b0f57be74627492edd432d58f67e6fb509bcd`。不同版本的驗收紀錄及尚未覆蓋的情境見 [CHANGELOG.md](CHANGELOG.md) 及 [UPDATING.md](UPDATING.md)。

The test suite is available in [tests/](tests/). The recorded test run passed all 103 regression assertions, 2,000 tax comparisons and the UI/export scan on revision `1c620a8`. A separate [500-case edge suite](tests/edge_cases.py) passed all 1,000 year-specific comparisons and 2,450 numerical assertions on HTML Git blob `15111afb090464545b9ed0f377ddab4a535d1b91`. An additional 500-record extended boundary and mixed-case suite (496 distinct raw input states) was independently recalculated and checked against the browser engine: all 1,000 frozen tax amounts matched, and all 23 injected calculation mutations were detected in Chromium on HTML Git blob `2f1b0f57be74627492edd432d58f67e6fb509bcd`. See the [changelog](CHANGELOG.md) and [maintenance guide](UPDATING.md) for version-specific results and remaining coverage gaps.

```sh
npm install --no-save --package-lock=false jsdom
python3 -m pip install numpy playwright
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

[Calculator CI](.github/workflows/ci.yml) 會在推送至 main、提出 PR 時執行測試；UI 掃描發現問題會以非零退出碼結束。要阻止測試未通過的合併及分支式部署，仍須由管理員設定 main 的強制狀態檢查（`Tax calculator checks`）及禁止繞過規則。

[Calculator CI](.github/workflows/ci.yml) runs checks on pushes to main and pull requests; the UI scan exits nonzero when defects are reported. To block merges and branch-based deployments of untested changes, a repository administrator must still enforce the required status check (`Tax calculator checks`) and prevent bypass on main.

## 官方資料 · Official references

- [香港稅務局：2026/27 預算案稅務措施 FAQ](https://www.ird.gov.hk/eng/faq/budget2026_27.htm)
- [GovHK：基本及其他免稅額](https://www.gov.hk/tc/residents/taxes/salaries/allowances/allowances/allowances.htm)
- [GovHK：分開及合併評稅](https://www.gov.hk/tc/residents/taxes/salaries/salariestax/jointassessment.htm)
- [稅務局：僱主提供住所](https://www.ird.gov.hk/chi/tax/ere_house.htm)
- [自願醫保認可產品名單](https://www.vhis.gov.hk/en/consumer_corner/list-plans.html)

## 開源授權 · License

本項目免費及開源，採用 [MIT License](LICENSE)。歡迎使用、修改及分享，包括商業用途，惟須遵守原版權及許可聲明的保留要求（如果改得比我好，記得通知我）。

This project is free and open source under the [MIT License](LICENSE). Feel free to use, modify and share it, including commercially, subject to the copyright and license notice requirements (and let me know if you make it better).

Copyright © 2026 Carl Xu.
