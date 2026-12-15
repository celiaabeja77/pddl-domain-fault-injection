# -*- coding: utf-8 -*-
"""
【這支程式在做什麼】—— 把錯誤注入的「每一步」都印出來給人看
正式的程式（inject_faults.py、make_negatives.py）一次處理上千個改法，只輸出最後結果。
這支程式只挑「一個 Domain、一個改法」，把每一步的中間結果寫成一份 Markdown 報告，
方便檢查程式到底做了什麼。

它呼叫的是正式程式裡的同一批函式（不是另外重寫一套），所以看到的就是正式程式的行為。
只有「逐步重播」那一段為了印出每一步的細節，另外寫了 trace_replay；
它的規則和 pddl_mini.replay 完全一樣，而且每次都會和 replay 的結果比對，不一致就停下來。

【報告內容】
  正例（每一步）：
    步驟 1  讀正確 Domain：每個動作的參數、前提、效果（各是一個 Section）
    步驟 2  讀參考計畫
    步驟 3  列出所有改法（每種錯誤幾個、前幾個長什麼樣子）
    步驟 4  靜態檢查（多少個被擋掉、為什麼）
    步驟 5  挑出要看的那一個改法，顯示改完的 Domain 和原本差在哪裡
    步驟 6  把每條參考計畫拿到錯誤 Domain 上重播，列出成功／失敗
    步驟 7  挑一條成功、一條失敗的計畫，一步一步顯示前提檢查和狀態變化
    步驟 8  判斷合不合格、有沒有被抽中
  反例（加上 --neg-mutant 才做，需要 Fast Downward，所以要用 venv 的 python 執行）：
    步驟 N1 改完的 Domain
    步驟 N2 是不是「保證沒有反例」
    步驟 N3 用哪些題目
    步驟 N4 每道題目：方法 1 直接規劃 → 做不出來才用方法 2（Lin 2025：改寫成規劃題目）

【執行方式】
  只看正例：
    python show_steps.py --domain miconic --mutant "REP-PARAM#28"
  正例＋反例：
    ../experiments/depot_faults/.venv_upfd/Scripts/python.exe show_steps.py \
        --domain miconic --mutant "REP-PARAM#28" --neg-mutant "DEL-PRE#16"
  報告寫在 步驟示範/<domain>_<改法編號>.md。
"""
import argparse
import difflib
import json
import os
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from inject_faults import evaluate, load_pool  # noqa: E402
from mutation_operators import (OPERATORS, all_mutations, apply_mutation, static_check)  # noqa: E402
from pddl_mini import load_domain, load_problem, parse_domain_text, replay, show  # noqa: E402

NEED_PASS, NEED_FAIL = 2, 2      # 和正式程式一樣：至少 2 條成功、2 條失敗才合格
NEG_NEED = 2                     # 每個反例案例要幾條反例（make_negatives.py 的預設）
NEG_MAX_PROBLEMS = 6             # 最多試幾道題目（做 output_relax/negative 時用的設定）
SHOW_ROWS = 10                   # 計畫很多時，表格只列前幾條（成功的全部列出），其餘只算總數


# ---------------------------------------------------------------------------
# 小工具
# ---------------------------------------------------------------------------
def fact_text(fact):
    """('lift-at','f1') → (lift-at f1)"""
    return show(fact)


def facts_block(facts):
    """把一堆事實排序後，每行一個，放進程式碼區塊。"""
    return "```\n" + "\n".join(fact_text(f) for f in sorted(facts)) + "\n```"


def trace_replay(domain, problem, plan, lines, title):
    """
    和 pddl_mini.replay 規則完全一樣的重播，但把每一步的細節寫進 lines：
      每一步：動作和參數 → 每一條前提成立嗎（✓／✗）→ 刪掉哪些、加入哪些。
    卡住就停；全部走完再檢查目標。
    回傳 True／False（計畫有沒有成功）。
    """
    lines += [f"#### {title}", ""]
    state = set(problem.init)
    lines += ["一開始的狀態（:init）：", "", facts_block(state), ""]
    ok = True
    for no, (name, args) in enumerate(plan, start=1):
        act = domain.actions[name]
        bind = {p: a for (p, _), a in zip(act.params, args)}
        ground = lambda lit: (lit.pred,) + tuple(bind.get(x, x) for x in lit.args)  # noqa: E731
        lines.append(f"**第 {no} 步：`({name} {' '.join(args)})`**　"
                     f"參數代換：{', '.join(f'{p}={a}' for p, a in bind.items())}")
        lines.append("")
        bad = False
        for lit in act.precondition.literals:
            g = ground(lit)
            holds = (g in state) != lit.neg
            want = f"(not {fact_text(g)})" if lit.neg else fact_text(g)
            lines.append(f"- 前提 {'✓' if holds else '✗ **不成立**'}　`{want}`")
            bad |= not holds
        if bad:
            lines += ["", f"→ **第 {no} 步的前提不成立，計畫在這裡卡住（失敗）。**", ""]
            ok = False
            break
        dels = {ground(l) for l in act.effect.literals if l.neg}
        adds = {ground(l) for l in act.effect.literals if not l.neg}
        really_del = sorted(d for d in dels if d in state)
        state -= dels
        really_add = sorted(a for a in adds if a not in state)
        state |= adds
        lines.append(f"- 效果：刪掉 {', '.join(f'`{fact_text(d)}`' for d in sorted(dels)) or '（無）'}；"
                     f"加入 {', '.join(f'`{fact_text(a)}`' for a in sorted(adds)) or '（無）'}")
        lines.append(f"- 狀態實際變化：少了 {', '.join(f'`{fact_text(d)}`' for d in really_del) or '（無）'}；"
                     f"多了 {', '.join(f'`{fact_text(a)}`' for a in really_add) or '（無）'}")
        lines.append("")
    if ok:
        goal_lines = [f"- 目標 {'✓' if g in state else '✗ **沒達成**'}　`{fact_text(g)}`" for g in problem.goal]
        lines += ["全部步驟走完，檢查目標：", ""] + goal_lines + [""]
        ok = all(g in state for g in problem.goal)
        lines += [f"→ **{'成功：每一步都能做，目標也達成。' if ok else '失敗：步驟都做完了，但目標沒達成。'}**", ""]
    # 安全檢查：和正式程式的模擬器比對
    assert ok == replay(domain, problem, plan).ok, "trace_replay 和 pddl_mini.replay 結果不一致"
    return ok


def balanced(text):
    """去掉多出來的右括號（檔案最後一個動作後面接著整份 Domain 的右括號）。"""
    while text.count(")") > text.count("("):
        text = text[:-1].rstrip()
    return text


def show_domain(domain, lines):
    """步驟 1：每個動作的參數、前提 Section、效果 Section。"""
    for act in domain.actions.values():
        lines.append(f"**動作 `{act.name}`**　參數："
                     + "、".join(f"`{p}`（型別 {t}）" for p, t in act.params))
        lines.append("")
        for sec_name, zh in (("precondition", "前提"), ("effect", "效果")):
            sec = getattr(act, sec_name)
            lines.append(f"- {zh}（一個 Section，has_and={sec.has_and}，共 {len(sec.literals)} 條）：")
            for i, lit in enumerate(sec.literals, start=1):
                kind = ""
                if sec_name == "effect":
                    kind = "刪除效果" if lit.neg else "新增效果"
                elif lit.neg:
                    kind = "要不成立"
                lines.append(f"  - 第 {i} 條 `{lit.text()}`" + (f"（{kind}）" if kind else ""))
        lines.append("")


# ---------------------------------------------------------------------------
# 正例
# ---------------------------------------------------------------------------
def positive_part(name, mid, lines):
    src = HERE / "sources" / name
    domain = load_domain(src / "domain.pddl")
    lines += [f"# 正例的每一步：{name}／{mid}", "",
              "正例的意思：計畫在**正確** Domain 上能走完，在**錯誤** Domain 上卡住。", ""]

    # 步驟 1
    lines += ["## 步驟 1：讀正確 Domain（pddl_mini.load_domain）", "",
              f"檔案：`sources/{name}/domain.pddl`。共 {len(domain.actions)} 個動作、"
              f"{len(domain.predicates)} 個 predicate。", "",
              "predicate 和每個位置的型別：" + "、".join(f"`{p}`{tuple(t)}" for p, t in domain.predicates.items()),
              ""]
    show_domain(domain, lines)

    # 步驟 2
    pool = load_pool(src)
    lines += ["## 步驟 2：讀參考計畫（inject_faults.load_pool）", "",
              f"共 {len(pool)} 條參考計畫，都是 Fast Downward 在正確 Domain 上解出來的。"
              "排序固定（先訓練題、再測試題，題號由小到大），之後挑計畫就照這個順序取最前面的。", "",
              "| 順序 | 計畫編號 | 步數 | 在正確 Domain 上 |", "|---|---|---|---|"]
    for i, (pid, _, prob, plan) in enumerate(pool, start=1):
        ok = replay(domain, prob, plan).ok
        assert ok, f"{pid} 在正確 Domain 上竟然失敗"
        if i <= SHOW_ROWS:
            lines.append(f"| {i} | {pid} | {len(plan)} | 成功 |")
    if len(pool) > SHOW_ROWS:
        lines.append(f"| … | 其餘 {len(pool) - SHOW_ROWS} 條 |  | 全部成功 |")
    lines.append("")

    # 步驟 3
    muts = list(all_mutations(domain))
    by_op = defaultdict(list)
    for m in muts:
        by_op[m.op].append(m)
    lines += ["## 步驟 3：列出所有改法（mutation_operators.all_mutations）", "",
              f"9 種錯誤套到每個動作上，共列出 {len(muts)} 個改法。每個改法只改一條條件。", "",
              "| 錯誤種類 | 個數 | 前 3 個例子 |", "|---|---|---|"]
    for op in OPERATORS:
        ex = "<br>".join(f"`{m.mid}` {m.describe()}" for m in by_op[op][:3])
        lines.append(f"| {op} {OPERATORS[op]} | {len(by_op[op])} | {ex} |")
    lines.append("")

    # 步驟 4
    reasons = Counter()
    examples = {}
    passed_static = Counter()
    for m in muts:
        r = static_check(domain, m, apply_mutation(domain, m))
        if r:
            reasons[r] += 1
            examples.setdefault(r, m)
        else:
            passed_static[m.op] += 1
    lines += ["## 步驟 4：靜態檢查（mutation_operators.static_check）", "",
              "不跑計畫，只看改完的文字。通過的個數：" +
              "、".join(f"{op} {passed_static[op]}/{len(by_op[op])}" for op in OPERATORS), ""]
    if reasons:
        lines += ["被擋掉的原因：", "", "| 原因 | 個數 | 例子 |", "|---|---|---|"]
        for r, n in reasons.most_common():
            lines.append(f"| {r} | {n} | `{examples[r].mid}` {examples[r].describe()} |")
    else:
        lines.append("這個 Domain 沒有改法被擋掉。")
    lines.append("")

    # 步驟 5
    m = next((x for x in muts if x.mid == mid), None)
    if m is None:
        raise SystemExit(f"找不到改法 {mid}")
    new_text = apply_mutation(domain, m)
    diff = "".join(difflib.unified_diff(domain.text.splitlines(keepends=True), new_text.splitlines(keepends=True),
                                        "正確 domain.pddl", "錯誤 domain.pddl"))
    reason = static_check(domain, m, new_text)
    lines += [f"## 步驟 5：挑出改法 `{mid}`，寫成錯誤 Domain（apply_mutation）", "",
              f"- 錯誤種類：{m.op} {OPERATORS[m.op]}" + (f"（{m.note}）" if m.note else ""),
              f"- 改的位置：動作 `{m.action}` 的 {m.section}，第 {m.index} 條",
              f"- 改法：{m.describe()}",
              f"- 靜態檢查：{'通過' if reason is None else '不通過：' + reason}", "",
              "和正確 Domain 的差別（`-` 是原本的，`+` 是改完的）：", "", "```diff", diff.rstrip("\n"), "```", ""]

    # 步驟 6
    mutant = parse_domain_text(new_text)
    result = evaluate(m, mutant, pool)
    lines += ["## 步驟 6：把每條參考計畫拿到錯誤 Domain 上重播（inject_faults.evaluate）", "",
              "| 計畫編號 | 步數 | 在錯誤 Domain 上 | 卡在第幾步 | 哪個動作 | 不成立的條件 | 失敗的表現 |",
              "|---|---|---|---|---|---|---|"]
    shown_fail = 0
    for pid, *_ in pool:
        r = result["runs"][pid]
        if not r["ok"]:
            shown_fail += 1
            if shown_fail > SHOW_ROWS:
                continue
        if r["ok"]:
            lines.append(f"| {pid} | {r['plan_length']} | 成功 |  |  |  |  |")
        else:
            where = "目標沒達成" if r["fail_where"] == "goal" else r["fail_action"]
            lines.append(f"| {pid} | {r['plan_length']} | **失敗** | {r['fail_step']} | {where} | "
                         f"{'、'.join(r['unmet'])} | {r['symptom']} |")
    if shown_fail > SHOW_ROWS:
        lines.append(f"| … | 其餘 {shown_fail - SHOW_ROWS} 條失敗的沒列出 |  |  |  |  |  |")
    lines += ["", "（成功的計畫全部列出；失敗的只列前 %d 條。）" % SHOW_ROWS,
              "", f"結果：成功 {len(result['passed'])} 條、失敗 {len(result['failed'])} 條。"
              f"失敗的表現：{dict(result['symptoms']) or '無'}。", "",
              "（當場失敗＝卡在被改的那個動作的前提；延後失敗＝卡在之後別的步驟；終點失敗＝走完但目標沒達成。）", ""]

    # 步驟 7
    pool_by_id = {p[0]: p for p in pool}
    lines += ["## 步驟 7：一步一步看（成功和失敗各挑第一條）", ""]
    for kind, ids in (("成功", result["passed"]), ("失敗", result["failed"])):
        if not ids:
            lines += [f"沒有{kind}的計畫。", ""]
            continue
        pid = ids[0]
        _, prob_path, prob, plan = pool_by_id[pid]
        lines += [f"### {kind}的計畫：{pid}（題目 `{prob_path.relative_to(HERE).as_posix()}`）", "",
                  "目標：" + "、".join(f"`{fact_text(g)}`" for g in prob.goal), ""]
        trace_replay(domain, prob, plan, lines, "在「正確」Domain 上")
        trace_replay(mutant, prob, plan, lines, "在「錯誤」Domain 上")

    # 步驟 8
    n_pass, n_fail = len(result["passed"]), len(result["failed"])
    if n_fail == 0:
        verdict = "測不出來（所有參考計畫都還是成功）"
    elif n_pass < NEED_PASS or n_fail < NEED_FAIL:
        verdict = f"計畫數不足（需要至少 {NEED_PASS} 條成功、{NEED_FAIL} 條失敗）"
    else:
        verdict = "合格"
    picked = None
    for f in (HERE / "output" / name).glob("*/case.json"):
        info = json.loads(f.read_text(encoding="utf-8"))
        if info["mutation"]["mutant_id"] == mid:
            picked = info
    lines += ["## 步驟 8：合不合格、有沒有被抽中", "",
              f"- 判斷（analyse_domain 的規則）：成功 {n_pass} 條、失敗 {n_fail} 條 → **{verdict}**。"]
    if picked:
        lines.append(f"- 抽樣：這個改法被抽中，成為案例 **{picked['case']}**（`output/{name}/{picked['case']}/`）。"
                     "案例裡放的計畫是：" + "、".join(f"{t['trace_id']}={t['plan_id']}" for t in picked["traces"]) +
                     "（S＝成功、F＝失敗，照步驟 2 的順序取最前面的）。")
    else:
        lines.append("- 抽樣：這個改法沒有出現在 `output/` 的案例裡（不合格，或合格但沒被抽中）。")
    lines.append("")


# ---------------------------------------------------------------------------
# 反例
# ---------------------------------------------------------------------------
def negative_part(name, mid, lines):
    import make_negatives as mn          # 這裡才載入：它需要 Fast Downward（venv 裡才有）

    src = HERE / "sources" / name
    correct = load_domain(src / "domain.pddl")
    m = next((x for x in all_mutations(correct) if x.mid == mid), None)
    if m is None:
        raise SystemExit(f"找不到改法 {mid}")
    text = apply_mutation(correct, m)
    mutant = parse_domain_text(text)
    diff = "".join(difflib.unified_diff(correct.text.splitlines(keepends=True), text.splitlines(keepends=True),
                                        "正確 domain.pddl", "錯誤 domain.pddl"))
    lines += ["", "---", "", f"# 反例的每一步：{name}／{mid}", "",
              "反例的意思：計畫在**錯誤** Domain 上能走完，在**正確** Domain 上卡住。", "",
              "## 步驟 N1：改完的 Domain", "",
              f"- 錯誤種類：{m.op} {OPERATORS[m.op]}", f"- 改法：{m.describe()}",
              f"- 靜態檢查：{static_check(correct, m, text) or '通過'}", "",
              "```diff", diff.rstrip("\n"), "```", ""]

    no_neg = mn.provably_no_negative(correct, m)
    lines += ["## 步驟 N2：是不是「保證沒有反例」（provably_no_negative）", "",
              f"結果：**{'是，正式程式會直接跳過' if no_neg else '不是，要實際去試'}**。", ""]
    if no_neg:
        return

    probs = []
    for plan in (src / "plans").glob("*.plan"):
        if plan.stat().st_size:
            split, _, stem = plan.stem.partition("_")
            probs.append(src / "problems" / split / f"{stem}.pddl")
    probs = sorted(probs, key=lambda p: (p.stat().st_size, p.parent.name, p.name))[:NEG_MAX_PROBLEMS]
    lines += ["## 步驟 N3：用哪些題目", "",
              f"只用正確 Domain 上有解的題目，從檔案最小的開始，最多 {NEG_MAX_PROBLEMS} 題："
              + "、".join(f"`{p.parent.name}/{p.name}`" for p in probs), ""]

    workdir = Path(tempfile.mkdtemp(prefix="show_steps_"))
    old_cwd = os.getcwd()
    os.chdir(workdir)                    # Fast Downward 的暫存檔寫在這裡
    mutant_path = workdir / "mutant_domain.pddl"
    mutant_path.write_text(text, encoding="utf-8")
    lines += ["## 步驟 N4：每道題目試著做反例（make_negatives.try_problem）", "",
              "方法 1：直接在錯誤 Domain 上規劃，拿到正確 Domain 上檢查。",
              "方法 2（方法 1 做不出來才用）：Lin 2025 的做法，把「找反例」改寫成一道規劃題目"
              "（make_negatives.compile_negative_task），交給 Fast Downward 解，再還原成真正的動作。", ""]
    found = 0
    shown_task = False
    try:
        for prob_path in probs:
            if found >= NEG_NEED:
                break
            problem = load_problem(prob_path)
            lines += [f"### 題目 `{prob_path.parent.name}/{prob_path.name}`", "",
                      "目標：" + "、".join(f"`{fact_text(g)}`" for g in problem.goal), ""]
            # 方法 1
            try:
                plan1 = mn.parse_plan_text(mn.solve(mutant_path, prob_path))
            except Exception as e:  # noqa: BLE001
                plan1 = []
                lines.append(f"規劃器出錯：{type(e).__name__}")
            lines += ["#### 方法 1：直接在錯誤 Domain 上規劃", "",
                      "Fast Downward 在錯誤 Domain 上解出的計畫：" +
                      ("、".join(f"`({a} {' '.join(x)})`" for a, x in plan1) if plan1 else "（沒有解出來）"), ""]
            if plan1 and replay(mutant, problem, plan1).ok:
                if not trace_replay(correct, problem, plan1, lines, "把它拿到「正確」Domain 上"):
                    lines += ["→ **方法 1 成功：錯誤 Domain 上走得完、正確 Domain 上卡住，這就是一條反例。**", ""]
                    found += 1
                    continue
                lines += ["→ 這條計畫在正確 Domain 上也走得完，不是反例。改用方法 2。", ""]
            lines += ["#### 方法 2：改寫成規劃題目（Lin 2025）", ""]
            dom_text, task_text = mn.compile_negative_task(correct, mutant, prob_path.read_text(encoding="utf-8"),
                                                            problem)
            if not shown_task:
                # 只在第一道題目展示改寫結果（每道題目的改寫方式都一樣）
                acts = [blk for blk in dom_text.split("(:action ")[1:]
                        if blk.startswith(f"{m.action}--") or blk.startswith(f"{mn.TAG}--")]
                lines += ["改寫出來的規劃題目長什麼樣子（只列被改的動作 "
                          f"`{m.action}` 的各種版本，和「檢查目標」的動作）", "",
                          "- 每個 predicate 複製成兩份：`--m` 是錯誤 Domain 的狀態、`--c` 是正確 Domain 的狀態。",
                          "- `--ok`：兩邊都允許；`--brkK`：錯誤 Domain 允許、正確 Domain 的第 K 條前提不成立（漏洞）；"
                          "`--aft`：漏洞之後只管錯誤 Domain；`negsearch--goal-…`：兩邊都走完，但正確 Domain 的目標沒達成。",
                          "", "```pddl"] + [balanced("(:action " + blk.rstrip()) for blk in acts] + ["```", ""]
                shown_task = True
            dom_path, task_path = workdir / "negsearch_domain.pddl", workdir / "negsearch_problem.pddl"
            dom_path.write_text(dom_text, encoding="utf-8")
            task_path.write_text(task_text, encoding="utf-8")
            try:
                raw_plan = mn.parse_plan_text(mn.solve(dom_path, task_path))
            except Exception as e:  # noqa: BLE001
                raw_plan = []
                lines.append(f"規劃器出錯：{type(e).__name__}")
            if not raw_plan:
                lines += ["規劃器沒解出來：這道題目做不出反例。", ""]
                continue
            plan = mn.decode_plan(raw_plan)
            lines += ["Fast Downward 解出的計畫（改寫後的名稱）：" +
                      "、".join(f"`({a} {' '.join(x)})`" for a, x in raw_plan), "",
                      "還原成真正的動作：" + "、".join(f"`({a} {' '.join(x)})`" for a, x in plan), ""]
            ok_mut = replay(mutant, problem, plan).ok
            lines += [f"在錯誤 Domain 上重播：{'走得完 ✓' if ok_mut else '走不完 ✗（不應該發生）'}。拿到正確 Domain 上檢查：", ""]
            if ok_mut and not trace_replay(correct, problem, plan, lines, "在「正確」Domain 上"):
                lines += ["→ **這就是一條反例：錯誤 Domain 上走得完、正確 Domain 上卡住。**", ""]
                found += 1
            else:
                lines += ["→ 不是反例（不應該發生，代表改寫有錯）。", ""]
    finally:
        os.chdir(old_cwd)
    lines += ["## 結果", "",
              f"做出 {found} 條反例（需要 {NEG_NEED} 條）→ "
              f"**{'成為一個反例案例' if found >= NEG_NEED else '不夠，不算案例'}**。", ""]


def main():
    """讀指令參數，跑正例（和反例），把報告寫到 步驟示範/ 資料夾。"""
    ap = argparse.ArgumentParser(description="把錯誤注入的每一步都寫成報告")
    ap.add_argument("--domain", default="miconic")
    ap.add_argument("--mutant", default="REP-PARAM#28", help="正例要看的改法編號")
    ap.add_argument("--neg-mutant", default=None, help="反例要看的改法編號（不給就不做反例）")
    args = ap.parse_args()
    lines = []
    positive_part(args.domain, args.mutant, lines)
    if args.neg_mutant:
        negative_part(args.domain, args.neg_mutant, lines)
    out_dir = HERE / "步驟示範"
    out_dir.mkdir(exist_ok=True)
    tag = args.mutant + (f"_反例_{args.neg_mutant}" if args.neg_mutant else "")
    out = out_dir / f"{args.domain}_{tag.replace('#', '-')}.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("寫到", out)


if __name__ == "__main__":
    main()
