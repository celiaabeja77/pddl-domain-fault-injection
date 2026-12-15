# 其他論文用過的 Domain（開發用候選）

日期：2026-12-09。

**原則**：Lin et al. 2025 的 benchmark 要留到最後當測試集，所以開發階段不能用它的 Domain，以免針對它調參數（overfitting）。

## Lin 2025 用了哪些 Domain（要避開）

根據專案裡的官方 benchmark（`experiments/lin2025_reproduction_2026-10-30/source/official/`）：

- **隨機錯誤組，15 個**：floortile、freecell、ged、hiking（IPC 2014 版）、logistics00、logistics98、mprime、scanalyzer、slitherlink、sokoban、tetris、thoughtful、tidybot、woodworking08、woodworking11。
- **手工錯誤組，3 個**：blocksworld 兩個版本、gripper。

**注意：目前已經和 Lin 2025 重疊的地方**

- **manygripper**：PDDLGym 的 gripper 和 Lin 手工組的 Gripper 是同一個 Domain（predicate 和動作都一樣）。如果 Lin 要當測試集，manygripper 最好換掉。
- **Logistics（H30）**：Lin 的隨機組有 logistics00 和 logistics98。H30 已經用 Logistics 開發過方法，最後拿 Lin 的 Logistics 來測時要說明這一點，或在報告裡把它分開看。
- PDDLGym 的 hiking（walk／climb）和 Lin 的 hiking-opt14 名稱一樣，但內容是不同的 Domain，不衝突。

## 其他論文用過、Lin 2025 沒用的 Domain

| 論文 | 用了哪些 Domain（＊＝Lin 2025 也有，要避開） | 怎麼確認的 |
|---|---|---|
| Juba, Le, Stern 2021，*Safe Learning of Lifted Action Models*，KR 2021（[arXiv 2107.04169](https://arxiv.org/abs/2107.04169)） | Blocks＊、Depot、Ferry、Floortile＊、Gripper＊、Hanoi、Npuzzle、Parking、Satellite、Sokoban＊、Spanner、Transport | 讀了論文的 Table 2 |
| Aineto, Jiménez, Onaindia 2018，*Learning STRIPS Action Models with Classical Planning*，ICAPS 2018（[arXiv 1903.01153](https://arxiv.org/abs/1903.01153)） | Blocks＊、Driverlog、Ferry、Floortile＊、Grid、Gripper＊、Hanoi、Miconic、Satellite、Transport、Visitall、Zenotravel | 讀了論文的 Table 1、2 |
| Pozanco et al. 2026，*Planning Task Shielding*（[arXiv 2604.07042](https://arxiv.org/abs/2604.07042)），未經同儕審查 | Blocksworld＊、Rovers、Satellite、TPP、Depot | 讀了論文的實驗設定 |

Gragera et al. 2023 的 demo 論文只用 Blocksworld 當例子；它的正式論文（ICAPS 2023）沒讀到全文，不知道用了哪些 Domain。

## 建議的候選

| Domain | 幾篇用過 | 建議 | 理由 |
|---|---|---|---|
| Satellite | 3 | 優先 | 三篇都用過；動作有好幾個；題目大小差很多 |
| Ferry | 2 | 優先 | 搬運類，和 Logistics 像。PDDLGym 版只做得出 1 個合格案例，但 IPC 版題目不同，值得再試 |
| Transport | 2 | 優先 | 搬運類，有容量限制 |
| Depot | 2 | 已做過 | 專案已有 D1～D3 |
| Miconic | 1 | 已在用 | 目前的 manymiconic |
| Driverlog、Zenotravel、Rovers、TPP、Parking、Spanner、Grid | 1 | 備選 | 各只有一篇用過 |
| Hanoi、Visitall、Npuzzle | 1～2 | 不建議 | 只有一個動作，定位「哪個動作錯」沒有意義（Aineto 2018 也因為這樣把 Hanoi、Visitall 從部分實驗排除） |

## 還沒做的

這些 Domain 不在 PDDLGym 裡，要從 Fast Downward 的 benchmark 庫（[aibasel/downward-benchmarks](https://github.com/aibasel/downward-benchmarks)，Lin 2023、2025 也是從這裡取的）下載。

下載後要先用 `screen_domains.py` 篩一次，確認：

- 程式讀得懂，例如有沒有 `:constants`。目前的程式還不支援 `:constants`。
- 題目夠多樣，湊得出「2 成功＋2 失敗」。
