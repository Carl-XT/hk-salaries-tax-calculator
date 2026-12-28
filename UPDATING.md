# 維護與年度更新

本文件是現行維護指引；歷史版本的測試結果及修改紀錄見 [CHANGELOG.md](CHANGELOG.md)、Git commit 及 [Actions](https://github.com/Carl-XT/hk-salaries-tax-calculator/actions)。不要把舊版測試結果當成現行版本的驗收結果。

## 專案結構

| 路徑 | 用途 |
| --- | --- |
| `index.html` | 唯一的正式網頁及離線 HTML；包含稅務規則、計算、三語介面、報表及匯出。 |
| `_headers`、`_redirects` | Cloudflare Pages 安全標頭及下載路徑。 |
| `README.md`、`CHANGELOG.md` | 使用說明、支援範圍、正式版本更新紀錄。 |
| `tests/` | 回歸、獨立計算、凍結基準、變異及瀏覽器測試。 |
| `.github/workflows/` | 合併前 CI 及合併後公開版本一致性檢查。 |
| `docs/images/` | 文件使用的圖片，不是網頁執行依賴。 |
| `apple-touch-icon.png`、`icon-192.png`、`icon-512.png`、`manifest.webmanifest` | 加到手機主屏幕時用的圖標及名稱，圖案同分享預覽圖的 logo；離線檔案沒有它們也照常運作。`manifest.webmanifest` 的 `display_override` 令 Chrome 及 Edge 可以提供安裝提示（「加到桌面」按鈕使用），打開後保留返回及重新整理按鈕；不要加入 Service Worker，以免舊稅率留在快取。 |

保持單一 HTML、可離線運作、零第三方執行依賴，不新增稅務資料持久化。公開表格只收集 4 月 1 日至翌年 3 月 31 日的全年總入息；舊按月數值轉換保留作測試相容層，不重新加入介面。MPF 自動估算可手動覆蓋。

## 修改及測試

1. 從最新 `main` 建立分支。先確定問題及預期結果，再修改；將樣式整理、純重構及稅務規則變更分開。CSS 須保留 cascade 及 media queries 的作用。
2. 稅務規則以《稅務條例》及稅務局指引為準，核對生效年度及資格，不提前計入未立法措施。
   改動 `<script>` 內任何內容（包括簡體中文及英文文案）後，執行 `python3 tests/csp_hash.py --write` 更新 CSP 雜湊；未更新時 CI 會失敗並提示這條指令。在 GitHub 網頁直接改文案亦適用。
   `DATA_AS_OF` 由每星期一的自動核對更新（見下面「每日自動核對」）。人手重新核對稅率及免稅額（包括確認沒有變更）後，執行 `python3 tests/data_date.py 2027-01-04`（換成核對當日），它會一併更新頁尾日期及 CSP 雜湊。這個日期會顯示在頁面頂部及 PDF／CSV 附註；離線版不會自動更新，用戶只能靠這個日期判斷資料是否過時。頁尾的 `<span id="asOf">` 是同一日期（供沒有執行 JavaScript 的搜尋引擎讀取），回歸測試會檢查兩者一致。
   每年切換 `FINAL`／`PROV` 時，按稅務局[暫繳稅緩繳 FAQ](https://www.ird.gov.hk/chi/faq/hpt.htm) 更新 `HOLDOVER_DUE` 的第一期及第二期申請限期。每星期一執行的 `tests/rules_freshness.py`（`rules-freshness.yml`）會在 PROV 結束年份的 6 月 1 日後、`HOLDOVER_DUE` 不屬於現行稅單或 `DATA_AS_OF` 超過 200 日時失敗，作為更新提醒；它不在 pull request 上執行。
   頁面文字中的現行年度（包括稅單及預算案月份）跟隨 `FINAL`、`PROV` 及由 `PROV` 推算的 `PROV_END` 自動更新。新增文案時不要直接輸入年度：JavaScript 字串用這些常數，HTML 及 `data-t`／`data-h` 文案用 `{FINAL}`、`{PROV}`、`{PROV_END}`；回歸測試會找出直接輸入的年度。仍須人手更新的只有 `<meta>` 描述及 JSON-LD 的支援年度範圍、`llms.txt` 的年度、稅務局官方計算器連結（`k6` 及結果下面的 `trustIrd`），以及新生嬰兒免稅額等規則沿革說明。每星期的 `tests/rules_freshness.py` 會在這些年度落後於 `PROV` 時提醒。
   `Y` 的每個年度須寫明 `standardTier`、`adc`、`rentEnabled`、`arsEnabled` 四個開關，測試會檢查。扣除上限預設取 `C`；某年度起上限改變時，在該年度及其後年度加 `cap: { … }` 覆蓋，不要直接改 `C`，否則會連帶改變過往年度的結果。
   說明文字不要直接輸入上限：寫上限的名稱，例如 `{tvc}`、`{home}`（可用的名稱見 `C` 及 `fillText()`），頁面會按所選年度填入金額；建議文字按 `PROV` 填入。回歸測試會找出直接輸入的上限。標準稅率及稅階仍寫在文字內，改動時須人手更新。
3. 保留 `window.hkTax` 的 `compute`、`Y`、`C`、`billCalc` 接口及結果格式；畫面、PDF、CSV、複製及列印共用報表資料。
4. 純重構須比較修改前後完整計算結果，不只比較最終稅額。確認合法申索、扣除明細、分配、暫繳稅及匯出一致。
5. README 的繁體中文書面語及英文同步更新；網頁粵語、簡體中文、英文各自維持一致。文件及程式註釋不使用特定 AI 工具或模型名稱。
6. 通過完整 CI 再合併。不得為通過測試而降低斷言標準或覆蓋獨立基準。

### 本地測試命令

於 repository 根目錄執行。版本與 CI 保持一致（Node 22、Python 3.12）：

```sh
npm ci --prefix tests
python3 -m pip install --require-hashes -r tests/requirements.txt
python3 tests/csp_hash.py
python3 tests/privacy_static.py
node tests/regression-tests.js
node tests/edge-cases.js
python3 tests/edge_cases.py
python3 tests/edge_cases_extended.py
python3 tests/engine3.py 1000
python3 tests/mutation_check.py
python3 -m playwright install chromium
python3 tests/ui_scan.py
python3 -m playwright install webkit   # optional: Safari's engine
UI_BROWSER=webkit python3 tests/ui_scan.py
```

只有 `ui_scan.py` 需要瀏覽器；其餘數值測試經 `edge-cases.js` 於 Node（jsdom）執行，毋須 Chromium。`engine3.py`、`edge_cases_extended.py` 及 `mutation_check.py` 使用本機全部 CPU 核心並行計算，結果次序不變。CI 將數值測試、Chromium 瀏覽器測試及 WebKit（Safari 所用引擎）瀏覽器測試分為三個並行工作；必需檢查「Tax calculator checks」須三者均通過方為通過。WebKit 不支援 `page.pdf`，故該工作略過瀏覽器列印轉 PDF 一項，其餘檢查相同。

瀏覽器測試需 Chromium（或以 `UI_BROWSER=webkit` 改用 WebKit）、poppler-utils（`pdfinfo`）及 CJK 字型；可用 `CHROMIUM_PATH` 指定 Chromium。介面測試以頁面狀態作等候條件，不使用固定等候時間。受限環境可用 `CALC_HTML` 載入指定 HTML，但不能代替真實來源及儲存測試。生成檔案 `tests/scan-output/` 不納入 Git。

| 測試 | 目的 |
| --- | --- |
| `regression-tests.js` | 官方及 HKICPA 數值基準、歷史年度、特殊申索、狀態及 DOM 回歸。 |
| `edge_cases.py` | 500 個人工構造專項案例，兩年度共 1,000 組計算；經 `edge-cases.js` 執行，不需瀏覽器。 |
| `edge_cases_extended.py`、`edge-cases.json` | 574 個不同情境、1,382 個凍結年度結果（包括舊年度、多份租約及年內結婚）；另以獨立引擎及公式核對。 |
| `edge-cases.js` | 凍結基準及獨立引擎共用的 Node 執行器；最低稅款（`least`）逐元比較，並核對顯示的稅款等於最低稅款，或只在夫婦分開評稅時多 HK$1；支援 `--states states.json [index.html]`；頁面指令碼出錯即以非零退出碼結束。 |
| `engine3.py` | 獨立 NumPy 計算及合法分配枚舉；1,000 個隨機案例，另將其中每 4 個以表格的全年總額方式再輸入一次（共 1,250 個），按兩年度比較。 |
| `mutation_check.py` | 臨時副本植入 55 個錯誤（稅率、上限、免稅額及分開／合併評稅等邏輯），確認測試確實能偵測數值差異。崩潰或不完整結果不是成功。 |
| `privacy_static.py` | 不需依賴：HTML 及 `_headers` 的 CSP 逐項維持嚴格設定且兩者一致；沒有自動載入的外部資源；指令碼不用網絡、Cookie、IndexedDB 或 Storage 寫入介面。日後真的要放寬（例如加統計腳本），須先檢視再改 `POLICY` 並同步更新私隱聲明。 |
| `ui_scan.py` | 三語、響應式、深淺色、停用欄位、暫繳稅、PDF/CSV/列印及私隱（以線上相同標頭載入；匯出及複製期間只容許同源請求、網址不含填寫數字、無 CSP 違規、不留 Cookie／IndexedDB／快取）。 |
| `style_diff.py` | 兩版 HTML 逐個元素（連 `::before`／`::after`）比較 computed style，覆蓋 6 個闊度、深淺色及兩種語言；需 Playwright。屬性按名稱排序後才比較，有差異會再讀三次，逐項屬性相同的不計。純 CSS 整理應顯示零差異。CI 於 pull request 與 main 比較，只作參考。 |
| `page_diff.py` | 兩版 HTML 跑同一批步驟，逐步比較頁面資料、全部文字、輸入值、錯誤提示、PDF、CSV、列印及複製內容：三種語言、所有年度、每個金額框的正常及錯誤輸入，另加隨機操作（包括稅單視窗）；需 Playwright。純整理應顯示零差異。CI 於 pull request 與 main 比較，只作參考。 |
| `rules_freshness.py` | 不需依賴：每週檢查 `FINAL`／`PROV`、`HOLDOVER_DUE` 及 `DATA_AS_OF` 是否過期；只於排程及手動執行。 |
| `official_figures.py` | 需 poppler-utils 及 Node：每日把 TAX RULES 的每個數字與稅務局及積金局網頁比較；`--self-test` 逐個改動計算器數字、官方表格的每行及每個數字，確認全部會被發現。只於排程及手動執行。 |
| `data_date.py` | 只更新 `DATA_AS_OF`、頁尾日期及 CSP 雜湊；`--verify` 確認 commit 沒有改動其他內容。`run_workflow.sh` 供同一個 workflow 啟動及等候 CI。 |

只有在獨立核對通過且明確需要更新合法預期結果時，才使用 `python3 tests/edge_cases_extended.py --write` 重建凍結基準。不得以新版程式自己的輸出作為預期答案。測試失敗或不完整須回傳非零退出碼。

測試覆蓋不代表所有情境已驗證。獨立隨機引擎未全面覆蓋僱主住所、非均等業權、配偶傷殘、QDAP 等特殊組合；這些另有專項案例，仍應以官方例子補足。真實 Safari 及微信內置瀏覽器仍需實機驗證。

## 每日自動核對

`.github/workflows/rules-freshness.yml` 預定每日 02:23 UTC（香港時間 10:23）比較數字，GitHub 繁忙時可能遲數小時。只有星期一及在 Actions 頁面人手執行時，才會更新日期。

1. `official_figures.py` 比較以下官方網頁（星期一另由 `rules_freshness.py` 檢查年度是否過期）：
   - 稅務局[免稅額、扣除及稅率表（PAM 61）](https://www.ird.gov.hk/eng/pdf/pam61e.pdf)：除版本月份外，全文逐字比較，包括各年度免稅額、扣除上限、稅階、標準稅率及一次性寬減。
   - 稅務局[緩繳 FAQ](https://www.ird.gov.hk/eng/faq/hpt.htm)的申請限期、[居所福利](https://www.ird.gov.hk/eng/tax/ere_house.htm)的 10%／8%／4%、[捐款 FAQ](https://www.ird.gov.hk/eng/faq/acd.htm) 的 $100 下限。
   - 積金局[僱員供款](https://www.mpfa.org.hk/en/MPF-system/mandatory-contributions/employees)或財庫局[強積金制度](https://www.fstb.gov.hk/en/financial_ser/MPF-system.htm)的 5% 及有關入息上下限：積金局網站有時不回應 GitHub 的機器，所以兩頁讀到其中一頁就可以，讀到的都必須相符。
2. 星期一全部相符，才把日期改為當日，經 pull request 執行完整 CI，通過後合併，再核對正式網站。自動改動只限日期及 CSP 雜湊，`data_date.py --verify` 會拒絕其他改動。GitHub 不承認 workflow 自己啟動的 CI，所以必需檢查「Tax calculator checks」由同一個 workflow 在完整 CI 通過後，為該 commit 自行申報；GitHub 沒有獨立核實這一類日期更新。`main` 的保護規則不變。
3. 數字不同、網頁讀不到、找不到原來的句子或表格多了少了任何一行，都會失敗：網站及日期不變，GitHub 發電郵通知，執行紀錄列出兩邊的內容。電郵內失敗的工作名稱會分開「官方網頁的數字或寫法與計算器不同」及「有官方網頁讀不到，數字未必有變」；讀不到的網頁會先在約 18 分鐘內重試四次。未處理前每日都會再通知。核實後才人手修改計算器或 `official_figures.py`。

不會自動核對的內容：申索資格（例如年齡、同住期間、合資格子女的出生日期）、評稅方法、說明文字、搜尋引擎描述，以及未立法或只在施政報告、預算案提出的建議。日期只代表上述數字相符。

年度更新時，官方表格的年度欄會改變，`official_figures.py` 會因此失敗；更新 `Y` 後，同步修改該檔案的 `COLUMNS` 及年度標題。

合併需要 repository 設定 Settings → Actions → General → Workflow permissions 剔選「Allow GitHub Actions to create and approve pull requests」；預設權限維持唯讀。

## 年度規則與計算設計

從 `index.html` 的 TAX RULES（`FINAL`、`PROV`、`Y`、`C`）核對所有年度稅率、免稅額、扣除生效日及寬減，同步檢查參考表、暫繳稅、三語文案、報表及建議。正式參考連結集中於 README 的官方資料。

重點規則：
- 僱主住所：4%／8%／10%、實際期間收入、自付租金、應課差餉租值及住宅租金互斥；複雜住所使用全年已核實租值。[IRD](https://www.ird.gov.hk/eng/tax/ere_house.htm)
- MPF：全年平均估算不等同實際供款，核對入職供款假期及不完整糧期。[MPFA](https://www.mpfa.org.hk/en/MPF-system/mandatory-contributions/employees)
- 捐款：夫妻合計 HK$100 門檻、35% 上限及不重複申索。[DIPN 37](https://www.ird.gov.hk/eng/pdf/dipn37.pdf)
- TVC/QDAP：每人 HK$60,000 合計上限，TVC 優先且不可轉移，年金保費按夫婦規則分配。[IRD](https://www.ird.gov.hk/eng/faq/annuity_qp.htm)
- 居所貸款利息：實際業權比例、扣除上限及配偶提名。[IRD](https://www.ird.gov.hk/eng/tax/ind_hli_scen.htm)
- 傷殘受養人：免稅額跟隨實際受養人；須核對同住類別、院舍重疊及配偶資格。
- 合併評稅：標準稅率上限按第 13(2)(b) 條合計淨入息基礎計算；日後以官方高收入例子再驗證。
- 家庭搜尋：合併等價狀態、比較稅率轉折點及附近整元分配；逐元的最低稅款保留在結果的 `least`，畫面採用整齊的分法（一人全數申索，或以整千、整百分配），最多多 HK$1，最低稅款為零時不可多收；保留資源上限及未必全局最優的提示，不靜默宣稱最佳結果。
- 暫繳稅：正式估算與獨立下一年度試算分開，預測不代表已獲批准緩繳；保留年度輸入隔離及匯出標示。[IRD](https://www.ird.gov.hk/chi/faq/hpt.htm)

### 2027 年政策準備

見 [Issue #22](https://github.com/Carl-XT/hk-salaries-tax-calculator/issues/22)。2026 年施政報告的第二名及其後子女免稅額建議，須待立法及生效細節確認，再設計子女次序、出生日期及年度資格。2027/28 預算案公布後另行核對年度切換及寬減，不提前改動現行稅額。

## 私隱與發布

表格、語言、主題只保留在目前頁面記憶體；開啟時移除本工具舊版儲存鍵，不清除同源其他資料。歷史快取恢復時重新載入。PDF、CSV、剪貼板及瀏覽器／作業系統自身的資料不屬自動清除範圍。

正式發布：
1. 核對 CHANGELOG 及頁尾版本一致；README 的版本 badge 跟隨最新的 GitHub Release，不用手改。CHANGELOG 按發布版本整理，細節保留於 Git；純文件或細微修改不用另發 Release。
2. 維持 `main` 的 PR 及必須通過 `Tax calculator checks` 的保護規則，不繞過 CI。單靠 workflow 不會阻止直接推送部署；管理設定須由有權限的人核實。
3. Cloudflare Pages 的 `/download` 以 200 rewrite 指向同一份 HTML，下載檔名為 `HK-Salaries-Tax-Calculator.html`。不另建 HTML 副本。
4. 每次合併後查看 [發布一致性檢查](https://github.com/Carl-XT/hk-salaries-tax-calculator/actions/workflows/deployment.yml)。普通公開網址 `/`、`/download` 與本次 `main` 的 `index.html` 必須逐位元組一致（記錄 SHA-256），同時核對 HTTP 狀態、內容類型、附件標頭及檔名。超時或不一致須檢查部署與快取，未通過不可宣稱新版已上線。
5. 已下載至使用者裝置的舊檔案不會自動更新。不在 `hksalarytax.pages.dev` 開啟的版本會在頁面頂部提示這一點，並顯示 `DATA_AS_OF`。

如另行使用 GitHub Pages 作靜態鏡像，以 `main` 根目錄部署並保留 `.nojekyll`；正式下載仍以 Cloudflare Pages 的標頭及路徑為準。
