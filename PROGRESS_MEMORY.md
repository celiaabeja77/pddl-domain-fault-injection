# 自動錯誤注入：進度記憶（2026-12-09）

從開始到現在，做過的事和發現，照時間順序整理。最後一節是目前卡在哪裡、還有哪些事要決定。

---

## 一、起點：為什麼要做

- 以前的錯誤 Domain 是人工一個一個改的。例如 Logistics H30：30 個 Domain，每個只改一條 Assertion，配 2 條成功、2 條失敗的 Trace。Depot 的 D1～D3 也是人工做的。
- 你想改成**程式自動產生錯誤 Domain**，不用再一個一個手動改。
- 決定：
  - 錯誤照 **PDDL 結構**分類，也就是錯在前提還是效果、做了什麼改動。
  - 「當場失敗／延後失敗」這類表現當成第二層分類。
  - Domain 用 **PDDLGym**。
  - 程式要有**很詳細的中文註解**。

## 二、程式（全部在 `fault_injection/`）

| 檔案 | 做什麼 |
|---|---|
| `fetch_domains.py` | 從本機的 PDDLGym 官方倉庫（commit `ab268e4`）原封不動取出 Domain 和官方題目，並記下 sha256 |
| `make_plans.py` | 用 Fast Downward 在**正確** Domain 上求「參考計畫」，每題最多 30 秒 |
| `pddl_mini.py` | 讀寫 PDDL，加上模擬器（照計畫一步一步執行，看卡在哪一步） |
| `mutation_operators.py` | 錯誤種類的定義、怎麼改出錯誤 Domain、怎麼檢查只改了一條 |
| `inject_faults.py` | **正例**主程式，輸出到 `output/` |
| `make_negatives.py` | **反例**主程式，輸出到 `output_negative/` |
| `verify_cases.py` | 用 unified-planning 的 PlanValidator 獨立再驗一次 |
| `screen_domains.py` | 比較候選 Domain 適不適合 |
| `README.md` | 使用說明 |

每支程式開頭都有【這支程式在做什麼】的說明，逐段也有註解。

**「只改一條」怎麼保證**：程式直接在原始檔文字上改那一小段，其他位元組都不動。改完後重新解析，確認只差那一條；每個案例都附 `diff.txt`。

## 三、錯誤種類的演變

1. **第一版，14 種**：照 PDDL 結構分得很細，例如刪前提、多加前提、前提換 predicate、換參數、參數對調、正負寫反，效果也各有一套。
2. **第二版，6 種**（你在電話裡指定的，**程式目前用這版**）：
   - 刪前提
   - 多加前提
   - 刪新增效果
   - 刪刪除效果
   - 條件改成否定
   - 參數對調
3. **查文獻後的建議，還沒改程式**：改成 Lin et al. 2025 的 6 種：
   - 變寬鬆 3 種：刪前提、刪刪除效果、多加新增效果；
   - 變嚴格 3 種：多加前提、多加刪除效果、刪新增效果。

   和現在的版本相比，要拿掉「條件改成否定」「參數對調」（找不到文獻依據），補上「多加新增效果」「多加刪除效果」。

## 四、Domain 的選擇

- 一開始憑直覺選了 Gripper、Newspapers、Miconic。結果 **Gripper 和 Newspapers 一個合格案例都做不出來**。
  - 原因是官方題目太相似：同一個錯誤不是讓全部計畫失敗，就是讓全部都成功，湊不出「2 成功＋2 失敗」。
- 所以改用數據挑：從 PDDLGym 篩出 11 個候選，條件是基本 STRIPS 寫法、沒有 Gym 專用的動作 predicate、題目至少 10 題，並排除 Logistics 和 Depot。
- **選了 maze、manymiconic、manygripper**，hiking 當備選。
- 不能用的：
  - gripper、newspapers、blocks_medium：題目太相似；
  - manyferry：只有 1 個合格；
  - footwear、spannerlearning：規劃器讀不懂題目（物件名稱重複、名稱以數字開頭）；
  - manygrid：每題 30 秒內都解不出來。
- maze 的參考計畫只求出 41／51 條，剩下的太慢，中途停掉了。

## 五、正例和反例

- **正例**＝在正確 Domain 上能成功的計畫。放到錯誤 Domain 上，還能成功的當 S1、S2，失敗的當 F1、F2。和 H30 的格式一樣。
- **反例**＝在錯誤 Domain 上能成功、在正確 Domain 上會失敗的計畫（N1、N2）。
  - 程式先試「直接在錯誤 Domain 上規劃」，不行再試「先找漏洞，再規劃走到終點」。
  - 依你的要求，**反例另外放在 `output_negative/`，沒有和正例混在一起**。兩邊用同一套變異體編號（例如 `DEL-PRE#3`），以後要合併可以對起來。
- 失敗的表現分三種：
  - 當場失敗：被改的前提就卡在那一步；
  - 延後失敗：被改的動作先做完，後面另一步才卡住；
  - 終點失敗：每一步都能做，但目標沒達成。

## 六、目前的結果（用現行 6 種錯誤）

| 錯誤 | 方向 | maze | manymiconic | manygripper |
|---|---|---|---|---|
| 刪前提 | 變寬鬆 | 0／2 | 0／2 | 0／2 |
| 多加前提 | 變嚴格 | 2／0 | 2／0 | 0／0 |
| 刪新增效果 | 變嚴格 | 2／0 | 1／0 | 1／0 |
| 刪刪除效果 | 變寬鬆 | 0／2 | 0／2 | 0／2 |
| 條件改成否定 | 兩者 | 2／0 | 2／2 | 1／2 |
| 參數對調 | 兩者 | 2／2 | 1／0 | 0／2 |

（寫法是「正例案例數／反例案例數」）

- 正例 16 個案例，每個 4 條計畫；反例 20 個案例，每個 2 條反例。
- PlanValidator 驗證：104 條計畫全部和我們的模擬器判斷一致。
- 前提類錯誤在正例上全部是「當場失敗」；效果類幾乎都是「延後失敗」。

## 七、重要發現

1. **變寬鬆的錯誤，正例永遠測不出來。** 刪前提、刪刪除效果、多加新增效果只會讓 Domain 允許更多事，原本能成功的計畫一定還是成功。數據證實了這一點：這幾種錯誤在三個 Domain 的正例都是 0 個。
2. **文獻也這樣說。**
   - Lin 2023 只用正計畫，所以只能修變嚴格的錯誤。
   - Lin 2025 加入反例（counter-example plan，定義和我們的反例一樣），才處理得了變寬鬆的錯誤。
   - 綜述（IJCAI 2025）也說，修復方法從來不需要「加前提」。
3. **其他論文處理變寬鬆錯誤的五種做法**：給反例、拿到模擬器測試、指定不該發生的狀態、保守學習（寧可太嚴）、靠名稱讓 LLM 猜。細節在 `文獻依據_錯誤種類.md`。
4. **「條件改成否定」和「參數對調」找不到文獻依據**，查過的 PDDL 論文都沒有把它們當成一種錯誤。
5. **Domain 適不適合，要看官方題目夠不夠多樣**，只看 Domain 檔看不出來。
6. 兩個技術問題，都已處理：
   - Fast Downward 會把暫存檔寫在目前資料夾，同時跑好幾個會互相蓋掉。已改成每次執行都用自己的暫存資料夾。
   - 在前提完全沒有 `not` 的 Domain 裡，「多加前提」和「刪新增效果」可以證明不會有反例，所以產生反例時直接跳過。

## 八、文獻（細節在 `文獻依據_錯誤種類.md`）

**主要依據**：
- Lin et al. AAAI 2025：錯誤種類、反例定義；
- Lin et al. AAAI 2023：只用正計畫的限制；
- Bercher et al. IJCAI 2025 綜述。

**其他參考**：
- Gragera et al. ICAPS 2023：只讀了摘要；
- Sleath & Bercher PRICAI 2023：看檔案就能抓到的錯誤；
- Karimi Bavandpour & Bercher 2026（arXiv）；
- Beriachvili & Bit-Monnot ICAPS 2026：只讀了摘要；
- Pozanco et al. 2026（arXiv）；
- Juba, Le, Stern KR 2021。

另外寫了一份給其他 AI 查文獻用的 prompt（精簡版），在對話裡。

## 九、和 Lin 2025 benchmark 的關係（避免 overfitting）

- 你打算把 Lin 2025 的 benchmark 留到最後當測試集，所以開發時不要照著它的 Domain 調。
- **已經重疊的地方**：
  - manygripper 和 Lin 手工組的 Gripper 是同一個 Domain；
  - H30 的 Logistics 也在 Lin 的隨機組裡（logistics00、logistics98）。
- 其他論文用過、Lin 沒用的 Domain 大約有 15 個。優先建議 **Satellite、Ferry、Transport**，細節在 `候選Domain_其他論文.md`。**還沒下載、還沒測。**

---

## 十、目前卡在哪裡：待決定的事

**2026-12-09 你的決定**：反例先不決定要不要用，**目前只做正例**（`output/`，每案 S1、S2 在錯誤 Domain 上成功，F1、F2 失敗；四條在正確 Domain 上都成功）。`output_negative/` 保留不動，先不使用。

1. **要不要用反例？** 你目前想先專注在正例。
   - 如果只用正例，「刪前提、刪刪除效果、多加新增效果」這三種變寬鬆的錯誤做不出案例，論文裡要寫成限制。Lin 2023 也是這樣，有文獻可以支持。
   - 反例程式已經做好，放在另一個資料夾，不影響正例。以後要加，隨時可以加。
2. **錯誤種類要不要改成 Lin 2025 的 6 種？** 拿掉「條件改成否定」「參數對調」，或保留但標成「無文獻依據」。
3. **開發用的 Domain 要不要換？**
   - manygripper 和 Lin 的測試集重疊；
   - 要不要下載 Satellite、Ferry、Transport 來篩選。
4. **LOCM 那邊要改多少？** 還沒評估。要看那邊的程式怎麼讀錯誤 Domain 和 Trace。這次的輸出格式（每案 S1、S2、F1、F2 加上 `case.json`）是照 H30 的格式做的，但還沒有實際接接看。
5. **maze 的參考計畫**只求出 41／51 條。如果之後補齊，正例和反例都要重跑。

**還沒做的**：錯誤定位（SBFL／LOCM）還沒接上這批自動產生的錯誤 Domain；所有東西都還沒 commit。

## 十一、2026-12-09 晚：加 Domain、目標每個 Domain 約 30 個正例（做到一半）

- 新增 `fetch_ipc_domains.py`：從 Fast Downward benchmark 庫（commit `e21d49c`，本機在 `work/downward-benchmarks-src/repo`）取出 satellite、driverlog、zenotravel、rovers、tpp、miconic。
  - 被排除：transport、parking、nomystery（有 :functions）、storage（either 型別）、childsnack（:constants）、grid（只有 5 題）、zenotravel（官方檔有筆誤 `(aircraft?a)`，規劃器讀不懂）。
- `inject_faults.py` 新增 `--per-domain N`：每個 Domain 抽滿 N 個，各種錯誤輪流拿。還沒正式跑，`output/` 仍是舊的 16 個案例。
- 參考計畫在背景求解中（每題 30 秒）。部分計畫時的合格數（2 成功＋2 失敗）：
  - driverlog 52、rovers 76、tpp 21、maze 80、hiking 13 → 可望到 30（tpp、hiking 可能不夠）。
  - satellite 0、miconic 0、manymiconic 7、manygripper 2：題目太相似（錯誤不是讓全部計畫失敗，就是全部成功）。
- **下一步**：等計畫求完 → `python fault_injection/inject_faults.py --domains maze driverlog rovers tpp --per-domain 30` → `verify_cases.py`。注意這會覆蓋 `output/` 的舊案例。
- 合格的幾乎都是「多加前提」；要讓其他錯誤種類也夠多，可能要更多樣的題目（例如自己產生題目）。
- **計畫已全部求完（最終合格數）**：rovers 79、driverlog 52、tpp 21、miconic 19（150 題全解出）、satellite 0（27 題）。加上舊的 maze 80、hiking 13。
  - 能到 30 個：maze、rovers、driverlog。能到 20 個：tpp。不到 20：miconic 19、hiking 13。

## 十二、2026-12-10：正例擴充到每個 Domain 20～30 個

- 舊的 16 個案例搬到 `output_v1_16cases/`（沒刪）。
- 新的 `output/`：`python fault_injection/inject_faults.py --domains maze rovers driverlog tpp miconic hiking --per-domain 30`
  - maze 30、rovers 30、driverlog 30、tpp 21、miconic 19、hiking 13，共 143 個案例。
  - 種類很偏：「多加前提」最多（rovers 22／30）；「刪前提」「刪刪除效果」0 個（正例測不出變寬鬆錯誤）。
- manygripper 沒放進來（和 Lin 2025 的 Gripper 重疊，而且只有 2 個合格）。
- 文獻：其他 AI 查到的 10 篇已核對，寫在 `文獻依據_錯誤種類.md`。重點：DrPDDL（DX 2026）有「正負寫反」，是唯一支持 NEG 的文獻。

## 十三、2026-12-10：加入 Freecell、Barman、Childsnack、Tidybot（進行中）

- 你指定：牌類加 Freecell；生活化加 ALFWorld、Barman、Childsnack、Tidybot；照之前的方式做正例和反例。
- 來源：Fast Downward 官方 benchmark 庫（commit `e21d49c`），逐位元組核對過 sha256。
  - Barman 用 sat14 版（2011 版有計算成本的寫法，程式讀不懂）。
  - Childsnack 有 `:constants`，`pddl_mini.py` 和 `make_negatives.py` 已加入支援。
  - Tidybot 把 `cart` 同時當型別和 predicate，規劃器原本報錯；`make_plans.py` 已關掉這個檢查。
- **ALFWorld 沒做**：用了 or、forall、when、成本計算等進階寫法，程式不支援，題目也要另外下載大檔。你同意先不用。
- **注意**：Freecell、Tidybot 也在 Lin 2025 的 benchmark 裡（你打算留作最後的測試集），之後要決定是否排除。
- 參考計畫：freecell 73、barman 19、childsnack 6（其他題 30 秒內解不出）、tidybot 重跑中。
- 案例編號前綴統一放在 `inject_faults.py` 的 PREFIX，`make_negatives.py` 直接引用。
- 還沒做：產生正例與反例、驗證。

## 十四、2026-12-10 晚：10 個 Domain 的正例與反例

**正例（`output/`，已用 PlanValidator 驗證 904 條計畫，全部一致）**

| Domain | 案例 | 多加前提 | 刪新增效果 | 刪刪除效果 | 條件改否定 | 參數對調 |
|---|---|---|---|---|---|---|
| maze | 30 | 11 | 4 | 0 | 11 | 4 |
| rovers | 30 | 22 | 3 | 0 | 5 | 0 |
| driverlog | 30 | 18 | 2 | 0 | 7 | 3 |
| freecell | 30 | 8 | 8 | 0 | 7 | 7 |
| tidybot | 30 | 6 | 6 | 6 | 6 | 6 |
| barman | 23 | 12 | 2 | 0 | 9 | 0 |
| tpp | 21 | 15 | 3 | 0 | 3 | 0 |
| miconic | 19 | 12 | 1 | 0 | 5 | 1 |
| hiking | 13 | 7 | 1 | 0 | 5 | 0 |
| childsnack | 0 | — | — | — | — | — |

- 共 226 個案例。「刪前提」在所有 Domain 都是 0（正例測不出變寬鬆錯誤）。
- tidybot 有 6 個「刪刪除效果」：因為它的前提裡有 not，一個該刪沒刪的事實會讓後面的 (not ...) 前提不成立。
- childsnack 0 個：只解出 6 題，每個錯誤都讓 6 條計畫「全部成功」或「全部失敗」。

**反例（每種錯誤最多 5 個；先放在 `output_negative_parts/<Domain>/`，全部完成後用 `merge_negatives.py` 合併成 `output_negative/`）**

maze 14、rovers 16、driverlog 20、tpp 17、miconic 14、hiking 12、freecell 21、barman 16、childsnack 16；tidybot 跑很久（前提有 not，不能跳過任何錯誤種類），進行中。舊的反例在 `output_negative_v1/`。

**這次修正的程式問題**
- `mutation_operators.py`：常數（kitchen）查不到型別 → 改從 `domain.constants` 查；`all_atoms` 改成逐位置挑參數（結果與舊版完全相同，已驗證）。
- `pddl_mini.py`：Tidybot 自己宣告了 `object` 型別 → 原本會無限迴圈，且被誤當成「什麼都能放」的最上層型別，產生型別錯誤的錯誤 Domain（PlanValidator 抓到）。改成：Domain 自己宣告 object 時，object 是普通型別。其他 9 個 Domain 不受影響。
- `make_negatives.py`：`--out` 用相對路徑時，結果被寫進暫存資料夾後一起刪掉（遺失過一批）→ 改成先轉絕對路徑。
- `make_plans.py`、`verify_cases.py`：允許同一個名字同時當型別和 predicate（Tidybot 的 cart）。

### 十四之二：全部完成（2026-12-11 凌晨）

- 反例已合併到 `output_negative/`，共 160 個案例（每案 2 條反例）：tidybot 23、freecell 20、driverlog 19、tpp 16、barman 15、childsnack 15、rovers 15、maze 13、miconic 13、hiking 11。
  - 主要是「刪前提」「刪刪除效果」「條件改成否定」；tidybot 因為前提有 not，連「刪新增效果」也做得出反例。
- **PlanValidator 驗證：正例 904 條＋反例 320 條＝1224 條，全部一致。**
- 驗證時又抓到一個問題並已修正：「先找漏洞」的隨機走動，挑參數時沒檢查型別（tpp 有 3 條反例把 market 填進要 depot 的位置）。`make_negatives.py` 已加入型別檢查，tpp 反例已重做。
- 合併用新程式 `merge_negatives.py`。舊版正例在 `output_v1_16cases/`，舊版反例在 `output_negative_v1/`。

### 十四之三、決定：保留 Freecell 和 Tidybot（2026-12-10）

- 你決定：Freecell 和 Tidybot 雖然也在 Lin 2025 的 benchmark 裡，**先保留**在我們的 10 個 Domain 中。
- 之後拿 Lin 2025 當最後測試集時，要記得這兩個 Domain 有重疊：調整方法時看過它們的結果，所以報告時要註明，或在最終測試時把這兩個分開算。

## 十五、2026-12-10：第三輪文獻，錯誤種類可能擴充到 9 種

- 你問：SWAP 有沒有人用？6 種是不是太少？
- 結果（細節在 `文獻依據_錯誤種類.md` 的「第三輪」）：
  - **DrPDDL 的「換參數」錯誤，例子就是 `(edge ?from ?to)` → `(edge ?to ?from)`，SWAP 有依據了**；它的「效果正負寫反」也支持 NEG。
  - Text2World 把「參數順序寫反」列為 LLM 的語意錯誤例子；LLM 最常錯在前提或效果少了或寫錯（各約 3 成）。
  - Guan 2023：專家修 GPT-4 的 Domain 時，會「換掉用錯的 predicate」。
- H30 的 10 類裡，大約一半做不出來（換參數、換 predicate、多加刪除效果）。
- 建議改成 9 種：Lin 2025 的 6 種＋換參數（SWAP 擴大）＋正負寫反＋換 predicate。**等你決定，還沒改程式。**

## 十六、2026-12-10 晚：9 種錯誤已經做好，分成「主要」和「變寬鬆」兩組

- 你決定：9 種都做，但「只會變寬鬆」的 3 種（刪前提、多加新增效果、刪刪除效果）另外放，**目前的主要工作先不碰變寬鬆的錯誤**。
- 程式改動：
  - `mutation_operators.py`：9 種錯誤；舊的 SWAP 併進「換參數」（REP-PARAM，分「對調」和「換一個」）；新增「多加新增效果」「多加刪除效果」「換 predicate」。每種錯誤有分組（main／relax）。舊錯誤種類的編號沒有變（10 個 Domain 都比對過）。
  - 靜態檢查修正：只擋「這次改動新造成的」矛盾（Rovers 原本就有同時新增又刪除的寫法，舊版會全部擋掉）。
  - `inject_faults.py`、`make_negatives.py` 加 `--group main|relax|all`。`make_negatives.py` 的「保證沒有反例」也包含「多加刪除效果」。
- 結果：
  - **主要組正例 `output/`：268 個案例**（childsnack 0、hiking 28、其他 8 個 Domain 各 30）。換參數 46 個（對調 6、換一個 40）。
  - 變寬鬆組正例 `output_relax/positive/`：31 個（tidybot 30、hiking 1；其他 Domain 0，和理論一致：沒有 not 前提的 Domain，變寬鬆的錯誤做不出正例）。
  - 變寬鬆組反例 `output_relax/negative/`：134 個（每個 Domain 8～15 個）。
  - 舊的 6 種版本正例在 `output_v2_6types/`（226 個）；舊反例 `output_negative/`（160 個，含 SWAP）保留沒動。
- 主要組的反例還沒重做（主要組幾乎都是變嚴格的錯誤，反例只有換參數、條件改成否定、換 predicate 做得出來）。
- **PlanValidator 驗證（2026-12-10 晚）：主要組正例＋變寬鬆組正例＋變寬鬆組反例，共 1464 條計畫，全部一致。** 紀錄在 `verify_all_run.log`。

### 十六之二、檢查用的工具（2026-12-10 晚）

- 所有程式的每個函式都補上中文說明；`程式檢查清單.md` 列出 10 個檔案、83 個函式，可逐項打勾。
- 新增 `show_steps.py`：挑一個 Domain、一個改法，把每一步的中間結果寫成報告（`步驟示範/`）。
  示範：miconic，正例 REP-PARAM#28（down 的 (above ?f2 ?f1) 對調，即案例 MC-17），反例 DEL-PRE#16（down 刪掉 (lift-at ?f1)，即 MC-N03）。報告結果和正式程式一致。

### 十六之三、發現的問題：案例集中在少數動作（2026-12-10 晚，還沒處理）

- 新增 `正例清單.md`：268 個正例逐一列出（Domain、錯誤種類、動作、原本 → 改成、成功／失敗數）。
- 整理時發現：driverlog 有 25/30 個改在 disembark-truck，miconic 有 25/30 改在 down，hiking 有 24/28 改在 climb，tpp 有 29/30 改在 buy、load、unload。
- 原因：合格條件要「至少 2 條成功」，常用動作一改壞，所有計畫一起失敗，被淘汰；留下來的多半改在少用的動作。
- 後果：成功或失敗幾乎只取決於計畫有沒有用到那個動作，SBFL 可能太容易。miconic 有 26/30 個案例的成功／失敗都是 2／148（同一組計畫）。
- 可能的處理：(1) 抽樣時每個動作設上限（但合格的本來就集中，設上限會讓案例變少）；(2) 增加題目讓計畫更多樣；(3) 接受，報告時註明。尚未決定。


## 十七、2026-12-11：反例改成 Lin 2025 的做法；程式標註參考文獻

- **為什麼改**：舊做法的第二種方法是「隨機走、碰到漏洞就停」，會繞路（最多第 40 步才碰到漏洞）。使用者要求改成 Lin 2025 的做法。
- **第一版**（只用改寫方法：把「找反例」改寫成規劃題目）：改寫後題目變兩倍大，barman、freecell、tidybot 在 30 秒內解不出來（0 個案例）。Lin 2025 每題給 15 分鐘。
- **定案**（使用者選）：先直接在錯誤 Domain 上規劃，做不出反例才用改寫方法。舊結果備份在 `output_relax/negative_v1_randomwalk/`。
- **新結果** `output_relax/negative/`：130 個案例（舊 134；freecell 15→10、tidybot 14→13、hiking 8→10，其他一樣）。260 條反例：直接規劃 159、改寫方法 101。
  改寫方法那部分和舊的隨機走比：違規步數最大 40→24、≥10 步的 42→30、計畫長度中位 12→9、最長 249→52；但「最後一步才違規」12→55（規劃器常先把任務做完再多做一步違規動作；Lin 2025 公開的反例也常這樣，freecell 60 條有 51 條）。
- **驗證**：`verify_cases.py` 全部一致，共 1456 條計畫。
- **Lin 2025 的程式**：GitHub 修復器和 Zenodo benchmark 都沒有反例產生器，只能照論文自己寫。
- **參考文獻標註**：程式裡加【參考文獻】／【自己的設計】，總表在 `程式參考文獻對照.md`。之後寫程式參考到論文都要標。
- **還沒做**：`程式檢查清單.md` 的行號要重新產生（make_negatives.py 改過）。
