"""
fetch_ipc_domains.py
====================

【這支程式在做什麼】
  從 Fast Downward 的 benchmark 庫（國際規劃競賽 IPC 的官方題目整理），
  原封不動地複製幾個 Domain 和它們的題目到 sources/ 底下，
  之後就能和 PDDLGym 的 Domain 一樣，交給 make_plans.py 和 inject_faults.py 使用。

【為什麼要多拿這些 Domain】
  PDDLGym 的題目太相似，很多 Domain 做不出案例。這裡改用其他論文用過的 IPC Domain，
  而且避開 Lin et al. 2025 用過的（那套要留到最後當測試集，開發時不能碰）。
  每個 Domain 用過的論文寫在 候選Domain_其他論文.md。
  【參考文獻】題庫 downward-benchmarks 和 Lin et al.（AAAI 2025）實驗用的是同一個（論文註腳 3）。

【資料來源】
  本機複製下來的 https://github.com/aibasel/downward-benchmarks
  放在：專案根目錄/work/downward-benchmarks-src/repo
  固定用下面的 COMMIT，所以每次取出來的檔案都一模一樣。
  程式會用 git show 直接讀那個 commit 裡的檔案（不讀資料夾裡可能被改過的版本）。

【輸出】
  sources/<名稱>/domain.pddl
  sources/<名稱>/problems/test/<題目>.pddl     （IPC 沒有分訓練／測試，全部放 test）
  sources/ipc_manifest.json                     （每個檔案的 sha256，證明沒被改過）

【執行方式】
  python fault_injection/fetch_ipc_domains.py
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent / "work" / "downward-benchmarks-src" / "repo"
COMMIT = "e21d49c2cb61d147a46c5966f2581bf6fd422b9f"

# 左邊：存到 sources/ 用的名稱；右邊：benchmark 庫裡的資料夾名稱。
# 怎麼選的（2026-12-09）：
#   1. 其他論文用過（Juba 2021、Aineto 2018、Pozanco 2026），且 Lin 2025 沒用過；
#   2. pddl_mini 讀得懂（不能有 :constants、:functions、either 型別）。
#   被排除的：transport、parking、nomystery（有 :functions 計算成本）、
#             storage（用 either 型別）、childsnack（有 :constants）、
#             grid（只有 5 題，太少）。
DOMAINS = {
    "satellite": "satellite",
    "driverlog": "driverlog",
    "zenotravel": "zenotravel",
    "rovers": "rovers",
    "tpp": "tpp",
    "miconic": "miconic",
    # 2026-12-10 依你的指定加入（牌類 1 個、生活化 3 個）：
    #   freecell：新接龍（牌類）。注意：Lin 2025 的隨機錯誤組也有 freecell。
    #   barman：調酒機器人。用 sat14 版，因為 sat11／opt11 有 :functions 計算成本，sat14 沒有。
    #   childsnack：幫小孩做三明治。有 :constants，pddl_mini 已在 2026-12-10 加入支援。
    #   tidybot：整理房間的機器人。注意：Lin 2025 的隨機錯誤組也有 tidybot。
    "freecell": "freecell",
    "barman": "barman-sat14-strips",
    "childsnack": "childsnack-sat14-strips",
    "tidybot": "tidybot-sat11-strips",
}


def git_bytes(*args):
    """在 benchmark 庫執行 git 指令，回傳原始位元組（不轉換換行，保證原封不動）。"""
    return subprocess.run(["git", "-C", str(REPO), *args], check=True, capture_output=True).stdout


def main():
    """
    主程式：從本機的 IPC benchmark 倉庫（downward-benchmarks，固定在某個 commit），
    把指定 Domain 的 domain.pddl 和所有題目原封不動複製到 sources/<Domain>/（題目都放在 test/）。
    每個檔案的指紋記在 sources/ipc_manifest.json。指令後面可以只寫幾個 Domain 名稱，只取那幾個。
    """
    mpath = HERE / "sources" / "ipc_manifest.json"
    manifest = (json.loads(mpath.read_text(encoding="utf-8")) if mpath.exists()
                else {"source": "https://github.com/aibasel/downward-benchmarks", "commit": COMMIT, "files": {}})
    only = sys.argv[1:]                       # 可以只取指定的幾個，例如 python fetch_ipc_domains.py barman
    for name, folder in DOMAINS.items():
        if only and name not in only:
            continue
        # 列出這個資料夾在 COMMIT 裡的所有檔案
        files = git_bytes("ls-tree", "--name-only", COMMIT, f"{folder}/").decode().split()
        dst = HERE / "sources" / name
        (dst / "problems" / "test").mkdir(parents=True, exist_ok=True)
        n = 0
        for f in files:
            base = f.split("/")[-1]
            if not base.endswith(".pddl"):
                continue
            data = git_bytes("show", f"{COMMIT}:{f}")
            # domain.pddl 放最上層，其餘都是題目
            out = dst / "domain.pddl" if base == "domain.pddl" else dst / "problems" / "test" / base
            out.write_bytes(data)
            manifest["files"][str(out.relative_to(HERE)).replace("\\", "/")] = hashlib.sha256(data).hexdigest()
            n += base != "domain.pddl"
        print(f"{name}：domain.pddl ＋ {n} 題")
    mpath.write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
