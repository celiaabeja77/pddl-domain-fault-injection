# -*- coding: utf-8 -*-
"""
【這支程式在做什麼】—— 替反例題目補上成功計畫 S1、S2
反例題目（make_negatives.py 做的，放在 output_relax/negative/）每題只有反例 N1、N2：
    在錯誤 Domain 上跑得完、在正確 Domain 上跑不完。
SBFL 要拿「成功」和「失敗」的計畫來比，所以每題還需要成功計畫。
這支程式替每一題補 2 條成功計畫 S1、S2，挑法和正例（inject_faults.py）完全一樣：

  1. 讀這個 Domain 現成的參考計畫（sources/<domain>/plans/*.plan，make_plans.py 求出來的），
     順序照 inject_faults.load_pool()：train 在前、test 在後，同一組照題號由小到大，空檔跳過。
     直接 import load_pool，沒有另外重寫。
  2. 照這個順序，把每條參考計畫放到「這一題的錯誤 Domain（domain.pddl）」上重播
     （pddl_mini.replay，和正例用的是同一個模擬器）。
  3. 取最前面 2 條跑得完的，當 S1、S2。
  4. 每條 S 再放到正確 Domain（sources/<domain>/domain.pddl）上重播一次，確認也跑得完。

不叫規劃器（Fast Downward），只用現成的參考計畫，所以一般的 Python 3 就能跑。
補不到 2 條的題目照實記下來，不用其他方法硬補。

【不會動到什麼】
只讀 output_relax/negative/ 和 sources/，不寫回去。
原題的 domain.pddl、diff.txt、case.json、traces/N1*、traces/N2* 用位元組複製到新資料夾，內容一個字都不改。
case.json 不改；S 的資訊另外寫在 success_plans.json。

【輸出】fault_injection/output_negative_with_S/
    <domain>/<題號>/domain.pddl、diff.txt、case.json   ← 原樣複製
    <domain>/<題號>/traces/N1.plan、N1_problem.pddl、N2.plan、N2_problem.pddl   ← 原樣複製
    <domain>/<題號>/traces/S1.plan、S1_problem.pddl、S2.plan、S2_problem.pddl   ← 新增（參考計畫和它的官方題目，原樣複製）
    <domain>/<題號>/success_plans.json   ← 每條 S 用了哪個參考計畫、長度、兩邊是否跑得完、前面跳過了哪些
    summary.md                           ← 每個 Domain 幾題、補到 2 條的幾題、沒補到的題號、各錯誤種類幾題

【執行方式】（任何 Python 3.8 以上，不需要安裝套件）
    python add_success_plans.py
輸出資料夾已經存在時會停下來，不會覆蓋。要重做時加 --replace（只會刪掉 output_negative_with_S/ 自己）：
    python add_success_plans.py --replace
結果不含時間、不含隨機，同樣的輸入每次跑出來的檔案都一模一樣。
"""
import argparse
import json
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True   # 不在資料夾裡留下 __pycache__（只新增必要的檔案）

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from inject_faults import load_pool  # noqa: E402  正例用的同一個函式：讀參考計畫並排好固定順序
from pddl_mini import load_domain, replay  # noqa: E402  正例用的同一個模擬器

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

NEED = 2                                    # 每題要補幾條成功計畫（和正例的 --need-pass 預設一樣）
COPY_FILES = ["domain.pddl", "diff.txt", "case.json"]
COPY_TRACES = ["N1.plan", "N1_problem.pddl", "N2.plan", "N2_problem.pddl"]


def pick_success(mutant, correct, pool):
    """
    照 pool 的固定順序，把參考計畫一條一條放到錯誤 Domain 上重播，取最前面 NEED 條跑得完的。
    【自己的設計】照 inject_faults.py 的固定順序取（write_case 取 result["passed"][:need_pass]），
    不看計畫有沒有用到被改的動作，所以「挑哪幾條」是固定規則，不是人挑的。
    回傳 (選中的清單, 選到最後一條之前被跳過的清單)。
    """
    picked, skipped = [], []
    for pid, prob_path, prob, plan in pool:
        r = replay(mutant, prob, plan)
        if not r.ok:
            # 在錯誤 Domain 上跑不完 → 不能當成功計畫，記下來（方便之後檢查為什麼跳過）
            skipped.append({"plan_id": pid, "fail_where": r.fail_where, "fail_step": r.fail_step,
                            "fail_action": r.fail_action, "unmet": r.unmet})
            continue
        # 再確認一次：在正確 Domain 上也要跑得完（參考計畫本來就是在正確 Domain 上求的，照理一定成功）
        rc = replay(correct, prob, plan)
        picked.append({"plan_id": pid, "prob_path": prob_path, "plan_length": len(plan),
                       "on_mutant_ok": r.ok, "on_correct_ok": rc.ok})
        if len(picked) == NEED:
            break
    return picked, skipped


def build_case(src_case, dst_case, domain_name, correct, pool):
    """處理一題：原樣複製原題檔案，再補 S1、S2，寫 success_plans.json。回傳這題的摘要。"""
    case = json.loads((src_case / "case.json").read_text(encoding="utf-8"))
    mutant = load_domain(src_case / "domain.pddl")

    (dst_case / "traces").mkdir(parents=True)
    for f in COPY_FILES:
        shutil.copyfile(src_case / f, dst_case / f)                       # 位元組複製，不改內容
    for f in COPY_TRACES:
        shutil.copyfile(src_case / "traces" / f, dst_case / "traces" / f)

    picked, skipped = pick_success(mutant, correct, pool)
    traces = []
    for i, p in enumerate(picked, start=1):
        tid = f"S{i}"
        shutil.copyfile(HERE / "sources" / domain_name / "plans" / f"{p['plan_id']}.plan",
                        dst_case / "traces" / f"{tid}.plan")
        shutil.copyfile(p["prob_path"], dst_case / "traces" / f"{tid}_problem.pddl")
        traces.append({"trace_id": tid, "plan_id": p["plan_id"],
                       "problem": p["prob_path"].relative_to(HERE / "sources" / domain_name / "problems").as_posix(),
                       "plan_length": p["plan_length"],
                       "on_mutant_ok": p["on_mutant_ok"], "on_correct_ok": p["on_correct_ok"]})

    info = {
        "case": case["case"],
        "domain": domain_name,
        "mutant_id": case["mutation"]["mutant_id"],
        "operator": case["mutation"]["operator"],
        "rule": "照 inject_faults.load_pool 的固定順序（train 在前、test 在後，題號由小到大，空檔跳過），"
                "取最前面 2 條在錯誤 Domain 上跑得完的參考計畫；每條再確認在正確 Domain 上也跑得完。",
        "reference_plans_in_pool": len(pool),
        "found": len(picked),
        "traces": traces,
        "skipped_before_last_pick": skipped,
    }
    (dst_case / "success_plans.json").write_text(json.dumps(info, ensure_ascii=False, indent=1) + "\n",
                                                 encoding="utf-8", newline="\n")
    return info


def write_summary(out, rows, pool_sizes):
    """寫 summary.md：每個 Domain 幾題、補到 2 條的幾題、沒補到的題號、各錯誤種類幾題。"""
    by_dom = defaultdict(list)
    for r in rows:
        by_dom[r["domain"]].append(r)
    ops = ["DEL-PRE", "ADD-ADD", "DEL-DEL"]
    L = ["# 反例題目補上成功計畫 S1、S2", "",
         "來源：`output_relax/negative/`（原樣複製，沒有改動）。",
         "挑法：照 `inject_faults.load_pool()` 的固定順序（train 在前、test 在後，題號由小到大，空檔跳過），"
         "取最前面 2 條在錯誤 Domain 上跑得完的參考計畫；每條再確認在正確 Domain 上也跑得完。", "",
         "## 每個 Domain", "",
         "| Domain | 參考計畫數 | 題數 | 補到 2 條 | 沒補到 | " + " | ".join(ops) + " |",
         "|---|---:|---:|---:|---:|" + "---:|" * len(ops)]
    tot = Counter()
    for d in sorted(by_dom):
        rs = by_dom[d]
        full = sum(r["found"] == NEED for r in rs)
        oc = Counter(r["operator"] for r in rs)
        L.append(f"| {d} | {pool_sizes[d]} | {len(rs)} | {full} | {len(rs) - full} | "
                 + " | ".join(str(oc[o]) for o in ops) + " |")
        tot["n"] += len(rs); tot["full"] += full
        for o in ops:
            tot[o] += oc[o]
    L.append(f"| **合計** | | **{tot['n']}** | **{tot['full']}** | **{tot['n'] - tot['full']}** | "
             + " | ".join(f"**{tot[o]}**" for o in ops) + " |")

    L += ["", "## 沒補到 2 條的題目", ""]
    miss = [r for r in rows if r["found"] < NEED]
    if miss:
        L += ["| Domain | 題號 | 錯誤種類 | 補到幾條 | 參考計畫數 |", "|---|---|---|---:|---:|"]
        L += [f"| {r['domain']} | {r['case']} | {r['operator']} | {r['found']} | {r['reference_plans_in_pool']} |"
              for r in miss]
    else:
        L.append("沒有。")

    s_total = sum(r["found"] for r in rows)
    s_ok = sum(t["on_mutant_ok"] and t["on_correct_ok"] for r in rows for t in r["traces"])
    L += ["", "## 檢查", "",
          f"- 補上的 S 共 {s_total} 條；在錯誤 Domain 和正確 Domain 上都跑得完的有 {s_ok} 條。"]
    (out / "summary.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")


def main():
    ap = argparse.ArgumentParser(description="替反例題目補成功計畫 S1、S2")
    ap.add_argument("--src", default=str(HERE / "output_relax" / "negative"), help="反例題目的資料夾（只讀）")
    ap.add_argument("--out", default=str(HERE / "output_negative_with_S"), help="輸出資料夾")
    ap.add_argument("--replace", action="store_true", help="輸出資料夾已存在時，先刪掉它再重做")
    a = ap.parse_args()
    src, out = Path(a.src).resolve(), Path(a.out).resolve()

    if out.exists():
        if not a.replace:
            sys.exit(f"{out} 已經存在。要重做請加 --replace。")
        if out == src or src.is_relative_to(out):          # 保險：絕不刪到來源
            sys.exit("輸出資料夾和來源重疊，停止。")
        shutil.rmtree(out)

    rows, pool_sizes = [], {}
    for dom_dir in sorted(p for p in src.iterdir() if p.is_dir()):
        d = dom_dir.name
        pool = load_pool(HERE / "sources" / d)
        pool_sizes[d] = len(pool)
        correct = load_domain(HERE / "sources" / d / "domain.pddl")
        for case_dir in sorted(p for p in dom_dir.iterdir() if p.is_dir()):
            info = build_case(case_dir, out / d / case_dir.name, d, correct, pool)
            rows.append(info)
        n = sum(r["domain"] == d for r in rows)
        full = sum(r["domain"] == d and r["found"] == NEED for r in rows)
        print(f"{d}：{n} 題，補到 2 條的 {full} 題（參考計畫 {len(pool)} 條）")
    write_summary(out, rows, pool_sizes)
    print(f"完成，共 {len(rows)} 題，輸出在 {out}")


if __name__ == "__main__":
    main()
