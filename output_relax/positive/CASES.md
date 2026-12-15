# 自動錯誤注入（正例）：選中案例總表

錯誤種類（relax 組）：DEL-PRE 刪前提、ADD-ADD 多加新增效果、DEL-DEL 刪刪除效果

每個 Domain 最多 30 個（各種錯誤輪流拿）；合格＝至少 2 條成功、2 條失敗的參考計畫。隨機種子：`fault-injection-2026-12-09`。

「全部計畫」欄是這個錯誤 Domain 在所有參考計畫上的結果；表現＝失敗計畫中，當場／延後／終點失敗各幾條。

| 案例 | 變異體編號 | 錯誤種類 | 動作 | 部位 | 原條件 → 新條件 | 全部計畫 成功／失敗 | 表現 當場／延後／終點 |
|---|---|---|---|---|---|---|---|
| TB-01 | ADD-ADD#622 | ADD-ADD 多加新增效果 | get-right | :effect[5] | 新增 → `(gripper-obstacle ?basex ?basey)` | 5／3 | 0／3／0 |
| TB-02 | ADD-ADD#42 | ADD-ADD 多加新增效果 | base-down | :effect[5] | 新增 → `(gripper-obstacle ?x ?dy)` | 4／4 | 0／4／0 |
| TB-03 | ADD-ADD#946 | ADD-ADD 多加新增效果 | put-up | :effect[5] | 新增 → `(gripper-obstacle ?basex ?basey)` | 6／2 | 0／2／0 |
| TB-04 | ADD-ADD#389 | ADD-ADD 多加新增效果 | gripper-up | :effect[5] | 新增 → `(base-obstacle ?basex ?cgyabs)` | 4／4 | 0／4／0 |
| TB-05 | ADD-ADD#817 | ADD-ADD 多加新增效果 | put-left | :effect[5] | 新增 → `(base-obstacle ?gxabs ?basey)` | 6／2 | 0／2／0 |
| TB-06 | ADD-ADD#289 | ADD-ADD 多加新增效果 | gripper-left | :effect[5] | 新增 → `(base-obstacle ?dgxabs ?gyabs)` | 3／5 | 0／5／0 |
| TB-07 | ADD-ADD#337 | ADD-ADD 多加新增效果 | gripper-right | :effect[5] | 新增 → `(base-obstacle ?basex ?gyabs)` | 4／4 | 0／4／0 |
| TB-08 | ADD-ADD#894 | ADD-ADD 多加新增效果 | put-right | :effect[5] | 新增 → `(gripper-obstacle ?ox ?basey)` | 6／2 | 0／2／0 |
| TB-09 | ADD-ADD#1053 | ADD-ADD 多加新增效果 | finish-object | :effect[2] | 新增 → `(base-obstacle ?x ?y)` | 5／3 | 0／3／0 |
| TB-10 | ADD-ADD#736 | ADD-ADD 多加新增效果 | get-down | :effect[5] | 新增 → `(gripper-obstacle ?basex ?oy)` | 2／6 | 0／6／0 |
| TB-11 | ADD-ADD#23 | ADD-ADD 多加新增效果 | base-right | :effect[5] | 新增 → `(gripper-obstacle ?cx ?y)` | 5／3 | 0／3／0 |
| TB-12 | ADD-ADD#566 | ADD-ADD 多加新增效果 | get-left | :effect[5] | 新增 → `(gripper-obstacle ?basex ?basey)` | 5／3 | 0／3／0 |
| TB-13 | ADD-ADD#660 | ADD-ADD 多加新增效果 | get-up | :effect[5] | 新增 → `(base-obstacle ?basex ?gyabs)` | 6／2 | 0／2／0 |
| TB-14 | ADD-ADD#455 | ADD-ADD 多加新增效果 | gripper-down | :effect[5] | 新增 → `(gripper-obstacle ?basex ?dgyabs)` | 4／4 | 0／4／0 |
| TB-15 | ADD-ADD#15 | ADD-ADD 多加新增效果 | base-left | :effect[5] | 新增 → `(gripper-obstacle ?dx ?y)` | 6／2 | 0／2／0 |
| TB-16 | ADD-ADD#28 | ADD-ADD 多加新增效果 | base-up | :effect[5] | 新增 → `(parked ?r)` | 3／5 | 0／5／0 |
| TB-17 | ADD-ADD#985 | ADD-ADD 多加新增效果 | put-down | :effect[5] | 新增 → `(base-obstacle ?basex ?oy)` | 5／3 | 0／3／0 |
| TB-18 | ADD-ADD#614 | ADD-ADD 多加新增效果 | get-right | :effect[5] | 新增 → `(object-done ?o)` | 3／5 | 0／5／0 |
| TB-19 | ADD-ADD#41 | ADD-ADD 多加新增效果 | base-down | :effect[5] | 新增 → `(gripper-obstacle ?x ?cy)` | 4／4 | 0／4／0 |
| TB-20 | ADD-ADD#938 | ADD-ADD 多加新增效果 | put-up | :effect[5] | 新增 → `(object-done ?o)` | 5／3 | 0／3／0 |
| TB-21 | DEL-DEL#31 | DEL-DEL 刪刪除效果 | gripper-up | :effect[3] | `(not (gripper-obstacle ?gxabs ?cgyabs))` → 刪除 | 3／5 | 0／5／0 |
| TB-22 | DEL-DEL#33 | DEL-DEL 刪刪除效果 | gripper-down | :effect[3] | `(not (gripper-obstacle ?gxabs ?cgyabs))` → 刪除 | 3／5 | 0／5／0 |
| TB-23 | DEL-DEL#53 | DEL-DEL 刪刪除效果 | get-down | :effect[2] | `(not (gripper-obstacle ?gxabs ?oy))` → 刪除 | 2／6 | 0／6／0 |
| TB-24 | DEL-DEL#44 | DEL-DEL 刪刪除效果 | get-left | :effect[2] | `(not (gripper-obstacle ?ox ?gyabs))` → 刪除 | 6／2 | 0／2／0 |
| TB-25 | DEL-DEL#3 | DEL-DEL 刪刪除效果 | base-left | :effect[3] | `(not (base-obstacle ?cx ?y))` → 刪除 | 4／4 | 0／4／0 |
| TB-26 | DEL-DEL#29 | DEL-DEL 刪刪除效果 | gripper-right | :effect[3] | `(not (gripper-obstacle ?cgxabs ?gyabs))` → 刪除 | 2／6 | 0／6／0 |
| TB-27 | DEL-DEL#47 | DEL-DEL 刪刪除效果 | get-right | :effect[2] | `(not (gripper-obstacle ?ox ?gyabs))` → 刪除 | 5／3 | 0／3／0 |
| TB-28 | DEL-DEL#9 | DEL-DEL 刪刪除效果 | base-down | :effect[3] | `(not (base-obstacle ?x ?cy))` → 刪除 | 3／5 | 0／5／0 |
| TB-29 | DEL-DEL#7 | DEL-DEL 刪刪除效果 | base-up | :effect[3] | `(not (base-obstacle ?x ?cy))` → 刪除 | 4／4 | 0／4／0 |
| TB-30 | DEL-DEL#5 | DEL-DEL 刪刪除效果 | base-right | :effect[3] | `(not (base-obstacle ?cx ?y))` → 刪除 | 2／6 | 0／6／0 |
| HK-01 | ADD-ADD#12 | ADD-ADD 多加新增效果 | climb | :effect[3] | 新增 → `(iswater ?to)` | 7／4 | 0／4／0 |
