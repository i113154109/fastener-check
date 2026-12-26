# 交班之前｜扣件巡檢案例簿

[打開網站](https://i113154109.github.io/fastener-check/week09-inspection/) · [給 AI 的手冊](AGENTS.md) · [初版](docs/AGENTS-v1.md) · [修訂與接手實測](docs/review.md)

**如果同一件螺絲要覆核尺寸，也要複判外觀，交接簿會漏掉哪一項？** 這個網站讓新人從一筆模擬紀錄選出待辦，再看步驟及依據。每則有獨立網址，無須登入、金鑰或連線到語言模型。

## 三分鐘試用

1. [R02](https://i113154109.github.io/fastener-check/week09-inspection/cases/R02.html) 的長度剛好等於上限。勾「複判外觀」，按「核對答案」。
2. 從下方交接文字開啟 [R07](https://i113154109.github.io/fastener-check/week09-inspection/cases/R07.html)。長度多了 0.01 mm。先只選「覆核尺寸」，再補選「複判外觀」並重新核對。
3. 回目錄，篩選「兩項以上待辦」。初次發佈的七則中只有 R07。試搜 R03 觀察另一種情況，AOI 沒警示，尺寸仍有問題。

## 這週的交付方式

此資料夾是獨立專案。AGENTS.md 與 index.html 同層。網頁使用 HTML、CSS 與原生 JavaScript。Python 3 標準函式庫讀取模擬資料，用十進位數字計算長度差，再建置靜態索引與各案例頁。沒有部署伺服器程式。所有勾選都在瀏覽器處理。

- raw/　一件一檔，保留本週使用的模擬紀錄與問題。
- cases/　由程式依編號產生的獨立網頁。共用樣式與互動，答案從索引讀取。
- assets/　style.css、app.js 和自動建立的 catalog.js。
- docs/　[三項判讀規則](docs/rules.md)、初版手冊與測試說明。
- build.py、test_build.py、test_web.py　建置、資料檢查及瀏覽器測試。

## 加一筆練習

請先讀 [AGENTS.md](AGENTS.md)，依規則新增一份原始紀錄，再於此目錄執行以下指令。若系統使用 python3 或 py，請換成電腦對應的命令。

~~~sh
python build.py
python build.py --check
python test_build.py
~~~

打開 index.html 即可離線操作。若要跑自動化網頁測試，另裝 Playwright 和 Chromium。

~~~sh
python -m pip install playwright
python -m playwright install chromium
python test_web.py
~~~

確認異動只含新增的原文、新頁面及索引後，將三檔一併更新到既有 GitHub Pages 來源分支。再次檢查公開網址、舊案例及首頁查詢。

## 範圍

沿用自編的課程練習資料，僅供教學。用 ChatGPT 協作整理手冊、程式、對照題與驗收，另由沒有原對話紀錄的 AI 按規則接手。所有狀態只代表這份練習的判斷，不能用於實際產品放行。
