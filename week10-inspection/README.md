# 小扣帶你交班｜從一筆巡檢紀錄，寫出不漏項的交接單

給第一次接班的品檢人員。用六份自編模擬教材，練習分辨尺寸、機器警示、人工外觀和應交代的待辦。所有規格只限本練習。

[查詢 LLM Wiki](https://i113154109.github.io/fastener-check/week10-inspection/) · [開啟教學簡報](https://i113154109.github.io/fastener-check/week10-inspection/deck.html) · [比較流程與實測](https://i113154109.github.io/fastener-check/week10-inspection/report.html)

## 先試這一題

在[第 10 頁](https://i113154109.github.io/fastener-check/week10-inspection/deck.html#p10)讀 R07，先勾一項待辦，再核對人工外觀。若想知道為什麼 R02 和 R07 的待辦不同，從頁尾進入 K01，選 D09-04 比對量測。回到第 11 頁，檢查自己能不能用三行說清楚下一班要做什麼。

## 先決定讀者和問題，再逐篇整理

需求討論確定由新進人員練習「交接不漏項」，每組都要有完整欄名，生產日期、型號、時間依序排列。每段要能回查原文，矛盾先停下來查，不補寫缺少的單位或判斷。規則整理在 [AGENTS.md](AGENTS.md)。

| 來源 | 這篇能回答什麼 | 例子 |
|---|---|---|
| [D04](raw/D04.json) | 同一天、不同型號怎樣交班 | C04、K04，簡報 P8 |
| [D05](raw/D05.json) | 先四捨五入會漏掉什麼 | C01，P3 |
| [D06](raw/D06.json) | 怎麼引導新人核對漏掉的欄位 | C02、C04，P2／P10 |
| [D07](raw/D07.json) | 缺單位或有兩個版次怎麼處理 | C03，P5 |
| [D08](raw/D08.json) | 同編號的原始量測與複量怎麼分 | K01、K03，P7 |
| [D09](raw/D09.json) | 為什麼一件樣本會有兩件待辦 | K01，P10／P11 |

[來源索引與條目](wiki/index.md) · [匯入日誌](wiki/log.md) · [逐頁提問](lesson/outline.json) · [逐頁查詢依據](lesson/cards.json) · [逐頁稿](lesson/pages.json)

## 哪個步驟需要回頭

```mermaid
flowchart TD
    A["確認需求"] --> B["逐篇匯入"]
    B --> C{"來源與量測能區分嗎？"}
    C -->|否| R["查原文或請人確認"]
    R --> B
    C -->|是| D["更新 Wiki 與日誌"]
    D -->|還有資料| B
    D -->|已讀完| E["查詢每頁依據"]
    E --> F["撰寫單頁"]
    F --> G{"內容與引用相符嗎？"}
    G -->|依據不足| E
    G -->|文字有誤| F
    G -->|下一頁| E
    G -->|全數通過| H["產生 HTML"]
    H --> I{"版面與操作正常嗎？"}
    I -->|修正版型| H
    I -->|是| J["完成並保留紀錄"]
```

AI 在製作階段逐篇整理教材，再依 Wiki 的條目和可引用段落撰稿。另由未讀過原對話的 AI 審閱問題、答案與出處。Python 負責比對紀錄、檢查條目、限制引用範圍和套用版型。網頁使用內嵌資料，瀏覽時不必申請 API 金鑰。語意、上下文與實際需求仍須由人核對。若連續三輪仍無法解決，依手冊停下交由人確認。

## 這一輪的發現

- [試匯兩篇](checks/pilot.json)時未見衝突。[第一輪](checks/first.json)只按編號分組，把 R02、R04 混在各自同名的紀錄裡。多加來源後，D08 的原始 R02 和複量 R02 還在同一組。把來源、編號和情境三者的比對移到每次匯入時，[重跑](checks/second.json)這 11 筆就能區分。沒有衝突只表示這批資料在此規則下能分開。
- [P12 原引用](checks/first-citation.json)連到別的案例。回到大綱改查 K03，要求讀者找 R04 的頁面能直接連到兩筆原文的比較。
- [本次檢查](checks/run.json)另列六項刻意改錯的測試。[瀏覽器結果](checks/browser.json)記錄逐頁操作和八種視窗。這兩類測試沒有加入原始資料衝突的統計。

## 怎麼在自己的電腦驗證

下載這個目錄後，在瀏覽器開啟 index.html 就能看成果。若要核對檔案，可在此目錄使用 Python 3.10 以上版本，指令如下。

```sh
python checks/compare.py pilot
python checks/compare.py v1
python checks/compare.py
python build.py --check
python verify.py --check
```

第二行用舊規則，會列出兩組混用並以狀態碼 1 停止，請分行執行。第三行以修正後的規則比較。後兩行只核對，不改檔。若要重建同一版，依序執行以下指令。

```sh
python build.py --site
python verify.py
python build.py
python -m pip install playwright
python -m playwright install chromium
python web_test.py
```

前三行建立靜態檔與檢查紀錄，最後三行才需要瀏覽器測試套件。測試程式會更新本機的瀏覽器版本與結果。新增教材時，先建立新版本、重編段號與索引，讓 AI 依更新後的 Wiki 修訂引用及講稿，另存新的比對基準，再檢查頁數、樣本與題目。保留舊版紀錄，方便比較。
