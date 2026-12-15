# -*- coding: utf-8 -*-
"""
【這支程式在做什麼】—— 自動錯誤注入的主程式（正例部分）
給它一個正確的 Domain，它會自動做出很多「只錯一條條件」的錯誤 Domain，
並且替每一個錯誤 Domain 挑好 2 條會成功、2 條會失敗的計畫（和 Logistics H30 一樣的格式）。

【什麼是「正例」】
正例＝在「正確 Domain」上能成功的計畫（就是 make_plans.py 求出來的參考計畫）。
把正例放到錯誤 Domain 上：
  還是成功 → 這條計畫沒碰到錯誤（S1、S2）；
  變成失敗 → 這條計畫碰到了錯誤（F1、F2）。
正例只抓得到讓 Domain「變嚴格」的錯誤；「變寬鬆」的錯誤要靠反例，
反例由另一支程式 make_negatives.py 產生，放在另一個資料夾 output_negative/，不和這裡混在一起。

【整個流程】（main() 裡面就是照這個順序寫的）
  步驟 1  讀正確 Domain、官方題目、參考計畫（make_plans.py 先求好的）。
  步驟 2  用 9 種錯誤（mutation_operators.py）列出所有「只改一條」的改法，每個都有固定編號。
          --group 決定用哪一組：main（預設，主要實驗的 6 種）或 relax（只會變寬鬆的 3 種，另外放）。
  步驟 3  靜態檢查：改完能不能解析、是不是真的只改一條、有沒有自相矛盾。
  步驟 4  動態檢查：把每一條參考計畫拿到錯誤 Domain 上重播，記下
          哪些成功、哪些失敗、在第幾步失敗、失敗時是什麼表現（見下方）。
  步驟 5  合格條件：至少 2 條成功、2 條失敗（可以用參數改）。
          全部計畫都成功的錯誤，代表「用正確計畫測不出來」，不合格。
  步驟 6  每種錯誤隨機抽幾個合格的（種子固定，所以每次結果一樣），
          並盡量分散到不同動作。
  步驟 7  輸出錯誤 Domain、改動說明、差異檔、選好的計畫、總表。

【失敗的「表現」怎麼分】（就是電話裡講的「立即錯誤／延遲錯誤」）
注意：這是「錯誤造成什麼症狀」，和「錯誤是怎麼產生的」（6 種）是兩個不同層次。
同一種錯誤，在不同計畫上可能表現不同。
  當場失敗：被改的就是前提，而計畫正好卡在被改的那個動作。
            → 錯在哪裡，就在哪裡被發現。
  延後失敗：被改的動作本身順利執行了，但它留下錯的狀態，
            之後「另一步」的前提不成立才卡住。
            → 會額外記錄「距離被改的動作最後一次執行，隔了幾步」。
  終點失敗：每一步都能執行，但走完之後目標沒達成。
            → 最難定位：沒有任何一步出錯，只知道結果不對。

【執行方式】（任何 Python 3.8 以上都可以，不需要安裝套件）
    python fault_injection/inject_faults.py
常用參數：
    --domains maze manymiconic     只做指定的 Domain
    --per-operator 3               每種錯誤每個 Domain 抽 3 個（預設 2）
    --need-pass 2 --need-fail 2    合格門檻（預設 2 成功＋2 失敗）
    --seed 任意文字                 改變隨機抽樣（預設固定，每次結果相同）
    --group main                   main＝主要的 6 種（預設）；relax＝變寬鬆的 3 種；all＝全部 9 種
    --out 資料夾                    輸出到哪裡（relax 建議放 output_relax/positive）

【輸出】fault_injection/output/
    CASES.md                       所有選中案例的總表（格式仿照 H30 的 CASES_30.md）
    summary.md                     每種錯誤：列出幾個、被擋幾個、測不出來幾個、合格幾個
    <domain>/catalogue.csv         「全部」變異體的清單和判定結果（含沒被選中的）
    <domain>/<案例編號>/domain.pddl 錯誤 Domain
    <domain>/<案例編號>/case.json   改了什麼、選了哪些計畫、每條計畫的重播結果
    <domain>/<案例編號>/diff.txt    和正確 Domain 的差異（只會有一處）
    <domain>/<案例編號>/traces/     S1、S2（成功）F1、F2（失敗）的計畫與題目
"""
import argparse
import csv
import difflib
import hashlib
import json
import random
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
from mutation_operators import DIRECTION, OPERATORS, all_mutations, apply_mutation, ops_in, static_check  # noqa: E402
from pddl_mini import load_domain, load_problem, parse_domain_text, read_plan, replay  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")   # Windows 終端機才不會把中文印成亂碼

# 每個 Domain 的案例編號前綴，例如 TP-03 = tpp 第 3 個案例。
# 沒給 --domains 時，預設會做這裡列出的「全部」Domain（包含已經沒在用的舊候選，例如 manygripper、satellite）。
# 目前實際使用的是 10 個：barman、childsnack、driverlog、freecell、hiking、maze、miconic、
# rovers、tidybot、tpp（執行時用 --domains 指定）。（2026-12-10 更新：原本這裡寫「預設 3 個 Domain」，已過時）
PREFIX = {"maze": "MZ", "manymiconic": "MI", "manygripper": "GR",
          # 2026-12-09 新增的 IPC Domain（來源見 fetch_ipc_domains.py）
          "satellite": "SA", "driverlog": "DL", "zenotravel": "ZT", "rovers": "RV", "tpp": "TP", "miconic": "MC",
          # 2026-12-10 新增：牌類 freecell、生活化 barman／childsnack／tidybot
          "freecell": "FC", "barman": "BM", "childsnack": "CS", "tidybot": "TB", "hiking": "HK"}
TRACE_IDS = ["S1", "S2", "F1", "F2"]          # 前兩個是成功計畫，後兩個是失敗計畫


# ---------------------------------------------------------------------------
# 步驟 1：讀資料
# ---------------------------------------------------------------------------
def load_pool(src):
    """
    讀一個 Domain 的所有參考計畫，回傳清單，每一項是 (計畫編號, 題目路徑, Problem, 計畫)。
    排序：先訓練題再測試題，題號由小到大。之後挑計畫時就照這個順序取最前面的，
    這樣「挑哪幾條計畫」是固定規則，不是人挑的。
    """
    def order(p):
        """排序規則：train 題排在 test 題前面；同一組裡照檔名中的數字由小到大。"""
        split, _, stem = p.stem.partition("_")
        digits = "".join(ch for ch in stem if ch.isdigit())
        return (split != "train", int(digits) if digits else -1, stem)

    pool = []
    for plan_path in sorted((src / "plans").glob("*.plan"), key=order):
        if plan_path.stat().st_size == 0:          # 規劃器沒解出來的題目
            continue
        split, _, stem = plan_path.stem.partition("_")
        prob_path = src / "problems" / split / f"{stem}.pddl"
        pool.append((plan_path.stem, prob_path, load_problem(prob_path), read_plan(plan_path)))
    return pool


# ---------------------------------------------------------------------------
# 步驟 4：判斷失敗的表現
# ---------------------------------------------------------------------------
def symptom(m, r):
    """
    看一條「失敗」的重播結果 r，判斷它屬於哪一種表現，回傳 (表現, 補充資訊)。
    m 是這個錯誤 Domain 的改動。
    """
    if r.fail_where == "goal":
        return "終點失敗", {}
    if r.fail_action == m.action and m.section == "precondition":
        return "當場失敗", {}
    # 延後失敗：找出卡住之前，被改的動作最後一次是在第幾步執行的
    last = max((i for i, a in enumerate(r.executed[:-1], start=1) if a == m.action), default=None)
    gap = None if last is None else r.fail_step - last
    return "延後失敗", {"steps_after_mutated_action": gap}


def evaluate(m, mutant_domain, pool):
    """
    把每一條參考計畫拿到錯誤 Domain 上重播。
    回傳一個 dict：每條計畫的結果、成功清單、失敗清單、各種表現的次數。
    """
    runs, passed, failed, kinds = {}, [], [], Counter()
    for pid, _, prob, plan in pool:
        r = replay(mutant_domain, prob, plan)
        info = {"ok": r.ok, "plan_length": len(plan)}
        if r.ok:
            passed.append(pid)
        else:
            kind, extra = symptom(m, r)
            info.update({"symptom": kind, "fail_step": r.fail_step, "fail_where": r.fail_where,
                         "fail_action": r.fail_action, "unmet": r.unmet, **extra})
            failed.append(pid)
            kinds[kind] += 1
        runs[pid] = info
    return {"runs": runs, "passed": passed, "failed": failed, "symptoms": kinds}


# ---------------------------------------------------------------------------
# 步驟 6：抽樣
# ---------------------------------------------------------------------------
def pick_cases(qualified, per_operator, rng, ops):
    """
    從合格的變異體中，每種錯誤抽 per_operator 個。
    做法：
      1. 先把同一種錯誤的候選，依「動作」分組，每組內隨機打亂。
      2. 輪流從每個動作拿一個（動作的順序也隨機），直到湊滿。
    這樣抽出來的案例會盡量分散在不同動作上，而不是全擠在同一個動作。
    """
    chosen = []
    for op in ops:
        chosen += _take_spread([it for it in qualified if it["m"].op == op], per_operator, rng)
    return chosen


def _take_spread(items, n, rng):
    """從 items 裡拿最多 n 個，輪流從不同動作拿，盡量分散。"""
    by_action = defaultdict(list)
    for item in items:
        by_action[item["m"].action].append(item)
    for lst in by_action.values():
        rng.shuffle(lst)
    actions = sorted(by_action)
    rng.shuffle(actions)
    got = []
    while len(got) < n and any(by_action[a] for a in actions):
        for a in actions:
            if by_action[a] and len(got) < n:
                got.append(by_action[a].pop())
    return got


def pick_cases_total(qualified, total, rng, ops):
    """
    每個 Domain 抽滿 total 個（合格的不夠就全拿）。
    做法：每種錯誤輪流各拿 1 個，一輪一輪地拿，直到湊滿 total。
      → 合格數少的錯誤種類會全部被拿到；合格數多的（例如「多加前提」）
        只拿到湊滿為止，不會一種錯誤佔掉全部名額。
    同一種錯誤裡，也是輪流從不同動作拿（見 _take_spread）。
    【自己的設計】抽樣方式沒有文獻依據，目的是不讓某一種錯誤佔滿名額。
    """
    # 先把每種錯誤的候選照「分散在不同動作」的順序排好
    queues = {op: _take_spread([it for it in qualified if it["m"].op == op], len(qualified), rng)
              for op in ops}
    chosen = []
    while len(chosen) < total and any(queues.values()):
        for op in ops:
            if queues[op] and len(chosen) < total:
                chosen.append(queues[op].pop(0))
    # 輸出時照錯誤種類排，比較好讀
    order = list(OPERATORS)
    chosen.sort(key=lambda it: order.index(it["m"].op))
    return chosen


# ---------------------------------------------------------------------------
# 步驟 7：輸出
# ---------------------------------------------------------------------------
def sha256(text):
    """算出文字的指紋（SHA-256）。寫進 case.json，日後可以確認 Domain 檔有沒有被動過。"""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def write_case(case_dir, case_id, domain, m, new_text, result, pool_by_id, need_pass, need_fail):
    """把一個選中的錯誤 Domain 寫成一個資料夾。"""
    case_dir.mkdir(parents=True)
    (case_dir / "domain.pddl").write_text(new_text, encoding="utf-8", newline="")
    # 差異檔：用 diff 格式顯示和正確 Domain 不一樣的地方
    diff = difflib.unified_diff(domain.text.splitlines(keepends=True), new_text.splitlines(keepends=True),
                                "reference/domain.pddl", f"{case_id}/domain.pddl")
    (case_dir / "diff.txt").write_text("".join(diff), encoding="utf-8")

    # 照計畫的固定順序，取最前面的 need_pass 條成功、need_fail 條失敗
    picks = result["passed"][:need_pass] + result["failed"][:need_fail]
    ids = [f"S{i}" for i in range(1, need_pass + 1)] + [f"F{i}" for i in range(1, need_fail + 1)]
    traces = []
    for tid, pid in zip(ids, picks):
        _, prob_path, _, _ = pool_by_id[pid]
        tdir = case_dir / "traces"
        tdir.mkdir(exist_ok=True)
        shutil.copyfile(HERE / "sources" / case_dir.parent.name / "plans" / f"{pid}.plan", tdir / f"{tid}.plan")
        shutil.copyfile(prob_path, tdir / f"{tid}_problem.pddl")
        traces.append({"trace_id": tid, "plan_id": pid, **result["runs"][pid]})

    info = {
        "case": case_id,
        "mutation": m.to_json(),
        # PRE-NEG 會在前提裡用到 not；嚴格的 PDDL 要在 :requirements 宣告 :negative-preconditions。
        # 為了維持「只改一處」，這裡不自動補上，只標記出來，交給使用的人決定。
        "uses_negative_precondition": m.section == "precondition" and m.new is not None and m.new.neg,
        "reference_sha256": sha256(domain.text),
        "mutant_sha256": sha256(new_text),
        "all_reference_plans": {"passed": len(result["passed"]), "failed": len(result["failed"]),
                                "symptoms": dict(result["symptoms"])},
        "traces": traces,
    }
    (case_dir / "case.json").write_text(json.dumps(info, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return info


def analyse_domain(name, need_pass, need_fail, quiet=False, ops=None):
    """
    步驟 1～5（一個 Domain）：讀資料 → 列出所有變異體 → 靜態檢查 → 重播 → 判定合不合格。
    回傳 (domain, 參考計畫, 全部變異體清單, 合格清單, 統計)。
    【自己的設計】合格條件「至少 2 條成功、2 條失敗」沒有文獻依據：
    SBFL 要同時有成功和失敗的計畫才能比較，格式也和 H30 的案例一樣（S1、S2、F1、F2）。
    screen_domains.py（篩選 Domain 用）也會呼叫這個函式。
    """
    src = HERE / "sources" / name

    # 步驟 1：讀正確 Domain 和參考計畫
    domain = load_domain(src / "domain.pddl")
    pool = load_pool(src)
    for pid, _, prob, plan in pool:          # 再確認一次：參考計畫在正確 Domain 上都成功
        assert replay(domain, prob, plan).ok, f"{pid} 在正確 Domain 上竟然失敗"
    if not quiet:
        print(f"步驟1 讀入：{len(domain.actions)} 個動作、{len(domain.predicates)} 個 predicate、"
              f"{len(pool)} 條參考計畫")

    # 步驟 2～5：逐一產生、檢查、重播
    catalogue, qualified = [], []
    stats = defaultdict(Counter)             # stats[錯誤代號][結果] = 個數
    for m in all_mutations(domain, ops):
        new_text = apply_mutation(domain, m)                   # 步驟 2：寫出錯誤 Domain 文字
        row = {"mutant_id": m.mid, "operator": m.op, "action": m.action, "section": m.section,
               "index": m.index, "change": m.describe()}
        stats[m.op]["列出"] += 1
        reason = static_check(domain, m, new_text)             # 步驟 3：靜態檢查
        if reason:
            row.update(status="靜態檢查不合格", reason=reason)
            stats[m.op]["靜態擋掉"] += 1
            catalogue.append(row)
            continue
        result = evaluate(m, parse_domain_text(new_text), pool)  # 步驟 4：重播
        n_pass, n_fail = len(result["passed"]), len(result["failed"])
        row.update(passed=n_pass, failed=n_fail,
                   **{k: result["symptoms"].get(k, 0) for k in ("當場失敗", "延後失敗", "終點失敗")})
        if n_fail == 0:                                        # 步驟 5：合格條件
            row.update(status="測不出來", reason="所有參考計畫都還是成功")
            stats[m.op]["測不出來"] += 1
        elif n_pass < need_pass or n_fail < need_fail:
            row.update(status="計畫數不足", reason=f"成功 {n_pass}、失敗 {n_fail}")
            stats[m.op]["計畫數不足"] += 1
        else:
            row.update(status="合格", reason="")
            stats[m.op]["合格"] += 1
            qualified.append({"m": m, "text": new_text, "result": result, "row": row})
        catalogue.append(row)
    if not quiet:
        print(f"步驟2～5 列出 {len(catalogue)} 個變異體，其中合格 {len(qualified)} 個")
    return domain, pool, catalogue, qualified, stats


def main():
    """
    主程式：做正例。
      1. 讀指令參數（要做哪些 Domain、哪一組錯誤、每個 Domain 抽幾個、輸出到哪裡）。
      2. 清空輸出資料夾，每次都從頭產生。
      3. 每個 Domain：analyse_domain（列出改法、檢查、重播、判斷合格）
                     → 抽樣（pick_cases_total 或 pick_cases）
                     → 每個選中的寫成一個案例資料夾（write_case）
                     → 全部改法的清單寫成 catalogue.csv（包含沒選中、不合格的）。
      4. 最後寫總表 CASES.md 和統計 summary.md。
    """
    ap = argparse.ArgumentParser(description="自動錯誤注入：正例（照 PDDL 結構分 9 種錯誤，分成 main／relax 兩組）")
    ap.add_argument("--domains", nargs="*", default=list(PREFIX))
    ap.add_argument("--per-operator", type=int, default=2, help="每種錯誤每個 Domain 抽幾個（沒給 --per-domain 時用）")
    ap.add_argument("--per-domain", type=int, default=None,
                    help="每個 Domain 總共抽幾個（例如 30）；有給的話，改用「各種錯誤輪流拿」的抽法")
    ap.add_argument("--need-pass", type=int, default=2, help="至少幾條成功計畫才算合格")
    ap.add_argument("--need-fail", type=int, default=2, help="至少幾條失敗計畫才算合格")
    ap.add_argument("--seed", default="fault-injection-2026-12-09", help="隨機種子（文字即可）")
    ap.add_argument("--group", choices=["main", "relax", "all"], default="main",
                    help="用哪一組錯誤：main＝主要的 6 種；relax＝只會變寬鬆的 3 種；all＝全部")
    ap.add_argument("--out", default=str(HERE / "output"))
    args = ap.parse_args()
    ops = ops_in(args.group)
    print(f"錯誤種類（{args.group}）：{'、'.join(ops)}")

    out = Path(args.out)
    if out.exists():
        shutil.rmtree(out)          # 只清掉本程式自己的輸出資料夾，每次都從頭產生
    out.mkdir(parents=True)

    all_cases, summary_rows = [], []
    for name in args.domains:
        print(f"\n===== {name} =====")
        domain, pool, catalogue, qualified, stats = analyse_domain(name, args.need_pass, args.need_fail, ops=ops)
        pool_by_id = {p[0]: p for p in pool}

        # 步驟 6：抽樣（每個 Domain 用自己的隨機種子，互不影響）
        rng = random.Random(f"{args.seed}-{name}")
        if args.per_domain:
            chosen = pick_cases_total(qualified, args.per_domain, rng, ops)
        else:
            chosen = pick_cases(qualified, args.per_operator, rng, ops)

        # 步驟 7：輸出每個選中的案例
        for i, item in enumerate(chosen, start=1):
            case_id = f"{PREFIX.get(name, name[:2].upper())}-{i:02d}"
            item["row"]["selected_as"] = case_id
            info = write_case(out / name / case_id, case_id, domain, item["m"], item["text"],
                              item["result"], pool_by_id, args.need_pass, args.need_fail)
            all_cases.append((name, info))
        print(f"步驟6～7 選出 {len(chosen)} 個案例，寫到 {out / name}")

        # 全部變異體的清單（包含沒選中、不合格的），方便日後查
        fields = ["mutant_id", "operator", "action", "section", "index", "change", "status", "reason", "passed", "failed",
                  "當場失敗", "延後失敗", "終點失敗", "selected_as"]
        (out / name).mkdir(parents=True, exist_ok=True)
        with open(out / name / "catalogue.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(catalogue)
        for op in ops:
            summary_rows.append((name, op, stats[op]))

    write_reports(out, all_cases, summary_rows, args)
    print(f"\n完成。總表：{out / 'CASES.md'}；統計：{out / 'summary.md'}")


def write_reports(out, all_cases, summary_rows, args):
    """寫 CASES.md（選中案例總表）和 summary.md（每種錯誤的統計）。"""
    lines = ["# 自動錯誤注入（正例）：選中案例總表", "",
             f"錯誤種類（{args.group} 組）：" + "、".join(f"{op} {OPERATORS[op]}" for op in ops_in(args.group)), "",
             (f"每個 Domain 最多 {args.per_domain} 個（各種錯誤輪流拿）；" if args.per_domain else f"每種錯誤每個 Domain 最多 {args.per_operator} 個；") + f"合格＝至少 {args.need_pass} 條成功、"
             f"{args.need_fail} 條失敗的參考計畫。隨機種子：`{args.seed}`。", "",
             "「全部計畫」欄是這個錯誤 Domain 在所有參考計畫上的結果；"
             "表現＝失敗計畫中，當場／延後／終點失敗各幾條。", "",
             "| 案例 | 變異體編號 | 錯誤種類 | 動作 | 部位 | 原條件 → 新條件 | 全部計畫 成功／失敗 | 表現 當場／延後／終點 |",
             "|---|---|---|---|---|---|---|---|"]
    for name, info in all_cases:
        m = info["mutation"]
        s = info["all_reference_plans"]
        sym = s["symptoms"]
        old = f"`{m['old']}`" if m["old"] else "新增"
        new = f"`{m['new']}`" if m["new"] else "刪除"
        lines.append(f"| {info['case']} | {m['mutant_id']} | {m['operator']} {m['operator_name']} | {m['action']} | "
                     f":{m['section']}[{m['index']}] | {old} → {new} | {s['passed']}／{s['failed']} | "
                     f"{sym.get('當場失敗', 0)}／{sym.get('延後失敗', 0)}／{sym.get('終點失敗', 0)} |")
    (out / "CASES.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    lines = ["# 每種錯誤的統計（正例）", "",
             "- 列出：程式列出的所有「只改一條」的改法。",
             "- 靜態擋掉：改完自相矛盾、重複等（原因見 catalogue.csv）。",
             "- 測不出來：所有參考計畫在錯誤 Domain 上都還是成功，用正例找不到這個錯（可能要靠反例）。",
             "- 計畫數不足：有失敗，但成功或失敗的計畫湊不滿門檻。",
             "- 合格：可以拿來做實驗的；選中的數量見 CASES.md。", "",
             "| Domain | 錯誤種類 | 方向 | 列出 | 靜態擋掉 | 測不出來 | 計畫數不足 | 合格 |",
             "|---|---|---|---|---|---|---|---|"]
    for name, op, c in summary_rows:
        lines.append(f"| {name} | {op} {OPERATORS[op]} | {DIRECTION[op]} | {c['列出']} | {c['靜態擋掉']} | {c['測不出來']} | "
                     f"{c['計畫數不足']} | {c['合格']} |")
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
