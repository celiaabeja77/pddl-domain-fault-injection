# 每種錯誤的統計（正例）

- 列出：程式列出的所有「只改一條」的改法。
- 靜態擋掉：改完自相矛盾、重複等（原因見 catalogue.csv）。
- 測不出來：所有參考計畫在錯誤 Domain 上都還是成功，用正例找不到這個錯（可能要靠反例）。
- 計畫數不足：有失敗，但成功或失敗的計畫湊不滿門檻。
- 合格：可以拿來做實驗的；選中的數量見 CASES.md。

| Domain | 錯誤種類 | 方向 | 列出 | 靜態擋掉 | 測不出來 | 計畫數不足 | 合格 |
|---|---|---|---|---|---|---|---|
| maze | ADD-PRE 多加前提 | 變嚴格 | 60 | 0 | 4 | 0 | 56 |
| maze | DEL-ADD 刪新增效果 | 變嚴格 | 12 | 0 | 8 | 0 | 4 |
| maze | ADD-DEL 多加刪除效果 | 變嚴格 | 40 | 0 | 40 | 0 | 0 |
| maze | REP-PARAM 換參數 | 兩者皆可能 | 36 | 16 | 0 | 0 | 20 |
| maze | NEG 條件改成否定 | 兩者皆可能 | 44 | 0 | 28 | 0 | 16 |
| maze | REP-PRED 換 predicate | 兩者皆可能 | 72 | 48 | 8 | 0 | 16 |
| rovers | ADD-PRE 多加前提 | 變嚴格 | 156 | 0 | 13 | 72 | 71 |
| rovers | DEL-ADD 刪新增效果 | 變嚴格 | 17 | 0 | 0 | 11 | 6 |
| rovers | ADD-DEL 多加刪除效果 | 變嚴格 | 177 | 0 | 26 | 25 | 126 |
| rovers | REP-PARAM 換參數 | 兩者皆可能 | 40 | 2 | 5 | 24 | 9 |
| rovers | NEG 條件改成否定 | 兩者皆可能 | 75 | 12 | 7 | 51 | 5 |
| rovers | REP-PRED 換 predicate | 兩者皆可能 | 102 | 8 | 9 | 39 | 46 |
| driverlog | ADD-PRE 多加前提 | 變嚴格 | 272 | 0 | 2 | 230 | 40 |
| driverlog | DEL-ADD 刪新增效果 | 變嚴格 | 7 | 0 | 0 | 5 | 2 |
| driverlog | ADD-DEL 多加刪除效果 | 變嚴格 | 291 | 0 | 261 | 20 | 10 |
| driverlog | REP-PARAM 換參數 | 兩者皆可能 | 183 | 12 | 32 | 116 | 23 |
| driverlog | NEG 條件改成否定 | 兩者皆可能 | 47 | 0 | 7 | 33 | 7 |
| driverlog | REP-PRED 換 predicate | 兩者皆可能 | 188 | 2 | 27 | 131 | 28 |
| freecell | ADD-PRE 多加前提 | 變嚴格 | 1273 | 0 | 130 | 418 | 725 |
| freecell | DEL-ADD 刪新增效果 | 變嚴格 | 26 | 0 | 3 | 4 | 19 |
| freecell | ADD-DEL 多加刪除效果 | 變嚴格 | 1278 | 0 | 1189 | 10 | 79 |
| freecell | REP-PARAM 換參數 | 兩者皆可能 | 690 | 46 | 170 | 191 | 283 |
| freecell | NEG 條件改成否定 | 兩者皆可能 | 117 | 0 | 39 | 22 | 56 |
| freecell | REP-PRED 換 predicate | 兩者皆可能 | 546 | 32 | 160 | 94 | 260 |
| tidybot | ADD-PRE 多加前提 | 變嚴格 | 973 | 0 | 387 | 192 | 394 |
| tidybot | DEL-ADD 刪新增效果 | 變嚴格 | 59 | 0 | 37 | 10 | 12 |
| tidybot | ADD-DEL 多加刪除效果 | 變嚴格 | 1056 | 0 | 709 | 145 | 202 |
| tidybot | REP-PARAM 換參數 | 兩者皆可能 | 668 | 60 | 275 | 102 | 231 |
| tidybot | NEG 條件改成否定 | 兩者皆可能 | 321 | 4 | 149 | 80 | 88 |
| tidybot | REP-PRED 換 predicate | 兩者皆可能 | 252 | 38 | 109 | 22 | 83 |
| barman | ADD-PRE 多加前提 | 變嚴格 | 100 | 0 | 4 | 84 | 12 |
| barman | DEL-ADD 刪新增效果 | 變嚴格 | 22 | 0 | 0 | 20 | 2 |
| barman | ADD-DEL 多加刪除效果 | 變嚴格 | 107 | 0 | 65 | 32 | 10 |
| barman | REP-PARAM 換參數 | 兩者皆可能 | 65 | 22 | 3 | 38 | 2 |
| barman | NEG 條件改成否定 | 兩者皆可能 | 97 | 0 | 23 | 65 | 9 |
| barman | REP-PRED 換 predicate | 兩者皆可能 | 134 | 22 | 24 | 77 | 11 |
| tpp | ADD-PRE 多加前提 | 變嚴格 | 66 | 0 | 6 | 45 | 15 |
| tpp | DEL-ADD 刪新增效果 | 變嚴格 | 7 | 0 | 0 | 4 | 3 |
| tpp | ADD-DEL 多加刪除效果 | 變嚴格 | 69 | 0 | 34 | 22 | 13 |
| tpp | REP-PARAM 換參數 | 兩者皆可能 | 102 | 14 | 21 | 48 | 19 |
| tpp | NEG 條件改成否定 | 兩者皆可能 | 31 | 0 | 7 | 21 | 3 |
| tpp | REP-PRED 換 predicate | 兩者皆可能 | 9 | 0 | 2 | 4 | 3 |
| miconic | ADD-PRE 多加前提 | 變嚴格 | 47 | 0 | 0 | 35 | 12 |
| miconic | DEL-ADD 刪新增效果 | 變嚴格 | 4 | 0 | 0 | 3 | 1 |
| miconic | ADD-DEL 多加刪除效果 | 變嚴格 | 57 | 0 | 46 | 4 | 7 |
| miconic | REP-PARAM 換參數 | 兩者皆可能 | 32 | 8 | 1 | 19 | 4 |
| miconic | NEG 條件改成否定 | 兩者皆可能 | 24 | 0 | 3 | 16 | 5 |
| miconic | REP-PRED 換 predicate | 兩者皆可能 | 88 | 12 | 9 | 49 | 18 |
| hiking | ADD-PRE 多加前提 | 變嚴格 | 16 | 0 | 3 | 6 | 7 |
| hiking | DEL-ADD 刪新增效果 | 變嚴格 | 2 | 0 | 0 | 1 | 1 |
| hiking | ADD-DEL 多加刪除效果 | 變嚴格 | 20 | 0 | 20 | 0 | 0 |
| hiking | REP-PARAM 換參數 | 兩者皆可能 | 16 | 4 | 4 | 3 | 5 |
| hiking | NEG 條件改成否定 | 兩者皆可能 | 12 | 0 | 2 | 5 | 5 |
| hiking | REP-PRED 換 predicate | 兩者皆可能 | 32 | 4 | 12 | 6 | 10 |
| childsnack | ADD-PRE 多加前提 | 變嚴格 | 19 | 0 | 0 | 19 | 0 |
| childsnack | DEL-ADD 刪新增效果 | 變嚴格 | 7 | 0 | 0 | 7 | 0 |
| childsnack | ADD-DEL 多加刪除效果 | 變嚴格 | 21 | 0 | 18 | 3 | 0 |
| childsnack | REP-PARAM 換參數 | 兩者皆可能 | 3 | 2 | 0 | 1 | 0 |
| childsnack | NEG 條件改成否定 | 兩者皆可能 | 37 | 0 | 10 | 27 | 0 |
| childsnack | REP-PRED 換 predicate | 兩者皆可能 | 38 | 12 | 6 | 20 | 0 |
