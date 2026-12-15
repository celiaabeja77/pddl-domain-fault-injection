"""
merge_negatives.py
==================

【這支程式在做什麼】
  反例（make_negatives.py）很慢，所以 2026-12-10 改成「每個 Domain 各開一個程式同時跑」，
  每個 Domain 的結果先放在 output_negative_parts/<Domain>/ 底下。
  這支程式把它們合併成一個 output_negative/，格式和一次跑完全部 Domain 時一樣：
    output_negative/<Domain>/<案例>/...     ← 直接複製每個案例資料夾
    output_negative/CASES.md                ← 各 Domain 的總表接在一起（表頭只留一份）
    output_negative/summary.md              ← 各 Domain 的統計接在一起（表頭只留一份）

【執行方式】
  python fault_injection/merge_negatives.py
  （會先清掉 output_negative/，再從 output_negative_parts/ 重新合併；parts 本身不會被動到）

  也可以指定別的資料夾（2026-12-10 新增，給「變寬鬆」那一組用）：
  python fault_injection/merge_negatives.py output_relax_parts/negative output_relax/negative
  第一個是各 Domain 結果的資料夾，第二個是合併後的輸出資料夾（相對於 fault_injection/）。
"""
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARTS = HERE / "output_negative_parts"
OUT = HERE / "output_negative"


def merge_table(files):
    """
    把好幾份 Markdown 檔合併：第一份完整保留（說明文字＋表頭＋表格內容），
    後面幾份只取「表格內容」那幾行（以 | 開頭，但不是表頭、也不是 |---| 分隔線）。
    """
    if not files:
        return ""
    first = files[0].read_text(encoding="utf-8").rstrip("\n").splitlines()
    lines = list(first)
    for f in files[1:]:
        rows = [l for l in f.read_text(encoding="utf-8").splitlines() if l.startswith("|")]
        lines += rows[2:]               # 前兩行是表頭和分隔線，跳過
    return "\n".join(lines) + "\n"


def main():
    """
    主程式：反例是每個 Domain 分開跑、各自存在一個資料夾的，這裡把它們合併成一個資料夾。
    案例資料夾直接複製過去；CASES.md 和 summary.md 的表格合併成一份。
    可以在指令後面給兩個資料夾：分開跑的結果在哪、合併到哪（都相對於 fault_injection/）。
    """
    global PARTS, OUT
    if len(sys.argv) == 3:
        PARTS, OUT = HERE / sys.argv[1], HERE / sys.argv[2]
    if OUT.exists():
        shutil.rmtree(OUT)              # 只清掉合併結果，不碰 output_negative_parts/
    OUT.mkdir(parents=True)
    domains = sorted(p.name for p in PARTS.iterdir() if p.is_dir())
    for d in domains:
        src = PARTS / d / d
        n = 0
        if src.exists():
            shutil.copytree(src, OUT / d)
            n = sum(1 for p in (OUT / d).iterdir() if p.is_dir())
        print(f"{d}：{n} 個反例案例")
    for name in ("CASES.md", "summary.md"):
        files = [PARTS / d / name for d in domains if (PARTS / d / name).exists()]
        (OUT / name).write_text(merge_table(files), encoding="utf-8")
    print(f"合併完成：{OUT}")


if __name__ == "__main__":
    main()
