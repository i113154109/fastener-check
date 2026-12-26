# 句讀｜情緒感知與辨識及適當回應系統

[打開案例庫](https://i113154109.github.io/fastener-check/week09/) · [開發手冊](AGENTS.md) · [手冊初版](docs/AGENTS-v1.md) · [修訂原因及新增實測](docs/review.md)

「我好挫折」是對方說的。「不知道來不來得及」可能代表擔憂，也可能只是在估時間。句讀把自述和推測分開，讓讀者先確認感受，再比較不同回應方式。

## 可以從這三則開始

| 前往案例 | 可以試什麼 |
| --- | --- |
| [E001　論文修改](https://i113154109.github.io/fastener-check/week09/#case/E001) | 保留原句與情緒，確認「先聽我說」，再改選「一起想辦法」。觀察下方策略及兩次回覆。 |
| [E006　算了，先這樣](https://i113154109.github.io/fastener-check/week09/#case/E006) | 保留情緒未定，按「確認暫停」。對方表達想暫停，就不繼續追問。 |
| [E007　老師說明天再談](https://i113154109.github.io/fastener-check/week09/#case/E007) | 同樣沒有足夠的情緒線索。這次「明天再談」來自老師，無法推定說話者想暫停。 |

## 本週完成的範圍

這是期末專案的情緒案例網站。使用生活、學習、工作三種自編情境，七類情緒可複選，「中性」單獨選。「未定」代表線索不足，不另列為情緒。原文旁會標明自述、預先由模型推測的候選與引文。使用者可以更正，也可以拒絕採用推測。

靜態網頁在瀏覽器使用小型關係圖譜。事件與證據依編號查詢，偏好連到策略，情緒連到回應措辭。確認後顯示查詢摘要及以句型整理的回覆。只在分頁記憶體留存已確認內容，重整即清除。沒有即時模型服務、私人對話輸入或後端資料庫。內容供課堂演示，不作診斷。

## 從一筆資料延伸成一個新頁面

先讀 [AGENTS.md](AGENTS.md)。在本目錄使用 Python 3.9 以上版本。網站已附建好的資料，直接開 index.html 就可離線操作。只有新增或修改案例才需要建置。

1. 把自編文字和上下文交給 AI，按規則接續編號，在 data/cases 新增 JSON。
2. 執行下列三個指令，核對檔名、引文、偏好及資料索引。

~~~sh
python build.py
python build.py --check
python test_build.py
~~~

3. 開啟 index.html，用新編號搜尋，打開案例並按確認。核對前一則、下一則、E001 和 E006。新增時只需提交新 JSON 和更新後的 assets/cases.js。重新整理後舊連結維持不變。
4. 選做瀏覽器測試。可在獨立 Python 環境執行以下指令，僅供開發驗收。

~~~sh
python -m pip install playwright
python -m playwright install chromium
python test_web.py
python test_web.py --url https://i113154109.github.io/fastener-check/week09/
~~~

## 資料及協作

案例皆為教學用模擬對話。參考第九週〈換你當老闆〉的交辦方式。專案沿用先前提出的情緒辨識構想，暫停規則由使用者指定。ChatGPT 協助手冊、案例、程式、介面及驗收。原始案例請見 [data/cases](data/cases)。
