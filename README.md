# PDDL Domain 自動錯誤注入：正例與反例

給一個正確的 PDDL Domain，程式會自動做出很多「只錯一條條件」的錯誤 Domain，並替每個錯誤 Domain 配好測試計畫。因為每個案例只改一個地方，錯的位置就是標準答案，可以拿來測試找錯（fault localization）的方法準不準。

最後更新：2026-12-16

## 正例和反例

| | 定義 | 抓得到哪種錯誤 | 放在 |
|---|---|---|---|
| **正例** | 在正確 Domain 上走得完的計畫。放到錯誤 Domain 上，有的成功（S1、S2）、有的失敗（F1、F2） | 變嚴格：錯誤 Domain 允許的事比正確的少 | `output/`、`output_relax/positive/` |
| **反例** | 在錯誤 Domain 上走得完、在正確 Domain 上走不完的計畫（N1、N2） | 變寬鬆：錯誤 Domain 允許的事比正確的多 | `output_relax/negative/` |

反例題目另外有一份補上成功計畫（S1、S2）的版本，放在 `output_negative_with_S/`，給 SBFL 用。

正例和反例分開存放，兩邊用同一套變異體編號（例如 `DEL-PRE#16`），要對照時靠編號就能對起來。

## 9 種錯誤

一個 PDDL 動作由**前提**（什麼情況下可以做）和**效果**（做完之後世界怎麼變）組成。9 種錯誤其實是三類改法：刪掉一條、多加一條、換掉一條。每種錯誤的文獻依據見 `文獻依據_錯誤種類.md`。

| 代號 | 名稱 | 例子 | 方向 | 分組 |
|---|---|---|---|---|
| ADD-PRE | 多加前提 | 新增 `(carry ?obj ?gripper)` | 變嚴格 | main |
| DEL-ADD | 刪新增效果 | `(carry ?obj ?gripper)` → 刪除 | 變嚴格 | main |
| ADD-DEL | 多加刪除效果 | 新增 `(not (truck ?t))` | 變嚴格 | main |
| REP-PARAM | 換參數 | `(in ?p ?t)` → `(in ?t ?p)`（對調）；`(at ?t ?to)` → `(at ?t ?from)`（換一個） | 兩者皆可能 | main |
| NEG | 條件改成否定 | `(free ?g)` → `(not (free ?g))` | 兩者皆可能 | main |
| REP-PRED | 換 predicate | `(at ?obj ?loc)` → `(in ?obj ?loc)` | 兩者皆可能 | main |
| DEL-PRE | 刪前提 | `(free ?gripper)` → 刪除 | 變寬鬆 | relax |
| ADD-ADD | 多加新增效果 | 新增 `(at ?obj ?room)` | 變寬鬆 | relax |
| DEL-DEL | 刪刪除效果 | `(not (free ?gripper))` → 刪除 | 變寬鬆 | relax |

- **main 組（6 種）**：主要實驗用，只做正例，放在 `output/`。
- **relax 組（3 種）**：只會讓 Domain 變寬鬆，正確的計畫放上去通常還是成功，正例測不出來，所以另外放一組，主要靠反例。正例放 `output_relax/positive/`，反例放 `output_relax/negative/`。
- 例外：前提裡有 `not` 的 Domain（例如 tidybot），變寬鬆的錯誤也可能做出正例。

**怎麼列出改法**（`mutation_operators.py`）：
- **刪掉**：把動作裡現有的條件逐條拿掉。
- **多加**：先把「這個 Domain 原本就有的 predicate」配上「這個動作自己的參數」，列出所有寫得出來的條件（同一條裡不重複用同一個參數，有型別時型別要對），再扣掉動作裡已經有的，剩下的一次加一條。
- **換掉**：位置不變，只換參數、換正負，或換成格數一樣、型別放得進去的另一個 predicate。
- 程式直接在原始檔案的文字上改那一小段，其他位元組一個都不動。每個案例都有 `diff.txt`，只會有一處差異。

## 用哪些 Domain、為什麼

目前用 10 個 Domain，題目都是從公開的題庫原封不動複製來的，來源和授權見 `sources/來源與授權.md`。

| Domain | 內容 | 來源 | 題目數 | 解出的參考計畫 |
|---|---|---|---:|---:|
| maze | 走迷宮 | PDDLGym | 51 | 41 |
| hiking | 走山路，遇到山坡要爬 | PDDLGym | 11 | 11 |
| barman | 調酒師調雞尾酒 | IPC | 20 | 19 |
| childsnack | 幫小孩做三明治 | IPC | 20 | 6 |
| driverlog | 司機開卡車送貨 | IPC | 20 | 20 |
| freecell | 新接龍紙牌 | IPC | 80 | 73 |
| miconic | 電梯載乘客 | IPC | 150 | 150 |
| rovers | 火星探測車 | IPC | 40 | 38 |
| tidybot | 整理房間的機器人 | IPC | 20 | 8 |
| tpp | 旅行採購 | IPC | 30 | 30 |

參考計畫由 Fast Downward 在正確 Domain 上求出，每題最多 30 秒，解不出來的題目不用。

**挑選經過**
1. 一開始從 PDDLGym 挑。條件是：基本 STRIPS 寫法、沒有 Gym 專用的動作 predicate、官方題目至少 10 題，並用 `screen_domains.py` 實際算過能做出多少合格案例。
2. PDDLGym 的題目大多太相似：一個錯誤不是讓全部計畫失敗，就是全部成功，湊不出「2 條成功、2 條失敗」。最後只留下 maze 和 hiking。
3. 再從 IPC 題庫（Fast Downward 團隊整理的 downward-benchmarks）補其他論文用過的 Domain，見 `候選Domain_其他論文.md`。

**沒用的 Domain**

| Domain | 來源 | 原因 |
|---|---|---|
| gripper、newspapers、blocks_medium | PDDLGym | 題目太相似，做不出合格案例 |
| manygripper | PDDLGym | 只有 2 個合格案例，而且和 Lin et al. 2025 的 Gripper 是同一個 Domain |
| manymiconic | PDDLGym | 改用 IPC 版的 miconic，題目比較多 |
| manyferry | PDDLGym | 只做得出 1 個合格案例 |
| footwear、spannerlearning | PDDLGym | unified-planning 讀不懂題目 |
| manygrid | PDDLGym | 每題都在 30 秒內解不出來 |
| satellite | IPC | 題目太相似，0 個合格案例 |
| zenotravel | IPC | 官方檔有筆誤 `(aircraft?a)`，規劃器讀不懂 |
| transport、parking、nomystery、storage、grid | IPC | 用到程式不支援的寫法（數值、either 型別），或題目太少 |
| ALFWorld | 其他 | 用到 or、forall、when 等進階寫法，程式不支援 |

這些 Domain 的題目有些仍留在 `sources/` 裡，是篩選時的紀錄。

**和 Lin et al. 2025 的重疊**：Lin 2025 的 benchmark 打算留作最後的測試集，所以開發時盡量避開它的 Domain。freecell 和 tidybot 也在 Lin 2025 的資料裡，但決定保留，最後報告時會分開計算。Lin 2025 的 hiking 是另一個 Domain（IPC 2014 的露營健行），和這裡的 PDDLGym hiking 只是名字一樣。

## 正例怎麼做（`inject_faults.py`）

| 步驟 | 做什麼 |
|---|---|
| 1 準備資料 | 讀入正確的 Domain 和參考計畫 |
| 2 列出改法 | 每個動作套用該組的錯誤，一次只改一條 |
| 3 靜態檢查 | 不跑計畫，只看文字，擋掉條件重複、前提自相矛盾、效果同時新增又刪除同一條的改法 |
| 4 重播計畫 | 把每條參考計畫放到錯誤 Domain 上一步一步走，記下哪些成功、哪些失敗、卡在第幾步 |
| 5 判斷合不合格 | 至少 2 條成功、2 條失敗才合格；全部成功代表測不出來 |
| 6 挑選並存檔 | 各種錯誤輪流拿，同一種錯誤裡也輪流從不同動作拿，每個 Domain 最多 30 個（`--per-domain 30`）。隨機種子固定，每次結果一樣 |

失敗的計畫會另外標上**表現**：

| 表現 | 意思 |
|---|---|
| 當場失敗 | 被改的是前提，計畫就卡在被改的那個動作 |
| 延後失敗 | 被改的動作先順利執行，卻留下錯的狀態，後面另一步才卡住 |
| 終點失敗 | 每一步都能執行，但目標沒達成 |

`output/<domain>/catalogue.csv` 列出所有改法和判定結果，包括沒選中的。

## 反例怎麼做（`make_negatives.py`）

每個錯誤 Domain、每道題目（從檔案最小的開始），依序試兩種方法：

1. **直接規劃**：請 Fast Downward 在錯誤 Domain 上解這道題目，再把計畫拿到正確 Domain 上重播，卡住就是反例。
2. **改寫成規劃題目**（方法 1 做不出反例才用）：讓同一條計畫同時在兩個 Domain 裡執行，各記一份狀態，目標是「錯誤 Domain 走得完，而且正確 Domain 在途中卡住或終點沒達成」。交給 Fast Downward 解，再還原成真正的動作。

最後一定再檢查一次：錯誤 Domain 上成功、正確 Domain 上失敗，才算反例。每個案例要 2 條反例，取自不同題目。`case.json` 會記錄每條反例是用哪個方法做出來的，以及它在正確 Domain 上卡在第幾步、哪個條件不成立。

- 方法 2 的想法參考 Lin et al.（AAAI 2025）。論文沒寫出改寫的細節，公開的程式和資料裡也沒有產生器，所以改寫方式是自己設計的。
- 「先方法 1、不行再方法 2」的順序也是自己定的：只用方法 2 時，改寫後的題目大約大兩倍，barman、freecell、tidybot 在 30 秒內解不出來。
- 2026-12-10 以前，方法 2 是「隨機走、碰到漏洞就停」，計畫會繞很多路，所以換掉。
- **直接跳過的改法**：Domain 的前提裡完全沒有 `not` 時，可以證明多加前提、刪新增效果、多加刪除效果一定做不出反例，程式直接跳過。證明寫在 `provably_no_negative()` 的說明裡。

## 目前結果

**main 組正例**（`output/`，共 268 個案例，每個 4 條計畫）

| Domain | 多加前提 | 刪新增效果 | 多加刪除效果 | 換參數 | 改成否定 | 換 predicate | 合計 |
|---|---:|---:|---:|---:|---:|---:|---:|
| freecell | 5 | 5 | 5 | 5 | 5 | 5 | **30** |
| rovers | 5 | 5 | 5 | 5 | 5 | 5 | **30** |
| tidybot | 5 | 5 | 5 | 5 | 5 | 5 | **30** |
| barman | 7 | 2 | 7 | 2 | 6 | 6 | **30** |
| driverlog | 6 | 2 | 6 | 6 | 5 | 5 | **30** |
| maze | 7 | 4 | 0 | 7 | 6 | 6 | **30** |
| miconic | 7 | 1 | 7 | 4 | 5 | 6 | **30** |
| tpp | 7 | 3 | 7 | 7 | 3 | 3 | **30** |
| hiking | 7 | 1 | 0 | 5 | 5 | 10 | **28** |
| childsnack | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| **合計** | **56** | **28** | **42** | **46** | **45** | **51** | **268** |

10 個 Domain 合計：列出 10,362 種改法 → 靜態檢查後 9,982 → 合格 3,094 → 選出 268 個。childsnack 只解出 6 題，湊不出 2 條成功和 2 條失敗。

**relax 組**
- 正例（`output_relax/positive/`）：31 個，tidybot 30、hiking 1。其他 Domain 的前提沒有 `not`，和預期一樣做不出正例。
- 反例（`output_relax/negative/`）：130 個案例、260 條反例。每種錯誤每個 Domain 最多 5 個，10 個 Domain 都有：barman 15、childsnack 15、driverlog 13、freecell 10、hiking 10、maze 14、miconic 12、rovers 15、tidybot 13、tpp 13。依錯誤種類：刪前提 50、多加新增效果 41、刪刪除效果 39。260 條反例中，159 條由方法 1 做出，101 條由方法 2 做出。

**驗證**：`verify_cases.py` 用 unified-planning 官方的 PlanValidator 重新檢查全部 1,456 條計畫（正例 299 個案例 × 4 條，加反例 260 條），判斷和我們自己的模擬器完全一致。紀錄在 `verify_all_run.log`。

## 每個案例裡有什麼

```
output/<domain>/<案例編號>/
    domain.pddl     錯誤 Domain
    diff.txt        和正確 Domain 的差異（只有一處）＝標準答案
    case.json       改了什麼、選了哪些計畫、每條計畫的重播結果
    traces/         S1、S2（成功）、F1、F2（失敗）的計畫與題目
output_relax/negative/<domain>/<案例編號>/
    domain.pddl、diff.txt、case.json
    traces/         N1、N2（反例）的計畫與題目
```

每個輸出資料夾還有 `CASES.md`（選中案例總表）和 `summary.md`（每種錯誤列出、擋掉、合格各幾個）。

注意：`diff.txt` 和 `case.json` 是答案。拿這些案例測試找錯方法時，不要把這兩個檔案交給找錯的程式。

## 跑法

需要兩種 Python：
- **一般的 Python 3.8 以上**：`fetch_*.py`、`inject_faults.py`、`merge_negatives.py`、`screen_domains.py`，不用安裝套件。
- **裝了規劃器的 Python**（以下寫成 `python-up`）：`make_plans.py`、`make_negatives.py`、`verify_cases.py`。這裡用的是 Python 3.10、unified-planning 1.3.0、up-fast-downward 0.5.2。

在這個資料夾裡執行：

```powershell
# 1. 取題目（sources/ 已經附上，只有要重新取的時候才需要，而且要先把 PDDLGym 和
#    downward-benchmarks 下載到上一層的 work/ 資料夾，路徑寫在兩支程式開頭）
python fetch_domains.py
python fetch_ipc_domains.py

# 2. 在正確 Domain 上求參考計畫（每題 30 秒，已經存在的不會重算）
python-up make_plans.py

# 3. main 組正例
python inject_faults.py --domains maze rovers driverlog freecell tidybot barman tpp miconic hiking childsnack --per-domain 30 --group main

# 4. relax 組正例
python inject_faults.py --domains maze rovers driverlog freecell tidybot barman tpp miconic hiking childsnack --per-domain 30 --group relax --out output_relax/positive

# 5. relax 組反例：每個 Domain 各跑一次（可以同時開好幾個），再合併
python-up make_negatives.py --domains maze --group relax --per-operator 5 --max-mutants 20 --max-problems 6 --out output_relax_parts/negative/maze
python merge_negatives.py output_relax_parts/negative output_relax/negative

# 6. 用 PlanValidator 重新驗證
python-up verify_cases.py --pos output output_relax/positive --neg output_relax/negative
```

想看某一個改法的每一步中間結果：

```powershell
python-up show_steps.py --domain miconic --mutant "REP-PARAM#28" --neg-mutant "DEL-PRE#16"
```

報告會寫在 `步驟示範/`。

## 每個檔案在做什麼

| 檔案 | 作用 |
|---|---|
| `pddl_mini.py` | 讀 Domain、題目、計畫，記下每條條件在檔案裡的位置；內建模擬器，照計畫一步一步執行 |
| `mutation_operators.py` | 9 種錯誤的定義和分組、怎麼列出改法、怎麼只改一小段文字、靜態檢查 |
| `inject_faults.py` | 正例主程式 |
| `make_negatives.py` | 反例主程式 |
| `add_success_plans.py` | 替反例題目補 2 條成功計畫 S1、S2，挑法和正例一樣 |
| `make_plans.py` | 用 Fast Downward 求參考計畫 |
| `verify_cases.py` | 用 PlanValidator 獨立驗證 |
| `merge_negatives.py` | 合併分開跑的反例結果 |
| `show_steps.py` | 把一個改法的每一步寫成報告 |
| `fetch_domains.py`、`fetch_ipc_domains.py` | 從 PDDLGym 和 IPC 題庫取題目 |
| `screen_domains.py` | 比較候選 Domain 能做出多少合格案例 |

每支程式開頭都有一段【這支程式在做什麼】，每個函式也都有說明。逐項檢查可以用 `程式檢查清單.md`。

## 文件

| 文件 | 內容 |
|---|---|
| `程式參考文獻對照.md` | 程式的哪個地方參考了哪篇論文，哪些是自己的設計 |
| `文獻依據_錯誤種類.md` | 9 種錯誤的文獻依據 |
| `候選Domain_其他論文.md` | 候選 Domain 在哪些論文用過 |
| `正例清單.md` | 268 個正例逐一列出 |
| `程式檢查清單.md` | 全部程式的函式清單 |
| `PROGRESS_MEMORY.md` | 開發過程的紀錄 |
| `screening.md` | 2026-12-09 的 PDDLGym 篩選結果（舊的錯誤分類） |

程式裡凡是參考論文的地方都標了【參考文獻】，自己決定的地方標了【自己的設計】。

## 限制

1. **錯誤集中在少數動作**：常用的動作一改壞，計畫幾乎全部失敗，湊不到 2 條成功，所以留下來的多半是少用的動作。例如 driverlog 有 25/30 個改在 `disembark-truck`，miconic 有 25/30 個改在 `down`，hiking 有 24/28 個改在 `climb`。這一點還沒處理。
2. **只用官方題目**：參考計畫只來自官方題目，題目太難的 Domain（childsnack）做不出案例，題目太相似的 Domain 也做不出來。
3. **反例可能漏找**：方法 1 和方法 2 每題都限時 30 秒，找不到不代表一定沒有反例。只有「直接跳過的改法」是證明過一定沒有反例。
4. **否定前提的宣告**：條件改成否定時，前提裡會出現 `not`。嚴格來說要在 `:requirements` 宣告 `:negative-preconditions`，但為了維持只改一處，程式沒有自動補上，只在 `case.json` 標記出來。
5. **只支援基本 STRIPS**：加上型別、否定前提和常數。遇到 forall、when、or、數值等寫法會直接報錯，不會默默算錯。
6. **舊版資料沒有上傳**：舊版結果（例如 6 種錯誤的版本、隨機走做的反例）只留在本機，見 `.gitignore`。
