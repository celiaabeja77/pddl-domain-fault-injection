# 自動錯誤注入（正例）：選中案例總表

錯誤種類（main 組）：ADD-PRE 多加前提、DEL-ADD 刪新增效果、ADD-DEL 多加刪除效果、REP-PARAM 換參數、NEG 條件改成否定、REP-PRED 換 predicate

每個 Domain 最多 30 個（各種錯誤輪流拿）；合格＝至少 2 條成功、2 條失敗的參考計畫。隨機種子：`fault-injection-2026-12-09`。

「全部計畫」欄是這個錯誤 Domain 在所有參考計畫上的結果；表現＝失敗計畫中，當場／延後／終點失敗各幾條。

| 案例 | 變異體編號 | 錯誤種類 | 動作 | 部位 | 原條件 → 新條件 | 全部計畫 成功／失敗 | 表現 當場／延後／終點 |
|---|---|---|---|---|---|---|---|
| MZ-01 | ADD-PRE#8 | ADD-PRE 多加前提 | move-up | :precondition[4] | 新增 → `(clear ?from)` | 11／30 | 30／0／0 |
| MZ-02 | ADD-PRE#52 | ADD-PRE 多加前提 | move-right | :precondition[4] | 新增 → `(move-dir-right ?to ?from)` | 9／32 | 32／0／0 |
| MZ-03 | ADD-PRE#38 | ADD-PRE 多加前提 | move-left | :precondition[4] | 新增 → `(clear ?from)` | 9／32 | 32／0／0 |
| MZ-04 | ADD-PRE#27 | ADD-PRE 多加前提 | move-down | :precondition[4] | 新增 → `(oriented-left ?p)` | 11／30 | 30／0／0 |
| MZ-05 | ADD-PRE#15 | ADD-PRE 多加前提 | move-up | :precondition[4] | 新增 → `(is-goal ?to)` | 12／29 | 29／0／0 |
| MZ-06 | ADD-PRE#53 | ADD-PRE 多加前提 | move-right | :precondition[4] | 新增 → `(clear ?from)` | 9／32 | 32／0／0 |
| MZ-07 | ADD-PRE#45 | ADD-PRE 多加前提 | move-left | :precondition[4] | 新增 → `(is-goal ?to)` | 11／30 | 30／0／0 |
| MZ-08 | DEL-ADD#10 | DEL-ADD 刪新增效果 | move-right | :effect[3] | `(at ?p ?to)` → 刪除 | 9／32 | 0／31／1 |
| MZ-09 | DEL-ADD#1 | DEL-ADD 刪新增效果 | move-up | :effect[3] | `(at ?p ?to)` → 刪除 | 11／30 | 0／29／1 |
| MZ-10 | DEL-ADD#7 | DEL-ADD 刪新增效果 | move-left | :effect[3] | `(at ?p ?to)` → 刪除 | 9／32 | 0／30／2 |
| MZ-11 | DEL-ADD#4 | DEL-ADD 刪新增效果 | move-down | :effect[3] | `(at ?p ?to)` → 刪除 | 7／34 | 0／32／2 |
| MZ-12 | REP-PARAM#1 | REP-PARAM 換參數 | move-up | :precondition[1] | `(at ?p ?from)` → `(at ?p ?to)` | 11／30 | 30／0／0 |
| MZ-13 | REP-PARAM#19 | REP-PARAM 換參數 | move-left | :precondition[1] | `(at ?p ?from)` → `(at ?p ?to)` | 9／32 | 32／0／0 |
| MZ-14 | REP-PARAM#31 | REP-PARAM 換參數 | move-right | :precondition[3] | `(move-dir-right ?from ?to)` → `(move-dir-right ?to ?to)` | 9／32 | 32／0／0 |
| MZ-15 | REP-PARAM#11 | REP-PARAM 換參數 | move-down | :precondition[2] | `(clear ?to)` → `(clear ?from)` | 7／34 | 34／0／0 |
| MZ-16 | REP-PARAM#3 | REP-PARAM 換參數 | move-up | :precondition[3] | `(move-dir-up ?from ?to)` → `(move-dir-up ?to ?from)` | 11／30 | 30／0／0 |
| MZ-17 | REP-PARAM#22 | REP-PARAM 換參數 | move-left | :precondition[3] | `(move-dir-left ?from ?to)` → `(move-dir-left ?to ?to)` | 9／32 | 32／0／0 |
| MZ-18 | REP-PARAM#30 | REP-PARAM 換參數 | move-right | :precondition[3] | `(move-dir-right ?from ?to)` → `(move-dir-right ?to ?from)` | 9／32 | 32／0／0 |
| MZ-19 | NEG#17 | NEG 條件改成否定 | move-down | :effect[3] | `(at ?p ?to)` → `(not (at ?p ?to))` | 7／34 | 0／32／2 |
| MZ-20 | NEG#36 | NEG 條件改成否定 | move-right | :precondition[3] | `(move-dir-right ?from ?to)` → `(not (move-dir-right ?from ?to))` | 9／32 | 32／0／0 |
| MZ-21 | NEG#1 | NEG 條件改成否定 | move-up | :precondition[1] | `(at ?p ?from)` → `(not (at ?p ?from))` | 11／30 | 30／0／0 |
| MZ-22 | NEG#28 | NEG 條件改成否定 | move-left | :effect[3] | `(at ?p ?to)` → `(not (at ?p ?to))` | 9／32 | 0／30／2 |
| MZ-23 | NEG#13 | NEG 條件改成否定 | move-down | :precondition[2] | `(clear ?to)` → `(not (clear ?to))` | 7／34 | 34／0／0 |
| MZ-24 | NEG#34 | NEG 條件改成否定 | move-right | :precondition[1] | `(at ?p ?from)` → `(not (at ?p ?from))` | 9／32 | 32／0／0 |
| MZ-25 | REP-PRED#1 | REP-PRED 換 predicate | move-up | :precondition[2] | `(clear ?to)` → `(is-goal ?to)` | 12／29 | 29／0／0 |
| MZ-26 | REP-PRED#56 | REP-PRED 換 predicate | move-right | :precondition[3] | `(move-dir-right ?from ?to)` → `(move-dir-up ?from ?to)` | 9／32 | 32／0／0 |
| MZ-27 | REP-PRED#19 | REP-PRED 換 predicate | move-down | :precondition[2] | `(clear ?to)` → `(is-goal ?to)` | 9／32 | 32／0／0 |
| MZ-28 | REP-PRED#40 | REP-PRED 換 predicate | move-left | :precondition[3] | `(move-dir-left ?from ?to)` → `(move-dir-right ?from ?to)` | 9／32 | 32／0／0 |
| MZ-29 | REP-PRED#3 | REP-PRED 換 predicate | move-up | :precondition[3] | `(move-dir-up ?from ?to)` → `(move-dir-left ?from ?to)` | 11／30 | 30／0／0 |
| MZ-30 | REP-PRED#55 | REP-PRED 換 predicate | move-right | :precondition[2] | `(clear ?to)` → `(is-goal ?to)` | 10／31 | 31／0／0 |
| RV-01 | ADD-PRE#42 | ADD-PRE 多加前提 | calibrate | :precondition[6] | 新增 → `(equipped_for_soil_analysis ?r)` | 18／20 | 20／0／0 |
| RV-02 | ADD-PRE#111 | ADD-PRE 多加前提 | communicate_rock_data | :precondition[7] | 新增 → `(equipped_for_imaging ?r)` | 20／18 | 18／0／0 |
| RV-03 | ADD-PRE#137 | ADD-PRE 多加前提 | communicate_image_data | :precondition[7] | 新增 → `(can_traverse ?r ?y ?x)` | 20／18 | 18／0／0 |
| RV-04 | ADD-PRE#19 | ADD-PRE 多加前提 | sample_soil | :precondition[6] | 新增 → `(equipped_for_rock_analysis ?x)` | 7／31 | 31／0／0 |
| RV-05 | ADD-PRE#18 | ADD-PRE 多加前提 | navigate | :precondition[5] | 新增 → `(at_rock_sample ?z)` | 3／35 | 35／0／0 |
| RV-06 | DEL-ADD#4 | DEL-ADD 刪新增效果 | sample_rock | :effect[2] | `(full ?s)` → 刪除 | 5／33 | 0／33／0 |
| RV-07 | DEL-ADD#14 | DEL-ADD 刪新增效果 | communicate_rock_data | :effect[5] | `(available ?r)` → 刪除 | 3／35 | 0／35／0 |
| RV-08 | DEL-ADD#2 | DEL-ADD 刪新增效果 | sample_soil | :effect[2] | `(full ?s)` → 刪除 | 9／29 | 0／29／0 |
| RV-09 | DEL-ADD#9 | DEL-ADD 刪新增效果 | communicate_soil_data | :effect[3] | `(channel_free ?l)` → 刪除 | 3／35 | 0／35／0 |
| RV-10 | DEL-ADD#6 | DEL-ADD 刪新增效果 | drop | :effect[2] | `(empty ?y)` → 刪除 | 3／35 | 0／35／0 |
| RV-11 | ADD-DEL#170 | ADD-DEL 多加刪除效果 | communicate_image_data | :effect[6] | 新增 → `(not (communicated_rock_data ?x))` | 31／7 | 0／0／7 |
| RV-12 | ADD-DEL#45 | ADD-DEL 多加刪除效果 | drop | :effect[3] | 新增 → `(not (store_of ?y ?x))` | 3／35 | 0／35／0 |
| RV-13 | ADD-DEL#141 | ADD-DEL 多加刪除效果 | communicate_rock_data | :effect[6] | 新增 → `(not (communicated_soil_data ?p))` | 18／20 | 0／0／20 |
| RV-14 | ADD-DEL#24 | ADD-DEL 多加刪除效果 | sample_soil | :effect[5] | 新增 → `(not (equipped_for_imaging ?x))` | 24／14 | 0／14／0 |
| RV-15 | ADD-DEL#15 | ADD-DEL 多加刪除效果 | navigate | :effect[3] | 新增 → `(not (communicated_rock_data ?y))` | 8／30 | 0／0／30 |
| RV-16 | REP-PARAM#21 | REP-PARAM 換參數 | communicate_soil_data | :effect[4] | `(communicated_soil_data ?p)` → `(communicated_soil_data ?x)` | 6／32 | 0／0／32 |
| RV-17 | REP-PARAM#27 | REP-PARAM 換參數 | communicate_rock_data | :precondition[3] | `(have_rock_analysis ?r ?p)` → `(have_rock_analysis ?r ?x)` | 5／33 | 33／0／0 |
| RV-18 | REP-PARAM#14 | REP-PARAM 換參數 | communicate_soil_data | :precondition[3] | `(have_soil_analysis ?r ?p)` → `(have_soil_analysis ?r ?x)` | 7／31 | 31／0／0 |
| RV-19 | REP-PARAM#32 | REP-PARAM 換參數 | communicate_rock_data | :precondition[4] | `(visible ?x ?y)` → `(visible ?x ?p)` | 3／35 | 35／0／0 |
| RV-20 | REP-PARAM#10 | REP-PARAM 換參數 | communicate_soil_data | :precondition[1] | `(at ?r ?x)` → `(at ?r ?p)` | 6／32 | 32／0／0 |
| RV-21 | NEG#22 | NEG 條件改成否定 | sample_rock | :effect[2] | `(full ?s)` → `(not (full ?s))` | 5／33 | 0／33／0 |
| RV-22 | NEG#25 | NEG 條件改成否定 | drop | :precondition[1] | `(store_of ?y ?x)` → `(not (store_of ?y ?x))` | 3／35 | 35／0／0 |
| RV-23 | NEG#13 | NEG 條件改成否定 | sample_soil | :effect[2] | `(full ?s)` → `(not (full ?s))` | 9／29 | 0／29／0 |
| RV-24 | NEG#26 | NEG 條件改成否定 | drop | :precondition[2] | `(full ?y)` → `(not (full ?y))` | 3／35 | 35／0／0 |
| RV-25 | NEG#28 | NEG 條件改成否定 | drop | :effect[2] | `(empty ?y)` → `(not (empty ?y))` | 3／35 | 0／35／0 |
| RV-26 | REP-PRED#89 | REP-PRED 換 predicate | communicate_rock_data | :effect[5] | `(available ?r)` → `(equipped_for_soil_analysis ?r)` | 3／35 | 0／35／0 |
| RV-27 | REP-PRED#94 | REP-PRED 換 predicate | communicate_image_data | :precondition[5] | `(available ?r)` → `(equipped_for_soil_analysis ?r)` | 19／19 | 19／0／0 |
| RV-28 | REP-PRED#14 | REP-PRED 換 predicate | sample_soil | :precondition[2] | `(at_soil_sample ?p)` → `(at_rock_sample ?p)` | 5／33 | 33／0／0 |
| RV-29 | REP-PRED#54 | REP-PRED 換 predicate | take_image | :precondition[3] | `(equipped_for_imaging ?r)` → `(equipped_for_soil_analysis ?r)` | 19／19 | 19／0／0 |
| RV-30 | REP-PRED#2 | REP-PRED 換 predicate | navigate | :precondition[2] | `(available ?x)` → `(equipped_for_rock_analysis ?x)` | 9／29 | 29／0／0 |
| DL-01 | ADD-PRE#131 | ADD-PRE 多加前提 | disembark-truck | :precondition[6] | 新增 → `(at ?truck ?driver)` | 2／18 | 18／0／0 |
| DL-02 | ADD-PRE#128 | ADD-PRE 多加前提 | disembark-truck | :precondition[6] | 新增 → `(driver ?loc)` | 2／18 | 18／0／0 |
| DL-03 | ADD-PRE#129 | ADD-PRE 多加前提 | disembark-truck | :precondition[6] | 新增 → `(at ?driver ?truck)` | 2／18 | 18／0／0 |
| DL-04 | ADD-PRE#151 | ADD-PRE 多加前提 | disembark-truck | :precondition[6] | 新增 → `(path ?driver ?truck)` | 2／18 | 18／0／0 |
| DL-05 | ADD-PRE#135 | ADD-PRE 多加前提 | disembark-truck | :precondition[6] | 新增 → `(in ?driver ?loc)` | 2／18 | 18／0／0 |
| DL-06 | ADD-PRE#148 | ADD-PRE 多加前提 | disembark-truck | :precondition[6] | 新增 → `(link ?truck ?loc)` | 2／18 | 18／0／0 |
| DL-07 | DEL-ADD#5 | DEL-ADD 刪新增效果 | disembark-truck | :effect[3] | `(empty ?truck)` → 刪除 | 5／15 | 0／15／0 |
| DL-08 | DEL-ADD#4 | DEL-ADD 刪新增效果 | disembark-truck | :effect[2] | `(at ?driver ?loc)` → 刪除 | 2／18 | 0／15／3 |
| DL-09 | ADD-DEL#288 | ADD-DEL 多加刪除效果 | walk | :effect[3] | 新增 → `(not (path ?loc-to ?loc-from))` | 16／4 | 0／4／0 |
| DL-10 | ADD-DEL#225 | ADD-DEL 多加刪除效果 | drive-truck | :effect[3] | 新增 → `(not (link ?loc-from ?loc-to))` | 4／16 | 0／16／0 |
| DL-11 | ADD-DEL#143 | ADD-DEL 多加刪除效果 | disembark-truck | :effect[4] | 新增 → `(not (at ?truck ?loc))` | 3／17 | 0／15／2 |
| DL-12 | ADD-DEL#42 | ADD-DEL 多加刪除效果 | load-truck | :effect[3] | 新增 → `(not (empty ?truck))` | 10／10 | 0／10／0 |
| DL-13 | ADD-DEL#44 | ADD-DEL 多加刪除效果 | unload-truck | :effect[3] | 新增 → `(not (obj ?obj))` | 18／2 | 0／2／0 |
| DL-14 | ADD-DEL#286 | ADD-DEL 多加刪除效果 | walk | :effect[3] | 新增 → `(not (path ?loc-from ?loc-to))` | 11／9 | 0／9／0 |
| DL-15 | REP-PARAM#109 | REP-PARAM 換參數 | disembark-truck | :effect[3] | `(empty ?truck)` → `(empty ?driver)` | 5／15 | 0／15／0 |
| DL-16 | REP-PARAM#95 | REP-PARAM 換參數 | disembark-truck | :precondition[5] | `(driving ?driver ?truck)` → `(driving ?truck ?truck)` | 2／18 | 18／0／0 |
| DL-17 | REP-PARAM#104 | REP-PARAM 換參數 | disembark-truck | :effect[2] | `(at ?driver ?loc)` → `(at ?loc ?driver)` | 2／18 | 0／15／3 |
| DL-18 | REP-PARAM#86 | REP-PARAM 換參數 | disembark-truck | :precondition[2] | `(truck ?truck)` → `(truck ?loc)` | 2／18 | 18／0／0 |
| DL-19 | REP-PARAM#108 | REP-PARAM 換參數 | disembark-truck | :effect[2] | `(at ?driver ?loc)` → `(at ?driver ?truck)` | 2／18 | 0／15／3 |
| DL-20 | REP-PARAM#84 | REP-PARAM 換參數 | disembark-truck | :precondition[1] | `(driver ?driver)` → `(driver ?loc)` | 2／18 | 18／0／0 |
| DL-21 | NEG#25 | NEG 條件改成否定 | disembark-truck | :precondition[2] | `(truck ?truck)` → `(not (truck ?truck))` | 2／18 | 18／0／0 |
| DL-22 | NEG#26 | NEG 條件改成否定 | disembark-truck | :precondition[3] | `(location ?loc)` → `(not (location ?loc))` | 2／18 | 18／0／0 |
| DL-23 | NEG#31 | NEG 條件改成否定 | disembark-truck | :effect[3] | `(empty ?truck)` → `(not (empty ?truck))` | 5／15 | 0／15／0 |
| DL-24 | NEG#28 | NEG 條件改成否定 | disembark-truck | :precondition[5] | `(driving ?driver ?truck)` → `(not (driving ?driver ?truck))` | 2／18 | 18／0／0 |
| DL-25 | NEG#27 | NEG 條件改成否定 | disembark-truck | :precondition[4] | `(at ?truck ?loc)` → `(not (at ?truck ?loc))` | 2／18 | 18／0／0 |
| DL-26 | REP-PRED#105 | REP-PRED 換 predicate | disembark-truck | :precondition[4] | `(at ?truck ?loc)` → `(in ?truck ?loc)` | 2／18 | 18／0／0 |
| DL-27 | REP-PRED#120 | REP-PRED 換 predicate | disembark-truck | :effect[2] | `(at ?driver ?loc)` → `(path ?driver ?loc)` | 2／18 | 0／15／3 |
| DL-28 | REP-PRED#121 | REP-PRED 換 predicate | disembark-truck | :effect[3] | `(empty ?truck)` → `(obj ?truck)` | 5／15 | 0／15／0 |
| DL-29 | REP-PRED#97 | REP-PRED 換 predicate | disembark-truck | :precondition[2] | `(truck ?truck)` → `(obj ?truck)` | 2／18 | 18／0／0 |
| DL-30 | REP-PRED#111 | REP-PRED 換 predicate | disembark-truck | :precondition[5] | `(driving ?driver ?truck)` → `(link ?driver ?truck)` | 2／18 | 18／0／0 |
| FC-01 | ADD-PRE#1148 | ADD-PRE 多加前提 | colfromfreecell | :precondition[6] | 新增 → `(successor ?ncells ?newcard)` | 35／38 | 38／0／0 |
| FC-02 | ADD-PRE#534 | ADD-PRE 多加前提 | sendtohome | :precondition[9] | 新增 → `(value ?oldcard ?vcard)` | 2／71 | 71／0／0 |
| FC-03 | ADD-PRE#1255 | ADD-PRE 多加前提 | newcolfromfreecell | :precondition[6] | 新增 → `(value ?ncells ?cells)` | 70／3 | 3／0／0 |
| FC-04 | ADD-PRE#50 | ADD-PRE 多加前提 | move-b | :precondition[7] | 新增 → `(on ?newcard ?ncols)` | 35／38 | 38／0／0 |
| FC-05 | ADD-PRE#882 | ADD-PRE 多加前提 | homefromfreecell | :precondition[10] | 新增 → `(cellspace ?card)` | 5／68 | 68／0／0 |
| FC-06 | DEL-ADD#12 | DEL-ADD 刪新增效果 | sendtonewcol | :effect[2] | `(clear ?oldcard)` → 刪除 | 25／48 | 0／48／0 |
| FC-07 | DEL-ADD#18 | DEL-ADD 刪新增效果 | homefromfreecell | :effect[1] | `(home ?card)` → 刪除 | 5／68 | 0／62／6 |
| FC-08 | DEL-ADD#1 | DEL-ADD 刪新增效果 | move | :effect[1] | `(on ?card ?newcard)` → 刪除 | 20／53 | 0／53／0 |
| FC-09 | DEL-ADD#7 | DEL-ADD 刪新增效果 | sendtofree | :effect[3] | `(cellspace ?ncells)` → 刪除 | 5／68 | 0／68／0 |
| FC-10 | DEL-ADD#22 | DEL-ADD 刪新增效果 | colfromfreecell | :effect[3] | `(on ?card ?newcard)` → 刪除 | 35／38 | 0／38／0 |
| FC-11 | ADD-DEL#179 | ADD-DEL 多加刪除效果 | sendtofree | :effect[7] | 新增 → `(not (value ?card ?cells))` | 54／19 | 0／19／0 |
| FC-12 | ADD-DEL#1108 | ADD-DEL 多加刪除效果 | colfromfreecell | :effect[7] | 新增 → `(not (canstack ?card ?newcard))` | 61／12 | 0／12／0 |
| FC-13 | ADD-DEL#454 | ADD-DEL 多加刪除效果 | sendtohome | :effect[6] | 新增 → `(not (colspace ?vhomecard))` | 13／60 | 0／60／0 |
| FC-14 | ADD-DEL#76 | ADD-DEL 多加刪除效果 | move-b | :effect[6] | 新增 → `(not (canstack ?card ?newcard))` | 63／10 | 0／10／0 |
| FC-15 | ADD-DEL#8 | ADD-DEL 多加刪除效果 | move | :effect[5] | 新增 → `(not (clear ?card))` | 20／53 | 0／53／0 |
| FC-16 | REP-PARAM#199 | REP-PARAM 換參數 | sendtonewcol | :effect[1] | `(bottomcol ?card)` → `(bottomcol ?cols)` | 25／48 | 0／48／0 |
| FC-17 | REP-PARAM#645 | REP-PARAM 換參數 | newcolfromfreecell | :precondition[4] | `(successor ?cols ?ncols)` → `(successor ?ncols ?cols)` | 70／3 | 3／0／0 |
| FC-18 | REP-PARAM#594 | REP-PARAM 換參數 | colfromfreecell | :precondition[3] | `(canstack ?card ?newcard)` → `(canstack ?newcard ?card)` | 35／38 | 38／0／0 |
| FC-19 | REP-PARAM#92 | REP-PARAM 換參數 | sendtofree | :precondition[4] | `(successor ?cells ?ncells)` → `(successor ?cells ?oldcard)` | 5／68 | 68／0／0 |
| FC-20 | REP-PARAM#472 | REP-PARAM 換參數 | homefromfreecell | :precondition[2] | `(home ?homecard)` → `(home ?cells)` | 5／68 | 68／0／0 |
| FC-21 | NEG#24 | NEG 條件改成否定 | sendtofree | :effect[1] | `(incell ?card)` → `(not (incell ?card))` | 5／68 | 0／68／0 |
| FC-22 | NEG#48 | NEG 條件改成否定 | sendtonewcol | :effect[2] | `(clear ?oldcard)` → `(not (clear ?oldcard))` | 25／48 | 0／48／0 |
| FC-23 | NEG#84 | NEG 條件改成否定 | homefromfreecell | :precondition[4] | `(suit ?homecard ?suit)` → `(not (suit ?homecard ?suit))` | 5／68 | 68／0／0 |
| FC-24 | NEG#102 | NEG 條件改成否定 | colfromfreecell | :effect[3] | `(on ?card ?newcard)` → `(not (on ?card ?newcard))` | 35／38 | 0／38／0 |
| FC-25 | NEG#112 | NEG 條件改成否定 | newcolfromfreecell | :effect[2] | `(clear ?card)` → `(not (clear ?card))` | 70／3 | 0／3／0 |
| FC-26 | REP-PRED#45 | REP-PRED 換 predicate | move-b | :precondition[2] | `(bottomcol ?card)` → `(colspace ?card)` | 35／38 | 38／0／0 |
| FC-27 | REP-PRED#370 | REP-PRED 換 predicate | sendtohome-b | :effect[6] | `(not (colspace ?cols))` → `(not (cellspace ?cols))` | 14／59 | 0／59／0 |
| FC-28 | REP-PRED#102 | REP-PRED 換 predicate | sendtofree | :precondition[3] | `(cellspace ?cells)` → `(bottomcol ?cells)` | 5／68 | 68／0／0 |
| FC-29 | REP-PRED#516 | REP-PRED 換 predicate | newcolfromfreecell | :effect[1] | `(bottomcol ?card)` → `(home ?card)` | 70／3 | 0／3／0 |
| FC-30 | REP-PRED#208 | REP-PRED 換 predicate | sendtonewcol | :precondition[2] | `(colspace ?cols)` → `(bottomcol ?cols)` | 25／48 | 48／0／0 |
| TB-01 | ADD-PRE#322 | ADD-PRE 多加前提 | gripper-right | :precondition[9] | 新增 → `(base-obstacle ?cgxabs ?basey)` | 3／5 | 5／0／0 |
| TB-02 | ADD-PRE#400 | ADD-PRE 多加前提 | gripper-down | :precondition[9] | 新增 → `(sum-y ?cgyabs ?cgyrel ?basey)` | 4／4 | 4／0／0 |
| TB-03 | ADD-PRE#17 | ADD-PRE 多加前提 | base-right | :precondition[6] | 新增 → `(gripper-empty ?r)` | 3／5 | 5／0／0 |
| TB-04 | ADD-PRE#380 | ADD-PRE 多加前提 | gripper-up | :precondition[9] | 新增 → `(gripper-empty ?r)` | 3／5 | 5／0／0 |
| TB-05 | ADD-PRE#763 | ADD-PRE 多加前提 | put-left | :precondition[10] | 新增 → `(object-pos ?o ?ox ?basey)` | 3／5 | 5／0／0 |
| TB-06 | DEL-ADD#6 | DEL-ADD 刪新增效果 | base-up | :effect[2] | `(base-pos ?r ?x ?dy)` → 刪除 | 3／5 | 0／5／0 |
| TB-07 | DEL-ADD#42 | DEL-ADD 刪新增效果 | get-up | :effect[4] | `(holding ?r ?o)` → 刪除 | 6／2 | 0／2／0 |
| TB-08 | DEL-ADD#54 | DEL-ADD 刪新增效果 | put-down | :effect[2] | `(object-pos ?o ?gxabs ?oy)` → 刪除 | 3／5 | 0／5／0 |
| TB-09 | DEL-ADD#40 | DEL-ADD 刪新增效果 | get-left | :effect[4] | `(holding ?r ?o)` → 刪除 | 5／3 | 0／3／0 |
| TB-10 | DEL-ADD#50 | DEL-ADD 刪新增效果 | put-right | :effect[4] | `(gripper-empty ?r)` → 刪除 | 4／4 | 0／4／0 |
| TB-11 | ADD-DEL#706 | ADD-DEL 多加刪除效果 | get-down | :effect[5] | 新增 → `(not (object-goal ?o ?gxabs ?gyabs))` | 5／3 | 0／3／0 |
| TB-12 | ADD-DEL#840 | ADD-DEL 多加刪除效果 | put-right | :effect[5] | 新增 → `(not (leftof ?basex ?gxabs))` | 6／2 | 0／2／0 |
| TB-13 | ADD-DEL#955 | ADD-DEL 多加刪除效果 | put-down | :effect[5] | 新增 → `(not (above ?basey ?oy))` | 5／3 | 0／3／0 |
| TB-14 | ADD-DEL#322 | ADD-DEL 多加刪除效果 | gripper-right | :effect[5] | 新增 → `(not (sum-x ?dgxabs ?dgxrel ?basex))` | 3／5 | 0／5／0 |
| TB-15 | ADD-DEL#580 | ADD-DEL 多加刪除效果 | get-right | :effect[5] | 新增 → `(not (sum-x ?basex ?gxrel ?gxabs))` | 3／5 | 0／5／0 |
| TB-16 | REP-PARAM#478 | REP-PARAM 換參數 | get-right | :precondition[9] | `(object-pos ?o ?ox ?gyabs)` → `(object-pos ?o ?basex ?gyabs)` | 3／5 | 5／0／0 |
| TB-17 | REP-PARAM#21 | REP-PARAM 換參數 | base-up | :precondition[3] | `(above ?dy ?cy)` → `(above ?dy ?dy)` | 3／5 | 5／0／0 |
| TB-18 | REP-PARAM#598 | REP-PARAM 換參數 | put-right | :effect[2] | `(object-pos ?o ?ox ?gyabs)` → `(object-pos ?o ?gxabs ?gyabs)` | 3／5 | 0／5／0 |
| TB-19 | REP-PARAM#401 | REP-PARAM 換參數 | gripper-down | :precondition[7] | `(sum-y ?basey ?dgyrel ?dgyabs)` → `(sum-y ?cgyabs ?dgyrel ?dgyabs)` | 4／4 | 4／0／0 |
| TB-20 | REP-PARAM#497 | REP-PARAM 換參數 | get-up | :precondition[5] | `(sum-y ?basey ?gyrel ?gyabs)` → `(sum-y ?basey ?gyrel ?oy)` | 6／2 | 2／0／0 |
| TB-21 | NEG#139 | NEG 條件改成否定 | gripper-up | :effect[3] | `(not (gripper-obstacle ?gxabs ?cgyabs))` → `(gripper-obstacle ?gxabs ?cgyabs)` | 2／6 | 0／6／0 |
| TB-22 | NEG#242 | NEG 條件改成否定 | get-down | :effect[2] | `(not (gripper-obstacle ?gxabs ?oy))` → `(gripper-obstacle ?gxabs ?oy)` | 2／6 | 0／6／0 |
| TB-23 | NEG#31 | NEG 條件改成否定 | base-up | :precondition[5] | `(not (base-obstacle ?x ?dy))` → `(base-obstacle ?x ?dy)` | 3／5 | 5／0／0 |
| TB-24 | NEG#263 | NEG 條件改成否定 | put-left | :precondition[8] | `(not (gripper-obstacle ?ox ?gyabs))` → `(gripper-obstacle ?ox ?gyabs)` | 3／5 | 5／0／0 |
| TB-25 | NEG#279 | NEG 條件改成否定 | put-right | :effect[2] | `(object-pos ?o ?ox ?gyabs)` → `(not (object-pos ?o ?ox ?gyabs))` | 3／5 | 0／5／0 |
| TB-26 | REP-PRED#193 | REP-PRED 換 predicate | get-down | :effect[2] | `(not (gripper-obstacle ?gxabs ?oy))` → `(not (base-obstacle ?gxabs ?oy))` | 2／6 | 0／6／0 |
| TB-27 | REP-PRED#107 | REP-PRED 換 predicate | gripper-right | :precondition[1] | `(parked ?r)` → `(gripper-empty ?r)` | 2／6 | 6／0／0 |
| TB-28 | REP-PRED#18 | REP-PRED 換 predicate | base-left | :effect[3] | `(not (base-obstacle ?cx ?y))` → `(not (gripper-obstacle ?cx ?y))` | 4／4 | 0／4／0 |
| TB-29 | REP-PRED#125 | REP-PRED 換 predicate | gripper-down | :precondition[8] | `(not (gripper-obstacle ?gxabs ?dgyabs))` → `(not (base-obstacle ?gxabs ?dgyabs))` | 2／6 | 6／0／0 |
| TB-30 | REP-PRED#1 | REP-PRED 換 predicate | unpark | :precondition[1] | `(parked ?r)` → `(gripper-empty ?r)` | 2／6 | 6／0／0 |
| BM-01 | ADD-PRE#67 | ADD-PRE 多加前提 | empty-shaker | :precondition[6] | 新增 → `(next ?l1 ?l)` | 2／17 | 17／0／0 |
| BM-02 | ADD-PRE#29 | ADD-PRE 多加前提 | pour-shot-to-clean-shaker | :precondition[7] | 新增 → `(ontable ?d)` | 2／17 | 17／0／0 |
| BM-03 | ADD-PRE#44 | ADD-PRE 多加前提 | pour-shot-to-used-shaker | :precondition[6] | 新增 → `(ontable ?d)` | 3／16 | 16／0／0 |
| BM-04 | ADD-PRE#18 | ADD-PRE 多加前提 | empty-shot | :precondition[3] | 新增 → `(ontable ?p)` | 9／10 | 10／0／0 |
| BM-05 | ADD-PRE#16 | ADD-PRE 多加前提 | refill-shot | :precondition[6] | 新增 → `(contains ?s ?i)` | 2／17 | 17／0／0 |
| BM-06 | ADD-PRE#21 | ADD-PRE 多加前提 | empty-shot | :precondition[3] | 新增 → `(clean ?p)` | 9／10 | 10／0／0 |
| BM-07 | ADD-PRE#15 | ADD-PRE 多加前提 | refill-shot | :precondition[6] | 新增 → `(handempty ?h1)` | 2／17 | 17／0／0 |
| BM-08 | DEL-ADD#7 | DEL-ADD 刪新增效果 | empty-shot | :effect[2] | `(empty ?p)` → 刪除 | 9／10 | 0／10／0 |
| BM-09 | DEL-ADD#6 | DEL-ADD 刪新增效果 | refill-shot | :effect[2] | `(contains ?s ?i)` → 刪除 | 2／17 | 0／17／0 |
| BM-10 | ADD-DEL#65 | ADD-DEL 多加刪除效果 | empty-shaker | :effect[6] | 新增 → `(not (shaker-empty-level ?s ?l))` | 2／17 | 0／17／0 |
| BM-11 | ADD-DEL#88 | ADD-DEL 多加刪除效果 | shake | :effect[6] | 新增 → `(not (cocktail-part1 ?b ?d1))` | 10／9 | 0／9／0 |
| BM-12 | ADD-DEL#23 | ADD-DEL 多加刪除效果 | empty-shot | :effect[3] | 新增 → `(not (used ?p ?b))` | 9／10 | 0／10／0 |
| BM-13 | ADD-DEL#12 | ADD-DEL 多加刪除效果 | refill-shot | :effect[3] | 新增 → `(not (holding ?h1 ?s))` | 2／17 | 0／17／0 |
| BM-14 | ADD-DEL#103 | ADD-DEL 多加刪除效果 | pour-shaker-to-shot | :effect[6] | 新增 → `(not (shaker-empty-level ?s ?l1))` | 2／17 | 0／17／0 |
| BM-15 | ADD-DEL#91 | ADD-DEL 多加刪除效果 | shake | :effect[6] | 新增 → `(not (cocktail-part2 ?b ?d2))` | 10／9 | 0／9／0 |
| BM-16 | ADD-DEL#20 | ADD-DEL 多加刪除效果 | empty-shot | :effect[3] | 新增 → `(not (holding ?h ?p))` | 9／10 | 0／10／0 |
| BM-17 | REP-PARAM#4 | REP-PARAM 換參數 | refill-shot | :precondition[2] | `(handempty ?h2)` → `(handempty ?h1)` | 2／17 | 17／0／0 |
| BM-18 | REP-PARAM#3 | REP-PARAM 換參數 | refill-shot | :precondition[1] | `(holding ?h1 ?s)` → `(holding ?h2 ?s)` | 2／17 | 17／0／0 |
| BM-19 | NEG#29 | NEG 條件改成否定 | empty-shot | :effect[2] | `(empty ?p)` → `(not (empty ?p))` | 9／10 | 0／10／0 |
| BM-20 | NEG#19 | NEG 條件改成否定 | refill-shot | :precondition[1] | `(holding ?h1 ?s)` → `(not (holding ?h1 ?s))` | 2／17 | 17／0／0 |
| BM-21 | NEG#27 | NEG 條件改成否定 | empty-shot | :precondition[2] | `(contains ?p ?b)` → `(not (contains ?p ?b))` | 9／10 | 10／0／0 |
| BM-22 | NEG#23 | NEG 條件改成否定 | refill-shot | :precondition[5] | `(used ?s ?i)` → `(not (used ?s ?i))` | 2／17 | 17／0／0 |
| BM-23 | NEG#26 | NEG 條件改成否定 | empty-shot | :precondition[1] | `(holding ?h ?p)` → `(not (holding ?h ?p))` | 9／10 | 10／0／0 |
| BM-24 | NEG#25 | NEG 條件改成否定 | refill-shot | :effect[2] | `(contains ?s ?i)` → `(not (contains ?s ?i))` | 2／17 | 0／17／0 |
| BM-25 | REP-PRED#19 | REP-PRED 換 predicate | refill-shot | :precondition[5] | `(used ?s ?i)` → `(contains ?s ?i)` | 2／17 | 17／0／0 |
| BM-26 | REP-PRED#84 | REP-PRED 換 predicate | empty-shaker | :effect[2] | `(not (shaker-level ?s ?l))` → `(not (shaker-empty-level ?s ?l))` | 2／17 | 0／17／0 |
| BM-27 | REP-PRED#62 | REP-PRED 換 predicate | pour-shot-to-used-shaker | :precondition[3] | `(unshaked ?d)` → `(ontable ?d)` | 3／16 | 16／0／0 |
| BM-28 | REP-PRED#24 | REP-PRED 換 predicate | empty-shot | :effect[1] | `(not (contains ?p ?b))` → `(not (used ?p ?b))` | 9／10 | 0／10／0 |
| BM-29 | REP-PRED#34 | REP-PRED 換 predicate | pour-shot-to-clean-shaker | :precondition[3] | `(empty ?d)` → `(ontable ?d)` | 2／17 | 17／0／0 |
| BM-30 | REP-PRED#18 | REP-PRED 換 predicate | refill-shot | :precondition[4] | `(empty ?s)` → `(clean ?s)` | 2／17 | 17／0／0 |
| TP-01 | ADD-PRE#52 | ADD-PRE 多加前提 | buy | :precondition[6] | 新增 → `(stored ?g ?l3)` | 5／25 | 25／0／0 |
| TP-02 | ADD-PRE#11 | ADD-PRE 多加前提 | load | :precondition[6] | 新增 → `(stored ?g ?l3)` | 5／25 | 25／0／0 |
| TP-03 | ADD-PRE#29 | ADD-PRE 多加前提 | unload | :precondition[6] | 新增 → `(loaded ?g ?t ?l4)` | 5／25 | 25／0／0 |
| TP-04 | ADD-PRE#43 | ADD-PRE 多加前提 | buy | :precondition[6] | 新增 → `(loaded ?g ?t ?l1)` | 5／25 | 25／0／0 |
| TP-05 | ADD-PRE#15 | ADD-PRE 多加前提 | load | :precondition[6] | 新增 → `(on-sale ?g ?m ?l3)` | 5／25 | 25／0／0 |
| TP-06 | ADD-PRE#41 | ADD-PRE 多加前提 | unload | :precondition[6] | 新增 → `(next ?l4 ?l1)` | 5／25 | 25／0／0 |
| TP-07 | ADD-PRE#60 | ADD-PRE 多加前提 | buy | :precondition[6] | 新增 → `(next ?l2 ?l3)` | 5／25 | 25／0／0 |
| TP-08 | DEL-ADD#4 | DEL-ADD 刪新增效果 | unload | :effect[1] | `(loaded ?g ?t ?l1)` → 刪除 | 8／22 | 0／22／0 |
| TP-09 | DEL-ADD#3 | DEL-ADD 刪新增效果 | load | :effect[3] | `(ready-to-load ?g ?m ?l1)` → 刪除 | 5／25 | 0／25／0 |
| TP-10 | DEL-ADD#6 | DEL-ADD 刪新增效果 | buy | :effect[1] | `(on-sale ?g ?m ?l1)` → 刪除 | 5／25 | 0／25／0 |
| TP-11 | ADD-DEL#39 | ADD-DEL 多加刪除效果 | unload | :effect[5] | 新增 → `(not (next ?l3 ?l2))` | 10／20 | 0／20／0 |
| TP-12 | ADD-DEL#52 | ADD-DEL 多加刪除效果 | buy | :effect[5] | 新增 → `(not (stored ?g ?l2))` | 5／25 | 0／25／0 |
| TP-13 | ADD-DEL#1 | ADD-DEL 多加刪除效果 | drive | :effect[3] | 新增 → `(not (connected ?from ?to))` | 5／25 | 0／25／0 |
| TP-14 | ADD-DEL#12 | ADD-DEL 多加刪除效果 | load | :effect[5] | 新增 → `(not (on-sale ?g ?m ?l2))` | 5／25 | 0／25／0 |
| TP-15 | ADD-DEL#42 | ADD-DEL 多加刪除效果 | unload | :effect[5] | 新增 → `(not (next ?l4 ?l2))` | 6／24 | 0／24／0 |
| TP-16 | ADD-DEL#59 | ADD-DEL 多加刪除效果 | buy | :effect[5] | 新增 → `(not (next ?l1 ?l4))` | 28／2 | 0／2／0 |
| TP-17 | ADD-DEL#8 | ADD-DEL 多加刪除效果 | load | :effect[5] | 新增 → `(not (stored ?g ?l2))` | 5／25 | 0／25／0 |
| TP-18 | REP-PARAM#74 | REP-PARAM 換參數 | buy | :precondition[3] | `(ready-to-load ?g ?m ?l3)` → `(ready-to-load ?g ?m ?l1)` | 5／25 | 25／0／0 |
| TP-19 | REP-PARAM#35 | REP-PARAM 換參數 | load | :effect[3] | `(ready-to-load ?g ?m ?l1)` → `(ready-to-load ?g ?m ?l4)` | 5／25 | 0／25／0 |
| TP-20 | REP-PARAM#66 | REP-PARAM 換參數 | unload | :effect[3] | `(stored ?g ?l4)` → `(stored ?g ?l2)` | 5／25 | 0／20／5 |
| TP-21 | REP-PARAM#80 | REP-PARAM 換參數 | buy | :precondition[4] | `(next ?l2 ?l1)` → `(next ?l4 ?l1)` | 5／25 | 25／0／0 |
| TP-22 | REP-PARAM#61 | REP-PARAM 換參數 | unload | :effect[1] | `(loaded ?g ?t ?l1)` → `(loaded ?g ?t ?l4)` | 8／22 | 0／22／0 |
| TP-23 | REP-PARAM#82 | REP-PARAM 換參數 | buy | :precondition[4] | `(next ?l2 ?l1)` → `(next ?l2 ?l3)` | 5／25 | 25／0／0 |
| TP-24 | REP-PARAM#60 | REP-PARAM 換參數 | unload | :effect[1] | `(loaded ?g ?t ?l1)` → `(loaded ?g ?t ?l3)` | 14／16 | 0／16／0 |
| TP-25 | NEG#28 | NEG 條件改成否定 | buy | :effect[1] | `(on-sale ?g ?m ?l1)` → `(not (on-sale ?g ?m ?l1))` | 5／25 | 0／25／0 |
| TP-26 | NEG#12 | NEG 條件改成否定 | load | :effect[3] | `(ready-to-load ?g ?m ?l1)` → `(not (ready-to-load ?g ?m ?l1))` | 5／25 | 0／25／0 |
| TP-27 | NEG#19 | NEG 條件改成否定 | unload | :effect[1] | `(loaded ?g ?t ?l1)` → `(not (loaded ?g ?t ?l1))` | 8／22 | 0／22／0 |
| TP-28 | REP-PRED#2 | REP-PRED 換 predicate | load | :effect[3] | `(ready-to-load ?g ?m ?l1)` → `(on-sale ?g ?m ?l1)` | 5／25 | 0／25／0 |
| TP-29 | REP-PRED#6 | REP-PRED 換 predicate | buy | :effect[1] | `(on-sale ?g ?m ?l1)` → `(ready-to-load ?g ?m ?l1)` | 5／25 | 0／25／0 |
| TP-30 | REP-PRED#3 | REP-PRED 換 predicate | load | :effect[4] | `(not (ready-to-load ?g ?m ?l2))` → `(not (on-sale ?g ?m ?l2))` | 5／25 | 0／25／0 |
| MC-01 | ADD-PRE#39 | ADD-PRE 多加前提 | down | :precondition[5] | 新增 → `(passenger ?f2)` | 2／148 | 148／0／0 |
| MC-02 | ADD-PRE#37 | ADD-PRE 多加前提 | down | :precondition[5] | 新增 → `(origin ?f2 ?f1)` | 2／148 | 148／0／0 |
| MC-03 | ADD-PRE#38 | ADD-PRE 多加前提 | down | :precondition[5] | 新增 → `(passenger ?f1)` | 2／148 | 148／0／0 |
| MC-04 | ADD-PRE#44 | ADD-PRE 多加前提 | down | :precondition[5] | 新增 → `(boarded ?f2)` | 2／148 | 148／0／0 |
| MC-05 | ADD-PRE#42 | ADD-PRE 多加前提 | down | :precondition[5] | 新增 → `(above ?f1 ?f2)` | 2／148 | 148／0／0 |
| MC-06 | ADD-PRE#36 | ADD-PRE 多加前提 | down | :precondition[5] | 新增 → `(origin ?f1 ?f2)` | 2／148 | 148／0／0 |
| MC-07 | ADD-PRE#47 | ADD-PRE 多加前提 | down | :precondition[5] | 新增 → `(lift-at ?f2)` | 2／148 | 148／0／0 |
| MC-08 | DEL-ADD#4 | DEL-ADD 刪新增效果 | down | :effect[1] | `(lift-at ?f2)` → 刪除 | 2／148 | 0／148／0 |
| MC-09 | ADD-DEL#18 | ADD-DEL 多加刪除效果 | depart | :effect[3] | 新增 → `(not (floor ?f))` | 5／145 | 0／145／0 |
| MC-10 | ADD-DEL#53 | ADD-DEL 多加刪除效果 | down | :effect[3] | 新增 → `(not (above ?f2 ?f1))` | 90／60 | 0／60／0 |
| MC-11 | ADD-DEL#32 | ADD-DEL 多加刪除效果 | up | :effect[3] | 新增 → `(not (floor ?f1))` | 2／148 | 0／148／0 |
| MC-12 | ADD-DEL#28 | ADD-DEL 多加刪除效果 | depart | :effect[3] | 新增 → `(not (lift-at ?f))` | 5／145 | 0／145／0 |
| MC-13 | ADD-DEL#47 | ADD-DEL 多加刪除效果 | down | :effect[3] | 新增 → `(not (floor ?f2))` | 2／148 | 0／148／0 |
| MC-14 | ADD-DEL#38 | ADD-DEL 多加刪除效果 | up | :effect[3] | 新增 → `(not (above ?f1 ?f2))` | 2／148 | 0／148／0 |
| MC-15 | ADD-DEL#46 | ADD-DEL 多加刪除效果 | down | :effect[3] | 新增 → `(not (floor ?f1))` | 55／95 | 0／95／0 |
| MC-16 | REP-PARAM#29 | REP-PARAM 換參數 | down | :precondition[4] | `(above ?f2 ?f1)` → `(above ?f1 ?f1)` | 2／148 | 148／0／0 |
| MC-17 | REP-PARAM#28 | REP-PARAM 換參數 | down | :precondition[4] | `(above ?f2 ?f1)` → `(above ?f1 ?f2)` | 2／148 | 148／0／0 |
| MC-18 | REP-PARAM#27 | REP-PARAM 換參數 | down | :precondition[3] | `(lift-at ?f1)` → `(lift-at ?f2)` | 2／148 | 148／0／0 |
| MC-19 | REP-PARAM#30 | REP-PARAM 換參數 | down | :precondition[4] | `(above ?f2 ?f1)` → `(above ?f2 ?f2)` | 2／148 | 148／0／0 |
| MC-20 | NEG#23 | NEG 條件改成否定 | down | :effect[1] | `(lift-at ?f2)` → `(not (lift-at ?f2))` | 2／148 | 0／148／0 |
| MC-21 | NEG#19 | NEG 條件改成否定 | down | :precondition[1] | `(floor ?f1)` → `(not (floor ?f1))` | 2／148 | 148／0／0 |
| MC-22 | NEG#21 | NEG 條件改成否定 | down | :precondition[3] | `(lift-at ?f1)` → `(not (lift-at ?f1))` | 2／148 | 148／0／0 |
| MC-23 | NEG#22 | NEG 條件改成否定 | down | :precondition[4] | `(above ?f2 ?f1)` → `(not (above ?f2 ?f1))` | 2／148 | 148／0／0 |
| MC-24 | NEG#20 | NEG 條件改成否定 | down | :precondition[2] | `(floor ?f2)` → `(not (floor ?f2))` | 2／148 | 148／0／0 |
| MC-25 | REP-PRED#63 | REP-PRED 換 predicate | up | :effect[2] | `(not (lift-at ?f1))` → `(not (floor ?f1))` | 2／148 | 0／148／0 |
| MC-26 | REP-PRED#81 | REP-PRED 換 predicate | down | :effect[1] | `(lift-at ?f2)` → `(floor ?f2)` | 2／148 | 0／148／0 |
| MC-27 | REP-PRED#68 | REP-PRED 換 predicate | down | :precondition[1] | `(floor ?f1)` → `(boarded ?f1)` | 2／148 | 148／0／0 |
| MC-28 | REP-PRED#72 | REP-PRED 換 predicate | down | :precondition[2] | `(floor ?f2)` → `(boarded ?f2)` | 2／148 | 148／0／0 |
| MC-29 | REP-PRED#67 | REP-PRED 換 predicate | down | :precondition[1] | `(floor ?f1)` → `(passenger ?f1)` | 2／148 | 148／0／0 |
| MC-30 | REP-PRED#78 | REP-PRED 換 predicate | down | :precondition[3] | `(lift-at ?f1)` → `(served ?f1)` | 2／148 | 148／0／0 |
| HK-01 | ADD-PRE#7 | ADD-PRE 多加前提 | walk | :precondition[5] | 新增 → `(ontrail ?from ?to)` | 2／9 | 9／0／0 |
| HK-02 | ADD-PRE#12 | ADD-PRE 多加前提 | climb | :precondition[5] | 新增 → `(isgoal ?from)` | 7／4 | 4／0／0 |
| HK-03 | ADD-PRE#10 | ADD-PRE 多加前提 | climb | :precondition[5] | 新增 → `(iswater ?to)` | 7／4 | 4／0／0 |
| HK-04 | ADD-PRE#16 | ADD-PRE 多加前提 | climb | :precondition[5] | 新增 → `(ontrail ?to ?from)` | 7／4 | 4／0／0 |
| HK-05 | ADD-PRE#11 | ADD-PRE 多加前提 | climb | :precondition[5] | 新增 → `(ishill ?from)` | 7／4 | 4／0／0 |
| HK-06 | ADD-PRE#13 | ADD-PRE 多加前提 | climb | :precondition[5] | 新增 → `(isgoal ?to)` | 7／4 | 4／0／0 |
| HK-07 | ADD-PRE#9 | ADD-PRE 多加前提 | climb | :precondition[5] | 新增 → `(at ?to)` | 7／4 | 4／0／0 |
| HK-08 | DEL-ADD#2 | DEL-ADD 刪新增效果 | climb | :effect[1] | `(at ?to)` → 刪除 | 7／4 | 0／4／0 |
| HK-09 | REP-PARAM#1 | REP-PARAM 換參數 | walk | :precondition[1] | `(not (ishill ?to))` → `(not (ishill ?from))` | 7／4 | 4／0／0 |
| HK-10 | REP-PARAM#9 | REP-PARAM 換參數 | climb | :precondition[1] | `(ishill ?to)` → `(ishill ?from)` | 7／4 | 4／0／0 |
| HK-11 | REP-PARAM#12 | REP-PARAM 換參數 | climb | :precondition[3] | `(adjacent ?from ?to)` → `(adjacent ?to ?to)` | 7／4 | 4／0／0 |
| HK-12 | REP-PARAM#13 | REP-PARAM 換參數 | climb | :precondition[3] | `(adjacent ?from ?to)` → `(adjacent ?from ?from)` | 7／4 | 4／0／0 |
| HK-13 | REP-PARAM#10 | REP-PARAM 換參數 | climb | :precondition[2] | `(at ?from)` → `(at ?to)` | 7／4 | 4／0／0 |
| HK-14 | NEG#9 | NEG 條件改成否定 | climb | :precondition[3] | `(adjacent ?from ?to)` → `(not (adjacent ?from ?to))` | 7／4 | 4／0／0 |
| HK-15 | NEG#11 | NEG 條件改成否定 | climb | :effect[1] | `(at ?to)` → `(not (at ?to))` | 7／4 | 0／4／0 |
| HK-16 | NEG#7 | NEG 條件改成否定 | climb | :precondition[1] | `(ishill ?to)` → `(not (ishill ?to))` | 7／4 | 4／0／0 |
| HK-17 | NEG#8 | NEG 條件改成否定 | climb | :precondition[2] | `(at ?from)` → `(not (at ?from))` | 7／4 | 4／0／0 |
| HK-18 | NEG#10 | NEG 條件改成否定 | climb | :precondition[4] | `(not (iswater ?from))` → `(iswater ?from)` | 7／4 | 4／0／0 |
| HK-19 | REP-PRED#27 | REP-PRED 換 predicate | climb | :effect[1] | `(at ?to)` → `(iswater ?to)` | 7／4 | 0／4／0 |
| HK-20 | REP-PRED#9 | REP-PRED 換 predicate | walk | :precondition[4] | `(not (iswater ?from))` → `(not (ishill ?from))` | 7／4 | 4／0／0 |
| HK-21 | REP-PRED#17 | REP-PRED 換 predicate | climb | :precondition[1] | `(ishill ?to)` → `(at ?to)` | 7／4 | 4／0／0 |
| HK-22 | REP-PRED#7 | REP-PRED 換 predicate | walk | :precondition[3] | `(adjacent ?from ?to)` → `(ontrail ?from ?to)` | 2／9 | 9／0／0 |
| HK-23 | REP-PRED#28 | REP-PRED 換 predicate | climb | :effect[1] | `(at ?to)` → `(ishill ?to)` | 7／4 | 0／4／0 |
| HK-24 | REP-PRED#19 | REP-PRED 換 predicate | climb | :precondition[1] | `(ishill ?to)` → `(isgoal ?to)` | 7／4 | 4／0／0 |
| HK-25 | REP-PRED#21 | REP-PRED 換 predicate | climb | :precondition[2] | `(at ?from)` → `(ishill ?from)` | 7／4 | 4／0／0 |
| HK-26 | REP-PRED#29 | REP-PRED 換 predicate | climb | :effect[1] | `(at ?to)` → `(isgoal ?to)` | 7／4 | 0／4／0 |
| HK-27 | REP-PRED#22 | REP-PRED 換 predicate | climb | :precondition[2] | `(at ?from)` → `(isgoal ?from)` | 7／4 | 4／0／0 |
| HK-28 | REP-PRED#18 | REP-PRED 換 predicate | climb | :precondition[1] | `(ishill ?to)` → `(iswater ?to)` | 7／4 | 4／0／0 |
