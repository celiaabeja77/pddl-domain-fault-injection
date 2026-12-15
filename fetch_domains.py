# -*- coding: utf-8 -*-
"""
【這支程式在做什麼】
從本機已經下載好的 PDDLGym 官方原始碼（git 倉庫）裡，
把我們要拿來做錯誤注入的 Domain 和官方題目「原封不動」複製出來。

【為什麼要這樣做】
1. 不重新上網下載：本機 work/pddlgym-official-depot 已經是官方倉庫，
   而且固定在某一個 commit，所以每次取出來的檔案都一樣。
2. 那個倉庫目前只「展開」了 depot 資料夾（叫 sparse checkout），
   其他 Domain 的檔案其實都在 git 裡，只是沒有放到硬碟上。
   所以這裡用 `git show <commit>:<路徑>` 直接從 git 讀出檔案內容，
   不會動到那個倉庫本身。
3. 每個檔案都記下 sha256（檔案指紋），之後可以證明「正確 Domain」沒被改過。

【輸出】
fault_injection/sources/<domain>/domain.pddl          ← 正確（原版）Domain
fault_injection/sources/<domain>/problems/train/*.pddl ← 官方訓練題
fault_injection/sources/<domain>/problems/test/*.pddl  ← 官方測試題
fault_injection/sources/source_manifest.json           ← 來源、commit、每個檔案的 sha256

【執行方式】（任何 Python 3 都可以，不需要另外安裝套件）
    python fault_injection/fetch_domains.py
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

# 這支程式所在的資料夾（fault_injection/）
HERE = Path(__file__).resolve().parent
# 專案根目錄（PDDL ontology/）
ROOT = HERE.parent
# 本機的 PDDLGym 官方倉庫
REPO = ROOT / "work" / "pddlgym-official-depot"
# 固定使用的 commit（和 Depot 實驗用的是同一個，確保來源一致）
COMMIT = "ab268e40ac7b2de8d060ec0c48c27003d1a62d62"

# 候選 Domain（用 PDDLGym 裡的檔名，不含 .pddl）。
# 怎麼來的：PDDLGym 裡所有 Domain 中，符合下面三個條件的：
#   1. 只用最基本的 STRIPS 寫法（pddl_mini 讀得懂）；
#   2. 沒有 PDDLGym 特有的「動作 predicate」（檔案裡有 ; (:actions ...) 的那種，
#      例如 ferry、elevator，它們的前提含有 (board ?car) 這種給 Gym 用的條件，
#      一般規劃器解不出來）；
#   3. 官方題目至少 10 題。
# 另外排除：manylogistics（H30 已經做過 Logistics）、depot（已有 D1～D3），
#           以及同一個 Domain 的變形版（easy／trap newspapers、各種 manyblocks），各留一個。
# 最後要用哪 2～3 個，由 screen_domains.py 用數據決定，理由寫在 README.md。
DOMAINS = {name: name for name in [
    "gripper", "manygripper", "manyferry", "manygrid", "manymiconic", "newspapers",
    "blocks_medium", "spannerlearning", "maze", "footwear", "hiking",
]}


def git(*args):
    """在 PDDLGym 倉庫裡執行一個 git 指令，回傳輸出的「位元組」（不轉文字，避免換行被改掉）。"""
    return subprocess.run(["git", "-C", str(REPO), *args], check=True, capture_output=True).stdout


def list_files(folder):
    """列出 git 裡某個資料夾底下的所有檔名（不需要該資料夾存在於硬碟上）。"""
    out = git("ls-tree", "--name-only", COMMIT, folder + "/").decode("utf-8")
    return [line for line in out.splitlines() if line.endswith(".pddl")]


def problem_sort_key(path):
    """讓 problem2 排在 problem10 前面（照數字排，不是照字母排）。"""
    stem = Path(path).stem
    digits = "".join(ch for ch in stem if ch.isdigit())
    return (int(digits) if digits else -1, stem)


def copy_out(git_path, dest, manifest):
    """從 git 讀出一個檔案，原封不動寫到 dest，並把指紋記到 manifest。"""
    data = git("show", f"{COMMIT}:{git_path}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)  # write_bytes：一個位元組都不改
    manifest.append({
        "source": git_path,
        "saved_as": dest.relative_to(HERE).as_posix(),
        "sha256": hashlib.sha256(data).hexdigest(),
        "bytes": len(data),
    })


def main():
    """
    主程式：從本機的 PDDLGym 倉庫（固定在某個 commit），把每個 Domain 的正確 Domain 檔
    和官方題目（訓練題、測試題）原封不動複製到 sources/<Domain>/。
    每個檔案的指紋（SHA-256）記在 sources/source_manifest.json，日後可以確認來源沒被改過。
    """
    sys.stdout.reconfigure(encoding="utf-8")   # Windows 終端機才不會把中文印成亂碼
    # 先確認倉庫真的在那個 commit 上有東西（找不到會直接報錯停下來）
    git("cat-file", "-e", COMMIT)
    manifest = []
    for name, gym_name in DOMAINS.items():
        out = HERE / "sources" / name
        # 1. 正確 Domain
        copy_out(f"pddlgym/pddl/{gym_name}.pddl", out / "domain.pddl", manifest)
        # 2. 官方題目：PDDLGym 的慣例是 <名字>/ 放訓練題、<名字>_test/ 放測試題
        for split, folder in (("train", gym_name), ("test", gym_name + "_test")):
            files = sorted(list_files(f"pddlgym/pddl/{folder}"), key=problem_sort_key)
            for f in files:
                copy_out(f, out / "problems" / split / Path(f).name, manifest)
            print(f"{name:11s} {split:5s} 題目 {len(files)} 題")

    info = {
        "repository": "https://github.com/tomsilver/pddlgym",
        "commit": COMMIT,
        "local_checkout": REPO.relative_to(ROOT).as_posix(),
        "domains": DOMAINS,
        "files": manifest,
    }
    (HERE / "sources" / "source_manifest.json").write_text(
        json.dumps(info, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("完成，共", len(manifest), "個檔案；指紋記在 sources/source_manifest.json")


if __name__ == "__main__":
    main()
