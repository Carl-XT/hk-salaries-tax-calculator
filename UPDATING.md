# 維護與年度更新

1. 以 `main` 最新版本為基準，在獨立分支修改。每次提交前檢查 diff。
2. 從 `index.html` 的 `TAX RULES` 區塊（`FINAL`、`PROV`、`Y`、`C`）開始核對年度規則。不要只改數值：同時檢查所有年度文案、暫繳稅日期、參考表、PDF、CSV、建議及資格變動。
3. 以稅務局及法例為準，區分已立法和建議措施。記錄來源與生效年度。
4. 測試單身、夫妻各自及合併、零收入、高收入、稅階邊界、各項扣除上限、夫妻身份互換、住所期間、長者重複申索、非法輸入。核對 PDF/CSV 與畫面金額勾稽。
5. 測試三語、手機/桌面、深色、Safari、Chromium、localStorage 恢復和實際下載。確認頁面無未定義翻譯及無效輸出。
6. 更新 README、CHANGELOG、頁尾版本號，通過驗收後再合併至 main。

首次部署：將本資料夾**內部文件**上傳至公開 GitHub repository `hk-salaries-tax-calculator` 根目錄，Settings → Pages → Deploy from a branch → main → / (root) → Save。`.nojekyll` 為空檔案，用於直接發佈靜態網頁。若改用不同 repository 名稱，請同步修改 index.html 與 README 的 GitHub / Pages 連結。
