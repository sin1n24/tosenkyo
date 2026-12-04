# -*- coding: utf-8 -*-
"""物理の版（PHYS_VER）ごとの写しを old/<版>/ に作る。

番付の記録は、その記録を出した版の物理で計算しないと同じ銘にならない（v1.7 で物理を変えたら、
v1.6 以前の記録が「旧版」になり、再生しても違う銘が出た）。そこで版ごとのゲームを丸ごと残し、
本体の番付から iframe で開いて照合・再生する（main.js の OLD_PHYS）。

写しへの手当て（物理・判定には触れない）:
  - 番付の受け皿（RANK_URL）を空にする（旧版で遊んだ記録を送らせない）
  - models/ mei/ img/ は本体のものを ../../ で共用する（どの版も同じファイル）
  - 末尾に、本体から呼ぶ口 window.__tsk = { ver, sim, replay } を足す

使い方（リポジトリの直下で）:  python tools/archive_old.py <commit> [<commit> ...]
物理を変えて PHYS_VER を上げるときは、変える前のコミットでこれを実行し、main.js の OLD_PHYS に版を足す。
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def show(commit, path):
    return subprocess.run(['git', 'show', f'{commit}:{path}'], cwd=ROOT, capture_output=True, check=True).stdout.decode('utf-8')


def assets(text):
    # 引用符・バッククォートの直後に来る models/ mei/ img/ を ../../ 付きにする
    return re.sub(r'([`"\'(])(models|mei|img)/', r'\1../../\2/', text)


HOOK = """

/* ---------- 旧版の写し（tools/archive_old.py が追記） ---------- */
// 本体の番付から iframe で開き、この版の物理で記録を照合・再生するための口
window.__tsk = { ver: PHYS_VER, sim: (t) => simThrow(t), replay: (e) => startReplay(e) };
"""


def main():
    for commit in sys.argv[1:]:
        js = show(commit, 'main.js')
        ver = re.search(r"const PHYS_VER = '([a-z0-9]+)'", js).group(1)
        js, n = re.subn(r"const RANK_URL = '[^']*';", "const RANK_URL = '';", js)
        assert n == 1, 'RANK_URL が見つからない'
        js = assets(js) + HOOK
        html = assets(show(commit, 'index.html'))
        html = html.replace('<head>', '<head>\n<meta name="robots" content="noindex">', 1)
        css = assets(show(commit, 'style.css'))
        out = ROOT / 'old' / ver
        out.mkdir(parents=True, exist_ok=True)
        for name, text in (('main.js', js), ('index.html', html), ('style.css', css)):
            with open(out / name, 'w', encoding='utf-8', newline='\n') as f:
                f.write(text)
        print(f'{commit} -> old/{ver}/')


if __name__ == '__main__':
    main()
