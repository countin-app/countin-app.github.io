#!/usr/bin/env python3
"""Turns privacy.md and terms.md into privacy.html and terms.html.
Edit the .md files, then run: python3 build.py
Handles only what these two files use: headings, paragraphs, lists, tables, **bold**, links."""
import html
import re
from pathlib import Path

HERE = Path(__file__).parent
PAGES = {'privacy': 'Privacy policy', 'terms': 'Terms of use'}


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', r'<a href="\2">\1</a>', t)
    t = re.sub(r'(?<!href=")(https://[^\s<)]+)', r'<a href="\1">\1</a>', t)
    return t


def convert(md):
    out, para, items, rows = [], [], [], []

    def flush():
        if para:
            out.append('<p>' + inline(' '.join(para)) + '</p>'); para.clear()
        if items:
            out.append('<ul>' + ''.join('<li>' + inline(i) + '</li>' for i in items) + '</ul>'); items.clear()
        if rows:
            head, body = rows[0], [r for r in rows[2:]]
            out.append('<table><thead><tr>' + ''.join('<th>' + inline(c) + '</th>' for c in head) + '</tr></thead><tbody>'
                       + ''.join('<tr>' + ''.join('<td>' + inline(c) + '</td>' for c in r) + '</tr>' for r in body) + '</tbody></table>')
            rows.clear()

    for line in md.splitlines():
        s = line.strip()
        if not s:
            flush(); continue
        m = re.match(r'^(#{1,3})\s+(.*)$', s)
        if m:
            flush(); n = len(m.group(1)); out.append(f'<h{n}>{inline(m.group(2))}</h{n}>'); continue
        if s.startswith('|'):
            if para or items: flush()
            rows.append([c.strip() for c in s.strip('|').split('|')]); continue
        if s.startswith('- '):
            if para or rows: flush()
            items.append(s[2:]); continue
        if items and line.startswith('  '):
            items[-1] += ' ' + s; continue
        if items or rows: flush()
        para.append(s)
    flush()
    return '\n'.join(out)


TEMPLATE = (HERE / 'page.html').read_text()
for name, title in PAGES.items():
    body = convert((HERE / f'{name}.md').read_text())
    (HERE / f'{name}.html').write_text(TEMPLATE.replace('{{title}}', title).replace('{{body}}', body))
    print('wrote', f'{name}.html')
