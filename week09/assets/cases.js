window.CASES = [
  {
    "candidates": [
      {
        "emotion": "挫折",
        "quote": "我好挫折",
        "source": "自述"
      },
      {
        "emotion": "擔憂",
        "quote": "不知道來不來得及",
        "source": "模型推測"
      }
    ],
    "context": "研究生把修改過的論文寄給老師，隔天收到回信。",
    "event": "論文第三次退回修改",
    "id": "E001",
    "nextStep": "先把老師的意見分成「報告前要改」和「之後再改」兩類。",
    "preference": "listen",
    "preferenceQuote": "你先聽我說就好",
    "prompt": "這一刻你比較希望我怎麼陪你？",
    "scene": "學習",
    "text": "改了三次還是被退回，我好挫折。下週就要報告了，不知道來不來得及。你先聽我說就好。",
    "title": "又收到一整頁修改意見"
  },
  {
    "candidates": [
      {
        "emotion": "生氣",
        "quote": "我真的很生氣",
        "source": "自述"
      }
    ],
    "context": "明早要進行專案簡報，傍晚才收到一份新的規格。",
    "event": "簡報前臨時變更需求",
    "id": "E002",
    "nextStep": "先把會影響明早決定的那一頁標出來，其他頁面稍後再排。",
    "preference": "plan",
    "preferenceQuote": "陪我想想先改哪裡",
    "prompt": "你想先聊聊這件事，還是一起整理要改的內容？",
    "scene": "工作",
    "text": "早上才確認好的內容，現在又要重做，我真的很生氣。陪我想想先改哪裡。",
    "title": "下班前，需求又改了"
  },
  {
    "candidates": [
      {
        "emotion": "喜悅",
        "quote": "我好開心",
        "source": "自述"
      },
      {
        "emotion": "驚訝",
        "quote": "居然輪到我了",
        "source": "模型推測"
      }
    ],
    "context": "朋友原本沒抽到週末球賽的票，今天收到候補通知。",
    "event": "收到球賽候補成功通知",
    "id": "E003",
    "nextStep": "先確認票券的付款期限，避免錯過。",
    "preference": "listen",
    "preferenceQuote": "聽我說完",
    "prompt": "你最想跟我分享的是哪一段？",
    "scene": "生活",
    "text": "居然輪到我了！我好開心，想先跟你分享這個好消息，聽我說完。",
    "title": "候補名單上的好消息"
  },
  {
    "candidates": [
      {
        "emotion": "悲傷",
        "quote": "我有點難過",
        "source": "自述"
      }
    ],
    "context": "一起練球好幾年的隊友下個月要搬到外縣市。",
    "event": "隊友搬家前的最後一次練球",
    "id": "E004",
    "nextStep": "如果你願意，可以先挑一張合照，留一段想對隊友說的話。",
    "preference": "listen",
    "preferenceQuote": "先陪我聊聊就好",
    "prompt": "你希望我陪你聊一會兒，還是一起想想接下來能做什麼？",
    "scene": "生活",
    "text": "收球的時候才發現，原來這是最後一次一起練球了。我有點難過，先陪我聊聊就好。",
    "title": "最後一次一起練球"
  },
  {
    "candidates": [
      {
        "emotion": "中性",
        "quote": "週會改到週四下午三點",
        "source": "模型推測"
      }
    ],
    "context": "同事正在確認行事曆，訊息只提到會議異動。",
    "event": "週會改到週四下午三點",
    "id": "E005",
    "nextStep": "先把週四下午三點標在自己的行事曆上。",
    "preference": "check",
    "preferenceQuote": "請幫我確認收到的時間",
    "prompt": "你想確認我收到的時間，還是想一起安排後續？",
    "scene": "工作",
    "text": "週會改到週四下午三點，請幫我確認收到的時間。",
    "title": "會議時間換了"
  },
  {
    "candidates": [],
    "context": "朋友談到週末的安排，只留下這句話。沒有前因，也沒有後續訊息。",
    "event": "對話暫停",
    "id": "E006",
    "nextStep": "等對方主動補充。",
    "preference": "space",
    "preferenceQuote": "先這樣",
    "prompt": "",
    "scene": "生活",
    "text": "算了，先這樣。",
    "title": "算了，先這樣"
  },
  {
    "candidates": [],
    "context": "下課後，組員問起老師看過報告大綱後說了什麼。",
    "event": "老師看完報告大綱後說明天再談",
    "id": "E007",
    "nextStep": "先寫下一個明天想問老師的問題。",
    "preference": "unknown",
    "preferenceQuote": "",
    "prompt": "這件事你想怎麼聊？",
    "scene": "學習",
    "text": "老師看完後說明天再談。",
    "title": "老師說明天再談報告大綱"
  }
];
