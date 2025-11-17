# -*- coding: utf-8 -*-
from pathlib import Path
text = Path('ui/scripts/render_script.py').read_text(encoding='utf-8')
seen = set()
for idx, ch in enumerate(text):
    if ch == '�':
        seen.add(text[idx:idx+6])
for frag in sorted(seen):
    print(repr(frag))
