# 詳細文件 · Project details

[返回項目首頁 / Back to README](README.md) · [直接使用 / Open calculator](https://hksalarytax.pages.dev/)

完整私隱聲明及安全分析直接在 [README](README.md#私隱聲明及安全分析) 公開展示。 / The complete privacy and security statement is displayed directly in the [README](README.md#privacy-and-security).

## 完整功能 · Full features


<details>
<summary>完整功能及支援的稅務情況</summary>

- 支援 2020/21 至 2026/27 課稅年度，按各年度適用稅率、免稅額、扣除生效日期及寬減計算；全部年度集中在同一個選單，預設為 2026/27。
- 只需輸入 4 月 1 日至翌年 3 月 31 日的全年總入息（包括多份工作、花紅等），支援強積金供款估算，以及僱主提供住所或合資格租金報銷的租值估算；可選填其他應評稅入息（例如已實現股份期權收益及合適的獨立董事袍金），不計入租值或自動 MPF 基數。
- 家庭免稅額、年中婚姻變動的本人評稅及合資格年內結婚夫婦的全年入息比較（須確認實際合資格申索）、自動比較夫婦分開及合併評稅，並在支援範圍內尋找較省稅的合資格申索分配；傷殘父母身份不明確時，須先確認全年同住的傷殘人數。
- 住宅租金（包括不重疊的多份租約分段、已核實扣除額及指定申索分配）、居所貸款利息（包括按本人／配偶直接輸入已核實扣除額）、自願醫保、TVC、合資格延期年金、慈善捐款、個人進修、工作開支、長者住宿照顧及合資格輔助生育服務開支等扣除。支援夫婦各自選擇額外住宅扣除、聯名自願醫保保費的法定份額，以及實際合資格租金的重新確認。
- 就現行 2025/26 最終評稅及 2026/27 暫繳稅週期，估算下一張稅單及可能的退稅；支援獨立設定下一年度入息、免稅額及扣除，比較暫繳稅調整情境，並提供有條件的節稅建議。
- 支援繁體粵語、簡體中文及英文介面，淺色及深色模式。
- 匯出 PDF、CSV，或直接複製計算明細。

</details>

<details>
<summary>Full feature list and supported tax scenarios</summary>

- Supports 2020/21 through 2026/27, applying year-specific allowances, deduction commencement dates, rates and reductions; one year selector, defaulting to 2026/27.
- Annual income only (1 April to 31 March, including all jobs and bonuses), estimated mandatory MPF contributions, rental value estimates for employer-provided accommodation or qualifying rent reimbursement, and optional other assessable income (e.g. realised share option gains or qualifying independent director fees) excluded from rental value and automatic MPF.
- Single and married taxpayers, individual computation for marital changes and full-year income comparison for eligible couples marrying during the year, with confirmed eligibility, family allowances, and automatic comparison of separate versus joint assessment and eligible claim allocations within the supported scope. Confirm the actual number of disabled parents living with you all year when their identity is ambiguous; complex household allocations may be approximate.
- Domestic rent (including sequential tenancy segments, verified deduction inputs and agreed claimant allocation), home loan interest (including direct verified deductions for each spouse), VHIS (actual qualifying premiums, capped at HK$8,000 per insured person per year, subject to separate married-couple rules), TVC, qualifying deferred annuity premiums, charitable donations, self-education, employment expenses, elderly residential care and qualifying assisted reproductive service expenses. Supports individual additional housing deduction elections, statutory shares of jointly held VHIS policies, and reconfirmation of manually entered eligible rent.
- For the current 2025/26 final assessment and 2026/27 provisional tax cycle, estimate the next bill and potential refunds; independent next-year income, allowance and deduction inputs for an adjusted provisional tax scenario, with conditional tax-saving tips.
- Cantonese (Traditional Chinese), Simplified Chinese and English; light and dark themes; phone and desktop layouts.
- Export to PDF or CSV (generated locally), or copy the computation details.

The test suite checks published IRD examples and independently recalculates test cases. [CI results](https://github.com/Carl-XT/hk-salaries-tax-calculator/actions/workflows/ci.yml) · [Known limitations](README.md#known-limitations-and-scope) · [Official references](README.md#官方資料--official-references)

</details>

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

## 測試與維護 · Testing & maintenance

這個項目不是算出幾個看似合理的數字就算完成。測試包括官方例子、HKICPA M14（2024 年 12 月至 2026 年 6 月）歷屆試題的數值基準、邊界個案、獨立引擎重算、故意植入錯誤的變異測試，以及瀏覽器介面和匯出檢查。包括 4,356 組夫妻收入及傷殘父母身份的獨立枚舉測試、5,000 組歷史年度獨立比較，以及 50 組大家庭收入情境（每組比較 12,800 種離散合法分配）。歷屆試題的指定申索分配與自動慳稅方案分開測試，亦涵蓋官方多份租約示例、年中婚姻變動及已核實住宅扣除。

Testing includes official worked examples, numerical benchmarks derived from HKICPA M14 exam answers (Dec 2024–Jun 2026), boundary cases, independent-engine comparisons, mutation checks, and browser and export checks. A further 4,356 combinations independently enumerate lawful family allocations for mixed co-resident and non-co-resident disabled parents. Specified claims are tested separately from automatic tax optimisation. Includes 50 large-household income scenarios (12,800 discrete lawful allocations per scenario), 5,000 independent historical-year comparisons, official sequential-tenancy examples and individual claims in years of marital change; eligible couples marrying during the year can compare full-year incomes using verified housing claims; other marital-transition scenarios remain limited. Passing these tests is not a guarantee of correctness for every taxpayer.

[最新 CI 紀錄 / CI results](https://github.com/Carl-XT/hk-salaries-tax-calculator/actions/workflows/ci.yml) · [發佈一致性檢查 / Deployment parity](https://github.com/Carl-XT/hk-salaries-tax-calculator/actions/workflows/deployment.yml) · [更新紀錄 / Changelog](CHANGELOG.md) · [維護指南 / Maintenance guide](UPDATING.md) · [測試源碼 / Test suite](tests/)

<details>
<summary>歷史驗收紀錄及本機測試指令 / Historical test records and local test commands</summary>

測試腳本位於 [tests/](tests/)。歷史驗收包括 103 項回歸斷言及 2,000 次稅額比對（`1c620a8`）、1,000 次專項稅額比對及 2,450 項數值斷言（HTML Git blob `15111afb090464545b9ed0f377ddab4a535d1b91`），以及 1,000 次延伸案例比對及 23/23 變異偵測（HTML Git blob `2f1b0f57be74627492edd432d58f67e6fb509bcd`）。各次結果均為當時版本的驗收紀錄，詳見 [CHANGELOG.md](CHANGELOG.md) 及 [UPDATING.md](UPDATING.md)。

Historical [test suite](tests/) results include 103 regression assertions and 2,000 tax comparisons (`1c620a8`), 1,000 specialised comparisons and 2,450 numerical assertions (HTML Git blob `15111afb090464545b9ed0f377ddab4a535d1b91`), and 1,000 extended comparisons with 23/23 detected mutations (HTML Git blob `2f1b0f57be74627492edd432d58f67e6fb509bcd`). These results apply to their recorded revisions; see the [changelog](CHANGELOG.md) and [maintenance guide](UPDATING.md).

```sh
npm ci --prefix tests
python3 -m pip install --require-hashes -r tests/requirements.txt
python3 -m playwright install chromium
python3 tests/csp_hash.py
node tests/regression-tests.js
python3 tests/engine3.py 1000
python3 tests/ui_scan.py
python3 tests/edge_cases.py
node tests/edge-cases.js
python3 tests/edge_cases_extended.py
python3 tests/mutation_check.py
```

介面及匯出測試亦需要 `pdfinfo`（poppler-utils）及適用的中日韓字型（CI 使用 fonts-noto-cjk）。

UI and export testing also require `pdfinfo` (poppler-utils) and suitable CJK fonts (CI uses fonts-noto-cjk).

目前測試目錄：保留 500 個專項案例；[延伸案例基準](tests/edge-cases.json) 移除 4 筆完全重複的輸入及預期答案，保留 496 種情境（兩年度共 992 次比對）。獨立引擎及變異測試共用同一 Node 執行器，介面、暫繳稅、停用欄位及匯出檢查合併至 `ui_scan.py`。歷史驗收紀錄仍按當時版本及案例數記載。

All 500 specialised cases remain; the [extended frozen baseline](tests/edge-cases.json) removes four identical input/expected-result records, retaining 496 distinct cases (992 year-specific comparisons). The independent engine and mutation checks share one Node runner; UI, provisional-tax, inactive-input and export checks run through `ui_scan.py`. Historical results retain their original revisions and counts.

已修正停用扣除項目後殘留錯誤輸入阻止匯出的問題；保留最後有效數值，摺疊但仍適用的欄位仍須通過驗證。HTML Git blob `d022d22f15a22d84cfaaab1547121da3d6115752` 的 Chromium 驗證：123/123 回歸斷言、兩套案例共 2,000/2,000 次稅額比對及 2,450/2,450 項專項斷言通過，並通過停用欄位及 PDF/CSV 下載測試。

Fixed export blocking caused by invalid drafts in disabled fields. The last valid value is retained; collapsed but applicable inputs still require validation. Chromium verification of HTML Git blob `d022d22f15a22d84cfaaab1547121da3d6115752`: 123/123 regression assertions, 2,000/2,000 tax comparisons across both case suites, 2,450/2,450 specialised assertions, and inactive-field and PDF/CSV download checks passed.

[Calculator CI](.github/workflows/ci.yml) 會在推送至 main、提出 PR 時執行測試；UI 掃描發現問題會以非零退出碼結束。main 已設強制 PR 及狀態檢查（`Tax calculator checks`），並限制強制推送、刪除及繞過；測試通過並不等同正式稅務或安全認證。

[Calculator CI](.github/workflows/ci.yml) runs checks on pushes to main and pull requests; the UI scan exits nonzero when defects are reported. The main branch requires pull requests and the `Tax calculator checks` status check, and restricts force-pushes, deletion and bypass. Passing tests is not formal tax or security certification.

</details>
