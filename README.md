# 香港薪俸稅傻瓜式計算器 / 香港薪俸税傻瓜式计算器

Hong Kong Salaries Tax Calculator, Made Easy · 2025/26 & 2026/27

**公開測試版 / 公开测试版 / Public beta · v0.1.0-beta.1**

[開啟計算器 / 打开计算器 / Open calculator](https://carl-xt.github.io/hk-salaries-tax-calculator/) ｜ [Issues / 意見及建議](https://github.com/Carl-XT/hk-salaries-tax-calculator/issues) ｜ [Changelog / 更新紀錄](CHANGELOG.md)

**語言 / 语言 / Language：** [繁體粵語](#cantonese) · [简体中文](#simplified-chinese) · [English](#english)

<a id="cantonese"></a>

## 繁體中文（粵語）

### 點解整呢個工具？

原因其實好簡單：我自己覺得香港稅務局個官方薪俸稅計算器實在太古老，用起上嚟唔太方便，UI 亦唔係幾好睇（有種返咗去二十年前嘅感覺）。

明明只係想知自己要交幾多稅，偏偏要先搞清楚一堆免稅額、扣除項目同評稅方式。於是我就借助 AI 整咗個自己都願意用嘅版本（順便叫幾個 AI 互相挑錯）。

除咗計稅，我仲想俾大家睇明有咩合資格嘅扣除可以申索，同埋下一張稅單大概要交幾多錢（費事收到稅單先發現冇預留現金）。

電話同電腦都用得，唔使登記，亦冇收集人工資料嘅後端（一來冇錢，二來唔想掂大家嘅私隱）。

呢個係免費嘅個人小項目，暫時仲係測試版。有錯誤、批評、建議，或者純粹覺得邊度唔好用，都歡迎搵我（有錯就改，暫時冇客服部）。

### 功能

- 支援 2025/26、2026/27 課稅年度，比較累進稅率同標準稅率。
- 支援多份工、花紅、強積金供款估算、僱主提供住所及合資格租金報銷嘅租值估算。
- 支援單身、已婚、家庭免稅額及分開／合併評稅比較；複雜家庭分配可能只係估算。
- 支援住宅租金、居所貸款利息、自願醫保（按實際合資格保費，每位受保人每年最多扣 HK$8,000，夫婦規則另計）、TVC、合資格延期年金、慈善捐款、個人進修、工作開支、長者住宿照顧開支及合資格輔助生育服務開支。
- 估算暫繳稅、下一張稅單同可能嘅退稅，提供有條件嘅慳稅提示。
- 繁體粵語、簡體中文、English；淺色／深色模式；支援手機同電腦。
- 本機產生 PDF、CSV，亦可以複製計算明細。

### 點用？

開啟上面嘅計算器，揀課稅年度，填收入同適用扣除就睇到結果。可以下載 PDF 或 CSV 保存；亦可以下載 `index.html` 用現代瀏覽器直接開，唔使裝 Node.js、Python 或伺服器。首次載入網頁字型可能要上網，離線會用系統字型。

### 私隱

所有稅務計算喺瀏覽器內完成，冇專門收集稅務資料嘅後端或者登入系統。表格會透過 `localStorage` 保存喺本機；重設或者清除網站資料可以移除已保存資料，共用裝置要留意。Google Fonts 係外部字型服務，GitHub Pages 亦可能處理一般網站存取資訊。

### 適用範圍及限制

- 只估算香港薪俸稅，未計個人入息課稅、海外入息豁免、跨境按日數分攤及雙重課稅寬免。
- 2026/27 一次性稅務寬減未納入；暫繳稅假設下一年度收入同家庭情況不變。
- 所有免稅額同扣除都要符合實際法定資格、金額同申索限期，唔可以單靠計算器判斷。
- MPF、部分年度租住及僱主住所等情況可能要按實際糧期或者日期計算，請對返糧單同僱主報稅表。
- 極複雜嘅夫婦扣除分配未保證全局最優；真實 Safari 兼容性同完整回歸測試仍待驗收。

**免責聲明：** 只供教育及一般估算用途，唔構成個人稅務、法律或財務意見，亦唔能夠代替正式報稅表或稅務局評稅。請自行核對資格、資料及結果，有疑問請向稅務局或合資格專業人士查詢。

### 聯絡我

歡迎喺 [GitHub Issues](https://github.com/Carl-XT/hk-salaries-tax-calculator/issues) 留言，或者電郵俾我：[carl.xutao@outlook.com](mailto:carl.xutao@outlook.com)。中文、英文都得。報告計算錯誤時，最好附上課稅年度、匿名測試數字、預期結果同官方依據（方便我同 AI 一齊搵出邊度計錯）。唔好貼身份證、真實稅單、薪金紀錄或其他敏感資料。

### 維護

`index.html` 係唯一網頁原始碼，包含 HTML、CSS 同 JavaScript。以 GitHub `main` 分支為主版本，修改前先核對差異。詳見 [UPDATING.md](UPDATING.md)。

---

<a id="simplified-chinese"></a>

## 简体中文

### 为什么做这个工具？

原因其实很简单：我个人觉得香港税务局的官方薪俸税计算器实在太古老了，用起来不太方便，UI 也不好看（有种穿越回二十年前的感觉）。

明明只是想知道自己要交多少税，却要先搞懂一堆免税额、扣除项目和评税方式。于是我就借助 AI 做了一个自己也愿意用的版本（顺便让几个 AI 互相挑错）。

除了算税，我也希望它能告诉你有哪些合资格的扣除可以申报，以及下一张税单大概要交多少钱（免得收到税单才发现自己没预留现金）。

手机、电脑都能用，不用注册，也没有收集工资数据的后端（一来没钱，二来不想碰大家的隐私）。

这是一个免费的个人小项目，目前还在测试阶段。有任何错误、批评、建议，或者单纯觉得哪里不好用，都欢迎联系我（有错就改，暂时没有客服部）。

### 功能

- 支持 2025/26、2026/27 课税年度，比较累进税率与标准税率。
- 支持多份工作、奖金、强积金供款估算、雇主提供住所及合资格租金报销的租值估算。
- 支持单身、已婚、家庭免税额及分开／合并评税比较；复杂家庭分配可能为近似估算。
- 支持住宅租金、住房贷款利息、自愿医保（按实际合资格保费，每位受保人每年最多扣 HK$8,000，夫妻规则另计）、TVC、合资格延期年金、慈善捐款、个人进修、工作开支、长者住宿照顾开支及合资格辅助生育服务开支。
- 估算暂缴税、下一张税单及可能的退税，提供有条件的省税建议。
- 繁体粤语、简体中文、English；浅色／深色模式；支持手机及电脑。
- 本地生成 PDF、CSV，也可以复制计算明细。

### 使用方式

打开上方计算器，选择课税年度，填写收入及适用扣除，即可查看结果。可以下载 PDF 或 CSV 保存；也可以下载 `index.html`，用现代浏览器直接打开，无需安装 Node.js、Python 或服务器。首次加载网页字体可能需要联网，离线时使用系统字体。

### 隐私

税务计算在浏览器内完成，没有专门收集税务数据的后端或登录系统。表单通过 `localStorage` 保存在本机；重设或清除网站数据可以删除已保存数据，共用设备请留意。Google Fonts 是外部字体服务，GitHub Pages 也可能处理一般网站访问数据。

### 适用范围及限制

- 仅估算香港薪俸税，暂不计算个人入息课税、海外收入豁免、跨境按日数分摊及双重课税宽免。
- 2026/27 一次性税务宽减尚未纳入；暂缴税假设下一年度收入及家庭情况不变。
- 所有免税额及扣除均须符合实际法定资格、金额及申报期限，不能仅凭计算器判断资格。
- MPF、部分年度租住及雇主住所等情况可能需要按实际工资期或日期计算，请核对工资单及雇主报税表。
- 极复杂的夫妻扣除分配未保证全局最优；真实 Safari 兼容性及完整回归测试仍待验收。

**免责声明：** 本工具仅供教育及一般估算用途，不构成个人税务、法律或财务意见，亦不能代替正式报税表或税务局评税。请自行核对资格、资料及结果，如有疑问请向税务局或合资格专业人士查询。

### 联系我

欢迎通过 [GitHub Issues](https://github.com/Carl-XT/hk-salaries-tax-calculator/issues) 留言，或者直接发邮件给我：[carl.xutao@outlook.com](mailto:carl.xutao@outlook.com)。中文、英文都可以。反馈计算错误时，最好附上课税年度、匿名测试数字、预期结果及官方依据（方便我和 AI 一起找出到底哪里算错了）。请勿附上身份证、真实税单、工资记录或其他敏感资料。

### 维护

`index.html` 是唯一网页源代码，包含 HTML、CSS 和 JavaScript。以 GitHub `main` 分支为主版本，修改前先核对差异。详见 [UPDATING.md](UPDATING.md)。

---

<a id="english"></a>

## English

### Why did I make this?

The reason is quite simple: I find the official Hong Kong salaries tax calculator rather dated, awkward to use, and not particularly nice to look at (a bit like travelling back twenty years).

All I wanted was to know how much tax I owed, but first I had to figure out a pile of allowances, deductions and assessment rules. So I used AI to build a version I would actually want to use (and got a few AIs to check each other's work along the way).

Besides calculating tax, I wanted it to explain which deductions might apply and roughly how much the next tax bill could be (rather than discovering I hadn't set enough money aside when the bill arrived).

It works on phones and computers, requires no account, and has no backend collecting your salary figures (partly because I have no budget for one, and partly because I'd rather not handle your private data).

It's a free personal project and still in beta. Bugs, criticism, suggestions, or complaints about awkward design are all welcome (I'll fix what I can; there is no customer service department yet).

### Features

- Supports the 2025/26 and 2026/27 years of assessment, comparing progressive and standard rates.
- Multiple jobs, bonuses, estimated mandatory MPF contributions, and rental value estimates for employer-provided accommodation or qualifying rent reimbursement.
- Single and married taxpayers, family allowances, and separate versus joint assessment; complex household allocations may be approximate.
- Domestic rent, home loan interest, VHIS (actual qualifying premiums, capped at HK$8,000 per insured person per year, subject to separate married-couple rules), TVC, qualifying deferred annuity premiums, charitable donations, self-education, employment expenses, elderly residential care and qualifying assisted reproductive service expenses.
- Provisional tax, estimated next tax bill and potential refunds, with conditional tax-saving tips.
- Cantonese (Traditional Chinese), Simplified Chinese and English; light and dark themes; phone and desktop layouts.
- Local PDF and CSV generation and copying of computation details.

### How to use

Open the calculator above, select the year of assessment, and enter your income and applicable deductions. Download a PDF or CSV to save your results. Alternatively, download `index.html` and open it in a modern browser. No Node.js, Python or server required. External web fonts may need an internet connection on first load; system fonts are used offline.

### Privacy

Tax calculations run in your browser, with no dedicated tax-data collection backend or login system. Form data is saved locally using `localStorage`; reset the form or clear site data to remove saved figures. Take care when using a shared device. Google Fonts is an external font service, and GitHub Pages may process ordinary site-access information.

### Scope and limitations

- Hong Kong salaries tax estimates only; personal assessment, offshore income exemptions, cross-border time apportionment and double taxation relief are not included.
- No one-off 2026/27 tax reduction has been incorporated; provisional tax assumes unchanged income and household circumstances in the following year.
- Allowances and deductions remain subject to actual statutory eligibility, amounts and claim deadlines. The calculator cannot determine eligibility on its own.
- MPF, part-year tenancy and employer housing may require actual payroll periods or dates; check your payslips and employer's tax returns.
- Global optimality is not guaranteed for very complex married-couple allocations. Real Safari compatibility and the full regression suite remain to be validated.

**Disclaimer:** For general estimation and educational purposes only. This is not personal tax, legal or financial advice, nor a substitute for an official tax return or IRD assessment. Check your eligibility, inputs and results, and consult the IRD or a qualified professional if needed.

### Contact

Criticism and suggestions are welcome via [GitHub Issues](https://github.com/Carl-XT/hk-salaries-tax-calculator/issues) or email: [carl.xutao@outlook.com](mailto:carl.xutao@outlook.com). Chinese and English are both fine. For calculation errors, please include the assessment year, anonymised test inputs, expected result and official reference if available (so the AIs and I can work out what went wrong). Do not share HKID numbers, actual tax bills, salary records or other sensitive personal information.

### Maintenance

`index.html` is the single webpage source, containing HTML, CSS and JavaScript. Use GitHub's `main` branch as the source of truth and review diffs before editing. See [UPDATING.md](UPDATING.md).

---

## 測試 / 测试 / Testing

測試檔案已放入 [tests/](tests/)。Claude 報告對發佈版完成 103 項回歸斷言、1,000 個隨機個案 × 兩個年度及 UI 掃描；覆蓋範圍與獨立重跑情況見維護文件。
测试文件已纳入仓库；Claude 报告 103 项回归断言、2,000 个随机计算结果一致及 UI 扫描无问题。这并不表示所有税务规则均已覆盖。
The supplied suite contains regression assertions, an independent NumPy engine and a Playwright UI/export scan. Claude reported 103 passed assertions, 2,000 matching tax results and no scan findings on the original published HTML. These results are attributed to that run, not a guarantee of complete coverage.

```sh
npm install --no-save --package-lock=false jsdom
python3 -m pip install numpy playwright
python3 -m playwright install chromium
node tests/regression-tests.js
python3 tests/engine3.py 1000
python3 tests/ui_scan.py
```

The UI scan also requires `pdfinfo` (poppler-utils). See [UPDATING.md](UPDATING.md).

## 官方資料 / 官方资料 / Official references

- [香港稅務局：2026/27 預算案稅務措施 FAQ](https://www.ird.gov.hk/eng/faq/budget2026_27.htm)
- [GovHK：基本及其他免稅額](https://www.gov.hk/tc/residents/taxes/salaries/allowances/allowances/allowances.htm)
- [GovHK：分開及合併評稅](https://www.gov.hk/tc/residents/taxes/salaries/salariestax/jointassessment.htm)
- [稅務局：僱主提供住所](https://www.ird.gov.hk/chi/tax/ere_house.htm)
- [自願醫保認可產品名單](https://www.vhis.gov.hk/en/consumer_corner/list-plans.html)

