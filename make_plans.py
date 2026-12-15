# -*- coding: utf-8 -*-
"""
【這支程式在做什麼】
用 Fast Downward（一個自動規劃器）在「正確 Domain」上，替每一道官方題目求出一條計畫。
這些計畫叫「參考計畫」：在正確 Domain 上一定能成功。
之後把它們拿到錯誤 Domain 上重播，就知道錯誤會不會讓計畫失敗、在哪一步失敗。

【為什麼要用特別的 Python 執行】
Fast Downward 透過 unified-planning 套件呼叫，這兩個套件已經裝在
experiments/depot_faults/.venv_upfd 這個虛擬環境裡（Depot 實驗用的同一套）。
一般的 Python 沒有裝，所以要用那個環境的 python.exe 執行：

    experiments/depot_faults/.venv_upfd/Scripts/python.exe fault_injection/make_plans.py

也可以只跑指定的 Domain，例如：
    ... make_plans.py gripper

【輸出】
fault_injection/sources/<domain>/plans/<train或test>_<題目名>.plan
已經存在的計畫不會重算（可以中斷後再接著跑）。
解不出來（超過時間）的題目會存成空檔，之後自動略過。

【安全檢查】
每求出一條計畫，就用我們自己的模擬器（pddl_mini.replay）在正確 Domain 上重播一次。
如果自己的模擬器說「失敗」，代表模擬器和 Fast Downward 意見不一致，程式會直接停下來，
因為後面所有判斷都靠這個模擬器，它必須先被證明是對的。
"""
import os
import sys
import tempfile
from pathlib import Path

from unified_planning.io import PDDLReader
from unified_planning.shortcuts import OneshotPlanner, get_environment

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from pddl_mini import load_domain, load_problem, read_plan, replay  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
get_environment().credits_stream = None   # 不要每次都印出規劃器的版權說明
# 有些 Domain 把同一個名字同時拿來當「型別」和「predicate」（例如 Tidybot 的 cart）。
# PDDL 允許這樣寫，但 unified-planning 預設會報錯。這裡關掉這個檢查。
# 不影響正確性：解出來的計畫之後還會用 pddl_mini 的模擬器在正確 Domain 上重播確認。
get_environment().error_used_name = False
TIMEOUT = 30                              # 每一題最多算 30 秒（太難的題目就略過）


def solve(domain_path, problem_path):
    """叫 Fast Downward 解一題，回傳計畫文字（每行一個動作）；解不出來回傳空字串。"""
    problem = PDDLReader().parse_problem(str(domain_path), str(problem_path))
    with OneshotPlanner(name="fast-downward") as planner:
        result = planner.solve(problem, timeout=TIMEOUT)
    if not result.plan:
        return ""
    return "".join(f"({a.action.name} {' '.join(str(x) for x in a.actual_parameters)})\n"
                   for a in result.plan.actions)


def main():
    """
    主程式：替每個 Domain 的每道題目求一條參考計畫（正確 Domain 上一定能走完的計畫）。
    已經求過的題目不會重求；規劃器出錯或解不出來的，存成空檔並略過。
    每條計畫都再用我們自己的模擬器（replay）檢查一次，不一致就整個停下來。
    """
    # Fast Downward 會把暫存檔（output.sas、sas_plan）寫在「目前所在的資料夾」。
    # 如果同時開好幾個 make_plans.py，它們會互相蓋掉對方的暫存檔，讀到別的 Domain 的計畫。
    # 所以每次執行都先切換到一個自己專用的暫存資料夾。
    os.chdir(tempfile.mkdtemp(prefix="make_plans_"))
    names = sys.argv[1:] or sorted(p.name for p in (HERE / "sources").iterdir() if p.is_dir())
    for name in names:
        src = HERE / "sources" / name
        domain_path = src / "domain.pddl"
        domain = load_domain(domain_path)
        solved = 0
        for split in ("train", "test"):
            for prob in sorted((src / "problems" / split).glob("*.pddl")):
                out = src / "plans" / f"{split}_{prob.stem}.plan"
                if not out.exists():
                    out.parent.mkdir(parents=True, exist_ok=True)
                    try:
                        text = solve(domain_path, prob)
                    except Exception as e:  # noqa: BLE001
                        # 例如 unified-planning 讀不懂某些物件名稱（數字開頭、名稱重複）。
                        # 記下原因、存成空檔，之後自動略過，不讓整批停下來。
                        print(f"  {name} {split}/{prob.name}：規劃器出錯（{type(e).__name__}: {str(e)[:120]}）")
                        text = ""
                    out.write_text(text, encoding="utf-8", newline="\n")
                if out.stat().st_size == 0:
                    print(f"  {name} {split}/{prob.name}：沒有解出計畫，略過")
                    continue
                # 安全檢查：自己的模擬器必須同意這條計畫在正確 Domain 上會成功
                r = replay(domain, load_problem(prob), read_plan(out))
                if not r.ok:
                    raise SystemExit(f"模擬器和 Fast Downward 不一致：{name} {prob.name} {r}")
                solved += 1
        print(f"{name}：{solved} 條參考計畫，全部通過模擬器檢查", flush=True)


if __name__ == "__main__":
    main()
