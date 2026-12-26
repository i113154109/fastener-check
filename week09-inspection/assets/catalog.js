const CASES = [
  {
    "id": "R04",
    "date": "2026-09-29",
    "time": "22:10",
    "model": "A01",
    "length": "19.90",
    "unit": "mm",
    "aoi": "未警示",
    "visual": "未提供",
    "question": "量到下限，還要覆核尺寸嗎？",
    "verdict": "符合規格",
    "gap": "剛好等於下限，尺寸符合規格。",
    "jobs": []
  },
  {
    "id": "R01",
    "date": "2026-09-29",
    "time": "23:55",
    "model": "A01",
    "length": "20.04",
    "unit": "mm",
    "aoi": "警示",
    "visual": "頭緣未見缺角",
    "question": "AOI 有警示，就一定要再複判嗎？",
    "verdict": "符合規格",
    "gap": "位於上下限之間，尺寸符合規格。",
    "jobs": []
  },
  {
    "id": "R03",
    "date": "2026-09-29",
    "time": "23:55",
    "model": "A02",
    "length": "20.14",
    "unit": "mm",
    "aoi": "未警示",
    "visual": "未提供",
    "question": "AOI 沒有警示，就能跳過尺寸覆核嗎？",
    "verdict": "高於上限",
    "gap": "高於上限 0.04 mm，請通知品檢人員。",
    "jobs": [
      "覆核尺寸"
    ]
  },
  {
    "id": "R06",
    "date": "2026-09-29",
    "time": null,
    "model": "A02",
    "length": "20.06",
    "unit": "mm",
    "aoi": "未警示",
    "visual": "未提供",
    "question": "沒寫時間，這筆紀錄放哪裡？",
    "verdict": "符合規格",
    "gap": "位於上下限之間，尺寸符合規格。",
    "jobs": [
      "補登時間"
    ]
  },
  {
    "id": "R02",
    "date": "2026-09-30",
    "time": "00:05",
    "model": "A01",
    "length": "20.10",
    "unit": "mm",
    "aoi": "警示",
    "visual": "待複判",
    "question": "剛好等於上限，還要交代什麼？",
    "verdict": "符合規格",
    "gap": "剛好等於上限，尺寸符合規格。",
    "jobs": [
      "複判外觀"
    ]
  },
  {
    "id": "R07",
    "date": "2026-09-30",
    "time": "00:05",
    "model": "A01",
    "length": "20.11",
    "unit": "mm",
    "aoi": "警示",
    "visual": "待複判",
    "question": "超過上限 0.01 mm，外觀也待複判，怎麼交班？",
    "verdict": "高於上限",
    "gap": "高於上限 0.01 mm，請通知品檢人員。",
    "jobs": [
      "覆核尺寸",
      "複判外觀"
    ]
  },
  {
    "id": "R05",
    "date": "2026-09-30",
    "time": "00:10",
    "model": null,
    "length": "20.01",
    "unit": "mm",
    "aoi": "未警示",
    "visual": "未提供",
    "question": "找不到型號，該歸在哪一組？",
    "verdict": "符合規格",
    "gap": "位於上下限之間，尺寸符合規格。",
    "jobs": [
      "補登型號"
    ]
  }
];
