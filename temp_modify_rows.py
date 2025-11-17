# -*- coding: utf-8 -*-
from pathlib import Path
path = Path('ui/scripts/render_script.py')
text = path.read_text(encoding='utf-8')
old = '''          <td data-label="����">${student.dorm || "--"}</td>
          <td data-label="��Դ��">${student.hometown || "--"}</td>'''
new = '''          <td data-label="����">${student.ethnicity || "--"}</td>
          <td data-label="������况">${student.financial_status || "--"}</td>
          <td data-label="��ѧ��">${student.scholarship || "--"}</td>
          <td data-label="Դ����ѧ��">${student.failed_courses || "--"}</td>
          <td data-label="����">${student.psychological_record || "--"}</td>
          <td data-label="����">${student.dorm || "--"}</td>
          <td data-label="��Դ��">${student.hometown || "--"}</td>'''
if old not in text:
    raise SystemExit('row pattern not found')
text = text.replace(old, new, 1)
path.write_text(text, encoding='utf-8')
