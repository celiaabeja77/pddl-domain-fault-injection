# 自動錯誤注入（反例）：選中案例總表

反例＝在錯誤 Domain 上成功、在正確 Domain 上失敗的計畫。每個案例 2 條反例，取自不同的官方題目。

| 案例 | 變異體編號 | 錯誤種類 | 方向 | 原條件 → 新條件 | 反例怎麼來的 | 在正確 Domain 上怎麼失敗 |
|---|---|---|---|---|---|---|
| BM-N01 | DEL-PRE#3 | DEL-PRE 刪前提 | 變寬鬆 | leave :precondition[1] (holding ?h ?c) → 刪除 | 直接規劃 | N1 第 3 步 leave 前提不成立；N2 第 3 步 leave 前提不成立 |
| BM-N02 | DEL-PRE#5 | DEL-PRE 刪前提 | 變寬鬆 | fill-shot :precondition[2] (handempty ?h2) → 刪除 | 直接規劃 | N1 第 3 步 fill-shot 前提不成立；N2 第 3 步 fill-shot 前提不成立 |
| BM-N03 | DEL-PRE#42 | DEL-PRE 刪前提 | 變寬鬆 | shake :precondition[4] (contains ?s ?d2) → 刪除 | 直接規劃 | N1 第 19 步 shake 前提不成立；N2 第 19 步 shake 前提不成立 |
| BM-N04 | DEL-PRE#23 | DEL-PRE 刪前提 | 變寬鬆 | pour-shot-to-clean-shaker :precondition[4] (clean ?d) → 刪除 | 直接規劃 | N1 第 23 步 pour-shot-to-clean-shaker 前提不成立；N2 第 23 步 pour-shot-to-clean-shaker 前提不成立 |
| BM-N05 | DEL-PRE#18 | DEL-PRE 刪前提 | 變寬鬆 | clean-shot :precondition[3] (empty ?s) → 刪除 | 直接規劃 | N1 第 15 步 clean-shot 前提不成立；N2 第 15 步 clean-shot 前提不成立 |
| BM-N06 | ADD-ADD#73 | ADD-ADD 多加新增效果 | 變寬鬆 | clean-shaker :effect[2] 新增 → (handempty ?h1) | 直接規劃 | N1 第 19 步 grasp 前提不成立；N2 第 21 步 clean-shot 前提不成立 |
| BM-N07 | ADD-ADD#57 | ADD-ADD 多加新增效果 | 變寬鬆 | pour-shot-to-used-shaker :effect[6] 新增 → (next ?l1 ?l) | 直接規劃 | N1 第 20 步 pour-shot-to-used-shaker 前提不成立；N2 第 20 步 pour-shot-to-used-shaker 前提不成立 |
| BM-N08 | ADD-ADD#63 | ADD-ADD 多加新增效果 | 變寬鬆 | empty-shaker :effect[6] 新增 → (clean ?s) | 直接規劃 | N1 第 23 步 pour-shot-to-clean-shaker 前提不成立；N2 第 23 步 pour-shot-to-clean-shaker 前提不成立 |
| BM-N09 | ADD-ADD#7 | ADD-ADD 多加新增效果 | 變寬鬆 | fill-shot :effect[5] 新增 → (holding ?h2 ?s) | 直接規劃 | N1 第 6 步 leave 前提不成立；N2 第 6 步 leave 前提不成立 |
| BM-N10 | ADD-ADD#99 | ADD-ADD 多加新增效果 | 變寬鬆 | pour-shaker-to-shot :effect[6] 新增 → (clean ?s) | 直接規劃 | N1 第 23 步 pour-shot-to-clean-shaker 前提不成立；N2 第 23 步 pour-shot-to-clean-shaker 前提不成立 |
| BM-N11 | DEL-DEL#12 | DEL-DEL 刪刪除效果 | 變寬鬆 | pour-shot-to-clean-shaker :effect[7] (not (shaker-level ?d ?l)) → 刪除 | 直接規劃 | N1 第 11 步 pour-shot-to-used-shaker 前提不成立；N2 第 11 步 pour-shot-to-used-shaker 前提不成立 |
| BM-N12 | DEL-DEL#18 | DEL-DEL 刪刪除效果 | 變寬鬆 | shake :effect[1] (not (unshaked ?s)) → 刪除 | 直接規劃 | N1 第 20 步 pour-shot-to-used-shaker 前提不成立；N2 第 22 步 pour-shot-to-used-shaker 前提不成立 |
| BM-N13 | DEL-DEL#15 | DEL-DEL 刪刪除效果 | 變寬鬆 | empty-shaker :effect[1] (not (shaked ?s)) → 刪除 | 直接規劃 | N1 第 31 步 pour-shaker-to-shot 前提不成立；N2 第 32 步 pour-shaker-to-shot 前提不成立 |
| BM-N14 | DEL-DEL#17 | DEL-DEL 刪刪除效果 | 變寬鬆 | empty-shaker :effect[4] (not (contains ?s ?b)) → 刪除 | 直接規劃 | N1 第 58 步 empty-shaker 前提不成立；N2 第 54 步 empty-shaker 前提不成立 |
| BM-N15 | DEL-DEL#3 | DEL-DEL 刪刪除效果 | 變寬鬆 | leave :effect[1] (not (holding ?h ?c)) → 刪除 | 直接規劃 | N1 第 11 步 shake 前提不成立；N2 第 11 步 shake 前提不成立 |
| CS-N01 | DEL-PRE#17 | DEL-PRE 刪前提 | 變寬鬆 | serve_sandwich :precondition[2] (waiting ?c ?p) → 刪除 | 直接規劃 | N1 第 23 步 serve_sandwich 前提不成立；N2 第 26 步 serve_sandwich 前提不成立 |
| CS-N02 | DEL-PRE#19 | DEL-PRE 刪前提 | 變寬鬆 | serve_sandwich :precondition[4] (at ?t ?p) → 刪除 | 直接規劃 | N1 第 23 步 serve_sandwich 前提不成立；N2 第 26 步 serve_sandwich 前提不成立 |
| CS-N03 | DEL-PRE#15 | DEL-PRE 刪前提 | 變寬鬆 | serve_sandwich_no_gluten :precondition[5] (at ?t ?p) → 刪除 | 改寫成規劃題目（Lin 2025） | N1 第 4 步 serve_sandwich_no_gluten 前提不成立；N2 第 4 步 serve_sandwich_no_gluten 前提不成立 |
| CS-N04 | DEL-PRE#14 | DEL-PRE 刪前提 | 變寬鬆 | serve_sandwich_no_gluten :precondition[4] (no_gluten_sandwich ?s) → 刪除 | 直接規劃 | N1 第 20 步 serve_sandwich_no_gluten 前提不成立；N2 第 22 步 serve_sandwich_no_gluten 前提不成立 |
| CS-N05 | DEL-PRE#6 | DEL-PRE 刪前提 | 變寬鬆 | make_sandwich :precondition[1] (at_kitchen_bread ?b) → 刪除 | 直接規劃 | N1 第 28 步 make_sandwich 前提不成立；N2 第 32 步 make_sandwich 前提不成立 |
| CS-N06 | ADD-ADD#21 | ADD-ADD 多加新增效果 | 變寬鬆 | serve_sandwich :effect[3] 新增 → (notexist ?s) | 改寫成規劃題目（Lin 2025） | N1 第 6 步 make_sandwich 前提不成立；N2 第 5 步 make_sandwich 前提不成立 |
| CS-N07 | ADD-ADD#5 | ADD-ADD 多加新增效果 | 變寬鬆 | make_sandwich :effect[5] 新增 → (no_gluten_sandwich ?s) | 直接規劃 | N1 第 20 步 serve_sandwich_no_gluten 前提不成立；N2 第 22 步 serve_sandwich_no_gluten 前提不成立 |
| CS-N08 | ADD-ADD#15 | ADD-ADD 多加新增效果 | 變寬鬆 | serve_sandwich :effect[3] 新增 → (at_kitchen_sandwich ?s) | 直接規劃 | N1 第 6 步 put_on_tray 前提不成立；N2 第 5 步 put_on_tray 前提不成立 |
| CS-N09 | ADD-ADD#14 | ADD-ADD 多加新增效果 | 變寬鬆 | serve_sandwich_no_gluten :effect[3] 新增 → (notexist ?s) | 直接規劃 | N1 第 8 步 make_sandwich 前提不成立；N2 第 8 步 make_sandwich 前提不成立 |
| CS-N10 | ADD-ADD#7 | ADD-ADD 多加新增效果 | 變寬鬆 | put_on_tray :effect[3] 新增 → (notexist ?s) | 直接規劃 | N1 第 6 步 make_sandwich 前提不成立；N2 第 8 步 make_sandwich 前提不成立 |
| CS-N11 | DEL-DEL#1 | DEL-DEL 刪刪除效果 | 變寬鬆 | make_sandwich_no_gluten :effect[1] (not (at_kitchen_bread ?b)) → 刪除 | 直接規劃 | N1 第 8 步 make_sandwich_no_gluten 前提不成立；N2 第 8 步 make_sandwich_no_gluten 前提不成立 |
| CS-N12 | DEL-DEL#5 | DEL-DEL 刪刪除效果 | 變寬鬆 | make_sandwich :effect[2] (not (at_kitchen_content ?c)) → 刪除 | 直接規劃 | N1 第 28 步 make_sandwich 前提不成立；N2 第 32 步 make_sandwich 前提不成立 |
| CS-N13 | DEL-DEL#8 | DEL-DEL 刪刪除效果 | 變寬鬆 | serve_sandwich_no_gluten :effect[1] (not (ontray ?s ?t)) → 刪除 | 直接規劃 | N1 第 5 步 serve_sandwich_no_gluten 前提不成立；N2 第 6 步 serve_sandwich_no_gluten 前提不成立 |
| CS-N14 | DEL-DEL#7 | DEL-DEL 刪刪除效果 | 變寬鬆 | put_on_tray :effect[1] (not (at_kitchen_sandwich ?s)) → 刪除 | 直接規劃 | N1 第 6 步 put_on_tray 前提不成立；N2 第 5 步 put_on_tray 前提不成立 |
| CS-N15 | DEL-DEL#2 | DEL-DEL 刪刪除效果 | 變寬鬆 | make_sandwich_no_gluten :effect[2] (not (at_kitchen_content ?c)) → 刪除 | 直接規劃 | N1 第 8 步 make_sandwich_no_gluten 前提不成立；N2 第 8 步 make_sandwich_no_gluten 前提不成立 |
| DL-N01 | DEL-PRE#1 | DEL-PRE 刪前提 | 變寬鬆 | load-truck :precondition[1] (obj ?obj) → 刪除 | 改寫成規劃題目（Lin 2025） | N1 第 8 步 load-truck 前提不成立；N2 第 15 步 load-truck 前提不成立 |
| DL-N02 | DEL-PRE#4 | DEL-PRE 刪前提 | 變寬鬆 | load-truck :precondition[4] (at ?truck ?loc) → 刪除 | 改寫成規劃題目（Lin 2025）、直接規劃 | N1 第 8 步 load-truck 前提不成立；N2 第 4 步 load-truck 前提不成立 |
| DL-N03 | DEL-PRE#14 | DEL-PRE 刪前提 | 變寬鬆 | board-truck :precondition[4] (at ?truck ?loc) → 刪除 | 直接規劃 | N1 第 1 步 board-truck 前提不成立；N2 第 1 步 board-truck 前提不成立 |
| DL-N04 | DEL-PRE#21 | DEL-PRE 刪前提 | 變寬鬆 | disembark-truck :precondition[5] (driving ?driver ?truck) → 刪除 | 直接規劃 | N1 第 3 步 disembark-truck 前提不成立；N2 第 3 步 disembark-truck 前提不成立 |
| DL-N05 | DEL-PRE#27 | DEL-PRE 刪前提 | 變寬鬆 | drive-truck :precondition[6] (driving ?driver ?truck) → 刪除 | 直接規劃 | N1 第 1 步 drive-truck 前提不成立；N2 第 1 步 drive-truck 前提不成立 |
| DL-N06 | ADD-ADD#87 | ADD-ADD 多加新增效果 | 變寬鬆 | board-truck :effect[4] 新增 → (obj ?driver) | 改寫成規劃題目（Lin 2025） | N1 第 8 步 load-truck 前提不成立；N2 第 13 步 load-truck 前提不成立 |
| DL-N07 | ADD-ADD#171 | ADD-ADD 多加新增效果 | 變寬鬆 | drive-truck :effect[3] 新增 → (obj ?truck) | 改寫成規劃題目（Lin 2025）、直接規劃 | N1 第 14 步 load-truck 前提不成立；N2 第 19 步 load-truck 前提不成立 |
| DL-N08 | ADD-ADD#196 | ADD-ADD 多加新增效果 | 變寬鬆 | drive-truck :effect[3] 新增 → (at ?driver ?loc-to) | 直接規劃 | N1 目標沒達成；N2 第 8 步 board-truck 前提不成立 |
| DL-N09 | DEL-DEL#2 | DEL-DEL 刪刪除效果 | 變寬鬆 | unload-truck :effect[1] (not (in ?obj ?truck)) → 刪除 | 改寫成規劃題目（Lin 2025） | N1 第 5 步 unload-truck 前提不成立；N2 第 20 步 unload-truck 前提不成立 |
| DL-N10 | DEL-DEL#6 | DEL-DEL 刪刪除效果 | 變寬鬆 | drive-truck :effect[1] (not (at ?truck ?loc-from)) → 刪除 | 改寫成規劃題目（Lin 2025）、直接規劃 | N1 第 8 步 load-truck 前提不成立；N2 第 7 步 drive-truck 前提不成立 |
| DL-N11 | DEL-DEL#5 | DEL-DEL 刪刪除效果 | 變寬鬆 | disembark-truck :effect[1] (not (driving ?driver ?truck)) → 刪除 | 改寫成規劃題目（Lin 2025）、直接規劃 | N1 第 8 步 disembark-truck 前提不成立；N2 第 8 步 drive-truck 前提不成立 |
| DL-N12 | DEL-DEL#4 | DEL-DEL 刪刪除效果 | 變寬鬆 | board-truck :effect[3] (not (empty ?truck)) → 刪除 | 改寫成規劃題目（Lin 2025） | N1 第 11 步 board-truck 前提不成立；N2 第 24 步 board-truck 前提不成立 |
| DL-N13 | DEL-DEL#3 | DEL-DEL 刪刪除效果 | 變寬鬆 | board-truck :effect[1] (not (at ?driver ?loc)) → 刪除 | 直接規劃 | N1 第 6 步 walk 前提不成立；N2 第 2 步 walk 前提不成立 |
| FC-N01 | DEL-PRE#47 | DEL-PRE 刪前提 | 變寬鬆 | homefromfreecell :precondition[5] (value ?card ?vcard) → 刪除 | 改寫成規劃題目（Lin 2025）、直接規劃 | N1 第 8 步 homefromfreecell 前提不成立；N2 第 3 步 homefromfreecell 前提不成立 |
| FC-N02 | DEL-PRE#33 | DEL-PRE 刪前提 | 變寬鬆 | sendtohome-b :precondition[1] (clear ?card) → 刪除 | 直接規劃 | N1 第 1 步 sendtohome-b 前提不成立；N2 第 2 步 sendtohome-b 前提不成立 |
| FC-N03 | DEL-PRE#48 | DEL-PRE 刪前提 | 變寬鬆 | homefromfreecell :precondition[6] (value ?homecard ?vhomecard) → 刪除 | 改寫成規劃題目（Lin 2025）、直接規劃 | N1 第 8 步 homefromfreecell 前提不成立；N2 第 3 步 homefromfreecell 前提不成立 |
| FC-N04 | DEL-PRE#36 | DEL-PRE 刪前提 | 變寬鬆 | sendtohome-b :precondition[4] (suit ?card ?suit) → 刪除 | 直接規劃 | N1 第 2 步 sendtohome-b 前提不成立；N2 第 1 步 sendtohome-b 前提不成立 |
| FC-N05 | DEL-PRE#40 | DEL-PRE 刪前提 | 變寬鬆 | sendtohome-b :precondition[8] (successor ?vcard ?vhomecard) → 刪除 | 直接規劃 | N1 第 8 步 sendtohome-b 前提不成立；N2 第 1 步 sendtohome-b 前提不成立 |
| FC-N06 | ADD-ADD#126 | ADD-ADD 多加新增效果 | 變寬鬆 | sendtofree :effect[7] 新增 → (on ?oldcard ?card) | 改寫成規劃題目（Lin 2025）、直接規劃 | N1 第 9 步 sendtohome 前提不成立；N2 第 7 步 sendtohome 前提不成立 |
| FC-N07 | ADD-ADD#350 | ADD-ADD 多加新增效果 | 變寬鬆 | sendtonewcol :effect[6] 新增 → (home ?oldcard) | 直接規劃 | N1 目標沒達成；N2 目標沒達成 |
| FC-N08 | ADD-ADD#144 | ADD-ADD 多加新增效果 | 變寬鬆 | sendtofree :effect[7] 新增 → (colspace ?cells) | 改寫成規劃題目（Lin 2025）、直接規劃 | N1 第 9 步 sendtohome-b 前提不成立；N2 第 7 步 sendtohome-b 前提不成立 |
| FC-N09 | DEL-DEL#8 | DEL-DEL 刪刪除效果 | 變寬鬆 | sendtofree :effect[6] (not (cellspace ?cells)) → 刪除 | 改寫成規劃題目（Lin 2025）、直接規劃 | N1 第 9 步 homefromfreecell 前提不成立；N2 第 9 步 homefromfreecell 前提不成立 |
| FC-N10 | DEL-DEL#21 | DEL-DEL 刪刪除效果 | 變寬鬆 | sendtohome-b :effect[6] (not (colspace ?cols)) → 刪除 | 直接規劃 | N1 第 4 步 sendtohome-b 前提不成立；N2 第 3 步 sendtohome-b 前提不成立 |
| HK-N01 | DEL-PRE#2 | DEL-PRE 刪前提 | 變寬鬆 | walk :precondition[2] (at ?from) → 刪除 | 直接規劃 | N1 第 1 步 walk 前提不成立；N2 第 1 步 walk 前提不成立 |
| HK-N02 | DEL-PRE#1 | DEL-PRE 刪前提 | 變寬鬆 | walk :precondition[1] (not (ishill ?to)) → 刪除 | 改寫成規劃題目（Lin 2025） | N1 第 5 步 walk 前提不成立；N2 第 5 步 walk 前提不成立 |
| HK-N03 | DEL-PRE#8 | DEL-PRE 刪前提 | 變寬鬆 | climb :precondition[4] (not (iswater ?from)) → 刪除 | 改寫成規劃題目（Lin 2025） | N1 第 7 步 climb 前提不成立；N2 第 7 步 climb 前提不成立 |
| HK-N04 | DEL-PRE#6 | DEL-PRE 刪前提 | 變寬鬆 | climb :precondition[2] (at ?from) → 刪除 | 直接規劃 | N1 第 1 步 climb 前提不成立；N2 第 1 步 climb 前提不成立 |
| HK-N05 | DEL-PRE#7 | DEL-PRE 刪前提 | 變寬鬆 | climb :precondition[3] (adjacent ?from ?to) → 刪除 | 直接規劃 | N1 第 1 步 climb 前提不成立；N2 第 1 步 climb 前提不成立 |
| HK-N06 | ADD-ADD#13 | ADD-ADD 多加新增效果 | 變寬鬆 | climb :effect[3] 新增 → (ishill ?from) | 改寫成規劃題目（Lin 2025） | N1 第 6 步 climb 前提不成立；N2 第 6 步 climb 前提不成立 |
| HK-N07 | ADD-ADD#4 | ADD-ADD 多加新增效果 | 變寬鬆 | walk :effect[3] 新增 → (ishill ?to) | 改寫成規劃題目（Lin 2025） | N1 第 11 步 climb 前提不成立；N2 第 11 步 climb 前提不成立 |
| HK-N08 | ADD-ADD#3 | ADD-ADD 多加新增效果 | 變寬鬆 | walk :effect[3] 新增 → (ishill ?from) | 改寫成規劃題目（Lin 2025） | N1 第 11 步 climb 前提不成立；N2 第 11 步 climb 前提不成立 |
| HK-N09 | DEL-DEL#1 | DEL-DEL 刪刪除效果 | 變寬鬆 | walk :effect[2] (not (at ?from)) → 刪除 | 改寫成規劃題目（Lin 2025） | N1 第 11 步 walk 前提不成立；N2 第 11 步 walk 前提不成立 |
| HK-N10 | DEL-DEL#2 | DEL-DEL 刪刪除效果 | 變寬鬆 | climb :effect[2] (not (at ?from)) → 刪除 | 改寫成規劃題目（Lin 2025） | N1 第 11 步 climb 前提不成立；N2 第 11 步 climb 前提不成立 |
| MZ-N01 | DEL-PRE#10 | DEL-PRE 刪前提 | 變寬鬆 | move-right :precondition[1] (at ?p ?from) → 刪除 | 直接規劃 | N1 第 1 步 move-right 前提不成立；N2 第 1 步 move-right 前提不成立 |
| MZ-N02 | DEL-PRE#4 | DEL-PRE 刪前提 | 變寬鬆 | move-down :precondition[1] (at ?p ?from) → 刪除 | 改寫成規劃題目（Lin 2025）、直接規劃 | N1 第 2 步 move-down 前提不成立；N2 第 1 步 move-down 前提不成立 |
| MZ-N03 | DEL-PRE#7 | DEL-PRE 刪前提 | 變寬鬆 | move-left :precondition[1] (at ?p ?from) → 刪除 | 改寫成規劃題目（Lin 2025）、直接規劃 | N1 第 2 步 move-left 前提不成立；N2 第 1 步 move-left 前提不成立 |
| MZ-N04 | DEL-PRE#9 | DEL-PRE 刪前提 | 變寬鬆 | move-left :precondition[3] (move-dir-left ?from ?to) → 刪除 | 改寫成規劃題目（Lin 2025）、直接規劃 | N1 第 2 步 move-left 前提不成立；N2 第 1 步 move-left 前提不成立 |
| MZ-N05 | DEL-PRE#3 | DEL-PRE 刪前提 | 變寬鬆 | move-up :precondition[3] (move-dir-up ?from ?to) → 刪除 | 改寫成規劃題目（Lin 2025）、直接規劃 | N1 第 1 步 move-up 前提不成立；N2 第 1 步 move-up 前提不成立 |
| MZ-N06 | ADD-ADD#7 | ADD-ADD 多加新增效果 | 變寬鬆 | move-up :effect[9] 新增 → (move-dir-right ?from ?to) | 改寫成規劃題目（Lin 2025） | N1 第 3 步 move-right 前提不成立；N2 第 7 步 move-right 前提不成立 |
| MZ-N07 | ADD-ADD#21 | ADD-ADD 多加新增效果 | 變寬鬆 | move-left :effect[9] 新增 → (move-dir-up ?from ?to) | 改寫成規劃題目（Lin 2025） | N1 第 4 步 move-up 前提不成立；N2 第 10 步 move-up 前提不成立 |
| MZ-N08 | ADD-ADD#11 | ADD-ADD 多加新增效果 | 變寬鬆 | move-down :effect[9] 新增 → (move-dir-up ?from ?to) | 改寫成規劃題目（Lin 2025） | N1 第 4 步 move-up 前提不成立；N2 第 6 步 move-up 前提不成立 |
| MZ-N09 | ADD-ADD#8 | ADD-ADD 多加新增效果 | 變寬鬆 | move-up :effect[9] 新增 → (move-dir-right ?to ?from) | 改寫成規劃題目（Lin 2025） | N1 第 2 步 move-right 前提不成立；N2 第 6 步 move-right 前提不成立 |
| MZ-N10 | ADD-ADD#15 | ADD-ADD 多加新增效果 | 變寬鬆 | move-down :effect[9] 新增 → (move-dir-left ?from ?to) | 改寫成規劃題目（Lin 2025） | N1 第 4 步 move-left 前提不成立；N2 第 6 步 move-left 前提不成立 |
| MZ-N11 | DEL-DEL#1 | DEL-DEL 刪刪除效果 | 變寬鬆 | move-up :effect[1] (not (at ?p ?from)) → 刪除 | 改寫成規劃題目（Lin 2025） | N1 第 2 步 move-left 前提不成立；N2 第 6 步 move-right 前提不成立 |
| MZ-N12 | DEL-DEL#6 | DEL-DEL 刪刪除效果 | 變寬鬆 | move-down :effect[1] (not (at ?p ?from)) → 刪除 | 改寫成規劃題目（Lin 2025） | N1 第 4 步 move-down 前提不成立；N2 第 7 步 move-down 前提不成立 |
| MZ-N13 | DEL-DEL#11 | DEL-DEL 刪刪除效果 | 變寬鬆 | move-left :effect[1] (not (at ?p ?from)) → 刪除 | 改寫成規劃題目（Lin 2025） | N1 第 2 步 move-down 前提不成立；N2 第 7 步 move-left 前提不成立 |
| MZ-N14 | DEL-DEL#16 | DEL-DEL 刪刪除效果 | 變寬鬆 | move-right :effect[1] (not (at ?p ?from)) → 刪除 | 改寫成規劃題目（Lin 2025） | N1 目標沒達成；N2 第 7 步 move-left 前提不成立 |
| MC-N01 | DEL-PRE#8 | DEL-PRE 刪前提 | 變寬鬆 | depart :precondition[4] (destin ?p ?f) → 刪除 | 直接規劃 | N1 第 3 步 depart 前提不成立；N2 第 3 步 depart 前提不成立 |
| MC-N02 | DEL-PRE#9 | DEL-PRE 刪前提 | 變寬鬆 | depart :precondition[5] (boarded ?p) → 刪除 | 直接規劃 | N1 第 1 步 depart 前提不成立；N2 第 1 步 depart 前提不成立 |
| MC-N03 | DEL-PRE#16 | DEL-PRE 刪前提 | 變寬鬆 | down :precondition[3] (lift-at ?f1) → 刪除 | 改寫成規劃題目（Lin 2025） | N1 第 5 步 down 前提不成立；N2 第 5 步 down 前提不成立 |
| MC-N04 | DEL-PRE#3 | DEL-PRE 刪前提 | 變寬鬆 | board :precondition[3] (lift-at ?f) → 刪除 | 直接規劃 | N1 第 1 步 board 前提不成立；N2 第 1 步 board 前提不成立 |
| MC-N05 | DEL-PRE#17 | DEL-PRE 刪前提 | 變寬鬆 | down :precondition[4] (above ?f2 ?f1) → 刪除 | 直接規劃 | N1 第 1 步 down 前提不成立；N2 第 1 步 down 前提不成立 |
| MC-N06 | ADD-ADD#52 | ADD-ADD 多加新增效果 | 變寬鬆 | down :effect[3] 新增 → (above ?f1 ?f2) | 改寫成規劃題目（Lin 2025） | N1 第 5 步 down 前提不成立；N2 第 5 步 down 前提不成立 |
| MC-N07 | ADD-ADD#8 | ADD-ADD 多加新增效果 | 變寬鬆 | board :effect[2] 新增 → (destin ?p ?f) | 直接規劃 | N1 第 3 步 depart 前提不成立；N2 第 3 步 depart 前提不成立 |
| MC-N08 | ADD-ADD#39 | ADD-ADD 多加新增效果 | 變寬鬆 | up :effect[3] 新增 → (above ?f2 ?f1) | 改寫成規劃題目（Lin 2025） | N1 第 3 步 up 前提不成立；N2 第 3 步 up 前提不成立 |
| MC-N09 | ADD-ADD#17 | ADD-ADD 多加新增效果 | 變寬鬆 | depart :effect[3] 新增 → (origin ?p ?f) | 改寫成規劃題目（Lin 2025） | N1 第 5 步 board 前提不成立；N2 第 5 步 board 前提不成立 |
| MC-N10 | DEL-DEL#1 | DEL-DEL 刪刪除效果 | 變寬鬆 | depart :effect[1] (not (boarded ?p)) → 刪除 | 改寫成規劃題目（Lin 2025） | N1 第 5 步 depart 前提不成立；N2 第 5 步 depart 前提不成立 |
| MC-N11 | DEL-DEL#3 | DEL-DEL 刪刪除效果 | 變寬鬆 | down :effect[2] (not (lift-at ?f1)) → 刪除 | 改寫成規劃題目（Lin 2025） | N1 第 5 步 board 前提不成立；N2 第 5 步 board 前提不成立 |
| MC-N12 | DEL-DEL#2 | DEL-DEL 刪刪除效果 | 變寬鬆 | up :effect[2] (not (lift-at ?f1)) → 刪除 | 直接規劃 | N1 第 3 步 depart 前提不成立；N2 第 3 步 depart 前提不成立 |
| RV-N01 | DEL-PRE#3 | DEL-PRE 刪前提 | 變寬鬆 | navigate :precondition[3] (at ?x ?y) → 刪除 | 改寫成規劃題目（Lin 2025）、直接規劃 | N1 第 9 步 navigate 前提不成立；N2 第 1 步 navigate 前提不成立 |
| RV-N02 | DEL-PRE#16 | DEL-PRE 刪前提 | 變寬鬆 | drop :precondition[2] (full ?y) → 刪除 | 改寫成規劃題目（Lin 2025） | N1 第 1 步 drop 前提不成立；N2 第 4 步 drop 前提不成立 |
| RV-N03 | DEL-PRE#1 | DEL-PRE 刪前提 | 變寬鬆 | navigate :precondition[1] (can_traverse ?x ?y ?z) → 刪除 | 改寫成規劃題目（Lin 2025）、直接規劃 | N1 第 10 步 navigate 前提不成立；N2 第 5 步 navigate 前提不成立 |
| RV-N04 | DEL-PRE#25 | DEL-PRE 刪前提 | 變寬鬆 | take_image :precondition[4] (supports ?i ?m) → 刪除 | 改寫成規劃題目（Lin 2025） | N1 第 2 步 take_image 前提不成立；N2 第 9 步 take_image 前提不成立 |
| RV-N05 | DEL-PRE#37 | DEL-PRE 刪前提 | 變寬鬆 | communicate_rock_data :precondition[4] (visible ?x ?y) → 刪除 | 改寫成規劃題目（Lin 2025） | N1 第 10 步 communicate_rock_data 前提不成立；N2 第 14 步 communicate_rock_data 前提不成立 |
| RV-N06 | ADD-ADD#149 | ADD-ADD 多加新增效果 | 變寬鬆 | communicate_rock_data :effect[6] 新增 → (at_rock_sample ?p) | 改寫成規劃題目（Lin 2025） | N1 第 10 步 sample_rock 前提不成立；N2 第 14 步 sample_rock 前提不成立 |
| RV-N07 | ADD-ADD#124 | ADD-ADD 多加新增效果 | 變寬鬆 | communicate_rock_data :effect[6] 新增 → (can_traverse ?r ?y ?p) | 改寫成規劃題目（Lin 2025） | N1 第 17 步 navigate 前提不成立；N2 第 18 步 navigate 前提不成立 |
| RV-N08 | ADD-ADD#14 | ADD-ADD 多加新增效果 | 變寬鬆 | navigate :effect[3] 新增 → (communicated_soil_data ?z) | 直接規劃 | N1 目標沒達成；N2 目標沒達成 |
| RV-N09 | ADD-ADD#92 | ADD-ADD 多加新增效果 | 變寬鬆 | communicate_soil_data :effect[6] 新增 → (have_rock_analysis ?r ?x) | 直接規劃 | N1 第 6 步 communicate_rock_data 前提不成立；N2 第 10 步 communicate_rock_data 前提不成立 |
| RV-N10 | ADD-ADD#78 | ADD-ADD 多加新增效果 | 變寬鬆 | communicate_soil_data :effect[6] 新增 → (at ?r ?y) | 改寫成規劃題目（Lin 2025） | N1 第 9 步 calibrate 前提不成立；N2 第 11 步 calibrate 前提不成立 |
| RV-N11 | DEL-DEL#5 | DEL-DEL 刪刪除效果 | 變寬鬆 | sample_rock :effect[4] (not (at_rock_sample ?p)) → 刪除 | 改寫成規劃題目（Lin 2025） | N1 第 10 步 sample_rock 前提不成立；N2 第 14 步 sample_rock 前提不成立 |
| RV-N12 | DEL-DEL#1 | DEL-DEL 刪刪除效果 | 變寬鬆 | navigate :effect[1] (not (at ?x ?y)) → 刪除 | 改寫成規劃題目（Lin 2025）、直接規劃 | N1 第 10 步 calibrate 前提不成立；N2 第 4 步 take_image 前提不成立 |
| RV-N13 | DEL-DEL#6 | DEL-DEL 刪刪除效果 | 變寬鬆 | drop :effect[1] (not (full ?y)) → 刪除 | 改寫成規劃題目（Lin 2025） | N1 第 7 步 drop 前提不成立；N2 第 9 步 drop 前提不成立 |
| RV-N14 | DEL-DEL#4 | DEL-DEL 刪刪除效果 | 變寬鬆 | sample_rock :effect[1] (not (empty ?s)) → 刪除 | 直接規劃 | N1 第 6 步 sample_soil 前提不成立；N2 第 8 步 sample_soil 前提不成立 |
| RV-N15 | DEL-DEL#7 | DEL-DEL 刪刪除效果 | 變寬鬆 | take_image :effect[2] (not (calibrated ?i ?r)) → 刪除 | 改寫成規劃題目（Lin 2025） | N1 第 4 步 take_image 前提不成立；N2 第 4 步 take_image 前提不成立 |
| TB-N01 | DEL-PRE#25 | DEL-PRE 刪前提 | 變寬鬆 | base-down :precondition[4] (base-pos ?r ?x ?cy) → 刪除 | 直接規劃 | N1 第 2 步 base-down 前提不成立；N2 第 5 步 base-down 前提不成立 |
| TB-N02 | DEL-PRE#67 | DEL-PRE 刪前提 | 變寬鬆 | gripper-right :precondition[5] (sum-x ?basex ?cgxrel ?cgxabs) → 刪除 | 直接規劃 | N1 第 15 步 gripper-right 前提不成立；N2 第 16 步 gripper-right 前提不成立 |
| TB-N03 | DEL-PRE#10 | DEL-PRE 刪前提 | 變寬鬆 | base-left :precondition[4] (base-pos ?r ?cx ?y) → 刪除 | 直接規劃 | N1 第 2 步 base-left 前提不成立；N2 第 5 步 base-left 前提不成立 |
| TB-N04 | DEL-PRE#162 | DEL-PRE 刪前提 | 變寬鬆 | put-left :precondition[7] (leftof ?ox ?gxabs) → 刪除 | 直接規劃 | N1 第 12 步 put-left 前提不成立；N2 第 27 步 put-left 前提不成立 |
| TB-N05 | DEL-PRE#177 | DEL-PRE 刪前提 | 變寬鬆 | put-up :precondition[4] (sum-x ?basex ?gxrel ?gxabs) → 刪除 | 直接規劃 | N1 第 26 步 put-up 前提不成立；N2 第 18 步 put-up 前提不成立 |
| TB-N06 | ADD-ADD#400 | ADD-ADD 多加新增效果 | 變寬鬆 | gripper-up :effect[5] 新增 → (gripper-empty ?r) | 直接規劃 | N1 第 16 步 get-right 前提不成立；N2 第 17 步 get-right 前提不成立 |
| TB-N07 | ADD-ADD#702 | ADD-ADD 多加新增效果 | 變寬鬆 | get-down :effect[5] 新增 → (object-goal ?o ?basex ?basey) | 直接規劃 | N1 第 27 步 finish-object 前提不成立；N2 第 29 步 finish-object 前提不成立 |
| TB-N08 | ADD-ADD#1035 | ADD-ADD 多加新增效果 | 變寬鬆 | put-on-cart :effect[4] 新增 → (object-done ?o) | 直接規劃 | N1 目標沒達成；N2 目標沒達成 |
| TB-N09 | DEL-DEL#60 | DEL-DEL 刪刪除效果 | 變寬鬆 | put-down :effect[1] (not (holding ?r ?o)) → 刪除 | 直接規劃 | N1 第 20 步 put-right 前提不成立；N2 第 19 步 put-down 前提不成立 |
| TB-N10 | DEL-DEL#2 | DEL-DEL 刪刪除效果 | 變寬鬆 | base-left :effect[1] (not (base-pos ?r ?cx ?y)) → 刪除 | 直接規劃 | N1 第 12 步 gripper-right 前提不成立；N2 第 20 步 base-right 前提不成立 |
| TB-N11 | DEL-DEL#26 | DEL-DEL 刪刪除效果 | 變寬鬆 | gripper-left :effect[1] (not (gripper-rel ?r ?cgxrel ?gyrel)) → 刪除 | 直接規劃 | N1 第 8 步 gripper-up 前提不成立；N2 第 6 步 gripper-down 前提不成立 |
| TB-N12 | DEL-DEL#51 | DEL-DEL 刪刪除效果 | 變寬鬆 | get-up :effect[3] (not (gripper-empty ?r)) → 刪除 | 直接規劃 | N1 第 16 步 get-down 前提不成立；N2 第 24 步 get-down 前提不成立 |
| TB-N13 | DEL-DEL#6 | DEL-DEL 刪刪除效果 | 變寬鬆 | base-up :effect[1] (not (base-pos ?r ?x ?cy)) → 刪除 | 直接規劃 | N1 第 7 步 base-down 前提不成立；N2 第 20 步 get-down 前提不成立 |
| TP-N01 | DEL-PRE#5 | DEL-PRE 刪前提 | 變寬鬆 | load :precondition[3] (ready-to-load ?g ?m ?l2) → 刪除 | 直接規劃 | N1 第 2 步 load 前提不成立；N2 第 2 步 load 前提不成立 |
| TP-N02 | DEL-PRE#3 | DEL-PRE 刪前提 | 變寬鬆 | load :precondition[1] (at ?t ?m) → 刪除 | 直接規劃 | N1 第 4 步 load 前提不成立；N2 第 5 步 load 前提不成立 |
| TP-N03 | DEL-PRE#8 | DEL-PRE 刪前提 | 變寬鬆 | unload :precondition[1] (at ?t ?d) → 刪除 | 直接規劃 | N1 第 4 步 unload 前提不成立；N2 第 6 步 unload 前提不成立 |
| TP-N04 | DEL-PRE#6 | DEL-PRE 刪前提 | 變寬鬆 | load :precondition[4] (next ?l2 ?l1) → 刪除 | 直接規劃 | N1 第 2 步 load 前提不成立；N2 第 2 步 load 前提不成立 |
| TP-N05 | DEL-PRE#14 | DEL-PRE 刪前提 | 變寬鬆 | buy :precondition[2] (on-sale ?g ?m ?l2) → 刪除 | 改寫成規劃題目（Lin 2025） | N1 第 7 步 buy 前提不成立；N2 第 10 步 buy 前提不成立 |
| TP-N06 | ADD-ADD#57 | ADD-ADD 多加新增效果 | 變寬鬆 | buy :effect[5] 新增 → (next ?l1 ?l2) | 直接規劃 | N1 第 4 步 unload 前提不成立；N2 第 4 步 unload 前提不成立 |
| TP-N07 | ADD-ADD#8 | ADD-ADD 多加新增效果 | 變寬鬆 | load :effect[5] 新增 → (stored ?g ?l2) | 直接規劃 | N1 目標沒達成；N2 目標沒達成 |
| TP-N08 | ADD-ADD#67 | ADD-ADD 多加新增效果 | 變寬鬆 | buy :effect[5] 新增 → (next ?l4 ?l2) | 改寫成規劃題目（Lin 2025） | N1 第 3 步 load 前提不成立；N2 第 3 步 buy 前提不成立 |
| TP-N09 | ADD-ADD#40 | ADD-ADD 多加新增效果 | 變寬鬆 | unload :effect[5] 新增 → (next ?l3 ?l4) | 改寫成規劃題目（Lin 2025）、直接規劃 | N1 第 6 步 unload 前提不成立；N2 第 7 步 unload 前提不成立 |
| TP-N10 | ADD-ADD#6 | ADD-ADD 多加新增效果 | 變寬鬆 | load :effect[5] 新增 → (ready-to-load ?g ?m ?l4) | 改寫成規劃題目（Lin 2025） | N1 第 7 步 load 前提不成立；N2 第 10 步 load 前提不成立 |
| TP-N11 | DEL-DEL#1 | DEL-DEL 刪刪除效果 | 變寬鬆 | drive :effect[1] (not (at ?t ?from)) → 刪除 | 直接規劃 | N1 第 4 步 unload 前提不成立；N2 第 6 步 unload 前提不成立 |
| TP-N12 | DEL-DEL#3 | DEL-DEL 刪刪除效果 | 變寬鬆 | load :effect[4] (not (ready-to-load ?g ?m ?l2)) → 刪除 | 改寫成規劃題目（Lin 2025） | N1 第 7 步 load 前提不成立；N2 第 10 步 load 前提不成立 |
| TP-N13 | DEL-DEL#6 | DEL-DEL 刪刪除效果 | 變寬鬆 | buy :effect[2] (not (on-sale ?g ?m ?l2)) → 刪除 | 改寫成規劃題目（Lin 2025） | N1 第 7 步 buy 前提不成立；N2 第 10 步 buy 前提不成立 |
