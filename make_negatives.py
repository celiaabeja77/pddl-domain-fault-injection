# -*- coding: utf-8 -*-
"""
【這支程式在做什麼】—— 自動產生「反例」
反例＝一條計畫，它
    在「錯誤 Domain」上會成功（每一步都能做，最後也達成目標），
    在「正確 Domain」上卻會失敗（某一步做不了，或走完了目標沒達成）。
也就是說：錯誤 Domain 「放行了不該放行的計畫」。

【為什麼需要反例】
正例（inject_faults.py）是正確 Domain 上能成功的計畫。
如果錯誤讓 Domain「變寬鬆」（例如刪前提、刪刪除效果），
正確的計畫放上去一定還是成功，正例永遠抓不到這種錯誤。
反例剛好相反：它專門抓「錯誤 Domain 允許太多」的情況。
所以正例抓「變嚴格」，反例抓「變寬鬆」，兩者互補。

【反例和正例分開放】
輸出在 fault_injection/output_negative/，和正例的 output/ 完全分開。
兩邊都用同一套變異體編號（例如 DEL-PRE#3），之後如果要合併，靠編號對起來即可。

【怎麼自動產生】（2026-12-11 改版）每個錯誤 Domain、每道題目，依序試兩種方法：
  方法 1「直接規劃」：請 Fast Downward 在錯誤 Domain 上解這道題目，
     解出的計畫拿到正確 Domain 上重播，卡住就是反例。
  方法 2「改寫成規劃題目」（方法 1 做不出反例才用）：
     把「找一條在錯誤 Domain 走得完、在正確 Domain 走不完的計畫」改寫成一道普通的規劃題目
     （compile_negative_task）：讓計畫同時在兩個 Domain 裡執行、各記一份狀態，
     目標是「錯誤 Domain 達成目標，而且正確 Domain 在途中某一步卡住（或終點沒達成）」。
     交給 Fast Downward 解，再還原成真正的動作（decode_plan）。規劃器有系統地搜尋，不會亂繞。
  最後一定再檢查一次：錯誤 Domain 重播成功、正確 Domain 重播失敗，才算反例。
  【參考文獻】方法 2 的想法：Lin et al.（AAAI 2025）實驗一節，用 Fast Downward 解「改寫成規劃問題」的題目
            來產生負計畫；反例（negative plan）的定義也來自這篇的 Abstract。
  【自己的設計】論文沒寫出改寫的細節，compile_negative_task 的改寫方式是我們自己寫的；
            「先方法 1、不行再方法 2」的順序也是我們定的（只用方法 2 時大 Domain 在 30 秒內解不出來）。

  舊做法（2026-12-10 以前）：方法 2 是「隨機走、碰到漏洞就停，再從漏洞規劃到終點」。
  隨機走會繞路（有些反例到第 10～40 步才碰到漏洞），所以改掉。
  舊結果在 output_relax/negative_v1_randomwalk/。

【反例在正確 Domain 上怎麼失敗】
  卡在前提：某一步在正確 Domain 上做不了（會記下第幾步、哪個動作、哪個條件不成立）。
  終點失敗：每一步都做得了，但目標在正確 Domain 上沒達成。

【預期】
  DEL-PRE、DEL-DEL、ADD-ADD（變寬鬆）：應該找得到反例。
  ADD-PRE、DEL-ADD、ADD-DEL（變嚴格）：找不到反例，因為錯誤 Domain 能做的事，正確 Domain 都能做。
                              當 Domain 的前提完全沒有 not 時，這一點可以證明（見 provably_no_negative），
                              程式會直接跳過這些變異體，不浪費時間；前提有 not 的 Domain 照常去試。
  REP-PARAM、NEG、REP-PRED：兩種都可能。

【執行方式】（要用裝了規劃器的 Python；先跑過 fetch_domains.py、make_plans.py）
    experiments/depot_faults/.venv_upfd/Scripts/python.exe fault_injection/make_negatives.py
常用參數：
    --domains maze manymiconic     只做指定的 Domain
    --per-operator 2               每種錯誤每個 Domain 要做出幾個案例（預設 2）
    --need 2                       每個案例要幾條反例（預設 2，取自不同題目）
    --max-mutants 12               每種錯誤最多試幾個變異體（避免變嚴格的錯誤白白跑很久）
    --max-problems 6               每個變異體最多試幾道題目（從檔案最小的題目開始，比較快）
    --group all                    用哪一組錯誤：all（預設）、main、relax（見 mutation_operators.py）

【輸出】fault_injection/output_negative/
    CASES.md                        選中案例總表
    summary.md                      每種錯誤：試了幾個變異體、做出幾個案例
    <domain>/tried.csv              每個試過的變異體、每道題目的結果
    <domain>/<案例編號>/domain.pddl  錯誤 Domain
    <domain>/<案例編號>/diff.txt     和正確 Domain 的差異（只會有一處）
    <domain>/<案例編號>/case.json    改了什麼、每條反例怎麼來的、在正確 Domain 上怎麼失敗
    <domain>/<案例編號>/traces/      N1、N2…（反例計畫）和對應的官方題目
"""
import argparse
import csv
import difflib
import json
import os
import random
import shutil
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
from make_plans import solve  # noqa: E402  （呼叫 Fast Downward 的函式，和求參考計畫用的是同一個）
from mutation_operators import DIRECTION, OPERATORS, all_mutations, apply_mutation, ops_in, static_check  # noqa: E402
from pddl_mini import (Node, load_domain, load_problem, parse_domain_text, parse_sexp, read_plan,  # noqa: E402
                       replay, show)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# 和正例一樣的 Domain 與前綴（直接用 inject_faults.py 的那一份，兩邊才不會不一致）
from inject_faults import PREFIX  # noqa: E402
TAG = "negsearch"  # 改寫出來的規劃題目裡，額外加的名稱都用這個開頭，避免和原本的名稱撞到


# ---------------------------------------------------------------------------
# 工具 1：一步一步檢查（show_steps.py 也會用到）
# ---------------------------------------------------------------------------
def step_ok(domain, name, args, state):
    """在 state 下，這一個具體步驟（動作名稱＋參數）能不能做？"""
    act = domain.actions[name]
    bind = dict(zip([p for p, _ in act.params], args))
    return all(((lit.pred,) + tuple(bind.get(a, a) for a in lit.args) in state) != lit.neg
               for lit in act.precondition.literals)


def step_apply(domain, name, args, state):
    """做這一步之後的新狀態（先刪除、再新增，PDDL 的規定）。"""
    act = domain.actions[name]
    bind = dict(zip([p for p, _ in act.params], args))
    g = lambda l: (l.pred,) + tuple(bind.get(a, a) for a in l.args)  # noqa: E731
    return (state - {g(l) for l in act.effect.literals if l.neg}) | {g(l) for l in act.effect.literals if not l.neg}


# ---------------------------------------------------------------------------
# 工具 2：把「找反例」改寫成一道規劃題目（Lin et al. AAAI 2025 的做法）
# ---------------------------------------------------------------------------
def compile_negative_task(correct, mutant, problem_text, problem):
    """
    把「找一條反例」改寫成一道普通的規劃題目，交給規劃器去解。
    【參考文獻】Lin et al.（AAAI 2025）實驗一節：
      「把計算正計畫和負計畫的工作，編成另一個規劃問題，它的解就代表我們要的計畫」，用 Fast Downward 解。
    【自己的設計】論文沒有寫出編法的細節，下面是我們自己照這個想法寫的編法。

    想法：讓同一條計畫「同時」在兩個 Domain 裡執行，各自記一份狀態：
      每個 predicate p 複製成兩份：p--m（錯誤 Domain 的狀態）和 p--c（正確 Domain 的狀態）。
      另外加三個旗子：
        negsearch-ok     ：兩邊都還走得通（一開始就成立）
        negsearch-broken ：正確 Domain 已經在某一步卡住了
        negsearch-found  ：已經確定是反例
    每個動作 a 改寫成幾種版本：
      a--ok   ：兩邊都允許。前提＝錯誤 Domain 的前提（--m）＋正確 Domain 的前提（--c）＋ok；
                效果＝兩份狀態各自照自己的 Domain 更新。
      a--brkK ：「漏洞」：錯誤 Domain 允許，正確 Domain 的第 K 條前提不成立。
                前提＝錯誤 Domain 的前提（--m）＋正確 Domain 第 K 條前提「反過來」（--c）＋ok；
                效果＝錯誤 Domain 的狀態照常更新；ok 拿掉，加上 broken 和 found。
                （「正確 Domain 不允許」＝「至少有一條前提不成立」，所以每一條各做一個版本。）
      a--aft  ：漏洞之後，只管錯誤 Domain 走到終點。前提＝錯誤 Domain 的前提（--m）＋broken。
    另外，加「檢查目標」的動作 negsearch--goal-p（目標裡用到的每個 predicate p 一個）：
      兩邊每一步都走得通，錯誤 Domain 已經達成全部目標，但正確 Domain 有某一條目標沒達成
      → 也是反例（「終點失敗」）。做完這個動作就不能再做任何動作（ok 拿掉、也沒有 broken）。
    目標：錯誤 Domain 的全部目標成立，而且 found 成立。

    規劃器解出來的計畫，把 --ok／--brk／--aft 去掉、檢查目標的動作刪掉，就是一條真正的計畫：
    錯誤 Domain 上走得完，正確 Domain 上會卡住。
    回傳 (改寫後的 Domain 文字, 改寫後的題目文字)。
    """
    typed = ":typing" in correct.requirements
    assert list(correct.actions) == list(mutant.actions)

    def lit(l, side, flip=False):
        """把一條條件改寫到某一份（side：m＝錯誤、c＝正確）；flip=True 時正負顛倒（用在「這條前提不成立」）。"""
        atom = f"({l.pred}--{side}{''.join(' ' + a for a in l.args)})"
        return f"(not {atom})" if (l.neg != flip) else atom

    def fact(f, side):
        """把題目裡的一個事實（例如 ('lift-at','f0')）改寫到某一份，例如 (lift-at--m f0)。"""
        return f"({f[0]}--{side}{''.join(' ' + a for a in f[1:])})"

    def conj(parts):
        """把好幾條條件用 and 接起來；沒有條件時寫 (and)。"""
        return "(and " + " ".join(parts) + ")" if parts else "(and)"

    def params(act):
        """把動作的參數寫回 PDDL 文字，例如 ?f1 - floor ?f2 - floor。"""
        return " ".join(f"{p} - {t}" if typed else p for p, t in act.params)

    root = parse_sexp(correct.text)
    raw = {n.items[0]: correct.text[n.start:n.end] for n in root.items[1:] if isinstance(n, Node)}
    reqs = [r for r in correct.requirements if r != ":negative-preconditions"] + [":negative-preconditions"]

    preds = []
    for p, types in correct.predicates.items():
        args = " ".join(f"?x{i} - {t}" if typed else f"?x{i}" for i, t in enumerate(types))
        for side in ("m", "c"):
            preds.append(f"({p}--{side} {args})".replace(" )", ")"))
    preds += [f"({TAG}-ok)", f"({TAG}-broken)", f"({TAG}-found)"]

    acts = []
    for name, ma in mutant.actions.items():
        ca = correct.actions[name]
        assert ma.params == ca.params, "改錯不會改動作的參數"
        m_pre = [lit(l, "m") for l in ma.precondition.literals]
        m_eff = [lit(l, "m") for l in ma.effect.literals]
        c_pre = [lit(l, "c") for l in ca.precondition.literals]
        c_eff = [lit(l, "c") for l in ca.effect.literals]
        acts.append(f"(:action {name}--ok :parameters ({params(ma)})\n"
                    f"  :precondition {conj(m_pre + c_pre + [f'({TAG}-ok)'])}\n"
                    f"  :effect {conj(m_eff + c_eff)})")
        for k, l in enumerate(ca.precondition.literals, start=1):
            acts.append(f"(:action {name}--brk{k} :parameters ({params(ma)})\n"
                        f"  :precondition {conj(m_pre + [lit(l, 'c', flip=True), f'({TAG}-ok)'])}\n"
                        f"  :effect {conj(m_eff + [f'(not ({TAG}-ok))', f'({TAG}-broken)', f'({TAG}-found)'])})")
        acts.append(f"(:action {name}--aft :parameters ({params(ma)})\n"
                    f"  :precondition {conj(m_pre + [f'({TAG}-broken)'])}\n"
                    f"  :effect {conj(m_eff)})")
    # 「檢查目標」的動作：Domain 檔裡不能直接寫題目的物件（例如 p0），
    # 所以每個出現在目標裡的 predicate p，加一個標記 negsearch-isgoal-p，在題目的初始狀態裡標出哪些是目標，
    # 動作再用參數去配。做完這個動作後 ok 被拿掉、也沒有 broken，之後什麼動作都不能做，
    # 所以題目的目標「錯誤 Domain 的目標都成立」只能在這一刻成立。
    goal_m = [fact(g, "m") for g in problem.goal]
    for p in sorted({g[0] for g in problem.goal}):
        types = correct.predicates[p]
        xs = [f"?x{i}" for i in range(len(types))]
        plist = " ".join(f"{x} - {t}" if typed else x for x, t in zip(xs, types))
        preds.append(f"({TAG}-isgoal-{p} {plist})".replace(" )", ")"))
        atom_c = f"({p}--c{''.join(' ' + x for x in xs)})"
        mark = f"({TAG}-isgoal-{p}{''.join(' ' + x for x in xs)})"
        acts.append(f"(:action {TAG}--goal-{p} :parameters ({plist})\n"
                    f"  :precondition {conj([mark, '(not ' + atom_c + ')', f'({TAG}-ok)'])}\n"
                    f"  :effect {conj([f'(not ({TAG}-ok))', f'({TAG}-found)'])})")

    dom = [f"(define (domain {correct.name}-{TAG})", f"  (:requirements {' '.join(reqs)})"]
    for key in (":types", ":constants"):
        if key in raw:
            dom.append("  " + raw[key])
    dom.append("  (:predicates\n    " + "\n    ".join(preds) + ")")
    dom += acts
    dom.append(")")

    # 題目：物件不動；初始狀態每個事實複製成兩份＋ok；目標＝錯誤 Domain 的目標＋found
    proot = parse_sexp(problem_text)
    pieces = {n.items[0]: n for n in proot.items[1:] if isinstance(n, Node)}
    out = problem_text
    replace = {
        ":domain": f"(:domain {correct.name}-{TAG})",
        ":init": "(:init\n    " + "\n    ".join([fact(f, s) for f in sorted(problem.init) for s in ("m", "c")]
                                                + [f"({TAG}-isgoal-{g[0]}{''.join(' ' + a for a in g[1:])})"
                                                   for g in problem.goal]
                                                + [f"({TAG}-ok)"]) + ")",
        ":goal": "(:goal " + conj(goal_m + [f"({TAG}-found)"]) + ")",
    }
    for key in sorted(replace, key=lambda k: -pieces[k].start):      # 從後面往前換，位置才不會亂
        n = pieces[key]
        out = out[:n.start] + replace[key] + out[n.end:]
    return "\n".join(dom) + "\n", out


def plan_text(steps):
    """把計畫（一串 (動作, 參數)）寫成文字，一行一步，例如 (load-truck p1 t1 l1)。"""
    return "".join(f"({name} {' '.join(args)})\n" for name, args in steps)


def parse_plan_text(text):
    """把規劃器輸出的計畫文字讀回一串 (動作, 參數)；全部轉小寫，和 Domain 的寫法一致。"""
    steps = []
    for line in text.splitlines():
        words = line.strip().lower().strip("()").split()
        if words:
            steps.append((words[0], tuple(words[1:])))
    return steps


def decode_plan(steps):
    """
    把改寫後題目的計畫，還原成真正的計畫：
      load-truck--ok、load-truck--brk2、load-truck--aft → load-truck；
      negsearch--goal-served（檢查目標，不是真正的動作）→ 刪掉。
    """
    real = []
    for name, args in steps:
        if name.startswith(f"{TAG}--"):
            continue
        real.append((name.split("--")[0], args))
    return real


# ---------------------------------------------------------------------------
# 對一個錯誤 Domain、一道題目，試著做出一條反例
# ---------------------------------------------------------------------------
def try_problem(correct, mutant, mutant_path, prob_path, workdir):
    """
    對一個錯誤 Domain、一道題目，試著做出一條反例。依序試兩種方法：
      方法 1「直接規劃」：請 Fast Downward 在錯誤 Domain 上解這道題目，
             解出的計畫拿到正確 Domain 上重播，卡住就是反例。又快、計畫也自然。
      方法 2「改寫成規劃題目」（方法 1 做不出反例才用）：
             compile_negative_task 把「找反例」改寫成一道規劃題目，交給 Fast Downward 解，
             再還原成真正的動作（decode_plan）。規劃器有系統地找，不會隨機繞路。
             【參考文獻】Lin et al.（AAAI 2025）實驗一節的做法。
    【自己的設計】「先方法 1、不行再方法 2」的順序是我們自己定的（2026-12-11）：
      只用方法 2 時，改寫後的題目是原本的兩倍大，barman、freecell、tidybot 在 30 秒內解不出來；
      Lin 2025 每題給 15 分鐘，我們沒有那麼多時間。
    最後一定再檢查一次：錯誤 Domain 上重播成功、正確 Domain 上重播失敗，才算反例。
    回傳 (反例計畫, 怎麼來的, 正確 Domain 上的失敗情形)；做不出來回傳 (None, 原因, None)。
    """
    problem = load_problem(prob_path)

    def check(steps):
        """錯誤 Domain 成功、正確 Domain 失敗，才算反例；是的話回傳正確 Domain 上的重播結果。"""
        if steps and replay(mutant, problem, steps).ok:
            r = replay(correct, problem, steps)
            if not r.ok:
                return r
        return None

    # 方法 1：直接在錯誤 Domain 上規劃
    try:
        steps = parse_plan_text(solve(mutant_path, prob_path))
    except Exception as e:  # noqa: BLE001  （規劃器本身出錯，例如讀不懂某個寫法）
        steps = []
        print(f"      規劃器出錯（直接規劃）：{type(e).__name__}", flush=True)
    r = check(steps)
    if r:
        return steps, "直接規劃", r

    # 方法 2：改寫成規劃題目（Lin 2025）
    dom_text, prob_text = compile_negative_task(correct, mutant, prob_path.read_text(encoding="utf-8"), problem)
    dom_path, task_path = workdir / "negsearch_domain.pddl", workdir / "negsearch_problem.pddl"
    dom_path.write_text(dom_text, encoding="utf-8")
    task_path.write_text(prob_text, encoding="utf-8")
    try:
        text = solve(dom_path, task_path)
    except Exception as e:  # noqa: BLE001
        print(f"      規劃器出錯（改寫題目）：{type(e).__name__}: {str(e)[:150]}", flush=True)
        return None, "規劃器出錯", None
    if not text:
        return None, "兩種方法都做不出來（時間內找不到，或根本沒有反例）", None
    steps = decode_plan(parse_plan_text(text))
    r = check(steps)
    if r:
        return steps, "改寫成規劃題目（Lin 2025）", r
    # 理論上不會走到這裡；走到就代表改寫有錯，要停下來查
    raise RuntimeError(f"改寫題目解出的計畫沒通過檢查：{prob_path}\n{text}")


# ---------------------------------------------------------------------------
# 工具 3：哪些錯誤「保證」不會有反例（不用白跑）
# ---------------------------------------------------------------------------
def provably_no_negative(correct, m):
    """
    回傳 True 表示：這個錯誤 Domain 保證找不到反例，可以直接跳過。

    條件：錯誤是 ADD-PRE（多加一條「正面」前提）、DEL-ADD（刪新增效果）或 ADD-DEL（多加刪除效果），
          而且正確 Domain 的前提裡完全沒有 not。

    為什麼保證找不到（白話證明）：
      拿任何一條計畫，同時在兩個 Domain 裡一步一步執行，比較兩邊的狀態。
      ADD-PRE：效果完全一樣，所以兩邊的狀態永遠一樣。
               錯誤 Domain 的前提只是多一條，所以錯誤 Domain 能做的步驟，正確 Domain 一定也能做。
      DEL-ADD：錯誤 Domain 每次少加一個事實，所以它的狀態永遠是正確 Domain 狀態的「一部分」。
      ADD-DEL：錯誤 Domain 每次多刪一個事實，理由和 DEL-ADD 一樣，狀態永遠是正確 Domain 的「一部分」。
               前提都是「某事實要成立」（沒有 not），錯誤 Domain 裡成立的，正確 Domain 裡也一定成立。
      兩種情況下，錯誤 Domain 能走完的計畫，正確 Domain 也走得完；
      目標都是「某些事實要成立」，錯誤 Domain 達成了，正確 Domain 也一定達成。
      所以「錯誤 Domain 成功、正確 Domain 失敗」不可能發生。
    前提裡有 not 的 Domain 不適用這個證明（少一個事實反而可能讓 not 成立），那時照常去試。
    【參考文獻】想法接近 Lin et al.（AAAI 2023）：「加前提不可能讓動作變得能做」（Tantakoun 2025 綜述 4.2 節的轉述）。
    【自己的設計】上面的證明，以及擴充到「刪新增效果」「多加刪除效果」，是我們自己寫的。
    """
    has_not = any(l.neg for a in correct.actions.values() for l in a.precondition.literals)
    if has_not:
        return False
    if m.op == "ADD-PRE" and not m.new.neg:
        return True
    return m.op in ("DEL-ADD", "ADD-DEL")


# ---------------------------------------------------------------------------
# 主程式
# ---------------------------------------------------------------------------
def main():
    """
    主程式：做反例。
      1. 讀指令參數（Domain、哪一組錯誤、每種錯誤要幾個案例、最多試幾個改法、最多試幾道題目）。
      2. 每個 Domain：
         a. 挑題目：只用正確 Domain 上有解的題目，從檔案小的開始（規劃得快）。
         b. 列出所有改法，只留下通過靜態檢查的，依錯誤種類分組。
         c. 每種錯誤：先去掉「保證沒有反例」的（provably_no_negative），
            剩下的隨機排序（種子固定），一個一個試；
            每個改法在每道題目上用 try_problem 試著做反例，湊滿 --need 條就算一個案例。
         d. 每一次嘗試的結果都記在 tried.csv（包含失敗的原因）。
      3. 最後寫總表 CASES.md 和統計 summary.md。
    """
    ap = argparse.ArgumentParser(description="自動產生反例（錯誤 Domain 成功、正確 Domain 失敗）")
    ap.add_argument("--domains", nargs="*", default=list(PREFIX))
    ap.add_argument("--per-operator", type=int, default=2)
    ap.add_argument("--need", type=int, default=2)
    ap.add_argument("--max-mutants", type=int, default=12)
    ap.add_argument("--max-problems", type=int, default=6)
    ap.add_argument("--seed", default="negatives-2026-12-09")
    ap.add_argument("--group", choices=["main", "relax", "all"], default="all",
                    help="用哪一組錯誤：all＝全部 9 種；main＝主要的 6 種；relax＝只會變寬鬆的 3 種")
    ap.add_argument("--out", default=str(HERE / "output_negative"))
    args = ap.parse_args()
    ops = ops_in(args.group)
    print(f"錯誤種類（{args.group}）：{'、'.join(ops)}", flush=True)

    # 一定要先轉成絕對路徑：下面會切換到暫存資料夾，相對路徑會變成寫進暫存資料夾，
    # 結束時跟著暫存資料夾一起被刪掉。（2026-12-10 修正：曾因此遺失一整批反例）
    out = Path(args.out).resolve()
    if out.exists():
        shutil.rmtree(out)                 # 只清掉本程式自己的輸出資料夾
    out.mkdir(parents=True)
    workdir = Path(tempfile.mkdtemp(prefix="make_negatives_"))
    os.chdir(workdir)                      # Fast Downward 的暫存檔寫在這裡，不會弄髒專案資料夾

    all_cases, summary = [], []
    for name in args.domains:
        print(f"\n===== {name} =====", flush=True)
        src = HERE / "sources" / name
        correct = load_domain(src / "domain.pddl")

        # 題目順序：檔案由小到大（小題目規劃得快）。只用有參考計畫的題目，確定它在正確 Domain 上有解。
        probs = []
        for plan in (src / "plans").glob("*.plan"):
            if plan.stat().st_size:
                split, _, stem = plan.stem.partition("_")
                probs.append(src / "problems" / split / f"{stem}.pddl")
        probs = sorted(probs, key=lambda p: (p.stat().st_size, p.parent.name, p.name))[:args.max_problems]

        # 列出所有變異體，只留下通過靜態檢查的，依錯誤種類分組
        groups = defaultdict(list)
        for m in all_mutations(correct, ops):
            text = apply_mutation(correct, m)
            if static_check(correct, m, text) is None:
                groups[m.op].append((m, text))

        log_rows = []
        n_case = 0
        for op in ops:
            rng = random.Random(f"{args.seed}-{name}-{op}")
            cands = [(m, t) for m, t in groups[op] if not provably_no_negative(correct, m)]
            if groups[op] and not cands:
                print(f"  {op}：{len(groups[op])} 個變異體都保證沒有反例（見 provably_no_negative），跳過", flush=True)
                summary.append((name, op, len(groups[op]), 0, 0, "保證沒有反例，跳過"))
                continue
            rng.shuffle(cands)                 # 隨機決定試的順序（種子固定）
            got, tried = 0, 0
            for m, text in cands[:args.max_mutants]:
                if got >= args.per_operator:
                    break
                tried += 1
                mutant = parse_domain_text(text)
                mutant_path = workdir / "mutant_domain.pddl"     # 方法 1 直接規劃要用
                mutant_path.write_text(text, encoding="utf-8")
                print(f"  {m.mid:12s} {m.describe()}", flush=True)
                negatives = []
                for prob in probs:
                    if len(negatives) >= args.need:
                        break
                    steps, how, r = try_problem(correct, mutant, mutant_path, prob, workdir)
                    log_rows.append({"mutant_id": m.mid, "operator": op, "change": m.describe(),
                                     "problem": f"{prob.parent.name}/{prob.name}",
                                     "result": "反例" if steps else how, "method": how if steps else ""})
                    if steps:
                        negatives.append((prob, steps, how, r))
                print(f"      → 反例 {len(negatives)} 條", flush=True)
                if len(negatives) < args.need:
                    continue
                got += 1
                n_case += 1
                case_id = f"{PREFIX.get(name, name[:2].upper())}-N{n_case:02d}"
                all_cases.append(write_case(out / name / case_id, case_id, correct, m, text, negatives, src))
            summary.append((name, op, len(groups[op]), tried, got, ""))

        (out / name).mkdir(parents=True, exist_ok=True)
        with open(out / name / "tried.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["mutant_id", "operator", "change", "problem", "result", "method"])
            w.writeheader()
            w.writerows(log_rows)

    write_reports(out, all_cases, summary, args)
    shutil.rmtree(workdir, ignore_errors=True)
    print(f"\n完成。總表：{out / 'CASES.md'}")


def write_case(case_dir, case_id, correct, m, text, negatives, src):
    """把一個反例案例寫成一個資料夾。"""
    (case_dir / "traces").mkdir(parents=True)
    (case_dir / "domain.pddl").write_text(text, encoding="utf-8", newline="")
    diff = difflib.unified_diff(correct.text.splitlines(keepends=True), text.splitlines(keepends=True),
                                "reference/domain.pddl", f"{case_id}/domain.pddl")
    (case_dir / "diff.txt").write_text("".join(diff), encoding="utf-8")
    traces = []
    for i, (prob, steps, how, r) in enumerate(negatives, start=1):
        tid = f"N{i}"
        (case_dir / "traces" / f"{tid}.plan").write_text(plan_text(steps), encoding="utf-8", newline="\n")
        shutil.copyfile(prob, case_dir / "traces" / f"{tid}_problem.pddl")
        traces.append({
            "trace_id": tid,
            "problem": f"{prob.parent.name}/{prob.name}",
            "method": how,
            "plan_length": len(steps),
            "on_mutant": "成功",
            "on_correct": {"fail_where": r.fail_where, "fail_step": r.fail_step,
                           "fail_action": r.fail_action, "unmet": r.unmet},
        })
    info = {"case": case_id, "mutation": m.to_json(), "traces": traces}
    (case_dir / "case.json").write_text(json.dumps(info, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return info


def write_reports(out, all_cases, summary, args):
    """
    寫兩份報告：
      CASES.md  ：每個反例案例一行，寫改了什麼、反例怎麼來的、在正確 Domain 上第幾步失敗。
      summary.md：每個 Domain、每種錯誤，有幾個改法、試了幾個、做出幾個案例。
    """
    lines = ["# 自動錯誤注入（反例）：選中案例總表", "",
             "反例＝在錯誤 Domain 上成功、在正確 Domain 上失敗的計畫。"
             f"每個案例 {args.need} 條反例，取自不同的官方題目。", "",
             "| 案例 | 變異體編號 | 錯誤種類 | 方向 | 原條件 → 新條件 | 反例怎麼來的 | 在正確 Domain 上怎麼失敗 |",
             "|---|---|---|---|---|---|---|"]
    for info in all_cases:
        m = info["mutation"]
        hows = "、".join(sorted(Counter(t["method"] for t in info["traces"])))
        fails = "；".join(f"{t['trace_id']} " + (f"第 {t['on_correct']['fail_step']} 步 {t['on_correct']['fail_action']} 前提不成立"
                                                   if t["on_correct"]["fail_where"] == "precondition" else "目標沒達成")
                         for t in info["traces"])
        lines.append(f"| {info['case']} | {m['mutant_id']} | {m['operator']} {m['operator_name']} | {m['direction']} | "
                     f"{m['description']} | {hows} | {fails} |")
    (out / "CASES.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    lines = ["# 每種錯誤的統計（反例）", "",
             f"每種錯誤最多試 {args.max_mutants} 個變異體、每個最多試 {args.max_problems} 道題目；"
             f"做出 {args.per_operator} 個案例就停。", "",
             "| Domain | 錯誤種類 | 方向 | 可用的變異體 | 試了幾個 | 做出案例 | 備註 |",
             "|---|---|---|---|---|---|---|"]
    for name, op, n_all, tried, got, note in summary:
        lines.append(f"| {name} | {op} {OPERATORS[op]} | {DIRECTION[op]} | {n_all} | {tried} | {got} | {note} |")
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
