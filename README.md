# 自動錯誤注入（PDDLGym）：正例＋反例

給一個正確的 Domain，程式會自動做出很多「只錯一條條件」的錯誤 Domain，再替每個錯誤 Domain 配好測試計畫。測試計畫分兩種，**分開存放**：

| | 定義 | 放在 | 由哪支程式產生 |
|---|---|---|---|
| **正例** | 在正確 Domain 上能成功的計畫。放到錯誤 Domain 上，有的成功（S1、S2）、有的失敗（F1、F2） | `output/` | `inject_faults.py` |
| **反例** | 在錯誤 Domain 上能成功、在正確 Domain 上卻會失敗的計畫（N1、N2） | `output_negative/` | `make_negatives.py` |

兩邊用同一套**變異體編號**（例如 `DEL-PRE#3`），之後如果要合併，靠編號就能對起來。

## 9 種錯誤（照 PDDL Domain 結構分；2026-12-10 從 6 種擴充）

一個 PDDL 動作由兩部分組成：**前提**（什麼情況下可以做）和**效果**（做完之後世界怎麼變）。每種錯誤的文獻依據見 `文獻依據_錯誤種類.md` 的「第三輪」。

| 代號 | 名稱 | 例子 | 方向 | 分組 |
|---|---|---|---|---|
| ADD-PRE | 多加前提 | 新增 `(carry ?obj ?gripper)` | 變嚴格 | main |
| DEL-ADD | 刪新增效果 | `(carry ?obj ?gripper)` → 刪除 | 變嚴格 | main |
| ADD-DEL | 多加刪除效果 | 裝貨時多刪 `(not (at ?truck ?loc))` | 變嚴格 | main |
| REP-PARAM | 換參數 | `(in ?p ?t)` → `(in ?t ?p)`（對調）；`(at ?t ?to)` → `(at ?t ?from)`（換一個） | 兩者皆可能 | main |
| NEG | 條件改成否定 | 前提 `(free ?g)` → `(not (free ?g))`；效果「新增」改成「刪除」 | 兩者皆可能 | main |
| REP-PRED | 換 predicate | `(at ?obj ?loc)` → `(in ?obj ?loc)` | 兩者皆可能 | main |
| DEL-PRE | 刪前提 | `(free ?gripper)` → 刪除 | 變寬鬆 | relax |
| DEL-DEL | 刪刪除效果 | `(not (free ?gripper))` → 刪除 | 變寬鬆 | relax |
| ADD-ADD | 多加新增效果 | 效果多一條 `(at ?obj ?room)` | 變寬鬆 | relax |

- **變嚴格**：錯誤 Domain 允許的事比正確的少。正確的計畫放上去可能會失敗，所以**正例**抓得到。
- **變寬鬆**：錯誤 Domain 允許的事比正確的多。正確的計畫放上去一定還是成功，正例抓不到（前提有 `not` 的 Domain 例外），要靠**反例**。
- **分組**：使用者決定主要實驗先不做變寬鬆的錯誤，所以分成兩組，**分開存放**：
  - `main`（6 種）：正例放 `output/`。
  - `relax`（3 種）：正例放 `output_relax/positive/`，反例放 `output_relax/negative/`。
- 舊版（6 種，含 SWAP）的結果保留在 `output_v2_6types/`（正例）和 `output_negative/`（反例）。
- 這些舊版資料夾和中間產物只留在本機，沒有上傳到 GitHub（見 `.gitignore`）。題目來源和授權見 `sources/來源與授權.md`。

**「只改一條」怎麼保證**：程式直接在原始檔案文字上改那一小段，其他位元組都不動。改完後重新解析，確認和原版比起來真的只差那一條。每個案例都有 `diff.txt`，可以直接看到那一處差異。有型別的 Domain 只產生型別對得上的改法。

## 跑法（照順序）

```powershell
python fault_injection/fetch_domains.py
```
從本機的 PDDLGym 官方倉庫（`work/pddlgym-official-depot`，commit `ab268e4`）把 Domain 和官方題目原封不動複製出來，並記下每個檔案的指紋（sha256）。

```powershell
experiments/depot_faults/.venv_upfd/Scripts/python.exe fault_injection/make_plans.py
```
用 Fast Downward 在**正確** Domain 上替每一題求一條「參考計畫」，每題最多 30 秒。要用這個 Python，因為只有它裝了規劃器。

```powershell
python fault_injection/inject_faults.py --per-domain 30 --group main
python fault_injection/inject_faults.py --per-domain 30 --group relax --out fault_injection/output_relax/positive
```
**正例**，main 組輸出到 `output/`，relax 組輸出到 `output_relax/positive/`。

```powershell
experiments/depot_faults/.venv_upfd/Scripts/python.exe fault_injection/make_negatives.py
```
**反例**，輸出到 `output_negative/`。這一步要呼叫規劃器，比較慢。可以用 `--group relax --out ...` 只做變寬鬆那一組，每個 Domain 各開一個程式同時跑，最後用 `merge_negatives.py <各 Domain 的資料夾> <輸出資料夾>` 合併。

```powershell
experiments/depot_faults/.venv_upfd/Scripts/python.exe fault_injection/verify_cases.py
```
用 unified-planning 官方的 PlanValidator 把正例和反例全部再驗一次，確認我們自己的模擬器沒有算錯。

另外還有 `python fault_injection/screen_domains.py`（選用），用來比較候選 Domain 適不適合。

## 每個檔案在做什麼

| 檔案 | 作用 |
|---|---|
| `pddl_mini.py` | 讀寫 PDDL，加上模擬器（照計畫一步一步執行，看卡在哪一步） |
| `mutation_operators.py` | 9 種錯誤的定義、分組、怎麼改出錯誤 Domain、怎麼檢查改得對 |
| `inject_faults.py` | 正例主程式（步驟 1～7 寫在檔案開頭） |
| `make_negatives.py` | 反例主程式（兩種產生方法寫在檔案開頭） |
| `verify_cases.py` | 用 PlanValidator 獨立驗證 |
| `fetch_domains.py`、`make_plans.py`、`screen_domains.py` | 準備資料、挑 Domain |

每支程式開頭都有一段【這支程式在做什麼】，函式裡也有逐段的說明。

## 正例怎麼做（`inject_faults.py`）

1. 列出所有變異體。
2. 做靜態檢查。
3. 把全部參考計畫拿到錯誤 Domain 上重播。
4. 判定是否合格：至少 2 條成功、2 條失敗。
5. 每種錯誤每個 Domain 抽 2 個，盡量分散在不同動作上，隨機種子固定。
6. 挑計畫：照題號順序取最前面的 2 條成功和 2 條失敗。

失敗計畫另外標上**表現**：

| 表現 | 意思 |
|---|---|
| 當場失敗 | 被改的是前提，計畫就卡在被改的那個動作 |
| 延後失敗 | 被改的動作先順利執行，卻留下錯的狀態，後面另一步才卡住 |
| 終點失敗 | 每一步都能執行，但目標沒達成 |

`output/<domain>/catalogue.csv` 列出所有變異體和判定結果，包括沒選中的。

## 反例怎麼做（`make_negatives.py`）

每個錯誤 Domain、每道題目（從檔案最小的開始），依序試兩種方法：

1. **直接規劃**：請規劃器在錯誤 Domain 上解官方題目。錯誤 Domain 比較寬鬆時，規劃器常會「走捷徑」，用到正確 Domain 不允許的步驟。
2. **先找漏洞，再走到終點**：
   - 從初始狀態出發，同時在兩個 Domain 裡走。只要遇到「錯誤 Domain 允許、正確 Domain 不允許」的步驟，就走那一步；遇不到就隨機走一步，再繼續找。
   - 找到漏洞後，從那個狀態請規劃器在錯誤 Domain 上走到原本的目標。

最後一定再檢查一次：錯誤 Domain 上成功、正確 Domain 上失敗，才算反例。每個案例要 2 條反例，取自不同題目。`case.json` 記錄每條反例是用哪個方法做出來的，以及它在正確 Domain 上卡在第幾步、哪個條件不成立。

**直接跳過的變異體**：如果 Domain 的前提裡完全沒有 `not`，ADD-PRE 和 DEL-ADD 可以證明一定沒有反例，所以直接跳過，不浪費時間。證明寫在 `provably_no_negative()` 的說明裡。前提有 `not` 的 Domain 不會跳過，照常去試。

## 目前結果（2026-12-09）

每種錯誤、每個 Domain 最多做 2 個案例。下表是做出的案例數，寫法是「正例／反例」：

| 錯誤 | 方向 | maze | manymiconic | manygripper |
|---|---|---|---|---|
| DEL-PRE 刪前提 | 變寬鬆 | 0／2 | 0／2 | 0／2 |
| ADD-PRE 多加前提 | 變嚴格 | 2／0 | 2／0 | 0／0 |
| DEL-ADD 刪新增效果 | 變嚴格 | 2／0 | 1／0 | 1／0 |
| DEL-DEL 刪刪除效果 | 變寬鬆 | 0／2 | 0／2 | 0／2 |
| NEG 條件改成否定 | 兩者 | 2／0 | 2／2 | 1／2 |
| SWAP 參數對調 | 兩者 | 2／2 | 1／0 | 0／2 |

- 正例 16 個案例，每個 4 條計畫；反例 20 個案例，每個 2 條反例。
- 結果和預期一致：變寬鬆的錯誤（DEL-PRE、DEL-DEL）只有反例做得出來，變嚴格的錯誤（ADD-PRE、DEL-ADD）只有正例做得出來。所以 6 種錯誤每一種都至少有一邊測得到。
- `verify_cases.py` 驗證：全部 104 條計畫，PlanValidator 的判斷和我們的模擬器完全一致。
- maze 的 51 題中，只求出 41 條參考計畫，剩下的題目規劃器太慢，所以中途停掉。之後如果再跑 `make_plans.py` 把它們補齊，正例和反例都要重跑，數字可能會變。
- manygripper 的正例只有 2 個，因為它的官方題目很相似，見下一節。

## 用哪三個 Domain、為什麼

用 maze（迷宮）、manymiconic（電梯）、manygripper（機器人搬球）。

最初憑直覺選了 Gripper、Newspapers，但它們的官方題目太相似：一個錯誤不是讓全部正例失敗，就是全部成功，湊不出「2 成功＋2 失敗」。所以後來改用 `screen_domains.py` 把 PDDLGym 裡符合條件的 11 個 Domain 都算一遍，條件是基本 STRIPS 寫法、沒有 Gym 專用的動作 predicate、官方題目至少 10 題。結果在 `screening.md`。

不能用的 Domain：

| Domain | 原因 |
|---|---|
| gripper、newspapers、blocks_medium | 題目太相似 |
| manyferry | 只做得出 1 個合格案例 |
| footwear、spannerlearning | unified-planning 讀不懂題目 |
| manygrid | 每題都在 30 秒內解不出來 |

## 限制

1. 正例只用官方題目，所以效果類錯誤的正例案例偏少，也容易集中在同一個動作上。
2. 條件改成否定時，前提裡會出現 `not`。嚴格來說要在 `:requirements` 宣告 `:negative-preconditions`，但為了維持「只改一處」，程式沒有自動補上，只在 `case.json` 標記出來。
3. 模擬器只支援基本 STRIPS（加型別和否定前提）。遇到 forall、when 等寫法會直接報錯，不會默默算錯。
4. 反例的「找漏洞」用的是隨機走，找不到不代表一定沒有反例。只有上面那兩種直接跳過的情況，是保證沒有反例。
