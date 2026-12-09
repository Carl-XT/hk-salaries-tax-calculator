# 香港薪俸稅傻瓜式計算器

Hong Kong Salaries Tax Calculator, Made Easy · 2025/26 & 2026/27

**公開測試版 · v0.1.0-beta.1**

[開啟計算器](https://carl-xt.github.io/hk-salaries-tax-calculator/) ｜ [問題回報及建議](https://github.com/Carl-XT/hk-salaries-tax-calculator/issues) ｜ [更新紀錄](CHANGELOG.md)

## 為甚麼做這個工具？

原因其實很簡單：我個人覺得香港稅務局的官方薪俸稅計算器實在太古老了，用起來不太方便，UI 也不好看（有種穿越回二十年前的感覺）。

明明只是想知道自己要交多少稅，卻要先搞懂一堆免稅額、扣除項目和評稅方式。於是我就借助 AI 做了一個自己也願意用的版本（順便讓幾個 AI 互相挑錯）。

除了算出要交多少稅，我也希望它能告訴你有哪些合資格的扣除可以申索，以及下一張稅單大概要交多少錢（免得收到稅單才發現自己沒有預留現金）。

手機、電腦都能用，不用註冊，沒有收集薪金資料的後端（第一是沒錢，第二是不想碰大家的私隱）。

這只是一個免費的個人小項目，目前仍在測試階段。有任何錯誤、批評、建議，甚至單純覺得哪裏不好用，都歡迎聯絡我（有錯就改，暫時沒有客服部）。

## 功能

- 支援 2025/26、2026/27 課稅年度，按累進及標準稅率比較。
- 支援多份工作、花紅、強積金供款估算、僱主提供住所及合資格租金報銷的租值估算。
- 支援單身、已婚、家庭免稅額、分開與合併評稅比較；複雜家庭分配可能為近似估算。
- 支援住宅租金、居所貸款利息、自願醫保（按實際合資格保費，每位受保人每年上限 HK$8,000，夫婦規則另計）、TVC、合資格延期年金、慈善捐款、個人進修、工作開支、長者住宿照顧開支及合資格輔助生育服務開支。
- 估算暫繳稅、下一張稅單及可能的退稅，提供條件式節稅提示。
- 繁體粵語、簡體中文、English；淺色／深色模式；支援手機及桌面排版。
- 本機生成 PDF、CSV 及複製計算明細。

## 使用方式

開啟上方網站，選擇課稅年度，填寫收入及適用扣除，再查看結果。需要保存時可下載 PDF 或 CSV。亦可下載 `index.html`，在現代瀏覽器直接開啟；不需安裝 Node.js、Python 或伺服器。首次載入的網頁字型可能需要網絡連線，離線時使用系統字型。

## 私隱

計算在瀏覽器內完成，沒有專門收集稅務資料的後端或登入系統。表格使用 `localStorage` 保存在本機瀏覽器，使用重設功能或清除網站資料可移除已保存資料；共用裝置請留意。Google Fonts 是外部字型服務，GitHub Pages 亦可能處理一般網站存取資訊。請不要在公開 Issues 上貼出身份證、完整稅單、真實薪金資料或其他個人資料。

## 適用範圍及限制

- 只估算香港薪俸稅，不計個人入息課稅、海外入息豁免、跨境按日數分攤或雙重課稅寬免。
- 2026/27 一次性稅務寬減尚未納入；暫繳稅假設下一年度收入及家庭狀況不變。
- 所有免稅額及扣除須符合實際法定資格、金額及申索期限；不能只憑計算器判定資格。
- MPF、部分年度租住及僱主住所等情況可能涉及按實際糧期或日期計算；請核對工資單及僱主報稅表。
- 極複雜的夫妻扣除分配未保證全局最優。真實 Safari 兼容性及完整回歸測試仍待驗收。

**免責聲明：** 本工具只作教育及一般估算之用，不構成個人稅務、法律或財務意見，亦不能替代正式報稅表或稅務局評稅。使用者須自行核對資格、資料和結果；如有疑問，請向稅務局或合資格專業人士查詢。

## 官方資料

- [香港稅務局：2026/27 預算案稅務措施 FAQ](https://www.ird.gov.hk/eng/faq/budget2026_27.htm)
- [GovHK：基本及其他免稅額](https://www.gov.hk/tc/residents/taxes/salaries/allowances/allowances/allowances.htm)
- [GovHK：分開及合併評稅](https://www.gov.hk/tc/residents/taxes/salaries/salariestax/jointassessment.htm)
- [稅務局：僱主提供住所](https://www.ird.gov.hk/chi/tax/ere_house.htm)
- [自願醫保認可產品名單](https://www.vhis.gov.hk/en/consumer_corner/list-plans.html)

## Feedback / 聯絡

歡迎任何批評及建議，可以透過 [GitHub Issues](https://github.com/Carl-XT/hk-salaries-tax-calculator/issues) 留言，或者直接電郵給我：[carl.xutao@outlook.com](mailto:carl.xutao@outlook.com)。

中文、英文都可以。如果發現稅額算錯了，最好附上課稅年度、匿名測試數字、預期結果及官方依據（方便我和 AI 一起找出到底是哪裏算錯了）。請不要附上身份證、真實稅單或其他敏感個人資料。

## 維護

`index.html` 是唯一網頁原始碼，內含 HTML、CSS 和 JavaScript。請以 GitHub `main` 分支為主版本，修改先檢查差異，避免覆蓋其他改動。參考 [UPDATING.md](UPDATING.md)。

## English summary

A free, independent browser-based Hong Kong salaries tax estimator. It supports 2025/26 and 2026/27, family allowances, common deductions, employer housing, married assessment comparisons, provisional tax estimates and PDF/CSV exports. Calculations and form storage are local; external fonts may be fetched. This is a public beta, not an official IRD service or tax advice. Please report bugs, criticisms and suggestions through GitHub Issues or email carl.xutao@outlook.com using anonymised examples.
