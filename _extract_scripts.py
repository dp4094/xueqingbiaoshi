# -*- coding: utf-8 -*-
from pathlib import Path
import re
root = Path('ui_template.py')
text = root.read_text(encoding='utf-8')
pattern = re.compile(
    r'(\w+)_SCRIPT\s*=\s*ScriptSection\(\s*name="(?P<name>[^"]+)"\s*,\s*code=dedent\(\s*"""\n(?P<code>[\s\S]*?)\n\s*"""\n\)\s*\)\s*,?',
    re.MULTILINE,
)
output_dir = Path('ui/scripts')
output_dir.mkdir(parents=True, exist_ok=True)
for match in pattern.finditer(text):
    key = match.group(1)
    name = match.group('name')
    code = match.group('code')
    file_name = key.lower() + '.py'
    target = output_dir / file_name
    lines = [
        '"""JavaScript fragment: {}."""'.format(name),
        '',
        'from __future__ import annotations',
        '',
        'from textwrap import dedent',
        '',
        'from ..base import ScriptSection',
        '',
        '{}_SCRIPT = ScriptSection('.format(key),
        '    name="{}",'.format(name),
        '    code=dedent(',
        '        """',
        code,
        '        """',
        '    ).strip(),',
        ')',
        '',
        '__all__ = ["{}_SCRIPT"]'.format(key),
        '',
    ]
    target.write_text('\n'.join(lines), encoding='utf-8')
