# 維護與年度更新

1. 以 `main` 最新版本為基準，在獨立分支修改。每次提交前檢查 diff。
2. 從 `index.html` 的 `TAX RULES` 區塊（`FINAL`、`PROV`、`Y`、`C`）開始核對年度規則。不要只改數值：同時檢查所有年度文案、暫繳稅日期、參考表、PDF、CSV、建議及資格變動。
3. 以稅務局及法例為準，區分已立法和建議措施。記錄來源與生效年度。
4. 測試單身、夫妻各自及合併、零收入、高收入、稅階邊界、各項扣除上限、夫妻身份互換、住所期間、長者重複申索、非法輸入。核對 PDF/CSV 與畫面金額勾稽。
5. 測試三語、手機/桌面、深色、Safari、Chromium、重新整理及關閉頁面後資料清除和實際下載。確認頁面無未定義翻譯及無效輸出。
6. 更新 README、CHANGELOG、頁尾版本號，通過驗收後再合併至 main。

首次部署：將本資料夾**內部文件**上傳至公開 GitHub repository `hk-salaries-tax-calculator` 根目錄，Settings → Pages → Deploy from a branch → main → / (root) → Save。`.nojekyll` 為空檔案，用於直接發佈靜態網頁。若改用不同 repository 名稱，請同步修改 index.html 與 README 的 GitHub / Pages 連結。

## 回歸測試及重構門檻

在 repository 根目錄執行（需要 Node.js）：

```sh
npm install --no-save --package-lock=false jsdom
node tests/regression-tests.js index.html
```

目前已納入新版四份測試檔案（103 項回歸斷言、獨立 NumPy 引擎、Node bridge、Playwright UI scan）。既有測試報告記錄原始 Git blob `a64796c1817ececd41f4d682c605a7d7d17ac828` 完成 103/103、2,000 組稅額一致及 UI 無問題。後續在 Chromium（載入原始 HTML 及修改後 HTML，並執行原有斷言，非 jsdom）獨立重跑：兩版均 103/103；針對本次修改的 4 種寬度 × 3 種語言 UI 檢查全部通過。原始完整 NumPy 隨機及 UI scan 未於該次驗證重跑。

```sh
python3 -m pip install numpy playwright
python3 -m playwright install chromium
python3 tests/engine3.py 1000
python3 tests/ui_scan.py
python3 tests/edge_cases.py
```

UI scan 需要 poppler-utils 的 `pdfinfo`。輸出 `tests/scan-output/` 已忽略。注意：獨立引擎目前未生成僱主住所、非均等業權及配偶傷殘等隨機情境；不可把 2,000 組一致當成這些規則已獨立驗證。engine3.py 已補上差異或結果不完整時的非零退出；ui_scan.py 發現問題時亦回傳非零退出碼。

重構必須保留 `window.hkTax` 的 `compute`、`Y`、`C`、`billCalc` 接口及結果格式；如拆分源碼，須保留可離線運行的單 HTML 打包產物並驗證其結果及匯出。

新增 `tests/edge_cases.py`：10 類各 50 個人工構造的邊界／組合情境，兩個年度共 1,000 組計算及 2,450 項數值斷言。已在 HTML Git blob `15111afb090464545b9ed0f377ddab4a535d1b91` 重跑，全部通過，無頁面腳本錯誤；失敗時回傳非零退出碼。需要 NumPy、Playwright 和 Chromium；可使用 `CHROMIUM_PATH` 指定瀏覽器。這是獨立計算的合成案例，不是 500 個稅務局公布的實例，亦不涵蓋所有法定資格或日期情境。

後續補測及規則核對重點：
- 僱主住所：4% / 8% / 10%、實際期間收入、自付租金、應課差餉租值選擇及租金扣除期間互斥。[IRD](https://www.ird.gov.hk/eng/tax/ere_house.htm)
- MPF：首 30 日及隨後不完整糧期的僱員供款假期；頁面不再詢問免供款月數：強積金預設自動估算（可手改），估算按每個工作月都有供款計，實際供款以糧單為準。[MPFA](https://www.mpfa.org.hk/en/MPF-system/mandatory-contributions/employees)
- 認可慈善捐款：本人及沒有分居的配偶合計達 HK$100，另檢查 35% 上限、分配及不得重複申索。[DIPN 37](https://www.ird.gov.hk/eng/pdf/dipn37.pdf)
- TVC/QDAP：每人合共 HK$60,000，TVC 優先且不可轉移；合資格年金保費可按夫婦規則分配。[IRD FAQ](https://www.ird.gov.hk/eng/faq/annuity_qp.htm)
- 居所貸款利息：分權共有人按實際業權比例，利息及扣除上限皆須核對；另測配偶提名。[IRD examples](https://www.ird.gov.hk/eng/tax/ind_hli_scen.htm)
- 配偶傷殘：分開／合併評稅、單方無入息、身份互換、不得重複申索等情境。

重構應先在分支完成，先保留可重現的回歸基線，再分開提交格式化、樣式整理、三語字典整理及計算規則變更。CSS 須保持 cascade、media queries 和原本順序，不能只依 selector 名稱刪除規則。對比重構前後的計算結果、畫面、匯出與不持久儲存資料的行為。未完成驗收前不要更換公開版引擎。

## 版本更新紀錄原則

CHANGELOG 按正式發佈版本整理，不按每次 commit 或細微修改新增章節。同一版本的功能、修正及驗收結果合併至現有版本條目；只有正式提升版本號時才新增版本條目。詳細修改歷史保留於 Git commits，測試細節及限制記錄於維護文件。不要為純文件或細微修改建立新的 GitHub Release。

## 文件及程式碼命名原則

專案文件、網頁、測試及程式碼註釋不使用特定 AI 工具或模型名稱。驗收結果以測試方法、版本及實際結果記錄，並區分既有報告與獨立重跑；不改寫驗證來源或誇大覆蓋範圍。

## 雙語文件同步及暫繳稅試算

每次修改 README 的功能、限制、使用方式或測試紀錄時，繁體中文及英文必須同步更新，不可只改其中一種語言。

新增獨立下一年度試算：預設稅單金額及兩期分期沿用本年度資料，另以獨立快照重用完整表格輸入下一年度資料，不覆蓋本年度資料。試算情境與正式暫繳稅估算分開顯示及匯出，不能將預測收入當作稅務局已批准的暫繳稅調整。參考 [IRD 暫繳稅緩繳 FAQ](https://www.ird.gov.hk/chi/faq/hpt.htm)。

本次 HTML blob `2f1b0f57be74627492edd432d58f67e6fb509bcd` 的 Chromium 驗證：原有 103/103 回歸斷言，500 個疑難案例（兩年度 1,000/1,000 組計算、2,450/2,450 項數值斷言），兩年度資料隔離、預測結果、取消、重設、窄屏及三語 PDF/CSV 專項通過。本地測試環境限制網頁導覽，儲存恢復以 localStorage 模擬資料重建頁面驗證；未執行真實 Safari 及完整 UI 掃描。

## 延伸邊界案例與變異測試

保留原有 `tests/edge_cases.py` 的 500 個專項案例，不覆蓋同名文件。新增：

```sh
node tests/edge-cases.js
python3 tests/edge_cases_extended.py
python3 tests/mutation_check.py
```

- `edge_cases_extended.py` 生成原有 500 筆邊界及綜合個案後去除 4 筆重複，保留 496 種不同原始輸入狀態，由新版獨立引擎計算；`--write` 只在全部驗證通過時重建凍結基準。
- `edge-cases.json` 為原始提供的凍結基準；`edge-cases.js` 核對完整 496 筆、兩年度及有限數值。
- `mutation_check.py` 先確認未修改版本通過，再於臨時副本逐一植入 23 項錯誤，使用凍結基準快速檢查；不把程式崩潰或測試不完整當成成功偵測。
- 傷殘受養人免稅額按受養人填寫（`a_kidd`、`a_p60d`、`a_sibd`、院舍長者 `el[].dd`），跟隨同一受養人嘅申索人；`engine3.py` 亦按此隨機生成及分配。舊 `a_dd` 只用於讀取舊表格。
- `engine3.py` 新增 TVC／QDAP 分配規則；原有隨機生成器仍未隨機化 QDAP。僱主住所租值、非均等業權、配偶傷殘由原有專項案例另行驗證，仍未整合入此通用獨立引擎。
- 於 HTML blob `2f1b0f57be74627492edd432d58f67e6fb509bcd` 實測：重新生成的 1,000 項獨立預期稅額及所有輸入狀態與凍結基準一致；A 類公式核對全部一致；Chromium 執行網頁引擎 1,000/1,000 通過，23/23 變異被偵測。環境未安裝 jsdom，以上為等價的 Chromium 比對，非直接執行 Node 測試命令。
- 最弱的兩項變異為 MPF 門檻 7,100 改至 7,000（2 次差異）、進修扣除上限 100,000 改至 100,500（4 次差異）；後續應補強其靈敏度。23/23 並非所有可能錯誤的覆蓋率。

## 停用欄位驗證及 CI

- 已修正停用扣除項目、配偶欄、年度、住所類型及切換自動 MPF 時的殘留非法輸入。保留最後有效狀態；已摺疊但仍生效的欄位不可跳過驗證。
- 停用欄位專項（現已整合至 `python3 tests/ui_scan.py`），涵蓋九種扣除、摺疊、配偶、年度、MPF、住所、業權及實際下載。
- `ui_scan.py` 發現問題以非零退出碼結束；列印驗證檢查實際產生的表格而非預設成功值。可使用 `CHROMIUM_PATH` 指定瀏覽器，受限本地環境可用 `CALC_HTML` 載入 HTML（不等同真實網址／來源儲存測試）。
- HTML blob `d022d22f15a22d84cfaaab1547121da3d6115752`：Chromium 123/123 回歸、2,000/2,000 稅額比對及 2,450/2,450 專項斷言通過；停用欄位及 PDF/CSV 下載專項通過。UI 掃描的零／非零回傳值以模擬成功及注入問題核對。
- `.github/workflows/ci.yml` 在 main push、PR 或手動執行，使用指定 Node/Python 版本與直接依賴版本，執行回歸、凍結基準、兩套獨立檢查、隨機、變異、UI 及匯出測試。首輪 Actions 尚待完成，不應宣稱全部 CI 已通過。
- **部署門檻仍須設定：** Settings → Branches／Rulesets，保護 main，要求 PR 及通過 `Tax calculator checks`，限制繞過並要求分支更新。現有 GitHub Pages 和 Cloudflare 按 main 部署的設定不改動；單靠 CI workflow 不會阻止直接推送後的部署，現有連接沒有修改分支保護的管理權限。

## HTML 離線下載

Cloudflare Pages 的 `/download` 由 `_redirects` 以 200 代理至根頁面，`_headers` 為此下載路徑設定 Content-Disposition: attachment；下載檔名為 `HK-Salaries-Tax-Calculator.html`。不複製 `index.html`，不需要後端或額外建置。README 中英文下載連結必須一致。部署後應核對 `/download` 回應的 Content-Disposition 及內容與根頁面一致；根頁面仍須正常顯示，不得附加下載標頭。

每次合併至 `main` 後必須查看 [發佈一致性檢查](https://github.com/Carl-XT/hk-salaries-tax-calculator/actions/workflows/deployment.yml)。工作流程會等待 Cloudflare Pages 更新，使用普通公開網址取得 `/` 和 `/download`，驗證 HTTP 200、HTML 內容類型、下載附件標頭及檔名，並將兩份完整 HTML 與該次 `main` 提交的 `index.html` 逐位元組比較（記錄 SHA-256）。只比較兩個網址不足以排除兩者同時停留於舊版。任何一項不符均會重試，超時則標為失敗；不可宣稱已發佈最新版本，須檢查 Pages 部署及快取後重跑。此為合併後部署驗證，與合併前的 `Tax calculator checks` 分開；不新增任何瀏覽器執行依賴。用戶裝置內已下載的舊檔案不會自動更新。

## 測試文件整理

測試目錄由 11 個文件減至 8 個。`edge-cases.js --states states.json [index.html]` 取代舊的 `run_states3.js`，與凍結基準及變異測試共用同一執行器；`ui_scan.py` 包含原有暫繳稅及停用欄位測試，重用夫妻匯出情境作列印檢查，取消完全重複的下載。保留全部 500 個專項案例和 496 種不同的延伸輸入（992 個年度結果），原有 4 筆完全相同的輸入與預期答案已刪除；延伸案例重新生成時會核對凍結基準，只有 `--write` 且驗證成功才重建。23 項變異及 1,000 個隨機情境仍由 CI 執行。舊版測試紀錄保留原來的案例數。

## 私隱模式（不持久保存）

表格、語言及主題僅在目前頁面記憶體內使用。不得新增任何稅務資料持久化機制。開啟時移除本工具舊版儲存鍵，不清除同源其他網站資料；歷史快取恢復時重新載入。測試以真實瀏覽器來源驗證不寫入儲存、刷新及關閉後重開。PDF、CSV、剪貼板及瀏覽器／作業系統自身的資料不屬此功能的刪除範圍。

## 全年入息介面及家庭分配搜尋

公開表格只收集全年總入息（4 月 1 日至翌年 3 月 31 日）。月薪、花紅拆分及按月輔助器已移除；保留舊數值輸入轉換只為既有凍結及獨立計算測試，不可重新加入公開表格。MPF 自動估算仍可覆蓋，複雜住所以已核實的全年租值及實際合資格期間為準。

家庭搜尋合併相同扣除與傷殘免稅額的院舍分配狀態，保留完整家庭免稅額候選；使用稅率轉折點及附近整元分配比較，而不固定抽樣 400 組。重疊長者以不劣於供養免稅額的扣除優先，並合併等價選項。保留明確計算資源上限及提示，不聲稱所有可能輸入均全局最優。新增 50 組大家庭獨立枚舉及六位重疊長者測試；不以測試數量代替法例核對。

## 2027 年政策更新準備

2026 年施政報告建議第二名及其後子女（2026 年 9 月 16 日或之後出生）的基本及首兩年額外免稅額提高至 HK$160,000。須先確認立法及正式生效細節，再設計各子女的出生日期、次序及年度資格，維持子女免稅額依法由同一配偶申索及避免重複。參考 [IRD 政策頁](https://www.ird.gov.hk/eng/tax/policyaddress2026.htm) 及 [FAQ](https://www.ird.gov.hk/eng/faq/policyaddress2026.htm)。2027/28 預算案公布後須另行確認 FINAL/PROV 年度、寬減、稅率及測試基準。未確認前不可更改現行稅額。合併評稅的標準稅率上限依《稅務條例》第 13(2)(b) 條的合計淨入息基礎計算，保留單一兩級門檻，日後以官方高收入例子再驗證。
