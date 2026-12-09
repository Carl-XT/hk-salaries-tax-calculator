# 香港薪俸稅傻瓜式計算器

Hong Kong Salaries Tax Calculator, Made Easy

2020/21–2026/27 | Public Beta v0.1.0-beta.2 · [MIT License](LICENSE)

**直接使用： [粵語](https://hksalarytax.pages.dev/?lang=yue) · [简体中文](https://hksalarytax.pages.dev/?lang=hans) · [English](https://hksalarytax.pages.dev/?lang=en)**

**[下載 HTML 離線版](https://hksalarytax.pages.dev/download)** · [已知問題](#已知問題及適用範圍) · [官方資料](#官方資料--official-references) · [問題及建議](https://github.com/Carl-XT/hk-salaries-tax-calculator/issues) · [简体中文说明](#简体中文) · [English README](#english)

免費 · 開源 · 無廣告 · 毋須註冊 · 手機及電腦均可使用

## 為甚麼做這個工具？

大家好，我是 Carl，在香港做審計，目前仍在考 HKICPA，並非稅務專家。

一直覺得稅務局的薪俸稅計算器不太好用，介面也頗有千禧年互聯網的美感。原本只是想知道自己要交多少稅，結果還得先搞懂一堆免稅額、扣除項目和評稅方式。

所以索性借助 AI 做了一個自己也願意用的版本。

除了算稅，我還想知道自己有哪些扣除可以申索、夫婦怎樣評稅比較慳稅（可惜我連女朋友都沒有😂），以及下一張稅單大概要交多少錢，免得收到稅單才發現沒有預留現金。

所有稅務數字都在自己的瀏覽器裏計算，不設收集稅務資料的後端（一來沒錢，二來不想碰大家的私隱）。

<!-- 上傳本項目真實截圖 docs/images/project-home-2026-27.png 後，取消下一行註解即可顯示。 -->
<!-- ![本項目介面 / Calculator screenshot](docs/images/project-home-2026-27.png) -->

## 有甚麼功能？

| 你可能想知道 | 計算器可以幫你做甚麼 |
| --- | --- |
| 我今年要交多少稅？ | 輸入收入，即時查看稅款、實際稅率、月均稅款和計算明細；強積金也可以自動估算。 |
| 我還有甚麼可以扣稅？ | 按你填寫的情況提示可能適用的扣除及估算慳稅金額，例如租金、自願醫保、TVC 和進修開支。 |
| 結婚後怎樣評稅比較划算？ | 比較夫婦分開及合併評稅，在支援範圍內比較合資格申索方案。 |
| 下一張稅單要預留多少錢？ | 用最終稅減去已繳暫繳稅，再加上新一年度暫繳稅，也可以試算收入變動。 |
| 可以查以前的稅嗎？ | 支援 2020/21 至 2026/27 課稅年度。 |
| 算完可以留底嗎？ | 可以下載 PDF、CSV，或者複製計算明細。 |

支援粵語、簡體中文、英文，手機版及深色模式。複雜個案請先看看[適用範圍及限制](#已知問題及適用範圍)。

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

## 使用方式與私隱

1. [打開計算器](https://hksalarytax.pages.dev/?lang=yue)，選擇課稅年度。
2. 填寫全年總入息（4 月 1 日至翌年 3 月 31 日，未扣強積金），再填適用的免稅額和扣除。
3. 看結果；想留底可以下載 PDF 或 CSV。

不想連網也可以：[下載 HTML 離線版](https://hksalarytax.pages.dev/download)，直接用瀏覽器打開，不用安裝程式。舊的離線檔案不會自動更新，有新版本請重新下載。

**我不想知道你賺多少錢。** 計算器不會上傳或保存你填入的稅務數字；重新整理或關閉後重新開啟，會回到示例數字。

<details>
<summary>私隱、離線版與網站託管的技術細節</summary>

[打開計算器](https://hksalarytax.pages.dev/?lang=yue)，選擇課稅年度，填寫全年總入息（4 月 1 日至翌年 3 月 31 日），再剔適用的免稅額和扣除項目，即可查看結果。也可以[下載 HTML 離線版](https://hksalarytax.pages.dev/download)，直接在現代瀏覽器中離線使用（下載的檔案為 `HK-Salaries-Tax-Calculator.html`）；使用裝置字型，毋須連接任何第三方服務。離線版與網頁版共用同一份 HTML；合併至 main 後，由[發佈檢查](https://github.com/Carl-XT/hk-salaries-tax-calculator/actions/workflows/deployment.yml)核對線上頁面、下載檔案及 main 的內容是否一致。已下載至自己裝置的舊檔案不會自動更新，請重新下載。

**不保存填寫資料。** 表格只在目前頁面的記憶體內處理；計算器不會把稅務資料寫入 `localStorage`、`sessionStorage`、Cookie 或資料庫。重新整理、關閉頁面後重新開啟，均由示例數字開始；舊版在同一網站留下的計算器儲存資料會在開啟新版時移除。語言及主題選擇也不會保存。瀏覽器或作業系統的快取、記憶體交換、擴充套件及工作階段恢復並非本工具可完全控制；自行下載的 PDF／CSV 或複製的資料須自行刪除。 

線上版本的 Cloudflare Pages 及 GitHub Pages 等託管服務仍可能處理一般網站存取資訊（例如 IP 位址）；計算器本身不載入第三方資源。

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

## 已知問題及適用範圍

目前仍是測試版。一般受薪人士可以用它估算薪俸稅，但不代表所有個案都能算準，也不是正式報稅工具。

尤其要留意：跨境入息、股份獎勵、離職補償、追溯評稅、薪俸稅虧損及折舊、複雜家庭或租約申索，以及個人入息課稅，並未全部支援。自動估算的強積金、住所福利及扣除額亦應按實際資料核對。稅單金額及繳款日期以稅務局通知為準。

2026/27 稅款寬減未公布，暫按零計。測試通過不等於每個個案均已驗證。

<details>
<summary>詳細限制、需要核對的情況及開發方向</summary>

本工具以適用的香港薪俸稅規則為基礎，在已確認的合資格資料及支援範圍內，自動比較評稅及申索方案，盡可能降低合法應繳稅款。目前仍屬測試版；未有具代表性的納稅人樣本驗證，不能保證所有個案的準確性或實際覆蓋率。

### 尚未完整支援的情況

| 情況 | 現有限制 |
| --- | --- |
| 複雜租約組合 | 已支援不重疊的租約分段。若同時有僱主住所、重疊租期或婚姻變動涉及額外扣除等，須先按法例核實實際可扣除額，再用「已核實可扣除租金」輸入。 |
| 婚姻變動的特殊申索 | 年中結婚、離婚、分居及喪偶的本人評稅已支援；符合資格的年內結婚夫婦亦可比較分開與合併評稅。離婚、分居及喪偶涉及前配偶的跨人申索及複雜聯合評稅，仍須另行核實，未提供完整自動最佳化。 |
| 一次性入息追溯評稅 | 網頁支援 2020/21 至 2026/27 的單年度計算；尚未支援跨年度追溯評稅，合資格補發薪金、約滿酬金及離職／退休款項可參考[官方追溯評稅工具](https://www.ird.gov.hk/eng/ese/st_comp_2025_26/stc.htm)（一般最多 36 個月，須符合條件；部分僱主住所情況不適用）。 |
| 特殊及跨境入息 | 可輸入已確定的應評稅金額，但不會自動判斷股份期權、RSU、股份獎勵的納稅時點及估值，或離職補償、遣散費、長期服務金的免稅部分；亦不支援受僱來源判斷、按日數分攤、海外入息豁免及雙重課稅寬免。 |
| 個人入息課稅 | 不支援薪俸稅、物業稅及利得稅的綜合評稅；本項目聚焦薪俸稅。 |
| 薪俸稅虧損及折舊 | 合併評稅時，一方用不完的工作開支會抵扣另一半的入息（《稅務條例》第 12(3) 條）；但尚未支援折舊免稅額、上年度結轉虧損，以及計算可結轉至下年的虧損。個人進修開支只可扣至本人入息，不會轉移。 |

### 需要核對的估算及申索

| 情況 | 建議做法 |
| --- | --- |
| 強積金及認可退休計劃 | 自動估算假設全年入息平均分佈於 12 個月。月中入職離職、供款假期、收入波動、免供款及 ORSO 等情況，請手動輸入實際合資格僱員供款。 |
| 僱主提供住所及住宅租金 | 可直接輸入全年合計已確定的應評稅租值（包括零），留空則自動估算；部分年度、非平均薪金、多份工作及複雜住宿安排須核對。避免重複輸入 IR56B 已包括的租值。若同時申索住宅租金，須按實際租約及合資格期間核對；手動租金在相關資料變更後須重新確認。 |
| 複雜家庭申索 | 自動比較合資格方案，以等價狀態合併及稅率轉折點搜尋比較申索分配；超過計算資源上限時會標示未必全局最優。傷殘身份不明、無法配對的重疊院舍申索或重疊申索組合超出搜尋上限時，結果只供預覽並暫停匯出。院舍長者同住類別與父母人數不一致時，須修正實際身份才可匯出。可按確定的非重疊申索填寫，避免重複。 |
| 多份聯名自願醫保保單 | 每名受保人可使用一份聯名保單輔助欄；如有多份，先按法定份額合計合資格保費，再輸入相應受保人的金額，避免重複。 |
| 法定申索資格及年限 | 須自行確認受養人資格、申索期限、其他納稅人的申索，以及居所貸款利息和額外住宅扣除的累計申索年限及實際書面選擇。額外住宅扣除預設在確認符合資格後按夫婦均選擇計算；如只有一方符合資格或選擇，請修改選項。當年度最低稅款不一定是跨年度最優。 |
| 暫繳稅及稅單 | 支援獨立年度預測，但現有基準未自動處理部分年度入息的全年折算。實際評稅、已繳款項、寬減、緩繳及到期日仍以稅務局通知書為準。 |

### 政策更新及技術限制

- 2025/26 稅款寬減已計入（100%，上限 HK$3,000）；2026/27 寬減未公布，暫按 0 計。2026 年施政報告提出的合資格第二名及其後子女免稅額、額外新生子女免稅額各增至 HK$160,000 的建議，在確認立法生效前不納入。
- 測試涵蓋官方計算例子、HKICPA 歷屆試題、獨立引擎重算、邊界個案、變異測試及瀏覽器匯出檢查；通過測試不代表所有稅務情況均獲驗證。
- 真實 Safari、微信內置瀏覽器及完整安全審計仍有待驗證。

### 優先開發方向

優先確保計算準確，補齊稅務局官方薪俸稅計算器的計算能力，再考慮額外功能；預設自動比較合法申索，不為增加功能而增加填寫負擔。追溯評稅的跨年度比較暫緩；其後須在符合資格且能降低整體稅負時才建議申請。其他待完善項目包括進一步驗證極端家庭搜尋及整元分配、離婚、分居及喪偶年度的完整夫妻評稅及特殊租約組合。以上均為開發方向，並非已支援功能或發布承諾。

</details>

本工具僅供一般估算及教育用途，不構成個人稅務、法律或財務意見，亦不能代替正式報稅表或稅務局評稅。特殊個案請參考[稅務局官方計算器](https://www.ird.gov.hk/eng/ese/st_comp_2026_27_budget/stc.htm)及相關指引，或向稅務局或合資格專業人士查詢。

## 聯絡我

整個項目由我一個人維護（開發、測試、客服都是同一個人）。如果哪裏算錯了、哪裏不好用，或者你遇到甚麼比較特殊的薪俸稅問題，歡迎透過 [GitHub Issues](https://github.com/Carl-XT/hk-salaries-tax-calculator/issues) 或[電郵](mailto:carl.xutao@outlook.com)告訴我，有錯就改。

或者只是想和我交個朋友，也歡迎給我發電郵 😊

報告計算錯誤時，最好附上課稅年度、匿名測試數字、預期結果及官方依據（方便我和 AI 一起找出到底哪裏算錯了）。請勿提交真實稅單、身份證、薪金紀錄或其他敏感資料。

---

## 简体中文

一直觉得香港税务局的薪俸税计算器不太好用，所以借助 AI 做了一个自己也愿意用的版本。

**[在线使用（简体中文）](https://hksalarytax.pages.dev/?lang=hans)** · [下载离线版](https://hksalarytax.pages.dev/download)

- **算税：** 输入全年收入，自动估算强积金，实时查看税款、实际税率及每月平均税款。
- **省税：** 看看自己可能有哪些合资格的扣除可以申索，以及大概能省多少钱。
- **夫妻评税：** 比较分开评税和合并评税哪种更划算。
- **下一张税单：** 估算最终税及暂缴税，提前预留现金，也可以试算下一年度的收入变动。
- **方便使用：** 支持 2020/21 至 2026/27 课税年度、三种语言、手机及电脑、深色模式、PDF 和 CSV 导出。

完全免费、开源、无广告，不用注册。税务数据只在浏览器里计算，计算器不会上传或保存填写的数据；刷新或关闭后重新打开会恢复示例数字。也可以下载 HTML 文件离线使用。浏览器恢复、缓存和自行导出的文件等不完全由计算器控制，详见[隐私说明](#使用方式與私隱)。

目前仍是测试版，不是官方报税工具。跨境收入、股票奖励、离职补偿、追溯评税、折旧及亏损、复杂家庭和租约等情形尚未完全支持，也不支持个人入息课税。具体限制请参阅[已知问题及适用范围](#已知問題及適用範圍)。计算结果仅供参考，以税务局实际评税为准。

我在香港做审计，目前还在考 HKICPA，并非税务专家。如果发现计算错误或有改善建议，欢迎通过 [GitHub Issues](https://github.com/Carl-XT/hk-salaries-tax-calculator/issues) 或[邮件](mailto:carl.xutao@outlook.com)告诉我。或许只是想和我交个朋友，也欢迎给我发邮件 😊

请只提供匿名测试数字，不要发送真实税单或个人敏感信息。

---

## English

**Hong Kong Salaries Tax Calculator**

Estimate your salaries tax and see how much to set aside for your next bill. Covers 2020/21 through 2026/27, with provisional tax planning for the current assessment cycle.

**[Open calculator in English](https://hksalarytax.pages.dev/?lang=en)** · **[Download offline HTML](https://hksalarytax.pages.dev/download)**

![Example bill in HK dollars. Final tax of 21,160 less 10,000 already paid, plus provisional tax of 21,950, gives an estimated bill of 33,110.](docs/images/next-tax-bill.svg)

*Why can my next bill be higher than this year’s tax?* In this example, the bill settles the balance for 2025/26 and includes a provisional payment for 2026/27. [IRD worked example 1](https://www.ird.gov.hk/eng/pdf/2026/example2627.pdf)

### Why did I make this?

Hi, I'm Carl. I work in audit in Hong Kong and am still working through my HKICPA exams. I'm not a tax specialist.

I just wanted to know how much tax I owed, but the official calculator wasn't particularly easy to use (the interface has a certain early-2000s internet charm). So I built a version I would actually want to use, with some help from AI.

Besides calculating tax, I wanted to see which deductions I might qualify for, whether couples could save tax by choosing a different assessment method (unfortunately, I don't even have a girlfriend 😂), and how much cash to set aside for the next bill.

**Free, open source, ad-free, no account required.** The figures stay in your own browser, with no backend collecting tax data (partly because I have no budget for one, and partly because I'd rather not handle your private data).

### What can it help you with?

| What you want to know | What the calculator does |
| --- | --- |
| How much tax do I owe? | Enter your income and see a live estimate, effective tax rate, monthly average, breakdown and estimated MPF. |
| Am I missing any deductions? | See conditional tips and estimated savings for potentially applicable deductions. |
| How should married couples be assessed? | Compare separate and joint assessment and eligible claim allocations within the supported scope. |
| How much should I set aside for my next bill? | Estimate final tax, provisional tax and the impact of a change in next-year income. |
| Can I check earlier years? | Calculate salaries tax from 2020/21 through 2026/27. |
| Can I keep the result? | Export PDF or CSV, or copy the computation. |

Cantonese, Simplified Chinese and English; phone and desktop layouts; light and dark modes.

<details>
<summary>Full feature list and supported tax scenarios</summary>

- Supports 2020/21 through 2026/27, applying year-specific allowances, deduction commencement dates, rates and reductions; one year selector, defaulting to 2026/27.
- Annual income only (1 April to 31 March, including all jobs and bonuses), estimated mandatory MPF contributions, rental value estimates for employer-provided accommodation or qualifying rent reimbursement, and optional other assessable income (e.g. realised share option gains or qualifying independent director fees) excluded from rental value and automatic MPF.
- Single and married taxpayers, individual computation for marital changes and full-year income comparison for eligible couples marrying during the year, with confirmed eligibility, family allowances, and automatic comparison of separate versus joint assessment and eligible claim allocations within the supported scope. Confirm the actual number of disabled parents living with you all year when their identity is ambiguous; complex household allocations may be approximate.
- Domestic rent (including sequential tenancy segments, verified deduction inputs and agreed claimant allocation), home loan interest (including direct verified deductions for each spouse), VHIS (actual qualifying premiums, capped at HK$8,000 per insured person per year, subject to separate married-couple rules), TVC, qualifying deferred annuity premiums, charitable donations, self-education, employment expenses, elderly residential care and qualifying assisted reproductive service expenses. Supports individual additional housing deduction elections, statutory shares of jointly held VHIS policies, and reconfirmation of manually entered eligible rent.
- For the current 2025/26 final assessment and 2026/27 provisional tax cycle, estimate the next bill and potential refunds; independent next-year income, allowance and deduction inputs for an adjusted provisional tax scenario, with conditional tax-saving tips.
- Cantonese (Traditional Chinese), Simplified Chinese and English; light and dark themes; phone and desktop layouts.
- Export to PDF or CSV (generated locally), or copy the computation details.

The test suite checks published IRD examples and independently recalculates test cases. [CI results](https://github.com/Carl-XT/hk-salaries-tax-calculator/actions/workflows/ci.yml) · [Known limitations](#known-limitations-and-scope) · [Official references](#官方資料--official-references)

</details>

### How to use

[Open the calculator](https://hksalarytax.pages.dev/?lang=en), select the year of assessment, enter your total income for the year (1 April to 31 March), and tick the allowances and deductions that apply. Download a PDF or CSV to save your results. Alternatively, [download the offline HTML file](https://hksalarytax.pages.dev/download) and open it in a modern browser. The downloaded file is named `HK-Salaries-Tax-Calculator.html`. No Node.js, Python or server required. Device fonts are used; the calculator does not load third-party resources. The offline download and online calculator use the same HTML. After changes reach main, a [deployment check](https://github.com/Carl-XT/hk-salaries-tax-calculator/actions/workflows/deployment.yml) compares the public page, download and repository content. Previously downloaded copies do not update automatically; download a fresh copy when needed.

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

This is a public beta, not an official tax filing tool. It can help with everyday salaries tax estimates, but not every case is supported. Take particular care with cross-border income, equity awards, termination payments, relating-back, depreciation and losses, complicated household or tenancy claims, and personal assessment. Check estimated MPF, housing benefits and deductions against actual records. The IRD notice determines actual tax and payment dates.

<details>
<summary>Detailed limitations, eligibility checks and development priorities</summary>

The calculator compares assessment methods and eligible claim allocations under applicable Hong Kong salaries tax rules to minimise lawful tax within its supported scope. It remains a beta; no representative taxpayer dataset has established a coverage rate or guaranteed accuracy for every case.

#### Situations not fully supported

| Situation | Current limitation |
| --- | --- |
| Complex tenancy combinations | Sequential non-overlapping tenancies are supported. Where employer housing, overlapping leases or additional elections during a marital change complicate eligibility, independently verify the actual allowable deduction and use the verified rent input. |
| Special claims during marital transitions | Individual computation for marriage, divorce, separation and widowhood during the year is supported, as is comparison of separate and joint assessment for eligible newly married couples. Complex cross-spouse claims or joint assessment involving divorce, separation or widowhood still require separate verification and are not fully automated. |
| Lump sum relating back | Single-year computations support 2020/21 through 2026/27. Cross-year relating-back computations are not yet supported. Consult the [official tool](https://www.ird.gov.hk/eng/ese/st_comp_2025_26/stc.htm) for qualifying back pay, gratuities and termination or retirement awards (normally up to 36 months, subject to eligibility; some employer-housing cases are excluded). |
| Special and cross-border income | Enter taxable amounts already determined. The calculator does not determine taxable timing or valuation of share options, RSUs or awards; exempt portions of termination, severance or long-service payments; employment source, time apportionment, offshore exemptions or double-tax relief. |
| Personal assessment | Combined assessment of salaries tax, property tax and profits tax is outside the current salaries-tax scope. |
| Salaries tax losses and depreciation | Under joint assessment, one spouse's unabsorbed outgoings and expenses are set off against the other spouse's income (IRO s.12(3)). Depreciation allowances, losses brought forward and the loss to carry forward are not yet supported. Self-education is deductible only up to the payer's own income and is not transferred. |

#### Estimates and eligibility to check

| Situation | Recommended action |
| --- | --- |
| MPF and recognised retirement schemes | Automatic MPF estimates assume annual income spread over twelve equal months. Enter actual eligible employee contributions manually for irregular pay, contribution holidays, partial months, exemptions or ORSO. |
| Employer-provided housing and domestic rent | Enter the combined known taxable rental value for the year (including zero), or leave blank for an estimate. Check complex housing, part-year benefits, irregular pay and multiple jobs; avoid double-counting rental value already included in IR56B income. Verify tenancy and eligible periods; reconfirm manually entered eligible rent after relevant changes. |
| Complex household claims | Equivalent-state deduplication and tax breakpoint searches compare eligible allocations; exceptionally large searches may reach an explicit resource limit and are marked as not guaranteed globally optimal. Unresolved disability identity, unmatched care-home claims or excessive overlapping-claim combinations block exports. Resolve conflicts between care-home residence categories and parent counts before exporting; enter confirmed non-overlapping claims to avoid duplication. |
| Multiple jointly held VHIS policies | The optional helper models one joint policy per insured person. For multiple policies, calculate the total statutory qualifying shares for that person before entry and avoid duplication. |
| Eligibility and claim history | Confirm dependant eligibility, deadlines, other taxpayers' claims, cumulative home loan interest and additional housing deduction limits, and actual written elections. Once eligibility is confirmed, both spouses elect by default; change the selection if only one qualifies or elects. Current-year minimisation is not lifetime optimisation. |
| Provisional tax and tax bills | Independent next-year scenarios are supported, but the baseline does not automatically annualise part-year earnings. Actual assessments, payments, reductions, holdovers and due dates depend on the IRD notice. |

#### Policy updates and technical limits

- The 2025/26 reduction is included (100%, capped at HK$3,000). The 2026/27 reduction is not yet announced and is assumed nil. The 2026 Policy Address proposal to increase the child and additional newborn allowances to HK$160,000 each for eligible second and subsequent children is excluded pending confirmation of enactment and commencement.
- Tests cover official worked examples, HKICPA exam-derived benchmarks, independent calculations, boundary cases, mutation checks and browser exports. Passing tests is not a guarantee of correctness for every scenario.
- Real-device Safari/WeChat compatibility and a comprehensive security audit remain to be verified.

#### Development priorities

Prioritise accurate calculations and the capabilities of the official IRD salaries tax calculator before additional features; keep automatic lawful claim optimisation as the default without unnecessary form complexity. Cross-year relating-back is deferred; when implemented it should recommend an application only when eligible and beneficial to the overall tax liability. Remaining priorities include exact complex household allocations, full couple assessment in years of divorce, separation and widowhood and special tenancy combinations. These are development priorities, not implemented features or release commitments.

</details>

**Disclaimer:** For general estimation and educational purposes only. This is not personal tax, legal or financial advice or a substitute for an official tax return or IRD assessment. Refer to the [official IRD calculator](https://www.ird.gov.hk/eng/ese/st_comp_2026_27_budget/stc.htm) and guidance for special cases, and consult the IRD or a qualified professional if needed.

### Contact

I maintain this project on my own (developer, tester and customer support are all the same person). If something is wrong or awkward to use, or you have an unusual salaries tax scenario, please let me know via [GitHub Issues](https://github.com/Carl-XT/hk-salaries-tax-calculator/issues) or [email](mailto:carl.xutao@outlook.com).

And if you just feel like making a new friend, feel free to drop me an email too 😊

For calculation errors, please include the year, anonymised test inputs, expected result and official reference if available. Do not share HKID numbers, actual tax bills, salary records or other sensitive information.

---

## 測試與維護 · Testing & maintenance

這個項目不是算出幾個看似合理的數字就算完成。測試包括官方例子、HKICPA M14（2024 年 12 月至 2026 年 6 月）歷屆試題的數值基準、邊界個案、獨立引擎重算、故意植入錯誤的變異測試，以及瀏覽器介面和匯出檢查。包括 4,356 組夫妻收入及傷殘父母身份的獨立枚舉測試、5,000 組歷史年度獨立比較，以及 50 組大家庭收入情境（每組比較 12,800 種離散合法分配）。歷屆試題的指定申索分配與自動慳稅方案分開測試，亦涵蓋官方多份租約示例、年中婚姻變動及已核實住宅扣除。

Testing includes official worked examples, numerical benchmarks derived from HKICPA M14 exam answers (Dec 2024–Jun 2026), boundary cases, independent-engine comparisons, mutation checks, and browser and export checks. A further 4,356 combinations independently enumerate lawful family allocations for mixed co-resident and non-co-resident disabled parents. Specified claims are tested separately from automatic tax optimisation. Includes 50 large-household income scenarios (12,800 discrete lawful allocations per scenario), 5,000 independent historical-year comparisons, official sequential-tenancy examples and individual claims in years of marital change; eligible couples marrying during the year can compare full-year incomes using verified housing claims; other marital-transition scenarios remain limited. Passing these tests is not a guarantee of correctness for every taxpayer.

[最新 CI 紀錄 / CI results](https://github.com/Carl-XT/hk-salaries-tax-calculator/actions/workflows/ci.yml) · [發佈一致性檢查 / Deployment parity](https://github.com/Carl-XT/hk-salaries-tax-calculator/actions/workflows/deployment.yml) · [更新紀錄 / Changelog](CHANGELOG.md) · [維護指南 / Maintenance guide](UPDATING.md) · [測試源碼 / Test suite](tests/)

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
