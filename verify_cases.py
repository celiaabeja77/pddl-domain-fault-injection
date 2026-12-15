# -*- coding: utf-8 -*-
"""
【這支程式在做什麼】—— 用「別人的工具」再檢查一次
inject_faults.py（正例）和 make_negatives.py（反例）判斷計畫成功或失敗，
靠的都是我們自己寫的模擬器（pddl_mini.replay）。
為了確定這個模擬器沒有算錯，這裡改用 unified-planning 官方的 PlanValidator 重新驗證：

  正例（output/）：每個案例的 4 條計畫放到「錯誤 Domain」上
      S1、S2 必須有效（valid）；F1、F2 必須無效（invalid）。
  反例（output_negative/）：每條反例 N1、N2… 要驗兩次
      放到「錯誤 Domain」上必須有效；放到「正確 Domain」上必須無效。

同時也確認每個錯誤 Domain 都能被 unified-planning 正常讀進來（語法正確）。

【執行方式】（要用裝了 unified-planning 的 Python）
    experiments/depot_faults/.venv_upfd/Scripts/python.exe fault_injection/verify_cases.py

預設檢查 output/（正例）和 output_negative/（反例）。也可以指定別的資料夾
（2026-12-10 新增，給「變寬鬆」那一組用）：
    ... verify_cases.py --pos output output_relax/positive --neg output_relax/negative

全部一致會印出「全部一致」；有任何不一致會列出來，並以錯誤碼結束。
"""
import argparse
import sys
from pathlib import Path

from unified_planning.io import PDDLReader
from unified_planning.shortcuts import PlanValidator, get_environment

HERE = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8")
get_environment().credits_stream = None
# Tidybot 把 cart 同時當型別和 predicate；PDDL 允許，unified-planning 預設會報錯，這裡關掉（和 make_plans.py 相同）。
get_environment().error_used_name = False


def is_valid(domain_path, problem_path, plan_path):
    """用 PlanValidator 判斷：這條計畫在這個 Domain、這道題目上是不是有效。"""
    reader = PDDLReader()
    problem = reader.parse_problem(str(domain_path), str(problem_path))
    plan = reader.parse_plan(problem, str(plan_path))
    with PlanValidator(problem_kind=problem.kind) as validator:
        return validator.validate(problem, plan).status.name == "VALID"


def main():
    """
    主程式：用官方的 PlanValidator 把所有案例的計畫重新判一次，和我們的結論比對。
      正例：S 開頭的計畫在錯誤 Domain 上要有效，F 開頭的要無效。
      反例：計畫在錯誤 Domain 上要有效，在正確 Domain 上要無效。
    全部一致就印出「全部一致」；有不一致的會一條一條列出來。
    """
    ap = argparse.ArgumentParser(description="用 PlanValidator 再檢查一次正例和反例")
    ap.add_argument("--pos", nargs="*", default=["output"], help="正例資料夾（相對於 fault_injection/）")
    ap.add_argument("--neg", nargs="*", default=["output_negative"], help="反例資料夾（相對於 fault_injection/）")
    args = ap.parse_args()
    bad, n_plans = [], 0

    # 正例：S 開頭應該在錯誤 Domain 上成功，F 開頭應該失敗
    for case in sorted(c for d in args.pos for c in (HERE / d).glob("*/*")):
        if not (case / "domain.pddl").exists():
            continue
        for plan in sorted((case / "traces").glob("*.plan")):
            tid = plan.stem
            valid = is_valid(case / "domain.pddl", case / "traces" / f"{tid}_problem.pddl", plan)
            n_plans += 1
            if valid != tid.startswith("S"):
                bad.append(f"正例 {case.name} {tid}：PlanValidator 說{'有效' if valid else '無效'}")
        print(f"正例 {case.parent.name}/{case.name} 檢查完畢", flush=True)

    # 反例：在錯誤 Domain 上要有效，在正確 Domain 上要無效
    for case in sorted(c for d in args.neg for c in (HERE / d).glob("*/*")):
        if not (case / "domain.pddl").exists():
            continue
        correct = HERE / "sources" / case.parent.name / "domain.pddl"
        for plan in sorted((case / "traces").glob("*.plan")):
            prob = case / "traces" / f"{plan.stem}_problem.pddl"
            n_plans += 1
            if not is_valid(case / "domain.pddl", prob, plan):
                bad.append(f"反例 {case.name} {plan.stem}：在錯誤 Domain 上竟然無效")
            if is_valid(correct, prob, plan):
                bad.append(f"反例 {case.name} {plan.stem}：在正確 Domain 上竟然有效")
        print(f"反例 {case.parent.name}/{case.name} 檢查完畢", flush=True)

    if bad:
        print("\n不一致：")
        print("\n".join(bad))
        raise SystemExit(1)
    print(f"\n全部一致：共 {n_plans} 條計畫，PlanValidator 的判斷和我們的模擬器相同。")


if __name__ == "__main__":
    main()
