# -*- coding: utf-8 -*-
"""
【這個檔案在做什麼】
定義「錯誤種類」，以及每一種錯誤要怎麼自動產生。
分類方式是照 PDDL Domain 的結構：錯在「前提」還是「效果」，以及對那一條條件做了什麼改動。

給它一個正確的 Domain，它會列出「只改一條條件」的所有可能改法。
每一種改法叫一個「變異體」（mutant），也就是一個錯誤 Domain 的候選。

【9 種錯誤】【參考文獻】（2026-12-10 從 6 種擴充成 9 種，每種都有文獻依據，見 文獻依據_錯誤種類.md 的「第三輪」）
例子用 Gripper 的 pick 動作，或 Logistics 的動作。

  代號        名稱              例子                                          方向        文獻
  DEL-PRE     刪前提            (free ?gripper) → 刪除                        變寬鬆      Lin 2025、DrPDDL
  ADD-PRE     多加前提          新增 (carry ?obj ?gripper)                    變嚴格      Lin 2023/2025、DrPDDL
  DEL-ADD     刪新增效果        (carry ?obj ?gripper) → 刪除                  變嚴格      Lin 2023/2025、DrPDDL
  ADD-ADD     多加新增效果      效果新增 (at ?obj ?room)                      變寬鬆      Lin 2023/2025、DrPDDL
  DEL-DEL     刪刪除效果        (not (free ?gripper)) → 刪除                  變寬鬆      Lin 2023/2025、DrPDDL
  ADD-DEL     多加刪除效果      效果新增 (not (truck ?t))（H30 的 T5～T7）     變嚴格      Lin 2023/2025、DrPDDL
  REP-PARAM   換參數            (at ?t ?from) → (at ?t ?to)（換一個）；        兩者都可能  DrPDDL
                                (in ?p ?t) → (in ?t ?p)（對調，舊版的 SWAP）
  NEG         條件改成否定      前提 (free ?g) → (not (free ?g))；             兩者都可能  DrPDDL（效果的正負）
                                效果 (carry ?o ?g) → (not (carry ?o ?g))
  REP-PRED    換 predicate      (at ?obj ?loc) → (in ?obj ?loc)（H30 的 T10）  兩者都可能  Guan 2023

【兩組】（GROUP；2026-12-10 使用者決定：變寬鬆的錯誤另外獨立出來，主要實驗先不做）
  main  ：ADD-PRE、DEL-ADD、ADD-DEL、REP-PARAM、NEG、REP-PRED
          → 正例（計畫在正確 Domain 成功、在錯誤 Domain 失敗）做得出來的錯誤。
  relax ：DEL-PRE、DEL-DEL、ADD-ADD
          → 只會讓 Domain 變寬鬆。前提沒有 not 的 Domain 做不出正例，要靠反例；
            程式照樣會產生，但輸出到另一個資料夾，不和主要的混在一起。

【「變寬鬆」「變嚴格」是什麼意思，為什麼重要】
  變嚴格：錯誤 Domain 允許的事比正確的「少」。
          → 正確的計畫放到錯誤 Domain 上會失敗，所以「正例」抓得到。
          例：多加前提，動作多了一個要求，原本能做的步驟可能做不了。
  變寬鬆：錯誤 Domain 允許的事比正確的「多」。
          → 正確的計畫放上去一定還是成功，正例永遠抓不到；
            要靠「反例」（錯誤 Domain 允許、正確 Domain 不允許的計畫）才抓得到。
          例：刪前提，少了一個要求，原本不該做的步驟變成可以做。
          例外：Domain 的前提裡有 not 時（例如 Tidybot），少刪一條也可能讓 not 前提不成立，
                這時變寬鬆的錯誤也可能做出正例。
  REP-PARAM、NEG、REP-PRED 等於「拿掉原本那一條、換上另一條」，兩種方向都可能出現。

【「只改一條」的意思】
每個變異體在原始檔案裡只動一小段文字：
  替換（REP-PARAM、NEG、REP-PRED）：把那一條的文字換掉；
  刪除（DEL-*）                    ：把那一條拿掉；
  新增（ADD-*）                    ：在該段 (and ...) 最後面插入一條。
其他所有位元組（空白、換行、註解、其他動作）都和原版一模一樣。
"""
import itertools
from dataclasses import dataclass

from pddl_mini import Literal, parse_domain_text

# 每一種錯誤的中文說明。順序就是報告裡的排列順序，也是抽樣時「輪流拿」的順序。
# 排法：前提（刪、加）→ 新增效果（刪、加）→ 刪除效果（刪、加）→ 三種「換掉」。
OPERATORS = {
    "DEL-PRE": "刪前提",
    "ADD-PRE": "多加前提",
    "DEL-ADD": "刪新增效果",
    "ADD-ADD": "多加新增效果",
    "DEL-DEL": "刪刪除效果",
    "ADD-DEL": "多加刪除效果",
    "REP-PARAM": "換參數",
    "NEG": "條件改成否定",
    "REP-PRED": "換 predicate",
}

# 每一種錯誤讓 Domain 變寬鬆還是變嚴格（寫進報告，方便對照）
DIRECTION = {
    "DEL-PRE": "變寬鬆",
    "ADD-PRE": "變嚴格",
    "DEL-ADD": "變嚴格",
    "ADD-ADD": "變寬鬆",
    "DEL-DEL": "變寬鬆",
    "ADD-DEL": "變嚴格",
    "REP-PARAM": "兩者皆可能",
    "NEG": "兩者皆可能",
    "REP-PRED": "兩者皆可能",
}

# 分組：main＝主要實驗用；relax＝只會變寬鬆的，另外放（見檔案開頭的說明）。
GROUP = {op: ("relax" if DIRECTION[op] == "變寬鬆" else "main") for op in OPERATORS}


def ops_in(group):
    """回傳某一組的錯誤代號（照 OPERATORS 的順序）。group 可以是 'main'、'relax' 或 'all'。"""
    return [op for op in OPERATORS if group == "all" or GROUP[op] == group]


@dataclass
class Mutation:
    """
    一個變異體（一個錯誤 Domain 的候選）的完整描述。
      op      ：錯誤代號，例如 'REP-PARAM'。
      action  ：改的是哪個動作。
      section ：'precondition'（前提）或 'effect'（效果）。
      index   ：改的是該段第幾條（從 1 開始）；新增的話是「新的那一條」會在第幾條。
      old     ：原本那一條（新增時是 None）。
      new     ：改成的那一條（刪除時是 None）。
      mid     ：這個變異體的固定編號，例如 'REP-PARAM#3' = 第 3 個「換參數」。
                編號只看「列出的順序」，而列出的順序只看 Domain 檔，所以每次都一樣。
                正例和反例兩邊都用這個編號，之後要合併時才對得起來。
      note    ：補充說明。目前只有 REP-PARAM 會用：'對調'（兩個參數互換位置，就是舊版的 SWAP）
                或 '換一個'（某個位置換成另一個同型別的參數）。
    """
    op: str
    action: str
    section: str
    index: int
    old: Literal
    new: Literal
    mid: str = ""
    note: str = ""

    def describe(self):
        """一行人看得懂的說明，例如：pick :effect[1] (carry ?obj ?gripper) → (carry ?gripper ?obj)"""
        new = self.new.text() if self.new else "刪除"
        if self.note:
            new += f"（{self.note}）"
        if self.old is None:
            return f"{self.action} :{self.section}[{self.index}] 新增 → {new}"
        return f"{self.action} :{self.section}[{self.index}] {self.old.text()} → {new}"

    def to_json(self):
        """轉成可以寫進 case.json 的資料（錯誤代號、中文名稱、方向、分組、改了哪裡、改前改後）。"""
        return {
            "mutant_id": self.mid,
            "operator": self.op,
            "operator_name": OPERATORS[self.op],
            "direction": DIRECTION[self.op],
            "group": GROUP[self.op],
            "note": self.note,
            "action": self.action,
            "section": self.section,
            "index": self.index,
            "old": self.old.text() if self.old else None,
            "new": self.new.text() if self.new else None,
            "description": self.describe(),
        }


# ---------------------------------------------------------------------------
# 工具：判斷型別對不對得上
# ---------------------------------------------------------------------------
def fits(domain, action, pred, args):
    """
    這些參數放進這個 predicate，型別對得上嗎？
    例：Newspapers 的 (carrying ?paper - paper)，就不能放 ?loc（型別是 loc）。
    沒有型別的 Domain（Gripper）什麼都放得進去，這是正常的。
    有型別時，PDDL 解析器會直接擋掉型別錯的寫法，
    所以我們不產生那種「連解析都過不了」的錯誤。
    """
    need = domain.predicates.get(pred)
    if need is None or len(need) != len(args):
        return False
    # 參數的型別；條件裡也可能直接寫 Domain 的常數（例如 Childsnack 的 kitchen），
    # 常數的型別從 domain.constants 查。
    ptype = {**domain.constants, **action.param_type()}
    return all(domain.is_subtype(ptype[a], t) for a, t in zip(args, need))


def all_atoms(domain, action):
    """
    這個動作「可以寫出來」的所有條件（給「多加前提」用）：
    每個 predicate，配上動作的參數（同一條裡不重複用同一個參數），而且型別要對。
    例：Gripper 的 pick 有 3 個參數，(at ? ?) 有 3×2=6 種寫法。
    """
    names = [p for p, _ in action.params]
    ptype = action.param_type()
    for pred, types in domain.predicates.items():
        # 一個位置一個位置挑參數，只挑型別放得進去、而且這一條裡還沒用過的。
        # 結果和「列出所有排列再用 fits 過濾」完全相同（順序也相同），
        # 但參數很多的 Domain（例如 Tidybot 一個動作 8 個參數）會快非常多，
        # 因為型別不合的組合一開始就不會往下展開。（2026-12-10 為了 Tidybot 改寫）
        def build(pos, used):
            """
            從第 pos 個位置開始，把剩下的位置一個一個填上參數。
            used 是前面已經填好的參數；全部填完就吐出一組 (參數, 參數, ...)。
            """
            if pos == len(types):
                yield tuple(used)
                return
            for n in names:
                if n not in used and domain.is_subtype(ptype[n], types[pos]):
                    yield from build(pos + 1, used + [n])
        for args in build(0, []):
            yield pred, args


# ---------------------------------------------------------------------------
# 9 種錯誤，每一種是一個函式：輸入（domain, 動作），一個一個吐出 Mutation
# ---------------------------------------------------------------------------
def gen_del_pre(domain, action):
    """刪前提：前提裡的每一條，都試著刪掉一次。"""
    for i, lit in enumerate(action.precondition.literals, start=1):
        yield Mutation("DEL-PRE", action.name, "precondition", i, lit, None)


def gen_add_pre(domain, action):
    """多加前提：把所有「寫得出來、但前提裡還沒有」的條件，一條一條加進去試。"""
    lits = action.precondition.literals
    existing = {(l.pred, l.args) for l in lits}       # 已經寫了的（不論正負）不再加
    for pred, args in all_atoms(domain, action):
        if (pred, args) not in existing:
            yield Mutation("ADD-PRE", action.name, "precondition", len(lits) + 1,
                           None, Literal(False, pred, args))


def gen_del_effect(domain, action, want_neg, code):
    """
    刪效果：
      DEL-ADD（want_neg=False）：刪掉一條「新增效果」，也就是沒有 not 的那些；
      DEL-DEL（want_neg=True） ：刪掉一條「刪除效果」，也就是 (not ...) 的那些。
    """
    for i, lit in enumerate(action.effect.literals, start=1):
        if lit.neg == want_neg:
            yield Mutation(code, action.name, "effect", i, lit, None)


def gen_add_effect(domain, action, want_neg, code):
    """
    多加效果（2026-12-10 新增）【參考文獻】Lin 2023/2025、DrPDDL 都有這兩種：
      ADD-ADD（want_neg=False）：效果多一條「新增」(p)，動作做完後多出一件不該有的事 → 變寬鬆。
      ADD-DEL（want_neg=True） ：效果多一條「刪除」(not p)，動作做完後刪掉一件不該刪的事 → 變嚴格。
                                 例：Logistics 裝貨時刪掉卡車的位置（H30 的 T5）、
                                     刪掉城市歸屬（T6）、刪掉「是卡車」這個身分（T7）。
    可以加的條件和「多加前提」一樣：每個 predicate 配上動作的參數，型別要對；
    效果裡已經寫了的（不論新增或刪除）不再加，避免重複或「同時新增又刪除」。
    """
    lits = action.effect.literals
    existing = {(l.pred, l.args) for l in lits}
    for pred, args in all_atoms(domain, action):
        if (pred, args) not in existing:
            yield Mutation(code, action.name, "effect", len(lits) + 1,
                           None, Literal(want_neg, pred, args))


def gen_neg(domain, action):
    """
    條件改成否定（前提和效果都做）：
      前提：「要成立」(p) ↔「要不成立」(not p)
      效果：「新增」(p)   ↔「刪除」(not p)
    【參考文獻】DrPDDL（DX 2026）Table 1 的「incorrect effect polarity」（效果的正負寫反）。
    前提的正負寫反，DrPDDL 沒有直接列出，是我們把同樣的想法用到前提上。
    """
    for sec in ("precondition", "effect"):
        for i, lit in enumerate(getattr(action, sec).literals, start=1):
            yield Mutation("NEG", action.name, sec, i, lit, Literal(not lit.neg, lit.pred, lit.args))


def gen_rep_param(domain, action):
    """
    換參數（前提和效果都做；2026-12-10 由舊版的 SWAP「參數對調」擴充而來）：
    predicate 不變、正負不變，只改「參數填在哪個位置」。兩種改法：
      對調  ：任選兩個位置互換，例如 (in ?p ?t) → (in ?t ?p)。這就是舊版的 SWAP（H30 的 T4）。
      換一個：某一個位置換成動作的另一個參數，型別要放得進去，
              例如 drive 的效果 (at ?t ?to) → (at ?t ?from)（H30 的 T8「新狀態寫回舊狀態」），
              或前提 (at ?t ?from) → (at ?t ?to)（H30 的 T1「端點綁錯」）。
    【參考文獻】DrPDDL（DX 2026，4.2 節）的「rep」錯誤，就是把參數換成另一個同型別的參數；
          論文的例子 (edge ?from ?to) 可以換成 (edge ?to ?to)、(edge ?to ?from)、(edge ?from ?from)。
          所以這裡和 DrPDDL 一樣，允許換完後同一條裡出現重複的參數（例如 (edge ?to ?to)）。
    同一條條件，兩種改法得到一樣的結果時只算一次（對調優先）。
    """
    names = [p for p, _ in action.params]
    for sec in ("precondition", "effect"):
        for i, lit in enumerate(getattr(action, sec).literals, start=1):
            seen = {lit.args}
            # 對調：任兩個位置互換
            for a, b in itertools.combinations(range(len(lit.args)), 2):
                args = list(lit.args)
                args[a], args[b] = args[b], args[a]
                args = tuple(args)
                if args not in seen and fits(domain, action, lit.pred, args):
                    seen.add(args)
                    yield Mutation("REP-PARAM", action.name, sec, i, lit,
                                   Literal(lit.neg, lit.pred, args), note="對調")
            # 換一個：某個位置換成動作的另一個參數
            for pos in range(len(lit.args)):
                for n in names:
                    args = lit.args[:pos] + (n,) + lit.args[pos + 1:]
                    if args not in seen and fits(domain, action, lit.pred, args):
                        seen.add(args)
                        yield Mutation("REP-PARAM", action.name, sec, i, lit,
                                       Literal(lit.neg, lit.pred, args), note="換一個")


def gen_rep_pred(domain, action):
    """
    換 predicate（前提和效果都做；2026-12-10 新增）：
    參數和正負都不變，只把 predicate 換成另一個「參數個數一樣、型別也放得進去」的 predicate。
      例：Logistics 的 (at ?obj ?loc) → (in ?obj ?loc)，把「在地上」和「在車裡」搞混（H30 的 T10），
          或裝貨前提要求貨物「在車內」而不是「在地上」（H30 的 T2）。
    【參考文獻】Guan et al.（NeurIPS 2023）請專家修 GPT-4 寫的 Domain 時，修改之一就是
          「換掉用錯的 predicate」（5.1 節）。
    """
    for sec in ("precondition", "effect"):
        for i, lit in enumerate(getattr(action, sec).literals, start=1):
            for pred in domain.predicates:
                if pred != lit.pred and fits(domain, action, pred, lit.args):
                    yield Mutation("REP-PRED", action.name, sec, i, lit, Literal(lit.neg, pred, lit.args))


GENERATORS = {
    "DEL-PRE": gen_del_pre,
    "ADD-PRE": gen_add_pre,
    "DEL-ADD": lambda d, a: gen_del_effect(d, a, False, "DEL-ADD"),
    "ADD-ADD": lambda d, a: gen_add_effect(d, a, False, "ADD-ADD"),
    "DEL-DEL": lambda d, a: gen_del_effect(d, a, True, "DEL-DEL"),
    "ADD-DEL": lambda d, a: gen_add_effect(d, a, True, "ADD-DEL"),
    "REP-PARAM": gen_rep_param,
    "NEG": gen_neg,
    "REP-PRED": gen_rep_pred,
}


def all_mutations(domain, ops=None):
    """
    把錯誤套到每一個動作上，列出全部的變異體，並且給每一個固定編號（mid）。
      ops：只列哪幾種錯誤（例如 ops_in('main')）；不給就是全部 9 種。
           編號是「每種錯誤各自從 1 開始數」，所以只列其中幾種時，編號也不會變。
    這一步只是「列出來」，還沒檢查合不合理；檢查在 static_check。
    【自己的設計】每個改法只改一個地方（一個案例只有一個錯誤），方便判斷找錯方法有沒有找對。
    注意 Lin 2025 的做法不同：它在一個 Domain 裡同時注入好幾個錯誤（隨機選 20% 的動作）。
    """
    for code in (ops or OPERATORS):
        k = 0
        for action in domain.actions.values():
            for m in GENERATORS[code](domain, action):
                k += 1
                m.mid = f"{code}#{k}"
                yield m


# ---------------------------------------------------------------------------
# 把變異體真的寫成文字（只改一小段）
# ---------------------------------------------------------------------------
def apply_mutation(domain, m):
    """
    以原始檔案全文為底，只改動一小段文字，回傳新的 Domain 全文。
      替換：把舊那一條的文字（從 start 到 end）換成新的。
      刪除：把舊那一條拿掉，連同它前面那一段空白（避免留下空行）。
      新增：插在該段 (and ...) 的右括號前面；如果原本沒寫 and，就包成 (and 舊的 新的)。
    """
    text = domain.text
    section = getattr(domain.actions[m.action], m.section)
    if m.old is not None and m.new is not None:                     # 替換
        return text[:m.old.start] + m.new.text() + text[m.old.end:]
    if m.new is None:                                               # 刪除
        if not section.has_and:
            # 整段只有這一條又沒寫 and：換成空的 (and)，PDDL 仍然合法
            return text[:m.old.start] + "(and)" + text[m.old.end:]
        cut = m.old.start
        while cut > 0 and text[cut - 1] in " \t":                   # 連同前面的空白一起刪
            cut -= 1
        if cut > 0 and text[cut - 1] == "\n":                       # 這一條自己佔一整行 → 整行刪
            cut -= 1
        return text[:cut] + text[m.old.end:]
    node = section.node                                             # 新增
    if section.has_and:
        close = node.end - 1                                        # (and ...) 的右括號位置
        return text[:close] + " " + m.new.text() + text[close:]
    old = text[node.start:node.end]
    return text[:node.start] + f"(and {old} {m.new.text()})" + text[node.end:]


def static_check(domain, m, new_text):
    """
    不執行任何計畫，只看文字就能判斷的檢查。回傳「不合格的原因」；合格回傳 None。
      1. 改完的檔案要能被重新讀進來（括號、語法都正確）。
      2. 重新讀進來之後，和原版比較，真的「只差那一條」：
         其他動作完全一樣；被改的那一段，刪掉／加上／換掉那一條之後就和原版一樣。
      3. 同一段裡不能出現重複的條件（重複等於沒改）。
      4. 前提不能同時要求 p 和 (not p)：那樣動作永遠不能做，錯得太明顯。
      5. 效果不能同時新增又刪除同一條：結果要看 PDDL 細節規定，不好解讀。
    【自己的設計】這 5 條檢查都沒有文獻依據，是我們自己定的。
    """
    try:
        new = parse_domain_text(new_text)
    except ValueError as e:
        return f"改完無法解析：{e}"
    if list(new.actions) != list(domain.actions):
        return "動作清單被改到"
    for name, act in domain.actions.items():
        for sec in ("precondition", "effect"):
            before = [l.key() for l in getattr(act, sec).literals]
            after = [l.key() for l in getattr(new.actions[name], sec).literals]
            if (name, sec) != (m.action, m.section):
                if before != after:
                    return f"{name} :{sec} 意外被改到"
                continue
            expect = list(before)
            if m.old is not None and m.new is not None:
                expect[m.index - 1] = m.new.key()
            elif m.new is None:
                expect.pop(m.index - 1)
            else:
                expect.append(m.new.key())
            if after != expect:
                return "改完的內容和預期不符"
            if len(set(after)) != len(after):
                return "同一段出現重複的條件"
            # 「同時要求 p 和 not p」「同時新增又刪除 p」：只擋「這次改動才新造成的」。
            # 2026-12-10 修正：有些官方 Domain 原本就有這種寫法（例如 Rovers 的
            # communicate_soil_data 效果同時有 (not (channel_free ?l)) 和 (channel_free ?l)），
            # 舊版會因此把這個動作效果上的「所有」改動都擋掉，現在只看新增的矛盾。
            if contradictions(after) - contradictions(before):
                return ("前提同時要求成立和不成立（動作永遠不能做）" if sec == "precondition"
                        else "效果同時新增和刪除同一條")
    return None


def contradictions(keys):
    """回傳一段條件裡，「正的和否定的都出現」的那些 (predicate, 參數)。"""
    atoms = {}
    for neg, pred, args in keys:
        atoms.setdefault((pred, args), set()).add(neg)
    return {k for k, v in atoms.items() if len(v) == 2}
