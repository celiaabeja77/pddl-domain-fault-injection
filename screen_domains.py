# -*- coding: utf-8 -*-
"""
【這支程式在做什麼】—— 用數據挑 Domain
對每個候選 Domain，跑一次完整的錯誤注入分析（不輸出案例，只算數字），
看它「能做出多少合格的錯誤 Domain」，用來決定要拿哪些 Domain 做實驗。
（最早打算挑 2～3 個，後來擴充到 10 個。）

【為什麼需要這一步】
一開始憑直覺選了 Gripper，結果一個合格案例都沒有：
Gripper 的 20 道官方題目結構全部一樣（球都在 A 房間、都要搬到 B 房間），
所以一個錯誤不是讓「全部」計畫失敗，就是「全部」成功，
永遠湊不出「2 條成功＋2 條失敗」。
可見一個 Domain 適不適合，要看它的「官方題目夠不夠多樣」，只看 Domain 檔看不出來。

【看哪些數字】
  有合格案例的錯誤種類數：全部錯誤種類裡（目前 9 種），有幾種至少做得出 1 個合格案例。
                          越多越好，代表各種錯誤都能被公平地比較。
  合格總數：全部合格的變異體個數。
  參考計畫數：規劃器在官方題目上解出了幾條計畫。

【執行方式】（先跑 fetch_domains.py 和 make_plans.py）
    python fault_injection/screen_domains.py
輸出：fault_injection/screening.md
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
from inject_faults import analyse_domain  # noqa: E402
from mutation_operators import OPERATORS  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def main():
    """
    主程式：篩選 Domain。對每個候選 Domain 跑一次 analyse_domain，
    看每種錯誤有沒有做得出合格的正例，結果寫到 screening.md（做得出越多種錯誤的排越前面）。
    """
    names = sys.argv[1:] or sorted(p.name for p in (HERE / "sources").iterdir()
                                   if (p / "plans").is_dir())
    rows = []
    for name in names:
        domain, pool, catalogue, qualified, stats = analyse_domain(name, 2, 2, quiet=True)
        ops_ok = [op for op in OPERATORS if stats[op]["合格"] > 0]
        rows.append((len(ops_ok), len(qualified), name, len(domain.actions), len(pool), len(catalogue), stats))
        print(f"{name:16s} 參考計畫 {len(pool):3d}  變異體 {len(catalogue):5d}  合格 {len(qualified):5d}  "
              f"有合格的錯誤種類 {len(ops_ok)}/{len(OPERATORS)}", flush=True)

    rows.sort(reverse=True)   # 先比「有合格的錯誤種類數」，再比合格總數
    lines = ["# 候選 Domain 篩選結果", "",
             "合格＝至少 2 條成功、2 條失敗的參考計畫。排序：先比「有合格案例的錯誤種類數」，再比合格總數。", "",
             "| Domain | 動作數 | 參考計畫 | 變異體 | 合格 | 有合格的錯誤種類 |",
             "|---|---|---|---|---|---|"]
    for n_ops, n_q, name, n_act, n_plan, n_mut, _ in rows:
        lines.append(f"| {name} | {n_act} | {n_plan} | {n_mut} | {n_q} | {n_ops}/{len(OPERATORS)} |")
    lines += ["", "## 每種錯誤的合格數", "",
              "| 錯誤種類 | " + " | ".join(r[2] for r in rows) + " |",
              "|---|" + "---|" * len(rows)]
    for op in OPERATORS:
        lines.append(f"| {op} {OPERATORS[op]} | " + " | ".join(str(r[6][op]["合格"]) for r in rows) + " |")
    (HERE / "screening.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("寫到", HERE / "screening.md")


if __name__ == "__main__":
    main()
