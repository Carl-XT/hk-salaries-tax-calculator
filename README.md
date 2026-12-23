# 香港薪俸稅傻瓜式計算器

Hong Kong Salaries Tax Calculator, Made Easy

[![website](https://img.shields.io/website?url=https%3A%2F%2Fhksalarytax.pages.dev&label=website&up_message=online&down_message=offline)](https://hksalarytax.pages.dev) [![release](https://img.shields.io/github/v/release/Carl-XT/hk-salaries-tax-calculator?label=release)](https://github.com/Carl-XT/hk-salaries-tax-calculator/releases/latest) [![tests](https://img.shields.io/github/actions/workflow/status/Carl-XT/hk-salaries-tax-calculator/ci.yml?branch=main&label=tests)](https://github.com/Carl-XT/hk-salaries-tax-calculator/actions/workflows/ci.yml?query=branch%3Amain) [![license](https://img.shields.io/github/license/Carl-XT/hk-salaries-tax-calculator?label=license)](LICENSE)

2020/21–2026/27

**直接使用：[粵語](https://hksalarytax.pages.dev/?lang=yue) · [簡體中文](https://hksalarytax.pages.dev/?lang=hans) · [English](https://hksalarytax.pages.dev/?lang=en)**

**[下載 HTML 離線版](https://hksalarytax.pages.dev/download)**（建議電腦使用） · [English README](#english)

**免費 · 開源 · 無廣告 · 毋須註冊 · 手機及電腦均可使用**

> **私隱優先 · Privacy first** — 稅務數字只在你的瀏覽器內計算，不主動上傳或保存。線上及離線版重新整理或正常關閉後重開，均會回到預設示例；自行匯出的 PDF／CSV 不受影響。

[私隱聲明及安全分析](#私隱聲明及安全分析) · [Privacy & Security](#privacy-and-security) · [已知問題](#已知問題及適用範圍) · [官方資料](#官方資料--official-references) · [問題及建議](https://github.com/Carl-XT/hk-salaries-tax-calculator/issues)

<p>
<a href="docs/screenshots/desktop.png"><img src="docs/screenshots/desktop.png" height="200" alt="電腦版：填好收入及租金後的結果 / Desktop result"></a>
<a href="docs/screenshots/mobile.png"><img src="docs/screenshots/mobile.png" height="200" alt="手機版結果 / Mobile result"></a>
<a href="docs/screenshots/breakdown.png"><img src="docs/screenshots/breakdown.png" height="200" alt="計算明細 / Tax breakdown"></a>
</p>

<sub>截圖用虛構數字：全年收入 480,000、租金 168,000（可扣上限 100,000）。點圖看大圖。 · Screenshots use made-up figures; click to enlarge.</sub>

## 為甚麼做這個工具？

大家好，我是 Carl，在香港從事審計工作，目前仍在考 HKICPA，並非稅務專家。

一直覺得稅務局的計算器不太好用（介面頗有千禧年互聯網的美感），於是借助 AI 做了一個自己也願意用的版本。

除了算稅，我還想知道哪些項目可以扣稅、夫婦怎樣評稅比較慳稅（可惜我連女朋友都沒有😂），以及下一張稅單要預留多少錢。

所有稅務數字都在自己的瀏覽器裏計算，不設收集稅務資料的後端（一來沒錢，二來不想碰大家的私隱）。

## 有甚麼功能？

| 你可能想知道 | 計算器可以幫你做甚麼 |
| --- | --- |
| 我今年要交多少稅？ | 輸入收入，即時查看稅款、實際稅率、月均稅款、每月稅後收入和計算明細；強積金也可以自動估算。 |
| 我還有甚麼可以扣稅？ | 按你填寫的情況提示可能適用的扣除及估算慳稅金額，例如租金、自願醫保、TVC 和進修開支。 |
| 結婚後怎樣評稅比較划算？ | 比較夫婦分開及合併評稅，在支援範圍內比較合資格申索方案。 |
| 稅局是不是收多了？ | 把評稅通知書上的稅款（可加暫繳稅）填入結果卡「稅單」區按鈕打開的視窗中「收到咗：對一對」一頁，與你填寫的資料比較，列出可能沒有批的免稅額或扣除、反推應課稅入息實額，並提示反對期限。夫婦分開評稅時兩張通知書一起填，亦會指出可能沒有選擇合併評稅，或免稅額由另一方申索。 |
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

## 使用方式

1. [打開計算器](https://hksalarytax.pages.dev/?lang=yue)，選擇課稅年度。
2. 填寫全年總入息（4 月 1 日至翌年 3 月 31 日，未扣強積金），再填適用的免稅額和扣除。
3. 看結果；想留底可以下載 PDF 或 CSV。

不想連網也可以：[下載 HTML 離線版](https://hksalarytax.pages.dev/download)，直接用瀏覽器打開，不用安裝程式。舊的離線檔案不會自動更新，有新版本請重新下載。

> **手機使用提示：** 建議 iPhone／iPad 及 Android 使用者直接以 Safari 或 Chrome 開啟[線上版](https://hksalarytax.pages.dev/?lang=yue)。手機的檔案預覽或內置瀏覽器未必能完整執行本機 HTML 的 JavaScript，可能無法計算或匯出；離線版建議在電腦上以現代瀏覽器開啟。線上版的稅務資料同樣只在瀏覽器內計算，不會主動上傳或由計算器保存。

**我不想知道你賺多少錢。** 計算器不會上傳或保存你填入的稅務數字；重新整理或關閉後重新開啟，會回到示例數字。

## 私隱聲明及安全分析

> **你的收入、家庭及稅務資料，只需要你自己知道。**  
> 本項目的設計原則是：能在使用者裝置完成的事，就不把資料傳送至伺服器。

薪俸稅計算涉及的並不只是薪金，還可能反映婚姻狀況、家庭關係、財務負擔、受養人的傷殘狀況及醫療開支。因此，私隱不是附加功能，而是本項目的核心設計要求。

### 1. 我們對使用者的私隱承諾

| 設計原則 | 對你的實際意義 |
| --- | --- |
| **本機計算** | 輸入、試算、夫妻評稅比較及節稅分析均由你的瀏覽器執行。 |
| **不設帳戶** | 毋須註冊、登入或驗證身份。 |
| **不主動上傳稅務資料** | 不設接收計算資料的 API 或資料庫。 |
| **不保存填寫資料** | 不以瀏覽器持久儲存保留你的計算紀錄。 |
| **不設廣告或追蹤程式** | 計算器不植入廣告、行為分析或遙測程式。 |
| **不將填寫資料商業化** | 不出售、交換或使用計算器填寫資料作廣告定向或 AI 訓練。 |
| **提供離線版本** | 下載後可在不連網的情況下計算及匯出。 |
| **開源及可核查** | 任何人均可查閱原始碼、私隱相關測試及修改紀錄。 |

本工具採用純前端、本機運算及資料最少化（data minimisation）的設計。你毋須註冊或登入，亦毋須提供姓名、身份證號碼、稅務編號、電郵地址或上傳稅單。你填寫的入息、強積金、婚姻及受養人資料、扣除、暫繳稅與計算結果，只用於目前頁面的計算及顯示。項目不設接收稅務資料的後端或資料庫，不會主動上傳這些資料，亦不會收集、出售或用作廣告及 AI 訓練。計算器原始碼不含廣告、分析追蹤或遙測程式。

資料存在目前頁面的 JavaScript 記憶體及表格中，不會由計算器寫入瀏覽器永久儲存。按重設會清除目前的填寫資料並回到預設示例；正常重新整理或關閉後重新開啟亦由示例開始。語言及主題偏好不會寫入儲存空間（網址的 `lang` 參數只用於語言選擇）。網址沒有 `lang` 參數時一律以繁體中文（粵語）開啟，計算器不會讀取瀏覽器的語言設定。新版啟動時會嘗試清理同一來源內屬於本計算器的舊版儲存鍵，不會清除其他網站或無關的資料。

### 2. 資料種類及用途

| 資料 | 處理方式 |
| --- | --- |
| 收入、花紅、強積金、住所福利 | 在目前頁面計算應評稅入息。 |
| 婚姻、子女、父母及其他受養人情況 | 在目前頁面計算免稅額及比較合資格評稅方案。 |
| 租金、供樓利息、醫保及其他扣除 | 在目前頁面核算支援的扣除額。 |
| 暫繳稅、預測收入及計算結果 | 在目前頁面估算稅單；按你的選擇匯出。 |
| 姓名、身份證號碼、稅務編號、住址及聯絡資料 | 計算器不要求提供；請勿將這些資料放入任何支援請求。 |
| 網絡及訪問資料 | 線上託管服務可能處理一般訪問資訊，與表格內的稅務資料分開。 |

### 3. 資料流向及生命週期

```text
你的裝置（瀏覽器）
  ├─ 填寫資料 → 目前頁面的記憶體
  ├─ 本機 JavaScript 計算 → 即時顯示結果
  ├─ 自行選擇匯出 → 本機 PDF / CSV / 剪貼簿
  └─ 重設 / 重新整理 / 正常關閉後重開 → 預設示例

線上託管服務
  └─ 提供 HTML 及處理一般網站訪問請求
     不設接收稅務表格或計算結果的後端
```

計算器沒有跨工作階段的稅務紀錄、帳戶歷史或雲端同步功能，因此亦沒有可供維護者查閱或代為恢復的計算紀錄。若需要保存結果，請自行匯出並妥善保管。

<details>
<summary>詳細檢視：技術控制、仍然存在的風險、離線使用、自行驗證及漏洞回報（第 4–8 節）</summary>

### 4. 私隱及安全控制檢視

以下是 2026 年 12 月 10 日對當時 main 分支的原始碼檢視，並非第三方安全審計。

| 控制項目 | 原始碼所見及限制 |
| --- | --- |
| 本機運算及資料傳輸 | [index.html](index.html) 內含計算引擎、介面及匯出功能；未發現傳送填寫資料的 API、網絡請求、第三方指令碼或遠端字型。 |
| 瀏覽器儲存 | 不寫入 `localStorage`、`sessionStorage`、IndexedDB 或 Cookie；存取前兩者只用於嘗試刪除符合本項目命名規則的舊版鍵。 |
| 工作階段 | 表格關閉自動完成（autocomplete）；偵測到瀏覽器從返回／前進快取（BFCache）恢復頁面時會重新載入。這些措施不等於可保證抹除裝置記憶體。 |
| 網絡及內容限制 | HTML 內的 Content Security Policy（CSP）使用 `default-src 'none'`、`connect-src 'none'`、`form-action 'none'` 等限制資源載入、網絡連線和表單提交；在支援 CSP 的瀏覽器中，指令碼須符合頁面指定的 SHA-256 雜湊；不符合政策的注入指令碼及內嵌事件處理程式會被阻擋；樣式仍容許內嵌，但圖片只限本機資料、字型及網絡連線全部禁止。CI 會檢查雜湊與指令碼一致。 |
| 託管防護 | Cloudflare Pages 的 [_headers](_headers) 設定另包含禁止嵌入頁面（`frame-ancestors 'none'`、`X-Frame-Options: DENY`）、禁止 MIME 類型嗅探、不傳送來源網址（`Referrer-Policy: no-referrer`）、停用相機／麥克風／定位／付款／USB（`Permissions-Policy`），並限制跨來源視窗互動及資源讀取（`Cross-Origin-Opener-Policy`、`Cross-Origin-Resource-Policy`）；HTML 亦設有 no-referrer。[發佈檢查](https://github.com/Carl-XT/hk-salaries-tax-calculator/actions/workflows/deployment.yml)每次合併及每日逐項核對線上回應標頭。 |
| 開發及供應鏈 | 測試依賴透過 npm lockfile 及 Python 雜湊鎖定；GitHub Actions 固定至 commit SHA，工作流程只授予 `contents: read`。Dependabot 設定停用常規版本升級，保留安全更新（須啟用倉庫的安全更新設定）。這些依賴只供開發及測試，並未載入計算器頁面。 |
| 匯出及剪貼簿 | PDF、CSV 由瀏覽器本機生成，下載使用 Blob URL；複製功能按使用者操作寫入裝置剪貼簿，不會向項目伺服器提交計算結果。 |
| 加到桌面 | 由瀏覽器把網站圖示加到桌面或手機主畫面；頁面只負責打開瀏覽器的提示，或顯示該瀏覽器的步驟。不安裝 Service Worker，不保存任何填寫資料，每次打開都會載入最新版本。 |
| 分享計算器 | 只分享官網網址及語言設定（`?lang=`），不包含任何已填寫的收入、家庭或稅務資料。 |
| 可核查測試 | 每次修改都由 CI 自動執行，未通過不能合併入 main（main 即線上版本）。[tests/privacy_static.py](tests/privacy_static.py) 檢查 HTML 及 [_headers](_headers) 的 CSP 逐項維持上述限制（不容許任何外部網址、`unsafe-eval` 或 `blob:`），頁面沒有會自動載入的外部指令碼、樣式、圖片、字型或框架，指令碼亦沒有使用網絡請求、Cookie、IndexedDB、Cache Storage 或寫入 Web Storage 的介面。[tests/ui_scan.py](tests/ui_scan.py) 的 `privacy_session` 在 Chromium 及 WebKit 以線上相同的回應標頭載入頁面，填寫資料、匯出 PDF／CSV 及複製後確認：只有同源（及本機 `data:`／`blob:`）請求、請求網址及頁面網址不含填寫數字或稅款、沒有 CSP 違規、Storage 沒有寫入、沒有 Cookie／IndexedDB／Cache Storage／Service Worker，並涵蓋清理舊鍵、保留無關鍵及重新整理／關閉重開。這些測試只證明頁面本身不外傳資料；載入網頁時託管商仍會收到該次請求及 IP 位址（見第 5 節），測試亦不是全面的安全審計。可查閱 [CI 紀錄](https://github.com/Carl-XT/hk-salaries-tax-calculator/actions/workflows/ci.yml)。 |

### 5. 仍然存在的私隱風險

- **網站託管：** 唯一官方線上入口為 Cloudflare Pages（`hksalarytax.pages.dev`）；GitHub 用於公開原始碼、修改紀錄及問題回報。使用這些服務時，服務商可能按其政策處理 IP 位址、瀏覽器資訊、請求網址及一般存取紀錄。這些並不等同於填寫的稅務資料。本項目無法保證託管商不記錄任何訪問資訊，亦未獨立審核其實際日誌、分析設定或保存期限。參考 [Cloudflare 私隱政策](https://www.cloudflare.com/privacypolicy/)及 [GitHub 私隱聲明](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement)。
- **裝置及瀏覽器：** 瀏覽器快取、工作階段恢復、自動填寫、擴充套件、內置瀏覽器、作業系統記憶體交換、截圖、剪貼簿同步及惡意程式不受本工具完全控制；關閉頁面不代表安全抹除所有裝置層面的資料。
- **主動匯出及聯絡：** PDF／CSV、列印及複製內容可能保留在裝置或同步至雲端。點擊官方資料、GitHub 或電郵連結會離開本工具的私隱範圍；請勿在公開 Issues、電郵或截圖中提供真實稅務或身份資料，改用匿名示例。這些由你主動傳送的資料不屬於計算器的本機處理流程。
- **供應鏈及部署：** 開源使程式碼可以被查閱，但不能排除瀏覽器漏洞、惡意修改或託管帳戶遭入侵。現有檢視與測試不是滲透測試、全面安全審計或私隱合規認證。

### 6. 離線使用：進一步減少網絡接觸

[下載 HTML 離線版](https://hksalarytax.pages.dev/download)後，斷開網絡再以可信的現代瀏覽器開啟，不需安裝程式、伺服器或第三方資源。離線版與網頁版共用 HTML；[發佈檢查](https://github.com/Carl-XT/hk-salaries-tax-calculator/actions/workflows/deployment.yml)設計用來比較 main、線上頁面與下載內容。舊離線檔案不會自動更新，請按需要重新下載。想確認下載檔案未被改動，可在終端機執行 `shasum -a 256 HK-Salaries-Tax-Calculator.html`（Windows：`certutil -hashfile HK-Salaries-Tax-Calculator.html SHA256`），與相同版本的[發佈檢查記錄](https://github.com/Carl-XT/hk-salaries-tax-calculator/actions/workflows/deployment.yml)中 `Expected repository SHA-256` 比對。雜湊比對可確認檔案與該版本一致，並非獨立的安全認證。下載檔案本身仍需網絡存取（離線使用時才不需）；匯出檔案及裝置層面的私隱風險仍然存在。

### 7. 如何自行驗證？

不必單靠維護者的承諾。你可以在電腦瀏覽器打開開發者工具（DevTools），用虛構數字進行以下檢查：

1. 在 Network 面板開啟記錄，待頁面載入後修改薪金、免稅額及其他欄位，並檢查是否有攜帶輸入資料的網絡請求；不要點擊外部連結。
2. 在 Application／Storage 面板檢查 Local Storage、Session Storage、IndexedDB 及 Cookie；留意託管平台或瀏覽器本身的資料與計算器寫入的資料不同。
3. 重新整理、重設或關閉後重新開啟，確認不會恢復先前填寫的測試數字。
4. 下載離線版，斷開網絡後測試計算及匯出。使用虛構資料驗證，以免在開發者工具或截圖中留下敏感內容。

亦可直接查閱 [HTML 原始碼](index.html)、[安全回應標頭設定](_headers)、[私隱測試](tests/ui_scan.py)（及 [靜態檢查](tests/privacy_static.py)）及 [提交紀錄](https://github.com/Carl-XT/hk-salaries-tax-calculator/commits/main/)。

### 8. 私隱維護及漏洞回報

維護原則：日後新增功能或第三方依賴時，應重新評估資料流向、儲存、網絡連線及匯出風險；如私隱行為有實質改變，應同步更新本聲明及相關測試。測試、範例、截圖及問題回報一律使用虛構數字；開發時（包括使用 AI 工具）不提交真實稅單或個人資料。上述原則屬項目維護方向，並非獨立合規認證。

如發現疑似資料外傳或私隱漏洞，請使用 GitHub [私密漏洞回報](https://github.com/Carl-XT/hk-salaries-tax-calculator/security/advisories/new)（詳見 [SECURITY.md](SECURITY.md)），或以[電郵](mailto:carl.xutao@outlook.com)聯絡維護者，並提供不含真實個人資料的重現步驟。請勿公開敏感漏洞細節或其他人的資料。

</details>

## 與稅務局官方計算器有甚麼不同？

這不是要取代[稅務局官方計算器](https://www.ird.gov.hk/eng/ese/st_comp_2026_27_budget/stc.htm)，而是把稅務表格變成比較容易理解的填寫流程。官方工具仍是重要的核對依據，亦支援本項目尚未涵蓋的情況。

| | 稅務局官方計算器 | 本項目 |
| --- | --- | --- |
| 填寫方式 | 按入息、扣除及免稅額的專業表格填寫 | 預設填全年總入息、按生活情況展開相關項目 |
| 強積金 | 輸入符合資格的供款金額 | 自動估算，可按糧單修正 |
| 結果 | 按表格提交計算 | 即時更新稅款、實際稅率、月均稅款、每月稅後收入及分項明細 |
| 夫婦評稅 | 支援夫婦資料及評稅計算 | 自動比較分開及合併評稅；複雜分配可能是近似值 |
| 稅務規劃 | 官方計算及適用的追溯評稅工具 | 暫繳稅、下年度情境試算、有條件的節稅提示及對照稅單 |
| 使用體驗 | 傳統稅務表格 | 手機及桌面版、三語、深色模式、本機匯出 PDF/CSV |
| 特殊情況與權威性 | 官方工具，包括部分本項目尚未支援的情況 | 非官方估算，不代替正式評稅或專業判斷 |

## 已知問題及適用範圍

一般受薪人士可以用它估算薪俸稅，但不代表所有個案都能算準，也不是正式報稅工具。

尤其要留意：跨境入息、股份獎勵、離職補償、追溯評稅、薪俸稅虧損及折舊、複雜家庭或租約申索，以及個人入息課稅，並未全部支援。自動估算的強積金、住所福利及扣除額亦應按實際資料核對。稅單金額及繳款日期以稅務局通知為準。

2026/27 稅款寬減未公布，暫按零計。測試通過不等於每個個案均已驗證。

<details>
<summary>詳細限制、需要核對的情況及開發方向</summary>

本工具以適用的香港薪俸稅規則為基礎，在已確認的合資格資料及支援範圍內，自動比較評稅及申索方案，盡可能降低合法應繳稅款。由於未有具代表性的納稅人樣本驗證，不能保證所有個案的準確性或實際覆蓋率。

### 尚未完整支援的情況

| 情況 | 現有限制 |
| --- | --- |
| 複雜租約組合 | 年中搬屋可用「＋ 再加一份租約」逐份輸入不重疊的租約。若同時有僱主住所、重疊租期或婚姻變動涉及額外扣除等，須先按法例核實實際可扣除額，再在「特殊情況」直接輸入已確認的可扣租金。 |
| 婚姻變動的特殊申索 | 年中結婚、離婚、分居及喪偶的本人評稅已支援；符合資格的年內結婚夫婦亦可比較分開與合併評稅；租金多填一格婚前月數（搬過屋就逐份租約填），婚前按單身、婚後按夫婦共用上限計（稅務局住宅租金例子 7），供樓利息及同住子女額外扣除仍須填已核實金額。離婚、分居及喪偶涉及前配偶的跨人申索及複雜聯合評稅，仍須另行核實，未提供完整自動最佳化。 |
| 一次性入息追溯評稅 | 網頁支援 2020/21 至 2026/27 的單年度計算；尚未支援跨年度追溯評稅，合資格補發薪金、約滿酬金及離職／退休款項可參考[官方追溯評稅工具](https://www.ird.gov.hk/eng/ese/st_comp_2025_26/stc.htm)（一般最多 36 個月，須符合條件；部分僱主住所情況不適用）。 |
| 特殊及跨境入息 | 可輸入已確定的應評稅金額，但不會自動判斷股份期權、RSU、股份獎勵的納稅時點及估值，或離職補償、遣散費、長期服務金的免稅部分；亦不支援受僱來源判斷、按日數分攤、海外入息豁免及雙重課稅寬免。 |
| 個人入息課稅 | 不支援薪俸稅、物業稅及利得稅的綜合評稅；本項目聚焦薪俸稅。 |
| 薪俸稅虧損及折舊 | 合併評稅時，一方用不完的工作開支會抵扣另一半的入息（《稅務條例》第 12(3) 條）；但尚未支援折舊免稅額、上年度結轉虧損，以及計算可結轉至下年的虧損。個人進修開支只可扣至本人入息，不會轉移。 |
| 同年租樓又供樓 | 租金填樓宇買賣完成之前的數額，月數則填租約在該年度有效的月數（包括完成買賣後未滿約的月份），因為租金上限按租約期分攤（稅務局住宅租金 FAQ 第 38 題）。租金及居所貸款利息各自按上限計算；兩者在同一年度的額外扣除會否合併封頂，稅務局指引未有說明，本工具未作合併限制，請以評稅為準。 |

### 需要核對的估算及申索

| 情況 | 建議做法 |
| --- | --- |
| 強積金及認可退休計劃 | 自動估算假設全年入息平均分佈於 12 個月。月中入職離職、供款假期、收入波動、免供款及 ORSO 等情況，請手動輸入實際合資格僱員供款。 |
| 僱主提供住所及住宅租金 | 可直接輸入全年合計已確定的應評稅租值（包括零），留空則自動估算；部分年度、非平均薪金、多份工作及複雜住宿安排須核對。避免重複輸入 IR56B 已包括的租值。若同時申索住宅租金，須按實際租約及合資格期間核對；手動租金在相關資料變更後須重新確認。 |
| 複雜家庭申索 | 自動比較合資格方案，以等價狀態合併及稅率轉折點搜尋比較申索分配；超過計算資源上限時會標示未必全局最優。夫婦可分配的扣除會取整齊的分法，稅款最多比最低稅款多 HK$1。傷殘身份不明、無法配對的重疊院舍申索或重疊申索組合超出搜尋上限時，結果只供預覽並暫停匯出。院舍長者同住類別與父母人數不一致時，須修正實際身份才可匯出。可按確定的非重疊申索填寫，避免重複。 |
| 多份聯名自願醫保保單 | 每名受保人可使用一份聯名保單輔助欄；如有多份，先按法定份額合計合資格保費，再輸入相應受保人的金額，避免重複。 |
| 法定申索資格及年限 | 須自行確認受養人資格、申索期限、其他納稅人的申索，以及居所貸款利息和額外住宅扣除的累計申索年限及實際書面選擇。額外住宅扣除預設在確認符合資格後按夫婦均選擇計算；如只有一方符合資格或選擇，請修改選項。當年度最低稅款不一定是跨年度最優。 |
| 暫繳稅及稅單 | 支援獨立年度預測，但現有基準未自動處理部分年度入息的全年折算。實際評稅、已繳款項、寬減、緩繳及到期日仍以稅務局通知書為準。 |

### 政策更新及技術限制

- 合併評稅時，標準稅率的兩級（首 HK$5,000,000 按 15%、餘額按 16%）只按夫婦合計淨入息計算一次，不是每人各有 HK$5,000,000。依據是稅務局《釋義及執行指引》第 18 號第 26 段：選擇合併評稅時，稅款不超過按夫婦合計淨應評稅入息（減去可扣除的免稅扣除）計算的標準稅率稅款；再配合 2024 年修訂的《稅務條例》附表 1。稅務局 2024 年後的官方例子只涉及個人，未見合併評稅例子。
- 2025/26 稅款寬減已計入（100%，上限 HK$3,000）；2026/27 寬減未公布，暫按 0 計。2026 年施政報告提出的合資格第二名及其後子女免稅額、額外新生子女免稅額各增至 HK$160,000 的建議，在確認立法生效前不納入。
- 測試涵蓋官方計算例子、HKICPA 歷屆試題、獨立引擎重算、邊界個案、變異測試及瀏覽器匯出檢查；通過測試不代表所有稅務情況均獲驗證。
- CI 以 Chromium 及 Safari 所用的 WebKit 引擎執行介面及匯出測試；已在微信內置瀏覽器手動試用，可以正常使用。真機 iPhone Safari 及完整安全審計仍有待驗證。

### 優先開發方向

1.0 發布後，優先修正已確認的計算錯誤、介面問題及安全漏洞，暫不擴充功能。跨年度追溯評稅、極端家庭分配、離婚／分居／喪偶年度的完整夫妻評稅及特殊租約組合仍屬未來可能研究的範圍，並非已支援功能或發布承諾。

</details>

本工具僅供一般估算及教育用途，不構成個人稅務、法律或財務意見，亦不能代替正式報稅表或稅務局評稅。特殊個案請參考[稅務局官方計算器](https://www.ird.gov.hk/eng/ese/st_comp_2026_27_budget/stc.htm)及相關指引，或向稅務局或合資格專業人士查詢。

## 聯絡我

整個項目由我一個人維護（開發、測試、客服都是同一個人）。如果哪裏算錯了、哪裏不好用，或者你遇到甚麼比較特殊的薪俸稅問題，歡迎透過 [GitHub Issues](https://github.com/Carl-XT/hk-salaries-tax-calculator/issues) 或[電郵](mailto:carl.xutao@outlook.com)告訴我，有錯就改。

或者只是想和我交個朋友，也歡迎給我發電郵 😊

報告計算錯誤時，最好附上課稅年度、匿名測試數字、預期結果及官方依據（方便我和 AI 一起找出到底哪裏算錯了）。請勿提交真實稅單、身份證、薪金紀錄或其他敏感資料。

---

## English

**Hong Kong Salaries Tax Calculator**

Estimate your salaries tax, find potential deductions and plan for your next bill. Covers 2020/21–2026/27, with provisional tax planning for the current assessment cycle.

**[Open calculator in English](https://hksalarytax.pages.dev/?lang=en)** · **[Download offline HTML](https://hksalarytax.pages.dev/download)** (desktop recommended) · [Privacy & Security](#privacy-and-security)

**Free · Open source · No ads · No account required**

Your tax figures stay in your browser. Neither version saves your entries; refreshing or normally closing and reopening restores the sample defaults. Exported PDF/CSV files are unaffected.

![Example bill in HK dollars. Final tax of 21,160 less 10,000 already paid, plus provisional tax of 21,950, gives an estimated bill of 33,110.](docs/images/next-tax-bill.svg)

*Why can my next bill be higher than this year’s tax?* In this example, the bill settles the balance for 2025/26 and includes a provisional payment for 2026/27. [IRD worked example 1](https://www.ird.gov.hk/eng/pdf/2026/example2627.pdf)

### Why did I make this?

Hi, I'm Carl, an auditor in Hong Kong, still working through my HKICPA exams and not a tax specialist.

I found the official calculator difficult to use (the interface has a certain early-2000s internet charm), so I built one I would actually want to use, with some help from AI.

Besides calculating tax, I wanted to find potential deductions, see how married couples could save tax (unfortunately, I don't even have a girlfriend 😂), and know how much to set aside for the next bill.

There is no backend collecting tax data (partly because I have no budget for one, and partly because I'd rather not handle your private data).

### What can it help you with?

| What you want to know | What the calculator does |
| --- | --- |
| How much tax do I owe? | Enter your income and see a live estimate, effective tax rate, monthly average tax, approximate monthly income after tax and MPF, breakdown and estimated MPF. |
| Am I missing any deductions? | See conditional tips and estimated savings for potentially applicable deductions. |
| How should married couples be assessed? | Compare separate and joint assessment and eligible claim allocations within the supported scope. |
| Did the IRD charge me too much? | Enter the tax on your notice of assessment (and optionally the provisional tax) in the "Got it: check" tab of the window that the result card's "Tax bill" button opens, to compare it with your entries: it lists allowances or deductions that may not have been granted, works back to net chargeable income and gives the objection deadline. A couple taxed separately enter both notices; it also says when joint assessment may not have been chosen or an allowance may have been claimed by the other spouse. |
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

> **Mobile note:** On iPhone/iPad and Android, we recommend opening the [online calculator](https://hksalarytax.pages.dev/?lang=en) directly in Safari or Chrome. Mobile file previews and in-app browsers may not fully execute JavaScript in local HTML files, which can prevent calculations or exports from working. For offline use, a modern desktop browser is recommended. Tax entries in the online version are likewise processed locally, without being actively uploaded or saved by the calculator.

### Privacy and security

> **Your income, family circumstances and tax details are yours.**  
> If a calculation can be performed on your device, the project should not send that data to a server.

Tax inputs can reveal more than salary: household relationships, disability-related circumstances, housing costs and medical expenses. Privacy is a core design requirement rather than an optional feature.

#### 1. Privacy commitments

| Design principle | What it means for you |
| --- | --- |
| **Local computation** | Calculations, assessment comparisons and tax-planning estimates run in your browser. |
| **No account** | No registration, login or identity verification. |
| **No active upload of tax entries** | No API or database collecting calculator entries. |
| **No persistent calculator history** | The app does not persist your entries across sessions. |
| **No advertising or tracking scripts** | No embedded advertising, behavioural analytics or telemetry in the calculator. |
| **No monetisation of tax entries** | No sale, exchange, ad targeting or AI training using calculator entries. |
| **Offline option** | Calculate and export without a network connection after downloading. |
| **Open and inspectable** | Source code, privacy-related tests and change history are public. |

**Your tax figures stay in your browser.** This calculator is designed for client-side computation and data minimisation. No account, name, HKID number, tax reference number, email address or tax bill upload is required. Income, MPF, marital and dependant information, deductions, provisional tax and results are used only to calculate and display your estimate in the current page. There is no backend or database collecting tax entries. The calculator does not actively upload, collect, sell or use them for advertising or AI training. Its source contains no advertising, analytics tracking or telemetry code.

Entries are held in the current page's JavaScript memory and form fields. Reset returns the form to its sample defaults, as does a normal reload or reopening. Language and theme preferences are not written to storage (the `lang` URL parameter selects only a language). Without a `lang` parameter the page always opens in Traditional Chinese (Cantonese); the calculator does not read the browser's language setting. On startup, the calculator attempts to remove its own legacy storage keys on the same origin, leaving unrelated keys alone.

#### 2. Data categories and purposes

| Data | Processing |
| --- | --- |
| Income, bonuses, MPF and housing benefits | Calculate assessable income in the current page. |
| Marital and dependant circumstances | Calculate allowances and compare supported eligible assessment options locally. |
| Rent, mortgage interest, medical insurance and other deductions | Calculate supported deductions locally. |
| Provisional tax, projected income and results | Estimate tax bills locally; export only on your instruction. |
| Name, HKID, tax reference, address and contact details | Not required by the calculator; do not include them in support requests. |
| Network and access information | Online hosting providers may process ordinary access information, separate from form entries. |

#### 3. Data flow and lifecycle

```text
Your device (browser)
  ├─ Input → current page memory
  ├─ Local JavaScript calculation → live results
  ├─ Optional export → local PDF / CSV / clipboard
  └─ Reset / reload / normal close and reopen → sample defaults

Online hosting service
  └─ Serves HTML and handles ordinary website requests
     No backend receiving tax forms or calculation results
```

The calculator has no cross-session tax history, account history or cloud synchronisation. The maintainer has no calculator history to retrieve or restore on your behalf. If you need a record, export it and store it securely yourself.

<details>
<summary>Details: technical review, residual risks, offline use, verifying it yourself and reporting (sections 4–8)</summary>

#### 4. Technical privacy review

Source-code review of the main branch on 10 December 2026; not an independent security audit.

| Control | Observed implementation and limitations |
| --- | --- |
| Local processing and transmission | [index.html](index.html) contains the engine, UI and export code. No API or network request transmitting form entries, external scripts or remote fonts was identified. |
| Browser storage | No writes to `localStorage`, `sessionStorage`, IndexedDB or cookies were identified; access to the first two is for attempted removal of matching legacy calculator keys. |
| Session handling | Form autocomplete is disabled; a detected back/forward cache (BFCache) restore triggers a reload. This does not guarantee secure erasure from device memory. |
| Content and network restrictions | The HTML Content Security Policy (CSP) uses `default-src 'none'`, `connect-src 'none'`, `form-action 'none'` and other resource restrictions. In browsers that enforce CSP, scripts must match the specified SHA-256 hash; injected scripts and inline event handlers that violate the policy are blocked. Inline styles remain allowed, but images are limited to local data and fonts and network connections are blocked. CI checks that the hash matches the script. |
| Hosting safeguards | Cloudflare Pages [_headers](_headers) configures frame blocking (`frame-ancestors 'none'`, `X-Frame-Options: DENY`), MIME-sniffing protection, `Referrer-Policy: no-referrer`, a `Permissions-Policy` that disables camera, microphone, location, payment and USB, and restrictions on cross-origin window interactions and resource access (`Cross-Origin-Opener-Policy`, `Cross-Origin-Resource-Policy`); the HTML also specifies no-referrer. The [deployment check](https://github.com/Carl-XT/hk-salaries-tax-calculator/actions/workflows/deployment.yml) verifies the live response headers on every merge and daily. |
| Development and supply chain | Test dependencies are locked using the npm lockfile and hash-pinned Python requirements. GitHub Actions are pinned to commit SHAs, and workflows use `contents: read`. Dependabot is configured to disable routine version bumps while retaining security updates (subject to the repository security-update setting). These dependencies are for development and testing only; the calculator page does not load them. |
| Exports and clipboard | PDF and CSV are generated locally and downloaded via Blob URLs. Copying writes to the device clipboard on user action; calculation results are not submitted to a project server. |
| Add to desktop | The browser adds the site's icon to the desktop or home screen; the page only opens the browser's prompt or shows that browser's steps. No service worker is installed, nothing you enter is saved, and each opening loads the current version. |
| Share calculator | Shares only the site address and language setting (`?lang=`); no income, family or tax figures entered are included. |
| Inspectable tests | CI runs these on every change, and a change cannot be merged into main (which is the live site) unless they pass. [tests/privacy_static.py](tests/privacy_static.py) checks that the CSP in the HTML and in [_headers](_headers) keeps every restriction above (no external address, `unsafe-eval` or `blob:` allowed), that the page has no external script, stylesheet, image, font or frame that would load by itself, and that the script uses no network request, cookie, IndexedDB, Cache Storage or Web Storage write API. The `privacy_session` test in [tests/ui_scan.py](tests/ui_scan.py) loads the page in Chromium and WebKit with the live response headers, fills in figures, exports PDF and CSV and copies the result, then confirms: only same-origin (and local `data:`/`blob:`) requests, no entered figure or tax amount in any request address or the page address, no CSP violations, no Storage writes, and no cookies, IndexedDB, Cache Storage or service worker; it also covers legacy-key removal, preservation of unrelated keys, reload and close/reopen. These tests show only that the page itself sends nothing; the host still receives the page request and IP address when the page is loaded (see section 5), and they are not a comprehensive security audit. See [CI results](https://github.com/Carl-XT/hk-salaries-tax-calculator/actions/workflows/ci.yml). |

#### 5. Residual risks and boundaries

- **Hosting:** Cloudflare Pages (`hksalarytax.pages.dev`) is the sole official online entry point. GitHub hosts the public source code, change history and issue tracker. When you use these services, their providers may process IP addresses, browser information, request URLs and other ordinary access logs under their policies. These are distinct from tax entries. The project cannot guarantee zero access logging; provider logs, analytics settings and retention have not been independently audited. See [Cloudflare's privacy policy](https://www.cloudflare.com/privacypolicy/) and [GitHub's privacy statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement).
- **Browser and device:** Caches, session restoration, autofill, extensions, in-app browsers, OS memory swapping, screenshots, clipboard synchronisation and malware are outside the calculator's full control. Closing a page is not a guarantee of secure erasure.
- **User-initiated disclosures:** Downloads, prints and copied data may remain on the device or be synchronised to cloud services. External government, GitHub and email links are subject to their respective privacy practices. Do not submit real tax or identity information in public issues, emails or screenshots; use anonymised examples instead.
- **Supply chain and deployment:** Open source makes inspection possible but does not eliminate browser vulnerabilities, malicious changes or compromised hosting accounts. The existing reviews and tests are not a penetration test, comprehensive security audit or privacy compliance certification.

#### 6. Offline use

For maximum separation from network access, [download the offline HTML](https://hksalarytax.pages.dev/download), disconnect from the internet and open it in a trusted modern browser. No installation, server or third-party resources are needed. The initial download still requires a network connection; exported files and device-level risks remain. Offline copies do not update automatically. To confirm a download is unaltered, run `shasum -a 256 HK-Salaries-Tax-Calculator.html` (Windows: `certutil -hashfile HK-Salaries-Tax-Calculator.html SHA256`) and compare it with `Expected repository SHA-256` in the [deployment check log](https://github.com/Carl-XT/hk-salaries-tax-calculator/actions/workflows/deployment.yml) for the same revision. A matching hash verifies file consistency with that revision, not independent security certification.

#### 7. Verify it yourself

Use fictional figures and your browser's developer tools (DevTools):

1. Open the Network panel, allow the page to finish loading, then change salary, allowances and deductions. Inspect whether any requests carry your inputs; avoid following external links during the test.
2. Inspect Local Storage, Session Storage, IndexedDB and cookies in the Application/Storage panel. Distinguish hosting or browser data from calculator-created data.
3. Reset, reload or close and reopen the page and verify that the previous test entries are not restored.
4. Download the offline HTML, disconnect from the internet and test calculation and export. Use fictional figures to avoid exposing sensitive information in developer tools or screenshots.

Inspect the [HTML source](index.html), [security header configuration](_headers), [privacy tests](tests/ui_scan.py) (and [static checks](tests/privacy_static.py)) and [commit history](https://github.com/Carl-XT/hk-salaries-tax-calculator/commits/main/).

#### 8. Privacy maintenance and vulnerability reporting

As a maintenance principle, new features and third-party dependencies should be reviewed for data flows, storage, network activity and export risks. Material changes in privacy behaviour should be accompanied by updates to this statement and relevant tests. Tests, examples, screenshots and issue reports use made-up figures only, and no real tax notice or personal data is shared during development, including with AI tools. This is a project maintenance direction, not independent compliance certification.

To report a suspected privacy vulnerability, use GitHub's [private vulnerability reporting](https://github.com/Carl-XT/hk-salaries-tax-calculator/security/advisories/new) (see [SECURITY.md](SECURITY.md)) or [email the maintainer](mailto:carl.xutao@outlook.com), with anonymised reproduction steps. Please do not publish sensitive vulnerability details or anyone's personal data.

</details>

### Interface comparison

This project is meant to make tax rules easier to navigate, not to replace the [official IRD calculator](https://www.ird.gov.hk/eng/ese/st_comp_2026_27_budget/stc.htm), which remains an important reference and supports some cases not covered here.

| | Official IRD calculator | This project |
| --- | --- | --- |
| Inputs | Tax-form categories and fields | Annual income first; relevant sections expand on demand |
| MPF | Enter eligible contributions | Estimate automatically; override from payslips |
| Results | Submit form for computation | Live tax estimate, effective rate, monthly average tax, approximate monthly income after tax and MPF and breakdown |
| Married couples | Household inputs and assessment calculations | Compares separate and joint assessment; complex allocations may be approximate |
| Planning | Official computation, including applicable relating-back tools | Provisional tax scenarios and conditional tax-saving tips |
| Interface | Traditional tax form | Responsive layout, three languages, dark mode, local PDF/CSV exports |
| Authority and special cases | Official tool, including some cases not supported here | Unofficial estimate, not a substitute for assessment or professional judgement |

### Known limitations and scope

This is not an official tax filing tool. It can help with everyday salaries tax estimates, but not every case is supported. Take particular care with cross-border income, equity awards, termination payments, relating-back, depreciation and losses, complicated household or tenancy claims, and personal assessment. Check estimated MPF, housing benefits and deductions against actual records. The IRD notice determines actual tax and payment dates.

<details>
<summary>Detailed limitations, eligibility checks and development priorities</summary>

The calculator compares assessment methods and eligible claim allocations under applicable Hong Kong salaries tax rules to minimise lawful tax within its supported scope. No representative taxpayer dataset has established a coverage rate or guaranteed accuracy for every case.

#### Situations not fully supported

| Situation | Current limitation |
| --- | --- |
| Complex tenancy combinations | Moving during the year: add each non-overlapping tenancy with "+ Add another tenancy". Where employer housing, overlapping leases or additional elections during a marital change complicate eligibility, independently verify the actual allowable deduction and enter it under special cases. |
| Special claims during marital transitions | Individual computation for marriage, divorce, separation and widowhood during the year is supported, as is comparison of separate and joint assessment for eligible newly married couples; rent takes one extra field, months before the marriage (one per tenancy after a move), and is split at the marriage (single caps before, one shared cap after, IRD domestic rent example 7), while home loan interest and the additional deduction for a child at home still need verified figures. Complex cross-spouse claims or joint assessment involving divorce, separation or widowhood still require separate verification and are not fully automated. |
| Lump sum relating back | Single-year computations support 2020/21 through 2026/27. Cross-year relating-back computations are not yet supported. Consult the [official tool](https://www.ird.gov.hk/eng/ese/st_comp_2025_26/stc.htm) for qualifying back pay, gratuities and termination or retirement awards (normally up to 36 months, subject to eligibility; some employer-housing cases are excluded). |
| Special and cross-border income | Enter taxable amounts already determined. The calculator does not determine taxable timing or valuation of share options, RSUs or awards; exempt portions of termination, severance or long-service payments; employment source, time apportionment, offshore exemptions or double-tax relief. |
| Personal assessment | Combined assessment of salaries tax, property tax and profits tax is outside the current salaries-tax scope. |
| Salaries tax losses and depreciation | Under joint assessment, one spouse's unabsorbed outgoings and expenses are set off against the other spouse's income (IRO s.12(3)). Depreciation allowances, losses brought forward and the loss to carry forward are not yet supported. Self-education is deductible only up to the payer's own income and is not transferred. |
| Renting and then buying in the same year | Enter the rent up to completion of the purchase, but all the months the tenancy ran in the year, including any after completion, because the rent ceiling follows the tenancy period (IRD domestic rent FAQ Q38). Rent and home loan interest are each capped on their own. IRD guidance does not say whether their additional ceilings share one limit in the same year, so no combined cap is applied; the assessment is final. |

#### Estimates and eligibility to check

| Situation | Recommended action |
| --- | --- |
| MPF and recognised retirement schemes | Automatic MPF estimates assume annual income spread over twelve equal months. Enter actual eligible employee contributions manually for irregular pay, contribution holidays, partial months, exemptions or ORSO. |
| Employer-provided housing and domestic rent | Enter the combined known taxable rental value for the year (including zero), or leave blank for an estimate. Check complex housing, part-year benefits, irregular pay and multiple jobs; avoid double-counting rental value already included in IR56B income. Verify tenancy and eligible periods; reconfirm manually entered eligible rent after relevant changes. |
| Complex household claims | Equivalent-state deduplication and tax breakpoint searches compare eligible allocations; exceptionally large searches may reach an explicit resource limit and are marked as not guaranteed globally optimal. Deductions a couple can share are split in round figures, for at most HK$1 more than the least tax. Unresolved disability identity, unmatched care-home claims or excessive overlapping-claim combinations block exports. Resolve conflicts between care-home residence categories and parent counts before exporting; enter confirmed non-overlapping claims to avoid duplication. |
| Multiple jointly held VHIS policies | The optional helper models one joint policy per insured person. For multiple policies, calculate the total statutory qualifying shares for that person before entry and avoid duplication. |
| Eligibility and claim history | Confirm dependant eligibility, deadlines, other taxpayers' claims, cumulative home loan interest and additional housing deduction limits, and actual written elections. Once eligibility is confirmed, both spouses elect by default; change the selection if only one qualifies or elects. Current-year minimisation is not lifetime optimisation. |
| Provisional tax and tax bills | Independent next-year scenarios are supported, but the baseline does not automatically annualise part-year earnings. Actual assessments, payments, reductions, holdovers and due dates depend on the IRD notice. |

#### Policy updates and technical limits

- Under joint assessment, the two-tier standard rate (15% on the first HK$5,000,000, 16% on the rest) is applied once to the couple's combined net income, not HK$5,000,000 each. This follows IRD Departmental Interpretation and Practice Notes No. 18, para 26: when joint assessment is elected, tax is not to exceed the tax at the standard rate on the aggregate of the couple's net assessable incomes, as reduced by their concessionary deductions; read with Schedule 1 to the Inland Revenue Ordinance as amended in 2024. IRD's post-2024 worked examples cover individuals only; none covers joint assessment.
- The 2025/26 reduction is included (100%, capped at HK$3,000). The 2026/27 reduction is not yet announced and is assumed nil. The 2026 Policy Address proposal to increase the child and additional newborn allowances to HK$160,000 each for eligible second and subsequent children is excluded pending confirmation of enactment and commencement.
- Tests cover official worked examples, HKICPA exam-derived benchmarks, independent calculations, boundary cases, mutation checks and browser exports. Passing tests is not a guarantee of correctness for every scenario.
- CI runs the UI and export checks in Chromium and in WebKit, Safari's engine. The calculator has been tried by hand in WeChat's in-app browser and works there. Safari on a real iPhone and a comprehensive security audit remain to be verified.

#### Development priorities

After 1.0, the priority is fixing confirmed calculation errors, UI defects and security vulnerabilities, with feature expansion deferred. Cross-year relating-back, extreme household allocations, full couple assessment in years of divorce, separation and widowhood, and special tenancy combinations remain possible areas for future investigation, not implemented features or release commitments.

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

目前測試目錄：保留 500 個專項案例；[延伸案例基準](tests/edge-cases.json) 移除 4 筆完全重複的輸入及預期答案，保留 496 種情境（兩年度共 992 次比對），另加 78 種舊年度、多份租約及年內結婚情境（390 次比對）。獨立引擎及變異測試共用同一 Node 執行器，介面、暫繳稅、停用欄位及匯出檢查合併至 `ui_scan.py`。歷史驗收紀錄仍按當時版本及案例數記載。

All 500 specialised cases remain; the [extended frozen baseline](tests/edge-cases.json) removes four identical input/expected-result records, retaining 496 distinct cases (992 year-specific comparisons), plus 78 cases (390 comparisons) for earlier years, tenancy lists and the year of marriage. The independent engine and mutation checks share one Node runner; UI, provisional-tax, inactive-input and export checks run through `ui_scan.py`. Historical results retain their original revisions and counts.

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
- [稅務局《釋義及執行指引》第 18 號：已婚人士的評稅 / IRD DIPN No. 18: taxation of married persons](https://www.ird.gov.hk/eng/pdf/dipn18.pdf)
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
