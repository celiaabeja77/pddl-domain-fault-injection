# -*- coding: utf-8 -*-
"""
【這個檔案在做什麼】
一個「小型」PDDL 工具，只做錯誤注入需要的三件事：
  1. 讀 Domain、Problem、計畫（plan）。
  2. 記住每一條條件（assertion）在原始檔案裡的「字元位置」，
     這樣改錯誤時可以只改那一小段文字，其他位元組完全不動。
  3. 一個簡單的模擬器：照著計畫一步一步執行，看哪一步卡住。

【只支援什麼樣的 PDDL】
只支援最基本的 STRIPS（加上型別 typing、否定前提）：
  - :precondition 和 :effect 是 (and 條件1 條件2 ...)，或只有一條條件。
  - 每一條條件是 (predicate 參數...) 或 (not (predicate 參數...))。
遇到 forall、when、or、exists、數值等較複雜的寫法會直接報錯，
而不是默默算錯。目前用的 10 個 Domain（barman、childsnack、driverlog、freecell、hiking、
maze、miconic、rovers、tidybot、tpp）都只用到這些寫法；Childsnack 另外用到常數（:constants），
也已支援。（2026-12-09 剛開始時只試了 Gripper、Newspapers、Miconic 三個 Domain，
這句話原本寫「這次選的三個 Domain」，2026-12-10 更新。）

【名詞對照】
  literal（條件）：例如 (at ?obj ?room)，或 (not (free ?g))。
  atom（事實）：條件把參數換成真的物件之後，例如 (at ball1 rooma)。
  state（狀態）：某一時刻所有為真的事實的集合。
  PDDL 不分大小寫，所以讀進來時全部轉成小寫再比較。
"""
from dataclasses import dataclass, field
from pathlib import Path


# ---------------------------------------------------------------------------
# 第一部分：把 PDDL 文字切成「巢狀串列」，同時記住位置
# ---------------------------------------------------------------------------
@dataclass
class Node:
    """
    一個括號運算式，例如 (at ?obj ?room)。
      items：裡面的東西；文字是 str（已轉小寫），括號是另一個 Node。
      start / end：這個括號在原始檔案文字中的位置（end 不含）。
    例：text[node.start:node.end] 會剛好是 "(at ?obj ?room)"。
    """
    items: list
    start: int
    end: int


def parse_sexp(text):
    """
    把整份 PDDL 文字讀成 Node。
    做法：從頭掃描每個字元；遇到 "(" 開一層，遇到 ")" 關一層，
    其他連續的非空白字元就是一個單字。分號 ; 後面到行尾是註解，跳過。
    """
    stack = [Node([], 0, len(text))]  # 最外層的「容器」，方便處理
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        if ch == ";":                      # 註解：跳到這一行結尾
            while i < n and text[i] != "\n":
                i += 1
        elif ch == "(":                    # 開一層新的括號
            stack.append(Node([], i, -1))
            i += 1
        elif ch == ")":                    # 關掉目前這一層，放回上一層
            node = stack.pop()
            node.end = i + 1
            if not stack:
                raise ValueError(f"第 {i} 個字元多了一個右括號")
            stack[-1].items.append(node)
            i += 1
        elif ch.isspace():
            i += 1
        else:                              # 一般單字：一直讀到空白或括號為止
            j = i
            while j < n and not text[j].isspace() and text[j] not in "();":
                j += 1
            stack[-1].items.append(text[i:j].lower())
            i = j
    if len(stack) != 1:
        raise ValueError("括號沒有成對（少了右括號）")
    top = [x for x in stack[0].items if isinstance(x, Node)]
    if len(top) != 1:
        raise ValueError("檔案裡應該剛好有一個 (define ...)")
    return top[0]


def plain(x):
    """把 Node 轉回單純的 tuple（不帶位置），方便比較與列印。"""
    return tuple(plain(i) for i in x.items) if isinstance(x, Node) else x


def show(x):
    """把 tuple 形式的運算式印回 PDDL 文字，例如 ('at','?b','?r') → (at ?b ?r)。"""
    if isinstance(x, tuple):
        return "(" + " ".join(show(i) for i in x) + ")"
    return x


def parse_typed_list(items):
    """
    讀「帶型別的清單」，例如 ?obj - ball ?from ?to - room，
    回傳 [('?obj','ball'), ('?from','room'), ('?to','room')]。
    沒寫型別的（像 Gripper）一律當作 'object'。
    """
    out, pending, it = [], [], iter(items)
    for tok in it:
        if isinstance(tok, Node):
            raise ValueError("型別清單中出現括號（例如 either），本工具不支援")
        if tok == "-":
            typ = next(it)
            if isinstance(typ, Node):
                raise ValueError("型別寫成 (either ...)，本工具不支援")
            out += [(name, typ) for name in pending]
            pending = []
        else:
            pending.append(tok)
    out += [(name, "object") for name in pending]
    return out


# ---------------------------------------------------------------------------
# 第二部分：Domain 的資料結構
# ---------------------------------------------------------------------------
@dataclass
class Literal:
    """
    一條條件。
      neg   ：True 表示外面包了 (not ...)。
              在前提裡 → 「要求它不成立」；在效果裡 → 「把它刪掉」（刪除效果）。
      pred  ：predicate 名稱，例如 'at'。
      args  ：參數，例如 ('?obj', '?room')。
      start / end：整條（含 not）在原始檔案中的位置，改錯誤時用。
    """
    neg: bool
    pred: str
    args: tuple
    start: int = -1
    end: int = -1

    def key(self):
        """比較用：只看內容，不看位置。"""
        return (self.neg, self.pred, self.args)

    def text(self):
        """印成 PDDL 文字。"""
        atom = show((self.pred,) + self.args)
        return f"(not {atom})" if self.neg else atom


@dataclass
class Section:
    """
    動作的一個部位（:precondition 或 :effect）。
      literals：裡面每一條條件，照檔案中的順序。
      node    ：整段運算式（用來知道要把新條件插在哪裡）。
      has_and ：是不是寫成 (and ...)。只有一條時有些人不寫 and。
    """
    literals: list
    node: Node
    has_and: bool


@dataclass
class Action:
    """
    一個動作，例如 Logistics 的 load-truck。
      name        ：動作名稱。
      params      ：參數和型別，照檔案裡的順序，例如 [('?obj','package'), ('?truck','truck'), ...]。
      precondition：前提（做這個動作之前，哪些事要成立／不成立）。
      effect      ：效果（做完之後新增哪些事、刪掉哪些事）。
    """
    name: str
    params: list                     # [('?obj','object'), ...]
    precondition: Section
    effect: Section

    def param_type(self):
        """把參數清單變成「參數 → 型別」的對照表，例如 {'?obj':'package', '?truck':'truck'}，方便查型別。"""
        return dict(self.params)


@dataclass
class Domain:
    """
    一個讀進來的 Domain 檔。除了動作、predicate、型別之外，也留著原始全文（text），
    因為注入錯誤時是在原始文字上只改一小段，其他地方一字不動。
    """
    text: str                        # 原始檔案全文（改錯誤時以它為底）
    name: str
    requirements: list
    parent: dict                     # 型別 → 上一層型別，例如 {'ball':'object'}
    predicates: dict                 # predicate → 每個位置的型別，例如 {'at':['object','object']}
    actions: dict = field(default_factory=dict)  # 動作名稱 → Action（保留檔案中的順序）
    constants: dict = field(default_factory=dict)  # Domain 裡寫死的物件 → 型別，例如 {'kitchen':'place'}
    # Domain 有沒有在 :types 裡自己宣告一個叫 object 的型別（Tidybot 有，意思是「實體物品」）。
    # 有的話，object 就是一個普通型別，不是「什麼都放得進去」的最上層型別。
    # 這樣才和官方驗證工具（unified-planning）的理解一致。（2026-12-10 加入）
    object_declared: bool = False

    def is_subtype(self, have, need):
        """型別 have 可以放在需要 need 的位置嗎？（沿著上一層一路往上找）"""
        if need == "object" and not self.object_declared:
            return True
        seen = set()
        while have is not None and have not in seen:
            if have == need:
                return True
            seen.add(have)
            # 防呆：Tidybot 在 :types 裡又宣告了一次 object，會變成「object 的上一層是 object」，
            # 沒有 seen 的話這裡會無限繞圈。（2026-12-10 修正）
            have = self.parent.get(have)
        return False


def read_literal(x):
    """把一個 Node 讀成 Literal；不是簡單條件就報錯。"""
    if not isinstance(x, Node) or not x.items or isinstance(x.items[0], Node):
        raise ValueError(f"看不懂的條件：{plain(x)}")
    head = x.items[0]
    if head == "not":
        inner = x.items[1]
        lit = read_literal(inner)
        if lit.neg:
            raise ValueError("出現 (not (not ...))，本工具不支援")
        return Literal(True, lit.pred, lit.args, x.start, x.end)
    if head in ("and", "or", "forall", "exists", "when", "imply", "increase", "decrease", "="):
        raise ValueError(f"本工具只支援簡單條件，遇到 ({head} ...)")
    if any(isinstance(a, Node) for a in x.items[1:]):
        raise ValueError(f"條件的參數裡又有括號：{plain(x)}")
    return Literal(False, head, tuple(x.items[1:]), x.start, x.end)


def read_section(node):
    """讀 :precondition 或 :effect 後面的那一段。"""
    if node.items and node.items[0] == "and":
        return Section([read_literal(c) for c in node.items[1:]], node, True)
    return Section([read_literal(node)], node, False)


def load_domain(path):
    """讀一個 Domain 檔，回傳 Domain。"""
    text = Path(path).read_text(encoding="utf-8")
    return parse_domain_text(text)


def parse_domain_text(text):
    """
    把 Domain 的文字讀成 Domain 物件（load_domain 讀檔後也是呼叫這個）。
    做法：先拆成括號結構，再一段一段看開頭的關鍵字：
      domain       → 名稱
      :requirements→ 需要的 PDDL 功能
      :types       → 型別和它的上一層型別
      :predicates  → 每個 predicate 每個位置要什麼型別
      :action      → 動作的參數、前提、效果
      :constants   → Domain 裡寫死的物件
    遇到本工具不支援的寫法（:functions、:derived，或前提效果裡的 or、forall、when 等）就報錯，
    不會默默讀錯。錯誤 Domain 改完後，也是用這個函式重新讀一次，確認改完的檔案仍然合法。
    """
    root = parse_sexp(text)
    if root.items[0] != "define":
        raise ValueError("Domain 檔應該以 (define 開頭")
    dom = Domain(text=text, name="", requirements=[], parent={}, predicates={})
    for part in root.items[1:]:
        head = part.items[0]
        if head == "domain":
            dom.name = part.items[1]
        elif head == ":requirements":
            dom.requirements = list(part.items[1:])
        elif head == ":types":
            pairs = parse_typed_list(part.items[1:])
            dom.object_declared = any(child == "object" for child, _ in pairs)
            for child, par in pairs:
                if child == "object":
                    continue                       # 自己宣告的 object：最上層，沒有上一層
                # 有自己宣告 object 時，沒寫上一層的型別也是最上層，不是 object 的子型別
                dom.parent[child] = None if (dom.object_declared and par == "object") else par
        elif head == ":predicates":
            for p in part.items[1:]:
                dom.predicates[p.items[0]] = [t for _, t in parse_typed_list(p.items[1:])]
        elif head == ":action":
            name = part.items[1]
            # :parameters (...) :precondition (...) :effect (...) 兩兩一組
            kv = dict(zip(part.items[2::2], part.items[3::2]))
            pre = kv.get(":precondition")
            eff = kv.get(":effect")
            if pre is None or eff is None:
                raise ValueError(f"動作 {name} 缺少 :precondition 或 :effect")
            dom.actions[name] = Action(name, parse_typed_list(kv[":parameters"].items),
                                       read_section(pre), read_section(eff))
        elif head == ":constants":
            # 常數：Domain 裡直接寫死的物件（例如 Childsnack 的 kitchen）。
            # 它們在每一題都存在，動作的條件裡可以直接寫它的名字，例如 (at ?t kitchen)。
            # 2026-12-10 為了 Childsnack 加入支援。
            dom.constants = dict(parse_typed_list(part.items[1:]))
        elif head in (":functions", ":derived"):
            raise ValueError(f"本工具不支援 {head}")
    return dom


# ---------------------------------------------------------------------------
# 第三部分：Problem 與計畫
# ---------------------------------------------------------------------------
@dataclass
class Problem:
    """一道題目：有哪些物件、一開始哪些事實成立、目標要哪些事實成立。"""
    name: str
    objects: dict          # 物件 → 型別
    init: frozenset        # 一開始為真的事實，例如 {('at','ball1','rooma'), ...}
    goal: list             # 目標要成立的事實（只支援正面的）


def load_problem(path):
    """
    讀一個題目檔，回傳 Problem。
      :objects → 物件和型別
      :init    → 一開始成立的事實，每一條存成 tuple，例如 ('at', 'truck1', 'loc1')
      :goal    → 目標，只支援「某些事實要成立」；目標裡有 not 就報錯
                 （make_negatives.py 的「保證沒有反例」證明，靠的就是目標裡沒有 not）。
    """
    root = parse_sexp(Path(path).read_text(encoding="utf-8"))
    objects, init, goal, name = {}, set(), [], ""
    for part in root.items[1:]:
        head = part.items[0]
        if head == "problem":
            name = part.items[1]
        elif head == ":objects":
            objects = dict(parse_typed_list(part.items[1:]))
        elif head == ":init":
            init = {plain(a) for a in part.items[1:]}
        elif head == ":goal":
            g = part.items[1]
            lits = [read_literal(c) for c in g.items[1:]] if g.items[0] == "and" else [read_literal(g)]
            if any(l.neg for l in lits):
                raise ValueError("目標裡有 not，本工具不支援")
            goal = [(l.pred,) + l.args for l in lits]
    return Problem(name, objects, frozenset(init), goal)


def read_plan(path):
    """
    讀計畫檔：每行一個動作，例如 (pick ball1 rooma left)。
    分號開頭的行（Fast Downward 會寫 ; cost = ...）略過。
    回傳 [('pick', ('ball1','rooma','left')), ...]
    """
    steps = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip().lower()
        if not line or line.startswith(";"):
            continue
        words = line.strip("()").split()
        steps.append((words[0], tuple(words[1:])))
    return steps


# ---------------------------------------------------------------------------
# 第四部分：模擬器
# ---------------------------------------------------------------------------
@dataclass
class ReplayResult:
    """
    模擬一條計畫的結果。
      ok         ：每一步都能執行，而且最後達成目標 → True。
      fail_step  ：卡在第幾步（從 1 開始）；達成不了目標時是「步數＋1」；成功時是 None。
      fail_where ：'precondition'（某一步的前提不成立）或 'goal'（走完了但目標沒達成）。
      fail_action：卡住那一步的動作名稱（卡在目標時是 None）。
      unmet      ：哪些條件不成立（已換成真的物件），方便人看。
      executed   ：每一步的動作名稱（到卡住那一步為止，含卡住的那一步）。
    """
    ok: bool
    fail_step: int = None
    fail_where: str = None
    fail_action: str = None
    unmet: list = field(default_factory=list)
    executed: list = field(default_factory=list)


def replay(domain, problem, plan):
    """
    照計畫一步一步執行：
      1. 把動作的參數（?obj）換成計畫裡的真物件（ball1）。
      2. 檢查前提：正面的要在狀態裡，有 not 的要不在狀態裡。
         有任何一條不符合 → 這一步失敗，停下來。
      3. 套用效果：先刪掉「刪除效果」，再加入「新增效果」（PDDL 的規定）。
    全部走完後，檢查目標是否都成立。
    """
    state = set(problem.init)
    executed = []
    for step_no, (name, args) in enumerate(plan, start=1):
        act = domain.actions.get(name)
        if act is None:
            raise ValueError(f"計畫用到 Domain 裡沒有的動作 {name}")
        if len(args) != len(act.params):
            raise ValueError(f"第 {step_no} 步 {name} 參數個數不對")
        bind = {p: a for (p, _), a in zip(act.params, args)}
        ground = lambda lit: (lit.pred,) + tuple(bind.get(x, x) for x in lit.args)  # noqa: E731
        executed.append(name)
        unmet = [lit for lit in act.precondition.literals if (ground(lit) in state) == lit.neg]
        if unmet:
            return ReplayResult(False, step_no, "precondition", name,
                                [("not " if l.neg else "") + show(ground(l)) for l in unmet], executed)
        state -= {ground(l) for l in act.effect.literals if l.neg}
        state |= {ground(l) for l in act.effect.literals if not l.neg}
    missing = [g for g in problem.goal if g not in state]
    if missing:
        return ReplayResult(False, len(plan) + 1, "goal", None, [show(g) for g in missing], executed)
    return ReplayResult(True, executed=executed)
