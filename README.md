# 香港薪俸稅傻瓜式計算器

Hong Kong Salaries Tax Calculator, Made Easy

2020/21–2026/27 · Public Beta v0.9.0-beta · [MIT License](LICENSE)

**免費 · 開源 · 無廣告 · 毋須註冊 · 不保存填寫資料**

**直接使用：[粵語](https://hksalarytax.pages.dev/?lang=yue) · [簡體中文](https://hksalarytax.pages.dev/?lang=hans) · [English](https://hksalarytax.pages.dev/?lang=en)**

[下載 HTML 離線版](https://hksalarytax.pages.dev/download)（建議電腦使用） · [English README](#english)

## 為甚麼做這個工具？

大家好，我是 Carl，在香港從事審計工作，目前仍在考 HKICPA，並非稅務專家。

一直覺得稅務局的薪俸稅計算器不太好用，介面也頗有千禧年互聯網的美感。於是借助 AI 做了一個自己也願意用的版本。

除了算稅，我還想知道有哪些扣除可以申索、夫婦怎樣評稅比較慳稅（可惜我連女朋友都沒有😂），以及下一張稅單要預留多少錢。

## 有甚麼功能？

| 你想知道甚麼？ | 計算器可以幫你做甚麼？ |
| --- | --- |
| 今年要交多少稅？ | 即時計算稅款、實際稅率、月均稅款及明細，自動估算強積金。 |
| 還有甚麼可以扣稅？ | 提示可能適用的扣除及預計慳稅金額，例如租金、醫保、TVC 和進修。 |
| 夫婦怎樣評稅比較慳稅？ | 比較分開、合併評稅及支援範圍內的合資格申索方案。 |
| 下一張稅單要預留多少錢？ | 估算現行評稅週期的最終稅、暫繳稅及收入變動的影響。 |
| 想查以前的稅或保存結果？ | 支援 2020/21–2026/27，匯出 PDF、CSV 或複製明細。 |

支援粵語、簡體中文及英文，手機及電腦均可使用，另有深色模式。[完整功能](PROJECT_DETAILS.md#完整功能--full-features)

## 使用方式

1. [打開計算器](https://hksalarytax.pages.dev/?lang=yue)，選擇課稅年度。
2. 填寫全年總入息（4 月 1 日至翌年 3 月 31 日，未扣強積金），再填適用的免稅額及扣除。
3. 查看結果；如需留底，可匯出 PDF 或 CSV。

也可以[下載離線版](https://hksalarytax.pages.dev/download)，用電腦瀏覽器直接打開 HTML，無須安裝。手機建議使用線上版（本機 HTML 預覽未必支援計算或匯出）。舊離線檔案不會自動更新。

## 私隱聲明及安全分析

**我不想知道你賺多少錢。** 所有稅務數字均在你的瀏覽器內計算，不設收集稅務資料的後端，不主動上傳或保存填寫資料（一來沒錢，二來不想碰大家的私隱）。

線上及離線版重新整理、重設或正常關閉後重開，均會回到預設示例；自行匯出的檔案及剪貼簿資料由你保管。網站託管商仍可能處理 IP 位址等一般訪問資料；瀏覽器及裝置層面的資料不受本工具完全控制。

[完整私隱聲明、安全控制、已知風險及自行驗證方法](PROJECT_DETAILS.md#私隱聲明及安全分析)

## 與稅務局官方計算器有甚麼不同？

本項目着重使用體驗、即時計算、自動估算強積金、夫婦評稅比較、節稅提示及暫繳稅試算，而非取代[稅務局官方計算器](https://www.ird.gov.hk/eng/ese/st_comp_2026_27_budget/stc.htm)。[詳細比較](PROJECT_DETAILS.md#與稅務局官方計算器有甚麼不同)

## 已知問題及適用範圍

目前仍是測試版，適合一般受薪人士估算薪俸稅，並非正式報稅工具。跨境入息、股份獎勵、離職補償、追溯評稅、虧損及折舊、複雜家庭或租約申索，以及個人入息課稅，尚未全部支援。強積金、住所福利及扣除估算應按實際資料核對。

2026/27 稅款寬減未公布，暫按零計；實際稅款及繳款日期以稅務局通知為準。

[詳細限制、資格核對及開發方向](PROJECT_DETAILS.md#已知問題及適用範圍)

## 聯絡我

整個項目由我一個人維護（開發、測試、客服都是同一個人）。如果哪裏算錯了、哪裏不好用，歡迎透過 [GitHub Issues](https://github.com/Carl-XT/hk-salaries-tax-calculator/issues) 或[電郵](mailto:carl.xutao@outlook.com)告訴我。或者只是想交個朋友，也歡迎發電郵 😊

回報錯誤時請提供課稅年度、匿名示例、預期結果及官方依據（如有），不要提交真實稅單、身份證或薪金紀錄。

---

## English

**[Open calculator](https://hksalarytax.pages.dev/?lang=en)** · [Download offline HTML](https://hksalarytax.pages.dev/download) (desktop recommended)

Free · Open source · No ads · No account · No saved tax entries

### Why did I make this?

Hi, I'm Carl, an auditor in Hong Kong, still working through my HKICPA exams and not a tax specialist. I found the official calculator difficult to use (the interface has a certain early-2000s internet charm), so I built one I would actually want to use, with some help from AI.

I wanted to know how much tax I owe, which deductions I might qualify for, how married couples could save tax (unfortunately, I don't even have a girlfriend 😂), and how much to set aside for the next bill.

### What can it help you with?

| What you want to know | What the calculator does |
| --- | --- |
| How much tax do I owe? | Live tax estimate, effective rate, monthly average, breakdown and estimated MPF. |
| Am I missing deductions? | Conditional tips and estimated tax savings. |
| How should married couples be assessed? | Compare separate and joint assessment and eligible claim allocations within the supported scope. |
| How much should I set aside for the next bill? | Estimate final and provisional tax in the current assessment cycle, including next-year income scenarios. |
| Can I check earlier years or keep my results? | Covers 2020/21–2026/27; export PDF or CSV, or copy the computation. |

Cantonese, Simplified Chinese and English; mobile and desktop; light and dark modes. [Full features](PROJECT_DETAILS.md#完整功能--full-features)

### How to use

[Open the calculator](https://hksalarytax.pages.dev/?lang=en), select the year of assessment, enter your total annual income before MPF (1 April to 31 March), and fill in applicable allowances and deductions. Export the results if you wish to keep them.

For offline use, download the HTML file and open it in a modern desktop browser. No installation is needed. Mobile file previews may not support calculations or exports; use the online version on mobile. Previously downloaded copies do not update automatically.

### Privacy and security

Your tax figures stay in your browser. There is no backend collecting tax data, no account, no ads and no tracking code in the calculator. Resetting, refreshing or normally closing and reopening either version restores the sample defaults. Exports and clipboard data remain your responsibility. Hosting providers may process ordinary access information such as IP addresses; browser and device risks remain outside the calculator's full control.

[Full privacy statement, technical controls, residual risks and verification steps](PROJECT_DETAILS.md#privacy-and-security)

### Interface comparison

The focus is ease of use, live calculations, estimated MPF, married-couple comparisons, tax-saving tips and provisional tax planning, not replacing the [official IRD calculator](https://www.ird.gov.hk/eng/ese/st_comp_2026_27_budget/stc.htm). [Detailed comparison](PROJECT_DETAILS.md#interface-comparison)

### Known limitations and scope

This is a public beta for general salaries tax estimates, not a tax filing tool. Cross-border income, equity awards, termination payments, relating-back, losses and depreciation, complex family or tenancy claims, and personal assessment are not fully supported. Check estimated MPF, housing benefits and deductions against actual records.

The 2026/27 tax reduction has not been announced and is assumed nil. Actual tax and payment dates depend on the IRD notice. [Detailed limitations and development priorities](PROJECT_DETAILS.md#known-limitations-and-scope)

### Contact

I maintain this project on my own (developer, tester and customer support are all the same person). Feedback is welcome via [GitHub Issues](https://github.com/Carl-XT/hk-salaries-tax-calculator/issues) or [email](mailto:carl.xutao@outlook.com). And if you just feel like making a new friend, feel free to drop me an email too 😊

For bugs, include the assessment year, anonymised inputs, expected result and official reference if available. Do not share real tax bills, HKID numbers or salary records.

---

## 測試與維護 · Testing & maintenance

測試涵蓋稅務局官方例子、HKICPA M14 歷屆試題數值基準、獨立引擎重算、邊界個案、變異測試、瀏覽器及匯出檢查。通過測試不代表每個個案均已驗證。

Tests cover IRD examples, HKICPA M14 numerical benchmarks, independent-engine comparisons, edge cases, mutation tests, browser and export checks. Passing tests does not guarantee correctness for every taxpayer.

[CI results](https://github.com/Carl-XT/hk-salaries-tax-calculator/actions/workflows/ci.yml) · [Deployment parity](https://github.com/Carl-XT/hk-salaries-tax-calculator/actions/workflows/deployment.yml) · [Changelog](CHANGELOG.md) · [Maintenance guide](UPDATING.md) · [Test suite](tests/) · [詳細測試紀錄 / Detailed test records](PROJECT_DETAILS.md#測試與維護--testing--maintenance)

## 官方資料 · Official references

[完整官方資料及法例連結 / Full official references and legislation](PROJECT_DETAILS.md#官方資料--official-references) · [稅務局 / IRD](https://www.ird.gov.hk/eng/tax/ind.htm) · [《稅務條例》 / Inland Revenue Ordinance](https://www.elegislation.gov.hk/hk/cap112)

本工具僅供一般估算及教育用途，並非個人稅務、法律或財務意見。以法例及稅務局最新公布為準。

For general estimation and educational purposes only; not personal tax, legal or financial advice. The legislation and latest IRD guidance prevail.

## 開源授權 · License

[MIT License](LICENSE) · Copyright © 2026 Carl Xu.

歡迎使用、修改及分享，包括商業用途，惟須遵守原版權及許可聲明的保留要求（如果改得比我好，記得通知我）。

Feel free to use, modify and share it, including commercially, subject to the copyright and licence notice requirements (and let me know if you make it better).
