# 今日課 lesson format

One JSON file per lesson, uploaded with `python tools/push_lesson.py <file>`. The app (WJ English Lab) shows it under 今日課.
Write natural, accurate English for a Taiwanese TCAD director (level B2–C1). Chinese text is Traditional Chinese.
Do not include personal holdings, amounts or anything private: use general market or physics content only.

```json
{
  "id": "20261128-invest",                 // date + "-invest" or "-tcad"; unique
  "date": "2026-11-28",
  "src": "AI 投資晨報",                      // or "TCAD 物理日課"
  "level": "B2",
  "title": "Why Foreign Investors Keep Selling Taiwan Stocks",
  "zh": "一句中文摘要：這課在講什麼",

  "article": {                              // reading: 3–5 short paragraphs, 220–350 words total
    "p": ["paragraph 1", "paragraph 2", "paragraph 3"],
    "w": [["net selling", "淨賣超"], ["rate hike", "升息"]],      // 6–10 useful words/phrases; each MUST appear in the text exactly
    "q": [["Question?", ["option A", "option B", "option C", "option D"], 1, "中文解析"]]   // 3 questions; 3rd item = index of the right option (0–3)
  },

  "listen": {                               // listening: a short natural dialogue about the same topic, 8–12 lines
    "lines": [["A", "line"], ["B", "line"]],
    "q": [["Question?", ["A", "B", "C", "D"], 0, "中文解析"]]      // 2 questions answerable only by listening
  },

  "speak": [                                // 3 quick-answer questions a colleague or customer might ask about this topic
    {"q": "What do you think is driving the foreign selling?", "hint": "中文提示：可以講哪些點", "a": "A model answer of 40–70 words."}
  ],

  "roleplay": {                             // a scenario for AI conversation
    "en": "Explaining today's market move to a colleague who is worried about his TSMC shares",
    "zh": "向擔心台積電股票的同事解釋今天的盤勢"
  },

  "write": {                                // one writing task
    "title": "Summarize today's market in an email",
    "type": "Email",                        // Email | Report | Opinion | Summary
    "zh": "要寫什麼：用 80–120 字寫給同事的 email，先講結論…",
    "min": 80,
    "ph": ["The key takeaway is ...", "This is mainly because ...", "Going forward, ..."],
    "a": "A model answer."
  },

  "dictation": [                            // 5–6 key sentences from this lesson (10–20 words) for the dictation bank, with Chinese
    ["Foreign investors have been net sellers for ten days in a row.", "外資已經連續十天賣超。"]
  ],

  "grammar": [                              // 4–6 items built from sentences in this lesson; mix both types
    {"c": "tense", "t": "mc", "q": "Foreign investors ___ for ten days in a row.", "o": ["have sold", "sell", "are sell", "sold"], "a": 0, "zh": "中文解析"},
    {"c": "art", "t": "fix", "q": "Fed is expected to raise rates in December.", "a": "The Fed is expected to raise rates in December.", "zh": "中文解析"}
  ]
}
```

Grammar `c` must be one of: `art` (a/the), `num` (plural/uncountable), `tense`, `agree` (subject–verb), `prep`, `qword` (question word order), `conj`, `comp` (comparatives), `pass` (passive), `cn` (Chinglish), `word` (word choice), `other`.
For `"t": "mc"` the sentence has `___` for the blank and `a` is the index of the right option. For `"t": "fix"` the sentence contains one typical mistake and `a` is the corrected sentence.
