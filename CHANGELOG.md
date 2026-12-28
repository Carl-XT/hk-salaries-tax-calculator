# 更新紀錄 / Changelog

## Unreleased

- 自動化：每日自動將計算器嘅稅率、免稅額、扣除上限同寬減，同稅務局及積金局網頁逐項比較。星期一全部一樣先會更新頁面嘅資料日期，並且要通過全部測試先上線；有一項唔同或者讀唔到網頁，就乜都唔改，由 GitHub 發電郵通知。自動改動只限日期。頁面同計法不變。
- Automated: every day the calculator's rates, allowances, deduction caps and one-off reductions are compared with the IRD and MPFA pages. On Mondays the data date moves, only when everything matches and all tests pass. If a figure differs or a page cannot be read, nothing changes and GitHub sends an email. Only the date can ever be changed this way. The page and its calculations are unchanged.
- 改動：結果區「多賺 1 萬」嗰行換成「每月稅後收入約」：全年收入減強積金同薪俸稅，再除 12；兩個人都有收入就合埋計。公司住所租值唔係現金，冇計入；租金、TVC 等開支未扣。算式寫喺計算明細最底。稅款計法、PDF、CSV 同複製內容不變。
- Changed: monthly income after tax and MPF replaces the "Earn HK$10,000 more" line in the result panel: annual income less MPF and salaries tax, divided by 12, for both spouses together when both have income. Rental value of employer housing is not money received and is left out; rent, TVC and other spending are not taken off. The sum is spelt out at the end of the tax breakdown. Tax, PDF, CSV and copied text are unchanged.
- 文件：README 頂部加上網站、版本、測試同授權四個 badge，代替原本手寫嘅版本號。
- Docs: the README opens with website, release, tests and license badges in place of a typed version number.
- 修正：夫婦分開評稅時每人各有一張評稅通知書，但「對一對」只得一格，填自己嗰張就會話稅局少收，計多咗都睇唔出。而家兩個人都有收入就每人一格，加埋先比較，並寫明計算器計出每人幾多；只填一格會提你填埋另一格。可能原因加咗「未揀合併評稅」（附補揀方法）同「免稅額由另一位申索」，以前兩樣都會寫成「收入可能多咗」。例：收入 700,000 同 500,000、供養一位 60 歲以上父母，你嗰張應該係 64,000；免稅額冇批就變 72,500，以前話少收 30,000，而家話多 8,500。
- Fixed: a couple taxed separately have a notice of assessment each, but the notice check had one box. Entering your own notice said the IRD had charged less, even when it had charged too much. When both spouses have income there is now a box for each: the two are added up before comparing, the calculator's figure for each spouse is shown, and one box filled asks for the other. Joint assessment not chosen (with how to choose it now) and an allowance claimed by the other spouse are now possible causes; both used to be reported as higher income. Example: income of 700,000 and 500,000 with one parent aged 60 or above. Your notice should be 64,000, and 72,500 with the parent allowance refused. The check used to say 30,000 less; it now says 8,500 more.
- 修正：同一年租樓又買樓，頁面叫人填買樓之前嘅月數，會計細咗租金上限。上限係按租約期攤分，所以成交之後未完約嘅月份都要計入月數。例（稅務局住宅租金 FAQ 第 38 題）：月租 10,000、租約全年有效、7 月 1 日成交，可以扣 30,000；照舊文字填只得 25,000。計法不變，改咗三種語言嘅說明。
- Fixed: for renting and then buying in the same year, the page asked for the months before the purchase, which made the rent ceiling too small. The ceiling follows the tenancy period, so months after completion count while the tenancy still runs. Example (IRD domestic rent FAQ Q38): 10,000 a month, a tenancy all year and completion on 1 July gives 30,000; the old wording gave 25,000. The calculation is unchanged; the wording is corrected in all three languages.
- 修正：夫婦可以分配嘅扣除（租金、自願醫保、捐款等）以前會分成 1 同 99,999 呢類數字，只係為咗慳仙位嗰 HK$1。而家盡量成筆由一個人申索，要分就用整千或者整百，稅款最多多 HK$1；本身唔使交稅就一定唔會多。
- Fixed: deductions a couple can share (rent, VHIS, donations and so on) were split into figures such as 1 and 99,999, only to gain HK$1 from dropped cents. Each now goes to one spouse where possible, or is shared in whole thousands or hundreds. The tax is at most HK$1 more, and never more when it is nil.
- 修正：可扣稅自願性供款（TVC）建議以前會叫人供多過有用嘅金額。例：收入 160,000、稅款 140，以前建議供 60,000，而家係 7,000。
- Fixed: the TVC tip suggested paying in more than saves tax. Example: with income of 160,000 and tax of 140 it said 60,000; it now says 7,000.
- 修正：主頁答咗「有」交過 2025/26 暫繳稅但未填金額，以前當交咗 0，分期金額會錯。而家同稅單視窗一樣會叫你填金額，未填之前只顯示未扣已繳暫繳稅嘅合計；PDF、CSV、列印同複製跟住一樣。
- Fixed: answering Yes to 2025/26 provisional tax paid without an amount counted as a payment of nil on the main page, so the instalments were wrong. It now asks for the amount, as the tax bill window does, and until then shows only the total before that payment. PDF, CSV, print and copy follow.
- 測試：獨立引擎照樣逐元比較最低稅款，另外核對顯示嘅稅款只可以等於最低稅款或者多 HK$1；瀏覽器測試加入夫婦對稅單嘅版面；變異測試增至 55 個錯誤。
- Tests: the independent engines still compare the least tax to the dollar, and the tax shown must equal it or be HK$1 more. The browser scan covers the notice check for a couple, and the mutation checks plant 55 bugs.
- 修正：開頁時表格有時會跳一下。原因係最後一段樣式排喺程式後面，頁面顯示咗先至讀到；而家移到程式前面，一顯示就係最終位置。載入後嘅畫面不變。
- Fixed: the form sometimes jumped as the page opened, because the last block of styles came after the script and arrived once the page was already showing. It now comes before the script, so everything is in its final place from the start. The loaded page looks the same.
- 測試：`tests/ui_scan.py` 將頁面分兩截傳送，喺程式之後停住，檢查其餘內容到齊後冇任何元素移位。
- Tests: `tests/ui_scan.py` sends the page in two pieces, held right after the script, and checks that nothing moves when the rest arrives.
- 整理：PDF、CSV、列印同複製用嘅報表直接收資料嚟計，稅單視窗出 PDF 唔使再暫時換走全頁資料。清走冇用嘅文字、舊輸入框分支，同埋被後面規則蓋過嘅 CSS。畫面、數字同匯出內容不變。
- Tidied: the report behind PDF, CSV, print and copy takes its data as an argument, so the tax bill window no longer swaps the page's inputs out while it makes its PDF. Unused text, a branch for input boxes that no longer exist, and CSS that later rules always overrode are gone. The page, its figures and its exports are unchanged.
- 整理：頁面所有金額框嘅輸入、檢查同離開處理，由六段各自嘅程式改做一段；每個框只寫明數字存喺邊、可唔可以打算式同上限。輸入行為不變。
- Tidied: typing, checking and leaving an amount box is now one piece of code instead of six; each box only states where its figure is kept, whether it takes a sum, and its limit. The boxes behave as before.
- 整理：說明文字入面嘅扣除上限同免稅額（三種語言）改為由稅務規則填入，按所選年度顯示；將來改上限只需要改一處。而家顯示嘅數字不變。
- Tidied: caps and allowances quoted in the explanations, in all three languages, now come from the tax rules for the year on screen, so a changed cap is edited in one place. The figures shown today are the same.
- 測試：回歸測試會拒絕直接寫喺文字入面嘅上限，並核對某一年改咗上限時，只有嗰年嘅文字跟住變。
- Tests: the regression checks reject a cap typed in a sentence, and confirm that a cap changed for one year changes that year's text only.
- 測試：新增 `tests/page_diff.py`，喺兩版頁面跑同一批步驟，比較資料、文字、錯誤提示、PDF、CSV、列印同複製內容。CI 喺 pull request 會同 main 比較；呢步只作參考。
- Tests: new `tests/page_diff.py` runs the same steps on two copies of the page and compares inputs, text, errors, PDF, CSV, print and copied text. On pull requests CI compares against main; the step is informational.
- 測試：回歸測試加入三條 HKICPA M14 題目嘅數字（2023 年 6 月第 6(b) 題、2026 年題庫第 19(b) 同 (c) 題）。頁面不變。
- Tests: three more HKICPA M14 figures in the regression tests (June 2023 Q6(b), 2026 question bank Q19(b) and (c)). The page is unchanged.
- 資料：2026 年 12 月 28 日再用稅務局網頁核對 2025/26 同 2026/27 嘅稅率、稅階、標準稅率、免稅額、扣除上限、2025/26 寬減同暫繳稅緩繳限期，全部冇變；施政報告建議嘅第二名及其後子女免稅額 160,000 仲未立法，照舊未計入。`DATA_AS_OF` 同頁尾日期改為 2026-12-28。
- Data: re-checked the 2025/26 and 2026/27 rates, bands, standard rate, allowances, deduction caps, the 2025/26 reduction and the provisional tax holdover deadlines against IRD pages on 28 December 2026; nothing changed. The proposed HK$160,000 child allowance for second and later children is not yet law and is still left out. `DATA_AS_OF` and the footer date are now 2026-12-28.

## v1.1.1 · 2026-12-22

- 修正：對一對兩個金額框打錯數字（例如 `36.789.00`、`-500`），以前會顯示「少收 HK$0」或者照錯誤數字比較，而家會話「請輸入有效嘅金額」。逗號、HK$ 同仙位照用。
- Fixed: a malformed amount in the two notice-check boxes (such as `36.789.00` or `-500`) was compared as some other figure, or showed "HK$0 less". It now asks for a valid amount. Commas, HK$ and cents still work.
- 修正：主頁已經答咗有冇交過 2025/26 暫繳稅，稅單視窗唔使再答一次，會帶入答案同金額；「重設」會返去主頁嘅答案。編輯 2026/27 預計資料時亦用返 2025/26 嘅答案。
- Fixed: when the provisional tax question for 2025/26 is already answered on the main page, the tax bill window starts from that answer and amount, and Reset returns to it. The same applies while a 2026/27 forecast is being edited.
- 改動：租金可以打算式，同收入一樣，例如 `14000*12`。適用於租金、合資格月份租金、多份租約每份嘅租金，同埋公司住所自己俾嘅租。
- Changed: rent takes sums the way income does, such as `14000*12`: the rent box, rent for the eligible months, each tenancy in the list, and rent you paid for employer housing.
- 整理：稅單視窗嘅估算、對一對同 PDF 用同一個函數整理 2025/26 資料；收入同租金共用同一個算式處理。
- Tidied: the tax bill window's estimate, notice check and PDF take their 2025/26 figures from one function, and income and rent share one sum handler.
- 測試：獨立引擎加入 2020/21 至 2024/25、多份租約同年內結婚，凍結基準多 78 個情境、390 次比對，全部一致；變異測試由 31 個錯誤加到 54 個，全部捉到。
- Tests: the independent engine now covers 2020/21 to 2024/25, tenancy lists and the year of marriage, adding 78 cases and 390 comparisons to the frozen baseline, all in agreement. Mutation checks go from 31 planted bugs to 54, all caught.
- 新增：頁面左上角標題前面加銀包圖標，同網站圖標一樣，但唔要深藍色底；頁首高度不變。
- Added: the wallet from the site icon now sits before the title at the top left, without its navy tile. The header is no taller.
- 新增：頁尾「分享計算器」旁邊加「加到桌面」。Chrome、Edge 等會直接彈出安裝提示；iPhone、Mac Safari、Firefox 同 App 內置瀏覽器冇呢個功能，撳咗會顯示嗰個瀏覽器嘅步驟，再撳一次收返。由圖標打開或者離線檔案唔會顯示呢個按鈕。冇用 Service Worker，每次打開都係最新版本。
- Added: "Add to desktop" ("Add to home screen" on phones) next to "Share calculator" in the footer. Chrome, Edge and similar browsers open their install prompt; iPhone, Safari on Mac, Firefox and in-app browsers have none, so a press shows that browser's steps and a second press hides them. The button is absent when the page is opened from its icon or from a saved file. There is no service worker, so every opening loads the current version.
- 修正：編輯 2026/27 預計資料時開稅單視窗，或者匯出報表，稅單錯用咗預計收入。而家用返 2025/26 填嘅資料計，視窗會寫明。例：今年收入 600,000、預計 300,000，稅單合計由錯嘅 14,420 改返做 111,790。
- Fixed: while a 2026/27 forecast was being edited, the tax bill window and the exported report worked out the bill from the forecast income. They now use the figures entered for 2025/26, and the window says so. Example: income 600,000 this year and 300,000 forecast gave a bill total of 14,420; it is now 111,790.
- 修正：喺 2026/27 填咗新生 BB，稅單一律當佢喺 2025/26 已經出世，2026 年 4 月 1 日或之後先出世嘅就會計少咗稅。而家稅單視窗會問 BB 喺邊個年度出世（多過一個就問有幾多個），揀咗先計；對稅單、PDF、CSV、列印同複製都跟同一個答案，冇填新生 BB 就唔會問。由 2024/25 或更早年度開對稅單，嗰年嘅新生 BB 喺 2025/26 亦唔再當新生。
- Fixed: a newborn entered for 2026/27 was always treated as already born in 2025/26, which understated the bill for a baby born on or after 1 April 2026. The tax bill window now asks which year the baby was born in (or how many, if more than one) and shows a figure once answered; the notice check, PDF, CSV, print and copy follow the same answer. It is asked only when a newborn is entered. When the notice check is opened from 2024/25 or an earlier year, that year's newborn no longer counts as one in 2025/26.
- 修正：收入、配偶收入或者已繳暫繳稅有小數（例如 412,345.60），稅單視窗會話輸入有錯。而家同主頁一樣照計，收入唔計仙位。
- Fixed: an income, spouse income or provisional tax paid with cents (such as 412,345.60) was refused in the tax bill window. It now works as on the main page; cents of income are dropped.
- 修正：已婚時唔再顯示「單親」一行。稅款不變。
- Fixed: the single parent row no longer appears for married people. The tax is unchanged.
- 改動：網頁小圖標、手機主屏幕圖標同分享預覽圖由三條柱改做銀包。
- Changed: the browser tab icon, home-screen icons and link preview image now show a wallet instead of three bars.
- 資料：2026 年 12 月 22 日再用稅務局網頁核對 2025/26 同 2026/27 嘅稅率、稅階、標準稅率、免稅額、扣除上限、2025/26 寬減同暫繳稅緩繳限期，全部冇變；`DATA_AS_OF` 同頁尾日期改為 2026-12-22。
- Data: re-checked the 2025/26 and 2026/27 rates, bands, standard rate, allowances, deduction caps, the 2025/26 reduction and the provisional tax holdover deadlines against IRD pages on 22 December 2026; nothing changed. `DATA_AS_OF` and the footer date are now 2026-12-22.
- 修正：喺手機同平板，稅單視窗揀「收到咗：對一對」或者答「有」時，唔再自動將游標放入金額框，所以唔會未撳框就彈出數字鍵盤；撳金額框先會出鍵盤。電腦上不變。
- Fixed: on phones and tablets, choosing the check tab or answering Yes in the tax bill window no longer puts the cursor in an amount box, so the number keyboard only opens when you tap a box. Computers are unchanged.
- 改動：稅單視窗重新排版成單欄，好似收據咁由上讀到落：所有內容同頂部「✕」、底部「完成」左右對齊，有冇捲動條都一樣；收入一行，金額靠右；「唔清楚／冇／有」獨立一行、三格等闊；結果改為文字行（第一期、第二期、合計），合計放大用稅款顏色，唔再用深藍色大塊；已選分頁及答案用淺灰底深色字。主頁不變。
- Changed: the tax bill window is rebuilt as one column that reads top to bottom like a receipt. Every block lines up with Close at the top and Done at the bottom, with or without a scrollbar; income is one row with the amount on the right; Not sure / No / Yes sit on their own row as three equal cells; the result is plain rows (1st instalment, 2nd instalment, total) with the total larger in the tax colour instead of a navy block; the picked tab and answer use a pale grey fill with dark text. The main page is unchanged.
- 改動：稅單視窗底部「下載 PDF」對準視窗正中，「重設」同「完成」位置不變。
- Changed: in the tax bill window footer, Download PDF now sits on the window's centre line; Reset and Done stay where they were.
- 改動：稅單視窗所有金額框（收入、已繳暫繳稅、對一對兩格）改成主頁樣式：框內左邊寫「HK$」，冇提示字；標題刪咗「（HK$）」。揀「有」但未填金額，照舊提示「請填已繳暫繳稅金額」。
- Changed: every amount box in the tax bill window (income, provisional tax paid, and the two notice boxes) now looks like the main page's: HK$ inside the box on the left and no hint text; "(HK$)" is gone from the labels. Choosing Yes without an amount still asks for the provisional tax paid.
- 改動：稅單視窗改用主頁嘅顏色、字體同控制項：深色模式會跟住轉；「唔清楚／冇／有」同「估一估／對一對」用主頁嘅選擇按鈕（分頁較大、橫跨整行）；「重設」「下載 PDF」「完成」同輸入框跟主頁嘅按鈕同金額框；合計區用結果欄嘅深藍同粉紅數字。視窗嘅「下載稅單 PDF」改名「下載 PDF」。版面、內容同計法不變。
- Changed: the tax bill window now uses the main page's colours, fonts and controls, so it follows the dark theme. The "Not sure / No / Yes" choices and the two tabs use the main page's segmented buttons (the tabs larger and full width); Reset, Download PDF, Done and the amount fields match the main page's buttons and amount boxes; the total uses the result panel's navy and pink figure. The window's PDF button is now "Download PDF". Layout, content and calculations are unchanged.
- 資料：2026 年 12 月 14 日再用稅務局網頁核對 2025/26 同 2026/27 嘅稅率、稅階、標準稅率、免稅額、扣除上限、2025/26 寬減同暫繳稅緩繳限期，全部冇變；`DATA_AS_OF` 同頁尾日期改為 2026-12-14。
- Data: re-checked the 2025/26 and 2026/27 rates, bands, standard rate, allowances, deduction caps, the 2025/26 reduction and the provisional tax holdover deadlines against IRD pages on 14 December 2026; nothing changed. `DATA_AS_OF` and the footer date are now 2026-12-14.
- 改動：結果卡底部嘅「資料更新至…」一行刪咗。「已用稅務局例子核對」同「用稅務局計算器對數」兩個連結搬到頁尾「稅率及免稅額資料更新至…」嗰行後面，日期只出現一次。頁尾日期照樣寫入 HTML，回歸檢查改為核對呢個日期等於 `DATA_AS_OF`。
- Changed: the date line at the bottom of the result card is gone. Its two links, "Tested against IRD examples" and "Cross-check with the IRD calculator", now follow the footer's "Tax rates and allowances checked up to …" line, so the date appears once. The footer date is still written into the HTML, and the regression check now keeps that date equal to `DATA_AS_OF`.
- 改動：結果卡嘅「暫繳稅」同「對照稅單」合成一個「稅單」區，一句說明加一個按鈕。按鈕打開一個稅單視窗，唔再切換年度。視窗頂部分兩頁：「未收到：估一估」按 `FINAL` 年度收入估下一張稅單（1 月同 4 月兩期），可以喺視窗內改收入、揀有冇交過暫繳稅，同下載 PDF；「收到咗：對一對」就係原來嘅對照稅單，計法不變，用視窗入面嘅收入。兩頁共用同一份資料，唔使填兩次。`FINAL` 年度保留原本嘅稅單估算表，下面加「已收到稅單？對一對」；更早年度只有對一對。視窗文字有三種語言，年份跟 `FINAL`、`PROV`、`PROV_END`，唔再用 `alert()`。
- Changed: the result card's "Provisional tax" and "Check your tax notice" sections are now one "Tax bill" section with one line and one button. The button opens a tax-bill window instead of switching the year. The window has two tabs: "Not yet: estimate" works out the next bill (January and April instalments) from `FINAL` income, with income edits, the provisional-tax-paid choice and a PDF download inside the window; "Got it: check" is the former notice check, with the same logic, using the window's income. Both tabs share the same figures, so nothing is entered twice. The `FINAL` year keeps its bill table, with a "Got your tax notice? Check it" button under it; earlier years show only the check. The window's text is in all three languages, years follow `FINAL`, `PROV` and `PROV_END`, and there is no `alert()`.
- 改動：視窗嘅「下載 PDF」用返結果卡同一個 PDF 版面，按 `FINAL` 年度同視窗入面嘅收入、已交暫繳稅計。`PROV` 年度嘅「下載 PDF」多咗下一張稅單嘅部分。PDF 頁腳加網址 hksalarytax.pages.dev。
- Changed: the window's PDF button now builds the same PDF as the result card, for `FINAL` with the window's income and provisional tax paid. The `PROV` year's "Download PDF" now includes the next tax bill section. The PDF footer now ends with hksalarytax.pages.dev.
- 修正：電腦版浮動「要交 HK$」條會蓋住右邊結果卡最底嘅慳稅提示。而家要等結果卡捲過咗佢嘅位置先會出現；手機版不變。
- Fixed: on desktop the floating "HK$ due" bar could cover the last saving tip at the bottom of the result card. It now appears only once the result card has scrolled above it; phones are unchanged.
- 測試：`tests/ui_scan.py` 新增稅單視窗檢查：兩頁 × 三種語言 × 深淺色 × 6 個尺寸（360×740、393×852、768×1024、1051×800、1440×900、1280×600），檢查視窗唔超出畫面、冇橫向捲動、關閉同底部按鈕睇得到、內容太長時只係視窗內部捲動而且捲到最底，600px 以下係底部彈出式。
- Tests: `tests/ui_scan.py` now checks the tax-bill window on both tabs in three languages, light and dark, at six sizes (360×740, 393×852, 768×1024, 1051×800, 1440×900, 1280×600): it stays on screen with no sideways scroll, the close and footer buttons stay in view, only the window body scrolls when the content is taller and it scrolls to the end, and under 600px wide it sits at the bottom as a sheet.
- 新增：加到 iPhone 或 Android 主屏幕時用返計算器嘅柱狀圖標同短名「薪俸稅計算」，唔再顯示自動生成嘅「香」字。新增 `apple-touch-icon.png`、`icon-192.png`、`icon-512.png` 同 `manifest.webmanifest`；CSP 只容許同網站嘅圖片（`img-src 'self' data:`）同 manifest（`manifest-src 'self'`），冇 Service Worker，離線單一檔案照用。
- Added: adding the page to an iPhone or Android home screen now shows the calculator's bar-chart icon and the short name "薪俸稅計算" instead of an auto-generated letter. New `apple-touch-icon.png`, `icon-192.png`, `icon-512.png` and `manifest.webmanifest`; the CSP allows only same-site images (`img-src 'self' data:`) and manifest (`manifest-src 'self'`). No service worker; the offline single file still works.

## v1.1.0 · 2026-12-13

- 改動：信任說明嘅資料日期直接寫喺 HTML 入面，冇執行 JavaScript 嘅搜尋引擎同 AI 爬蟲都睇到；回歸測試會檢查佢同 `DATA_AS_OF` 一致。
- Changed: the trust line's data date is now written into the HTML, so search engines and AI crawlers that do not run JavaScript can see it; a regression check keeps it equal to `DATA_AS_OF`.
- 修正：全年已婚而只有一方有收入時，租金由有收入嗰位申索兩個人所付嘅全部租金（上限照計），唔再用「按已協議申索金額計算」嘅分配。之前會漏咗另一半嗰份：例如租金 90,000、協議自己 30,000，只有自己有收入時只扣 30,000，只有配偶有收入時只扣 60,000，兩個情況都應該扣 90,000。依據稅務局住宅租金 FAQ 第 3 題同 BIR60 指引第 8.5 部。兩個人都有收入、或者年內結婚，結果不變。分配欄下面嘅說明多咗一句講明呢點。
- Fixed: when married all year with only one spouse earning, that spouse now claims all the rent paid by both (subject to the ceiling) and the agreed claim amounts are not used. The other spouse's share used to be dropped: with rent of 90,000 and your agreed 30,000, only 30,000 was deducted when only you earned and only 60,000 when only your spouse earned; both should be 90,000. Per the IRD domestic rent FAQ Q3 and BIR60 guide Part 8.5. Results are unchanged when both earn or in the year of marriage. The hint under the agreed amounts now says so.
- 改動：網址冇 `?lang=` 時預設用繁體中文（粵語）開啟，唔再預設英文；仍然唔會讀瀏覽器語言設定。分頁標題未載入腳本前顯示中英文。
- Changed: without a `?lang=` link the page now opens in Traditional Chinese (Cantonese) instead of English; it still never reads the browser's language setting. Before the script runs, the tab title shows both languages.
- 新增：結果卡下面一行小字，寫資料更新日期、「已用稅務局例子核對」（連去測試說明）同稅務局計算器連結，方便對數。
- Added: one line of small text under the result card with the data date, "Tested against IRD examples" (linking to the testing notes) and a link to the IRD calculator for cross-checking.
- 新增：搜尋引擎同 AI 用嘅資料：三個語言版本嘅 `hreflang` 連結、每個版本嘅 canonical、`<head>` 入面一段 JSON-LD（只係資料，瀏覽器唔會執行）、`robots.txt`（所有爬蟲都可以讀）、`sitemap.xml` 同 `llms.txt`。全部唔會令頁面載入任何嘢；CSP 同私隱檢查照舊，`csp_hash.py` 同 `privacy_static.py` 只容許呢兩種標記。`rules_freshness.py` 會喺呢啲文字同稅務局計算器連結嘅年度落後時提醒。
- Added: data for search engines and AI crawlers: `hreflang` links for the three language versions, a canonical address for each, one JSON-LD block in `<head>` (data only; browsers never run it), `robots.txt` (all crawlers allowed), `sitemap.xml` and `llms.txt`. None of them makes the page load anything; the CSP and privacy checks are unchanged apart from `csp_hash.py` and `privacy_static.py` allowing exactly these two kinds of markup. `rules_freshness.py` now reminds when the years in this text or in the IRD calculator links fall behind.
- 修正：粵語介面填咗「股份期權收益、董事袍金等」之後，計算明細會因為腳本錯誤冇更新。
- Fixed: in the Cantonese interface, entering share option gains or director's fees caused a script error that stopped the breakdown from updating.
- 維護：新增每星期一次嘅提醒檢查（`tests/rules_freshness.py`、`.github/workflows/rules-freshness.yml`）。到咗 PROV 結束年份嘅 6 月 1 日仲未轉 `FINAL`／`PROV`、`HOLDOVER_DUE` 唔屬於而家嗰張稅單，或者 `DATA_AS_OF` 超過 200 日，檢查就會失敗，GitHub 會電郵通知。只喺排程同手動執行，唔會阻住 pull request。網頁不變。
- Maintenance: a weekly reminder check (`tests/rules_freshness.py`, `.github/workflows/rules-freshness.yml`). It fails, and GitHub emails the owner, from 1 June of PROV's end year if `FINAL`/`PROV` have not been switched, when `HOLDOVER_DUE` does not belong to the current bill, or when `DATA_AS_OF` is over 200 days old. Scheduled and manual runs only, so it never blocks a pull request. The page is unchanged.
- 重構：`marginal()` 改為由呼叫者傳入課稅年度，唔再固定讀 PROV 嘅規則。而家只有 PROV 會用到，結果不變。
- Refactor: `marginal()` now takes the year of assessment from its caller instead of always reading PROV's rules. Only PROV uses it today, so results are unchanged.
- 維護：整理 CSS。刪走 115 條一定會俾後面同一選擇器（同一或更闊嘅 media 條件）覆寫嘅宣告，例如舊嘅 `#yearSelect`、`.more>summary`、`.chip` 樣式；頁尾六個相連嘅 `<style>` 合併成一個，次序不變。只刪永遠唔會生效嘅宣告，用咗 `:has()`、`color-mix()` 之類新語法嘅覆寫唔計，以免舊瀏覽器失去後備樣式。網頁外觀應該完全不變。
- Maintenance: CSS tidy-up. Removed 115 declarations that a later rule with the same selector (under the same or a wider media condition) always overrides, such as the old `#yearSelect`, `.more>summary` and `.chip` styles, and merged the six adjacent `<style>` blocks at the end of the page into one, in the same order. Only declarations that can never apply were removed; overrides using newer syntax such as `:has()` or `color-mix()` were not counted, so older browsers keep their fallbacks. The page should look exactly the same.
- 測試：新增 `tests/style_diff.py`，喺 Chromium 同 WebKit 逐個元素（連 `::before`／`::after`）比較兩版頁面嘅 computed style，覆蓋 6 個闊度、深淺色同兩種語言。CI 喺 pull request 會同 main 比較並列出有變嘅元素；呢步只作參考，唔會令檢查失敗。
- Tests: new `tests/style_diff.py` compares the computed style of every element (including `::before`/`::after`) between two copies of the page in Chromium and WebKit, at 6 widths, light and dark, in two languages. On pull requests CI compares against main and lists any element whose style changed; the step is informational and does not fail the checks.
- 測試：補測試未有走過嘅分支。回歸測試由 794 項加到 839 項，包括全年總額連強積金數、業權比例只填一方或超過 100%、租約清單空白／超過 12 個月／同時有僱主提供居所、總租金留空但填咗合資格租金、年內結婚分別填供樓利息、合併評稅轉捐款、安老院院費多過申報人數或組合超過 128 個、下年暫繳稅估算要核對嘅情況。預期數字逐項手算。`engine3.py` 將每 4 個隨機案例用全年總額再輸入一次（1,000 → 1,250 個，2,500 次比對）。計算引擎覆蓋由 96.8% 升到 98.5%，未有測試走過嘅片段由 30 段減到 7 段。冇刪任何測試：同一路徑嘅案例驗嘅係唔同金額，刪咗會少咗金額邊界檢查。網頁不變。
- Tests: cover branches no test reached. Regression checks go from 794 to 839, adding annual income with an MPF figure, ownership shares given for one owner only or over 100%, an empty tenancy list, more than 12 months, or employer housing alongside it, eligible rent typed with the total blank, home loan interest typed for each spouse in the year of marriage, a donation moved to joint assessment, more care-home rows than parents or over 128 combinations, and next year's estimate needing a check. Expected figures are hand computations. `engine3.py` enters every fourth random household again as annual totals (1,000 → 1,250 cases, 2,500 comparisons). Engine coverage rises from 96.8% to 98.5%, and the untested fragments drop from 30 to 7. No test was removed: cases on the same code path check different amounts, so dropping them would lose amount-boundary checks. The page is unchanged.
- 測試：`style_diff.py` 先將屬性按名稱排好先比較，有差異會再讀三次，逐項屬性相同就唔計。之前 Chromium 會因為自訂屬性嘅排列次序唔同，報晒所有元素都有差異。
- Tests: `style_diff.py` now compares properties in name order, reads a difference again up to three times, and ignores elements whose properties all match. Chromium had reported every element as different because custom properties were listed in a different order.

- 新增：頁尾版本號旁邊加作者名「Carl XU」（英文「By Carl XU」）同「MIT 開源」連去 LICENSE 檔，同埋 `<meta name="author">`。
- Added: the author name "Carl XU" next to the version in the footer ("By Carl XU" in English) and "MIT licensed" linking to the LICENSE file, plus `<meta name="author">`.
- 修正：所有「要核對」提示都寫明係邊一項同點解。手機底部欄由「有項目要核對」改為「要核對：租金」之類，結果卡逐項寫原因（例如「有份租約未填租金」「每份租約要填婚前月數」），撳底部欄會跳去要改嘅欄位。所有提示由同一張清單產生，測試會喺有提示但冇寫項目時失敗。
- Fixed: every "needs checking" state now says which item and why. The mobile bottom bar shows e.g. "check Rent" instead of "needs checking", the result card gives each reason (such as "A tenancy has no rent entered" or "enter each tenancy's months before the marriage"), and tapping the bar goes to the field to fix. All warnings come from one list, and a test fails if a warning shows without naming its item.
- 新增：年內結婚可以直接計租金扣除，包括搬過屋。租金照舊用單份租約嘅欄位（月數預設 12、其他租客加減掣、簽約人按鈕），剔「年內結婚」後多一格「其中結婚前住咗幾多個月」：婚前由簽租約嘅人各自按單身計上限，婚後兩夫婦共用一個上限，依據稅務局住宅租金 FAQ 第 22–23 題同例子 7。唔填當 0，即全年共用一個上限，唔會多計。年中搬屋就撳「再加一份租約」，每份各自填婚前月數。空白欄位唔會出提示。同住子女額外扣除點分配冇官方說明，所以年內結婚兼同仔女住仍然要填已確認嘅可扣租金；供樓利息亦照舊要填已核實金額。冇剔年內結婚時結果不變。
- Added: the rent deduction in the year of marriage is now worked out, including a move. Rent keeps the usual one-tenancy fields (months default to 12, the other-tenants stepper, the signer buttons); ticking "married during the year" adds one field, "of these, months before the marriage": before the marriage whoever signed claims as a single person with their own cap, after it the couple shares one cap, per the IRD domestic rent FAQ Q22–23 and example 7. Left blank it counts as 0, so the couple shares one cap all year and nothing is overstated. After a move, "Add another tenancy" lists each tenancy with its own months before the marriage. Blank fields raise no warning. There is no official guidance on splitting the additional deduction for a child at home, so a marriage year with a child at home still needs a confirmed deductible amount, as does home loan interest. Results are unchanged when the marriage box is not ticked.
- 測試：私隱承諾改由自動測試把關。新增 `tests/privacy_static.py`（逐項檢查 HTML 同 `_headers` 嘅 CSP、冇外部資源、指令碼冇網絡同儲存介面）；`privacy_session` 改用線上相同嘅回應標頭，覆蓋匯出 PDF／CSV 同複製，並檢查網址唔含填寫數字、冇 CSP 違規、冇 Cookie／IndexedDB／快取。README 私隱聲明同步更新，寫明測試同回報只用虛構數字。網頁本身不變。
- Tests: the privacy promises are now enforced by automated checks. New `tests/privacy_static.py` (the CSP in the HTML and `_headers` directive by directive, no external resources, no network or storage APIs in the script); `privacy_session` now runs under the live response headers, covers PDF/CSV export and copy, and checks that no entered figure appears in any address, with no CSP violations and no cookies, IndexedDB or caches. The README privacy statement is updated and says tests and reports use made-up figures only. The page itself is unchanged.
- 修改：手機版表格同計算明細整理。頂部私隱提示縮短為「本機計算，唔上傳、唔保存。只供估算。」，稅務資料日期同「實際稅款以稅務局評稅為準」搬去頁尾；欄位標題同輸入數字稍為放大；手機底部總額欄改得更緊湊（保留「示例」標記），睇緊計算明細時會自動收起。螢幕上嘅計算明細分成「入息及扣除」、免稅額、「比較稅款」三段，突出所用評稅方法同應繳稅款，累進稅率分級明細可以逐人展開；矮屏手機減少上下留白，唔使捲動就見到年收入欄。PDF、CSV 同複製內容不變。
- Changed: a tidier mobile form and computation. The privacy notice at the top is shortened to "No uploads. Nothing saved. Estimates only.", and the tax data date and "The IRD assessment is final" move to the footer; field labels and entered amounts are slightly larger; the mobile bottom total bar is more compact (the "Sample" badge stays) and hides while the computation is on screen. The on-screen computation is grouped into income and deductions, allowances, and the tax comparison, with the method used and the tax payable highlighted and each person's progressive tax bands available on demand; short phones get less vertical padding so the annual income field is visible without scrolling. PDF, CSV and copied text are unchanged.
- 修改：手機同平板（闊度 1050px 或以下）嘅頁面底色跟頁首用深藍，Safari 喺頁頂向下拉時唔會喺頁首上面露出白色；表格、參考資料同頁尾保持原本嘅淺色／深色底。只改 CSS，計算同匯出不變。
- Changed: on phones and tablets (1050px wide or less) the page canvas uses the header navy, so Safari no longer shows white above the header when pulled down at the top; the form, reference section and footer keep their light and dark surfaces. CSS only; calculations and exports are unchanged.
- 修正：喺其他收入或者配偶收入填第一個真實數字時，會清走未改過嘅示例年薪 390,000，唔會再將示例收入當成你嘅收入一齊計；自己親手填 390,000 就會保留。收入欄逐個數字檢查千位逗號（例如 `1,2345` 唔會當成 12345，算式入面兩個數字之間只有空格亦唔會黐埋），未打完嘅千位數會等打完先更新結果，有錯時停用匯出。年薪同其他收入按 BIR60「金額不填仙」，計完算式後捨去元以下（之前係四捨五入），對收入嘅影響最多 HK$1。加咗回歸同瀏覽器測試。
- Fixed: entering the first real figure in other income or the spouse's income now clears the untouched HK$390,000 example salary, so the example is no longer counted as your income; a salary of exactly 390,000 typed by you is kept. Income fields check thousands separators one number at a time (`1,2345` is no longer read as 12,345, and two numbers separated only by a space in a sum are no longer joined); an unfinished thousands group waits until complete before the result updates, and exports are disabled while an entry is invalid. Annual and other income omit cents after any sum is worked out, as the BIR60 instructions ask (previously rounded), which changes income by at most HK$1. Regression and browser checks added.
- 修正：「對照稅單」嘅容差由稅款嘅 0.1%（最少 HK$10）改為固定 HK$10。之前高收入人士差 HK$1,000 都當「一樣」。測試加咗標準稅率、居所貸款利息、子女免稅額、已婚分開評稅同 HK$1 進位五組情況。
- Fixed: "Check your tax notice" now treats a notice as matching only within a fixed HK$10, not 0.1% of the tax (minimum HK$10), which let a HK$1,000 gap pass for a high earner. Tests add the standard rate, home loan interest, child allowance, a married couple under separate assessment, and HK$1 rounding.
- 新增：計算明細下面加「對照稅單」摺疊欄。填評稅通知書上 2025/26 年度應繳稅款（可再填 2026/27 年度暫繳稅），同你填嘅資料比較，列出可能原因：逐項拎走免稅額或扣除、或者加收入，睇邊樣計得返稅單嘅數；暫繳稅用嚟分辨原因。單一原因計唔返兩個數時，先試兩樣加埋（標明可能性較低）；兩樣都唔得就提你核對計算表或者問稅務局。亦會倒推應課稅入息實額、指出數字係咪對應另一個課稅年度，同提一個月內書面反對嘅期限，附稅務局指引連結。只喺本機計，唔改主結果。
- Added: a folded "Check your tax notice" panel under the computation details. Enter the 2025/26 tax payable from the notice of assessment (and optionally the 2026/27 provisional tax) to compare it with your entries. It lists possible causes by removing one allowance or deduction at a time, or adding income, and keeping those that reproduce the notice; the provisional tax tells causes apart. When no single cause gives both figures it tries pairs, marked less likely, and otherwise suggests checking the computation or asking the IRD. It also works back to net chargeable income, flags a figure that matches another year of assessment, and gives the one-month written objection deadline with a link to the IRD guide. Runs on the device only and does not change the main result.
- 修改：頁首、結果面板同手機底部欄嘅底色由好深嘅深藍改為柔和深藍（`#1d3461`，深色模式 `#16294f`），白字對比照樣清楚；計算明細入面兩隻較暗嘅字色（分段標題同最後一行金額）調亮少少，淺色同深色模式都符合 WCAG AA 對比；瀏覽器網址列顏色一齊改。結果數字放大、「HK$」縮細做單位（顏色不變）；手機上「示例金額」提示自成一行，唔會喺句中斷開。只改 CSS 同 theme-color，計算、PDF 同分享圖不變。
- Changed: the header, result panel and mobile bottom bar use a softer navy (`#1d3461`, dark mode `#16294f`) instead of the very dark navy, with white text still clearly readable; two dimmer text colours in the breakdown (section labels and the final amount) are slightly lighter so every panel text colour meets WCAG AA contrast in light and dark mode; the browser address-bar colour follows. The result figure is larger and "HK$" is a smaller unit in front of it (colour unchanged); on phones the "example amount" note gets its own line instead of breaking mid-phrase. CSS and theme-color only; calculations, PDF and the share image are unchanged.
- 新增：結果嘅三個數字下面加一行「多賺 1 萬：多交 HK$…（…%）」，即係收入多 HK$10,000 時應繳稅款會多幾多。用同一年度同一套計法計：扣除額同免稅額照填寫數字（強積金不變），已計一次性寬減上限、標準稅率同分開／合併評稅嘅選擇；已婚時加喺你嗰邊，顯示夫婦合計多交幾多。未填收入時唔顯示，冇輸入欄位改動。
- Added: one line under the three result figures, "Earn HK$10,000 more: +HK$… tax (…%)": how much more tax is payable if income is HK$10,000 higher. It uses the same year and engine with deductions and allowances as entered (MPF unchanged), so the one-off reduction cap, the standard rate and the choice between separate and joint assessment are included; for a married couple the income is added to you and the line shows the couple's extra tax. Hidden until income is entered; no new input fields.

## v1.0.0 · 2026-12-11

首個正式版 / First stable release

- 文件：頁尾同 README 版本改為 v1.0.0，README 刪走「測試版」字眼，但保留適用範圍同限制說明；README 記錄已喺微信內置瀏覽器手動試用；寫明合併評稅標準稅率 HK$5,000,000 門檻按夫婦合計淨入息計一次，依據稅務局 DIPN 18 第 26 段（計算方法不變）。
- Docs: the footer and README show v1.0.0, and the README drops the "beta" wording while keeping its scope and limitations; the README notes the calculator has been tried by hand in WeChat's in-app browser, and that under joint assessment the HK$5,000,000 standard-rate band applies once to the couple's combined net income, per IRD DIPN 18 para 26 (calculation unchanged).
- 修正：網絡慢時，打開網頁會先閃一下中文先轉英文。而家語言設定好之前頁面唔顯示；萬一腳本 3 秒內未完成，頁面照樣顯示；停用 JavaScript 時即時顯示。瀏覽器分頁標題預設改為英文。
- Fixed: on a slow connection the page could show Chinese for a moment before switching to English. The page now stays hidden until its language is set; if the script has not finished within 3 seconds the page shows anyway, and with JavaScript off it shows at once. The browser tab title now defaults to English.
- 修改：網址冇 `?lang=` 時一律以英文開啟，唔再讀取瀏覽器嘅語言設定（之前會按瀏覽器語言揀粵語、簡體或英文）。轉語言照舊一撳就得，`?lang=` 連結同分享連結不變；重新整理會返回英文，除非網址帶 `?lang=`。
- Changed: without a `?lang=` link the page always opens in English and no longer reads the browser's language setting (it used to pick Cantonese, Simplified Chinese or English from it). The language switch, `?lang=` links and share links are unchanged; a reload returns to English unless the address has `?lang=`.
- 新增：瀏覽器停用 JavaScript 時，頁面頂部用三種語言講明要開啟 JavaScript 先計到稅，唔會只係顯示一張冇反應嘅表格。
- Added: with JavaScript turned off, a notice at the top says in all three languages that JavaScript is needed to calculate, instead of a form that silently does nothing.
- 修正：喺 Safari（iPhone、Mac）填完一格之後直接撳掣（例如「改返自動估算」），有時要撳兩次先有反應。原因係離開欄位時頁面重寫咗掣上嘅文字，Safari 就取消咗嗰次點擊；而家只會喺文字真係改變時先重寫。WebKit 測試發現，加咗回歸測試把關。
- Fixed: in Safari (iPhone, Mac), pressing a button straight after typing in a field (such as "back to auto estimate") sometimes needed a second press. Leaving the field rewrote the button's text, and Safari cancels a click when that happens; text is now rewritten only when it changes. Found by the WebKit checks and guarded by a regression check.
- 測試：CI 加一個並行工作，用 Safari 所用嘅 WebKit 引擎再跑一次全部介面同匯出檢查（瀏覽器列印轉 PDF 只支援 Chromium，呢項略過）；介面測試唔再用固定等候時間，改為等頁面狀態；2026/27 單親免稅額加 5 個人手計算基準同 5 個延伸案例，改錯呢個免稅額會令 6 組凍結比對失敗（之前得 1 組）。README 刪走一句過時嘅內部備註。
- Tests: a parallel CI job runs every UI and export check again in WebKit, Safari's engine (the browser print-to-PDF check is Chromium-only and skipped there); UI checks wait for page state instead of fixed delays; the 2026/27 single parent allowance gets 5 hand-calculated benchmarks and 5 extended cases, so changing it now fails 6 frozen comparisons instead of 1. Removed an outdated internal note from the README.
- 新增：分享連結時有預覽圖（1200×630，`share-preview.png`）同大圖卡片標籤，WhatsApp、Telegram 等會顯示；微信一般唔讀呢類標籤。圖片由分享 app 自己攞，網頁本身唔會載入，CSP 不變。
- Added: a link preview image (1200×630, `share-preview.png`) and large-card tags, so WhatsApp, Telegram and similar apps show a picture when the link is shared; WeChat usually ignores these tags. The sharing app fetches the image itself; the page never loads it, so the CSP is unchanged.
- 新增：頁尾「分享計算器」掣，只分享官網網址同語言（`?lang=`），唔會帶任何已填資料；支援系統分享，否則複製網址。
- Added: a "Share calculator" button in the footer. It shares only the site address and language (`?lang=`), never anything entered; it uses the system share sheet where available, otherwise copies the link.
- 修正：緩繳提示加入稅務局例子嘅具體限期（第一期 2026 年 12 月 7 日；過咗仍可申請緩繳第二期，限期 2027 年 3 月 4 日），以稅單為準。限期集中喺 TAX RULES 嘅 `HOLDOVER_DUE`。
- Fixed: the holdover hint gives the IRD example deadlines (first instalment 7 December 2026; after that, the second instalment can still be held over until 4 March 2027), subject to the user's own notice. The dates live in `HOLDOVER_DUE` in TAX RULES.
- 維護：頁面文字嘅年度（包括稅單同預算案月份）改為跟 TAX RULES 嘅 `FINAL`／`PROV` 自動更新；扣除上限可以按年度設定（`cap`），唔會再一改就連舊年度一齊改；每個年度要寫明四個功能開關。顯示同計算結果不變，有測試把關。
- Maintenance: years in page text (including the bill and Budget months) now follow `FINAL`/`PROV` in TAX RULES; deduction caps can be set per year (`cap`) so a change no longer alters past years; each year states its four feature flags. Display and results are unchanged, and tests guard all three.
- 維護：程式碼入面嘅三語字典改為每個鍵一行，改一句譯文嘅 diff 清楚好多；`shareSync`（業權份額欄嘅顯示同檢查）由稅務計算部分搬去輸入處理部分。計算結果同頁面文字不變。
- Maintenance: the three-language dictionaries in the script now put one key per line, so a wording change shows as a one-line diff; `shareSync` (showing and checking the ownership-share boxes) moved from the tax engine section to input handling. Results and page text are unchanged.
- 測試：`edge_cases.py` 改經 Node（jsdom）執行，唔再需要瀏覽器；獨立引擎、延伸案例同變異測試用晒 CPU 核心並行；變異測試由 23 個增至 31 個（加 2026/27 免稅額、標準稅率同合併評稅邏輯）；CI 分成數值同瀏覽器兩個並行工作，由大約 3.5 分鐘減至大約 2 分鐘；頁面指令碼出錯時數值測試會即刻失敗。
- Tests: `edge_cases.py` runs through Node (jsdom) and no longer needs a browser; the independent engine, extended cases and mutation check use all CPU cores; the mutation check plants 31 bugs instead of 23 (adding 2026/27 allowances, the standard rate and joint assessment logic); CI runs numerical and browser checks as two parallel jobs, cutting a run from about 3.5 to about 2 minutes; a page script error now fails the numerical checks at once.
- 文件：新增 `SECURITY.md`，漏洞請經 GitHub 私密漏洞回報；README 嘅安全回報段落加上呢個途徑。
- Docs: added `SECURITY.md`, asking for vulnerabilities to be sent through GitHub private vulnerability reporting; the README security paragraphs mention it too.
- 無障礙：人數加減掣嘅讀屏標籤包括欄位名稱（例如「增加：仔女人數」），唔再只讀「−」「+」。
- Accessibility: counter buttons name their field for screen readers (for example "Increase: Number of children") instead of just "−" and "+".
- 修正：緩繳提示除咗符合稅務局九成測試，仲要預計稅款低過暫繳稅先出（例如 20 萬加到 20.5 萬唔會再提示）；結果面板入面嘅連結喺淺色模式睇得清；「自住比例」填 0 或超過 100 時顯示百分比提示。
- Fixed: the holdover hint also requires the forecast tax to be below the provisional tax (a 200k to 205k raise no longer triggers it); links in the result panel are readable in light mode; the residence-share field gives a percentage message for 0 or over 100.
- 文案：「兄弟姊妹或者傷殘」改為「我有供養兄弟姊妹，或者合資格攞傷殘津貼」，同其他兩項一樣用「我」做主語。
- Wording: "Siblings or disability" now reads "I support siblings, or am eligible for Disability Allowance", matching the other two items.
- 新增：2025/26 填咗下一年度預估、而預計應課稅入息實額低過今年九成時，提示可能符合申請緩繳暫繳稅（按稅務局 FAQ 嘅 90% 測試，附申請期限同官方連結）。合併評稅、評稅方式改變或者按標準稅率計時唔提示。
- 文案：供養父母建議第一句已包括 55–59 歲（減一半）；2026/27 有婚姻變動時唔再叫你轉去 2026/27；醫保建議喺另一半仍有額度時保留「兩個人合計」說明。
- Added: in 2025/26 with a 2026/27 forecast entered, a hint that provisional tax may be held over when forecast net chargeable income is below 90% of this year's (IRD FAQ 90% test, with deadline and official link), using only a forecast without unconfirmed entries. Not shown for joint assessment, a change of method, or standard-rate cases.
- Wording: the dependent parent tip mentions ages 55–59 (half) in its first sentence; the 2026/27 marital-change note no longer asks to switch to 2026/27; the VHIS tip keeps the couple context when only the spouse's room is left.
- 修正：單身但今年婚姻狀況有變時，建議區唔再成個消失；改為說明點解唔估算下一年度嘅建議，並保留按今年計嘅供養父母建議。
- Fixed: with a marital change this year the tips panel no longer disappears; it explains why next-year tips are not estimated and keeps this year's dependent parent tip.
- 安全：CSP 改為只准頁面本身嗰段指令碼執行（SHA-256 雜湊，唔再用 `'unsafe-inline'`），被注入嘅指令碼同 `onerror` 之類嘅內嵌處理程式唔會執行；CI 會檢查雜湊。新增 `Permissions-Policy`、`Cross-Origin-Opener-Policy` 同 `Cross-Origin-Resource-Policy` 標頭；發佈檢查改為每日亦會核對線上版同 main 逐字節一致及所有標頭。測試依賴改用 lockfile 及雜湊鎖定，GitHub Actions 固定到 commit SHA，Dependabot 只處理安全漏洞更新（常規版本升級已關閉）。README 加入離線檔 SHA-256 核對方法。
- Security: the CSP allows only the page's own script (SHA-256 hash instead of 'unsafe-inline'), so injected scripts and inline handlers do not run; CI checks the hash. Added Permissions-Policy, Cross-Origin-Opener-Policy and Cross-Origin-Resource-Policy headers; the deployment check also runs daily. Test dependencies are locked (lockfile, hash-pinned requirements), GitHub Actions are pinned to commit SHAs, and Dependabot handles security updates only (routine version bumps are off). README explains how to check the offline file's SHA-256.

## v0.9.0-beta · 2026-12-10

- 修正：醫保建議只有喺兩個人嘅保費都計入時先寫「兩個人合計」。
- 安全：CSP 嘅 `img-src` 收緊為只准 `data:`（`blob:` 只用於下載連結，唔受 img-src 管）；部署驗證會逐項核對線上回應標頭同 `_headers` 一致。
- README：私隱聲明第 4–8 節收入摺疊區，第 1–3 節維持展開。
- Fixed: the VHIS tip mentions "the two of you" only when both spouses' premiums are in the figure.
- Security: CSP img-src narrowed to data: (blob: is only used for download links); the deployment check now compares the live response headers with _headers.
- README: privacy sections 4–8 folded; sections 1–3 stay open.

- 修正：刪除後面嘅列表行或者租約時，前面未改正嘅輸入唔會再被清走；已確認嘅可扣金額保留千分位；醫保建議只計真正慳到稅嘅保費（例如一方唔使交稅時唔再報 16,000），已婚時寫明係兩個人合計。
- Fixed: removing a later row or tenancy keeps earlier rows' uncorrected entries; confirmed amounts keep their separators; the VHIS tip quotes only premium that actually saves tax and says when the room is the couple's together.

- 修正：改緊已格式化嘅數字（例如 39,000 退格變 39,00）唔會再閃紅；離開欄位後統一顯示標準格式（包括列表、租約同已確認金額），用嘅數字一定睇得到。
- 修正：供樓「其他聯名業主人數」嘅提示唔再顯示租約文案。
- 修正：供養父母建議按實際要交嘅稅（扣除 2025/26 寬減後）計少交幾多；條件摺埋喺「點先計得？」。
- 修正：自願醫保建議按夫婦合計剩餘額度計，唔再標「你／另一半」；分開評稅邊位攞建議改為直接比較兩位嘅邊際稅率；算式超過一萬億會講明；切換婚姻狀況同刪除租約時保留未改正嘅輸入。
- Fixed: editing a formatted figure (39,000 → 39,00) is no longer flagged while typing; every valid figure is shown in standard form on leaving the field. The home-loan co-owner hint no longer shows tenancy text. The dependent parent saving uses tax actually payable (after the 2025/26 reduction), with its conditions folded. VHIS tips use the couple's remaining room and name no one; the spouse for tips is chosen by marginal rate; sums over one trillion say so; drafts survive marital switches and tenancy deletion.

- 介面：租金卡唔再要揀「租金計算方式」。第一層直接填租金、月數、其他租客人數（已婚再問租約由邊個簽）；年中搬屋撳「＋ 再加一份租約」，原本填嘅會變成租約 1，刪返得一份就還原；已確認嘅可扣金額收入「特殊情況」。措辭改用白話（例如「今年喺呢份租約住咗幾多個月」）。計算方法冇改：600 個隨機案例確認「一份租約」同「租約列表得一份」結果完全相同。
- UI: the rent card no longer asks for a calculation method. Rent, months and other tenants are on the first level (and who signed, for couples); "+ Add another tenancy" turns the entry into tenancy 1 and adds tenancy 2, and removing back to one restores it; a confirmed deductible amount sits under special cases. Plainer wording. Calculations unchanged: 600 random cases confirm one tenancy gives the same result either way.

- 三語介面文案重新整理：用日常問題引導填寫，保留正式稅務名詞；供養家人及錯誤提示更清楚，並保留原有資格及計算方式。
- Reworked the Cantonese, Simplified Chinese and English UI copy with clearer questions, family allowances and actionable error messages. Tax rules and calculation methods are unchanged.

- 新增：頁面頂部同 PDF／CSV 附註顯示「稅率及免稅額資料更新至 2026 年 12 月 10 日」；唔喺 hksalarytax.pages.dev 打開嘅版本（例如下載咗嘅離線版）會提示佢唔會自動更新，要返官網再下載。
- 修正：醫保同長者院費兩個列表嘅錯誤輸入，切換語言後可能互相覆蓋（兩個列表用同一組行號同欄位名）。
- Added: the top of the page and the PDF/CSV notes show the date the tax rates and allowances were last checked; copies opened outside hksalarytax.pages.dev (such as the offline download) say they do not update and where to get a new copy.
- Fixed: an uncorrected entry in the VHIS list could be copied into the care-home list (same row and field names) after a language switch.
- 文案：供養父母建議同 ⓘ 說明改用白話，分「點先計得」同「要留意」，例如「冇俾足租」、「平均每月 1,000」、「長住內地或者外國就唔計」。
- Wording: the dependent parent tip and help text now use plain words, split into "Who counts?" and "Good to know".

- 新增：未填任何長輩資料時，「簡單建議」會提示供養父母／祖父母免稅額，按所選年度列出金額同估計少交幾多稅，並寫明四個條件（通常喺香港住；同住最少 6 個月或俾最少 12,000 生活費；55–59 歲減半、合資格攞傷殘津貼按 60 歲計；同一位長者只可以一個人申索，同安老院院費二揀一）。
- Added: while nothing is entered for parents or grandparents, the tips show the dependent parent allowance for the selected year, the estimated saving, and its four conditions (ordinarily resident in Hong Kong; lived with you 6 months or received HK$12,000; half for ages 55–59 and 60+ treatment for Disability Allowance eligibility; one claimant per parent, and not together with care-home fees).

- 修正（輸入狀態）：未改正嘅錯誤輸入喺切換語言、婚姻狀況或者加減列表行之後唔會再被舊數字取代；未打完嘅算式會凍結結果同停用匯出；「1 2」、「1,,2」、「$」等格式唔再被靜默當成 12 或 0；輸入框顯示嘅金額就係計算用嘅金額（0.49 唔再顯示成 0）；算式限 200 字元、20 層括號，唔會再爆 stack。
- Fixed (input state): uncorrected entries now survive language, marital-status and list re-renders instead of reverting to the last valid figure; an unfinished sum holds the result and blocks export; malformed numbers such as "1 2", "1,,2" and "$" are rejected instead of read as 12 or 0; input fields show the exact amount used (0.49 no longer shows as 0); sums are limited to 200 characters and 20 bracket levels, so deep nesting no longer overflows the stack.

- 修正：有 `hidden` 屬性嘅欄位喺真實瀏覽器仍然顯示（`.row{display:grid}` 蓋過咗），影響婚姻變動剔選框、傷殘父母拆分問題、租金確認掣同已核實租金行；UI 掃描加咗檢查。
- 層次：租樓同供樓卡片第一層只留金額、業主／租客、同仔女住；其餘收入「其他情況」。公司住所欄位重新排序、改用白話，開始月份只問夫婦；住所期間工作開支留空就按全年開支按月攤分（之前當 0，會高估租值）。婚姻變動改用白話，說明只喺揀咗變動先出。
- 算式：支援全形符號；打到「35000x」唔會閃紅；算式錯誤用專屬提示；手機數字鍵盤唔顯示算式提示。分開評稅嘅建議標明「你」定「另一半」，並用冇上限嘅扣除比較邊位稅階較高。
- Fixed: elements with the hidden attribute were still shown in real browsers (.row{display:grid} won), affecting the marital-change ticks, the disabled-parent split, the rent confirm button and the verified-rent row; ui_scan now checks this.
- Structure: rent and home-loan cards show amount, owner/tenant and the child question first, with the rest under one "Other cases" group. Employer-housing fields reordered and reworded; start month asked only of couples; blank period work expenses are the annual figure pro rata (previously 0, overstating rental value). Marital-change wording simplified; its note appears only after a change.
- Sums: full-width symbols, no red flash on "35000x", a dedicated message; the sums hint is hidden on phone number pads. Separate-assessment tips name the person and compare marginal rates with an uncapped deduction.

- 使用體驗：入息欄可以打算式（例如 35000*13、30000*12+50000），未打完唔會即時報錯；示例數字一撳就全選；年中婚姻變動移到入息同強積金之後；2026/27 頁可以一按跳去估 2027 年 1 月稅單；手機底部欄有項目要核對時轉色提示，撳一下去到提示；冇建議時唔再顯示空嘅「簡單建議」；分開評稅色條註明只顯示你嗰份；省稅建議跟住慳得多嗰位；手機上第 2、3 步預設摺埋；App 內置瀏覽器下載提示；歷史年度參考表註明比較邊兩年。
- Usability: the income field takes simple sums (35000*13, 30000*12+50000), quiet while unfinished; the sample figure is selected on first tap; mid-year marital changes sit after income and MPF; 2026/27 offers a one-tap switch to the January 2027 bill estimate; the phone bar turns red and links to the message when something needs checking; empty tips are hidden; the separate-assessment bar says whose share it shows; tips follow the spouse who saves more; steps 2 and 3 start folded on phones; a download hint in in-app browsers; the reference-table legend names the compared years.

- 審閱修正（外部 AI 審閱逐項核實）：只有一方選用租金額外扣除時，未選用一方最多只扣基本上限，額外 10,000 只歸選用一方（稅務局 eg_adrd 例子；IR1121）；夫婦合計上限維持 110,000。合併評稅捐款上限較低時明細仍然對數。年中結婚、離婚或分居唔再帶入下一年暫繳稅估算。
- 介面：單身加受保人唔再露出已婚選項；單身時舊租約「兩位」設定唔再鎖死；歷史年度唔再顯示 2026/27 暫繳稅說明及附註；已核實金額遇情況改變，可喺結果欄一按確認；年中結婚兼租樓或供樓會自動打開要填嘅欄；單身冇院費時唔再要求拆分傷殘父母；傷殘受養人合併一行；清除會收起自住比例；英文說明更新為全年入息。
- Review fixes (each claim from an external AI review verified first): with one rent additional election, the non-electing spouse is held to the basic ceiling and the extra 10,000 goes to the electing spouse (IRD eg_adrd; IR1121); the couple's ceiling stays 110,000. The joint schedule adds up when the joint donation cap is lower. A mid-year marriage, divorce or separation no longer carries into next year's provisional tax.
- UI: adding an insured person no longer shows married-only fields to a single person; a lease row last set to "both" no longer locks the form after switching to single; historical years no longer show the 2026/27 provisional-tax text and note; a verified figure made stale by a change can be confirmed in one click; a mid-year marriage with rent or home loan opens the field it needs; a single claimant without care-home fees is not asked to split a disabled parent; disabled dependants show on one line; reset folds the residence-share panel; English copy describes the annual form.

- 修正合併評稅：一方入息不足以扣除嘅工作開支（第 12(1)(a) 條），超出部分改為抵扣另一半嘅應評稅入息（第 12(3) 條；DIPN 18 第 18 段），之前會被截斷。個人進修開支照舊只扣至本人入息。合併評稅嘅捐款 35% 上限改按夫婦合計入息減合計開支計算。獨立引擎及凍結基準同步更新（只有一組案例改變）。
- Fixed joint assessment: outgoings (s.12(1)(a)) one spouse's income cannot absorb are now set off against the other spouse's net assessable income (s.12(3); DIPN 18 para 18) instead of being cut off. Self-education still stops at the payer's own income. The joint donation cap now uses the couple's combined income less combined outgoings. Independent engine and frozen baseline updated (one case changed).
- 新增「部分出租，或者唔係全部自住？」：居所貸款利息先按自住比例攤分，再套用上限（DIPN 35 第 14 段；稅務局居所貸款利息情況 3）。比例須大於 0% 及不超過 100%。
- Added "Part of the home let?": home loan interest is apportioned to the residential share before the ceiling applies (DIPN 35 para 14; IRD home loan interest scenario 3). The share must be above 0% and at most 100%.

- 統一介面控件：所有「選填問題」改為同一款帶箭嘴嘅展開行；下拉選單與金額欄同高、同邊框；表格內剔選框與第 2、3 步一致；頁頂課稅年度選單與語言、主題按鈕同款。「✓ 自動計」貼齊欄位右邊；手機版剔選框及加減掣留喺標籤同一行，選擇按鈕填滿整行；說明文字避免單字落行；修正 320px 英文版稅率表超出邊框。
- Unified controls: every optional question opens as the same chevron row; selects match money fields; in-row checkboxes match the step 2/3 ticks; the header year picker matches the language and theme groups. "✓ auto" aligns under the field; on phones checkboxes and steppers stay on the label's line and segmented choices fill the row; hints avoid orphaned characters; fixed the rates table overflowing at 320px in English.

## v0.1.0-beta.2 · 2026-12-09

- 統一課稅年度選單及多語言頁首佈局，修正手機版婚姻狀況標籤，更新網頁搜尋摘要及移除不再使用的字型名稱。
- Unified assessment-year selector and multilingual header, fixed mobile marital label, refreshed page metadata and removed unused font names.

- 第一欄只保留全年入息（4 月 1 日至翌年 3 月 31 日）、強積金及必要選填資料；移除按月輔助器及相關介面狀態。婚姻狀況用簡短雙按鈕，特殊情況摺疊顯示。
- Simplified income to annual totals only; removed the monthly helper and UI state. Restored compact marital buttons and collapsed special cases.
- 家庭分配以等價狀態合併及轉折點搜尋代替固定抽樣，取消固定四位／六位長者人數門檻，保留極端組合的資源上限及提示；新增 50 組大家庭獨立枚舉測試。
- Replaced fixed sampling with deduplicated allocation states and breakpoint search, replacing the fixed four/six care-recipient thresholds with explicit resource limits and warnings; added 50 independently enumerated large-household scenarios.

- 新增 2020/21 至 2024/25 歷史課稅年度、多份不重疊租約分段、已核實住宅扣除及指定申索分配、部分年度婚姻變動及合資格夫婦入息比較；補充傷殘父母及配偶資格說明。跨年度追溯評稅及部分複雜婚姻變動仍有限制。新增歷史年度獨立比較及官方／HKICPA 專項測試。
- Added historical years 2020/21–2024/25, sequential tenancies, verified housing deductions and agreed allocations, and limited marital-transition computations, with clarified disability eligibility. Added historical comparisons and official/exam-derived tests; relating-back and some complex marital transitions remain unsupported.
- 更新中英文 README 及維護者介紹；新增 main 合併後的公開網頁與離線下載一致性驗證（內容、SHA-256、下載標頭及檔名）。
- Revised both README languages and maintainer introduction; added post-merge deployment parity verification of the online HTML, offline download and repository source, including attachment headers and filename.

- 修正全年同住與其他傷殘父母身份分配；身份未確定時暫停匯出，新增 4,356 組獨立最優分配測試。手動合資格租金於租約或僱主住所期間變動後須確認，聯名醫保按本人／配偶身份處理；報表顯示小數及整元稅款調整。
- Fixed disabled-parent identity by residence category, with 4,356 independent allocation comparisons. Reconfirm manual eligible rent after relevant changes; track joint VHIS ownership by spouse and show whole-dollar tax rounding in reports.

- 新增夫婦額外住宅扣除選擇（符合資格後預設雙方選擇）、聯名自願醫保保費法定等額分攤輔助欄，以及四個考期 HKICPA M14 數值回歸測試。當時歷史課稅年度參數只供測試；保留自動比較最省稅方案。
- Added individual housing deduction elections (both by default when eligible), a statutory equal-share helper for joint VHIS policies, and exam-derived regression benchmarks across four HKICPA M14 sessions. At that stage historical year parameters were test-only; automatic tax optimisation remains the default.

- 修正部分月份僱主住所租值、住宅租金合約期與合資格期間的上限，並要求確認重疊長者的傷殘身份；未能確認的結果不能匯出。
- Fixed partial-month employer housing, separated contractual rental ceilings from eligible rent periods, and required explicit disability identity when overlapping care claims are ambiguous.
- 按月輔助器取消會丟棄草稿；網頁計算明細、PDF、CSV、列印及複製共用報告列，匯出附示例和限制提示；移除網上字型，加入 CSP 及安全回應標頭。
- Cancel discards monthly drafts; computation details and exports share report rows, including sample/limitation notices. Removed online fonts and added CSP and security response headers.

- 手機版精簡收入輸入及匯出操作，數字格式錯誤會在欄位旁提示。修正按月與按年切換時的強積金估算、僱主住所期間、重疊長者及夫婦分開評稅明細。
- Simplified income entry and export controls on mobile and added inline number errors. Updated monthly-to-annual MPF estimates, employer housing periods, overlapping elderly claims and separate-assessment breakdowns.

- 移除所有表格及偏好設定的持久儲存，開啟時清除本工具舊版儲存鍵；重新整理或關閉重開均以示例開始，加入私隱回歸測試。
- Removed persistent form and preference storage; clear legacy calculator keys at startup, start fresh on reload or reopening, and add privacy regression checks.

- 新增預設摺疊的其他應評稅入息選項，支援本人及配偶，計入薪俸稅及捐款扣除基數，不計入租值及自動 MPF 基數。
- Added a collapsed optional other assessable income field for each spouse; included in salaries tax and the donation ceiling, excluded from rental value and automatic MPF.
- 新增計算及介面回歸案例 / Added calculation and UI regression cases.
- 修正停用欄位後殘留非法輸入阻止匯出；新增專項回歸及 CI，UI 掃描失敗時返回非零退出碼。
- Fixed exports blocked by invalid drafts in inactive fields; added targeted regression checks and CI, and made UI scan failures return a nonzero exit code.

- 修正僱主只資助部分年度時的租金扣除估算、標準稅率圖表，以及夫婦各用不同稅率時的摘要。
- Corrected part-year employer housing in rent estimates, the standard-rate chart base and mixed-rate summaries for separately assessed spouses.

- 修正手機版稅單金額會從數字中間斷行；結果在填入收入前標示為「示例數字」；私隱提示縮短為一行。
- Fixed bill amounts breaking mid-number on phones; results are labelled as sample figures until income is entered; shortened the privacy notice.
- 稅單估算不再預設個人繳款日期，改為說明大部分人於 2027 年 1 月及 4 月繳交、以稅單為準；說明按鈕會讀出對應項目名稱；加入分享預覽資料及網站圖示。
- The bill estimate no longer implies personal due dates; the step-4 hint gives the usual January and April 2027 instalments and defers to the notice. Help buttons now name the item they explain; added link-preview metadata and a site icon.
- 第 1 步的選填項目改為問句（例如「公司提供住所／報銷租金，或者今年新入職？」），「加一份工」移到前面，並註明大部分人可以略過；修正 Safari 17.5 以前版本的顏色。
- Step 1 extras are now plain questions, with "Add another job" first and a note that most people can skip the rest; fixed colours on Safari before 17.5.
- 為供養兄弟姊妹、傷殘受養人、本人傷殘及輔助生育開支加入說明及官方連結；其餘「進階」標題改為問句；官方資料加入稅務局官方計算器、免稅額常見問題及輔助生育扣除連結。
- Added help with official links for dependent siblings, disabled dependants, personal disability and assisted reproduction; remaining "advanced" headings are now questions; official sources now list the IRD calculator, allowances FAQ and assisted reproduction deduction.
- 下年度試算保留新生 BB 數目（2025 年 4 月 1 日或之後出生可連續兩年申索），並新增回歸測試；出生日期提示改為「或之後」；月數及花紅欄位註明課稅年度為 4 月 1 日至翌年 3 月 31 日。
- The next-year forecast keeps the newborn count (born on or after 1 April 2025: two years), with a regression check; the birth-date hint says "on or after"; months and bonus fields state that the tax year runs 1 April to 31 March.
- 修正傷殘受養人免稅額分配：改為喺子女、60 歲以上父母、兄弟姊妹及院舍長者之下填寫，並跟隨同一受養人嘅申索人；夫婦分開評稅不再把兩項拆開申索。舊表格嘅單一數目按子女、父母、兄弟姊妹次序轉換。獨立引擎及延伸案例同步更新，並新增手算回歸測試。
- Fixed disabled dependant allowances: entered under children, 60+ parents, siblings or care-home residents, and claimed by whoever claims that dependant; separately assessed couples can no longer split the two. Old forms' single count converts to children, then parents, then siblings. Independent engine and extended cases updated, with hand-computed regression checks.
- 移除新入職免供款月數欄位；強積金照舊按人工自動估算，可按糧單直接修改；住所一項標題改為「公司提供住所或者報銷租金？」。
- Removed the new-job exempt-months field; MPF is still estimated from pay and can be typed over from payslips; the housing question no longer mentions new jobs.
- 強積金改按第 26G 條（第 4A 部）作特惠扣除，合併評稅時唔再因一方開支用盡入息而損失；簡單建議唔再重新計入已取消勾選嘅配偶金額。
- MPF is deducted under s.26G (Part 4A), so under joint assessment it is no longer lost when a spouse's outgoings use up their income; tips no longer revive amounts from unticked boxes.
- 第 1 步顯示所選課稅年度嘅日期；步驟狀態改為「唔適用就跳過」，第 2 步改名「供養屋企人」；供養父母註明須通常喺香港居住；其餘「今年」改為課稅年度；月數欄留空即 12；冇子女時隱藏單親；有錯誤嘅欄位所在區塊自動展開，業權錯誤顯示具體原因；PDF 喺舊 Safari 可以生成，退稅抵銷第一期時高亮第二期，只有配偶有收入時標題改為配偶嘅計算。
- Step 1 shows the selected tax year's dates; step status reads "Skip if not applicable" and step 2 is "Dependants"; dependent parents must ordinarily reside in Hong Kong; remaining "this year" labels name the tax year; blank month fields show 12; single parent is hidden without children; sections holding an error open, with a specific ownership message; PDFs work on older Safari, highlight the 2nd instalment when a refund covers the 1st, and title a spouse-only sheet as the spouse's.
- 介面減法：收入預設只填全年總入息（按月計算放入「唔知全年收入？按月幫我計」，返回時自動回填）；強積金按 12 個相同月份估算；供養屋企人改為三個勾選，剔咗先展開；已繳暫繳稅分「唔清楚／冇／有」，唔清楚時稅單註明未減已繳暫繳稅；夫婦評稅比較預設收起；「重設」改為表單底部嘅「清除所有輸入」；網頁預設英文及 2026/27。舊表單照舊按月計算。
- Simpler first use: income is one yearly total by default (monthly working moves into "Don't know the total? Work it out by month" and fills the total back); MPF on twelve equal months; dependants are three boxes that open when ticked; provisional tax paid is "Not sure / No / Yes", and "Not sure" shows the bill before payments; the couple comparison is collapsed; Reset becomes "Clear all inputs" below the form; the page opens in English for 2026/27. Saved forms keep working by month.
- 按月計算改為獨立輔助工具：打開後只預覽全年入息及強積金，撳「用按月計法」先生效，「取消」保留原本全年數字；由按月改返全年時保留按月估算嘅強積金（唔再按 12 個月重估）及第 2 份工嘅僱主住所；隱藏欄位嘅錯誤唔再阻止匯出。工作月數可填小數（例如 2.5），強積金按比例計算。
- The monthly working is now a separate helper: it previews the yearly income and MPF, and changes nothing until "Use this working"; "Cancel" keeps the yearly figure. Going back from monthly to yearly keeps the month-by-month MPF (no longer re-estimated on twelve months) and a later job's employer housing; errors in hidden fields no longer block exports. Months worked accept decimals (e.g. 2.5), with MPF pro rata.

## v0.1.0-beta.1 · 2026-12-09

首次公開測試版 / Initial public beta

### 功能及改善 / Features & improvements

- 支援 2025/26、2026/27 課稅年度、家庭免稅額、夫婦評稅比較及暫繳稅估算。
- 支援僱主住所租值、MPF 供款估算、TVC／QDAP、非平均業權、配偶傷殘、慈善捐款、長者院費及輔助生育開支等計算。
- 改善三語介面、深淺色模式、手機排版、桌面自適應 Sticky 結果區及浮動稅款提示；簡化租金輸入和節稅建議。
- 支援 PDF、CSV 匯出；優化 A4 PDF 字號、欄寬、行距及自適應排版。
- 加入私隱說明、意見回報渠道、雙語 README 及維護文件。
- 納入回歸測試、獨立 Python 稅務引擎及 Playwright 介面與匯出測試。

### 測試 / Testing

| 檢查 | 結果 |
| --- | --- |
| 回歸測試 | 103/103；最近桌面排版修改後的 Chromium 驗證 |
| 獨立引擎 | 2,000/2,000；既有測試報告，版本 `1c620a8` 的完整測試報告 |
| 介面及匯出掃描 | 0 個問題；既有測試報告，版本 `1c620a8` 的測試報告 |
| PDF 專項 | 三語共 15 份單頁 A4 PDF 成功匯出 |
| Sticky 排版專項 | 4 種桌面及 2 種窄屏尺寸 × 3 語言 |

不同測試結果對應不同修訂；完整獨立引擎及介面掃描尚未對最近的 Sticky 修改重新執行。詳見 [UPDATING.md](UPDATING.md)。

### 已知限制 / Known limitations

- 暫不支援個人入息課稅及跨境稅務；複雜夫婦扣除分配未保證全局最優。
- 新入職 MPF 供款假期仍按整月估算；部分新功能尚缺獨立測試覆蓋。
- 真實 Safari 兼容性仍待驗證。

