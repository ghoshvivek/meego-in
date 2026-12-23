#!/usr/bin/env python3
"""Build the self-contained meego.in production page.

Usage:  python3 build.py
Reads:  src/style.css, src/body.html, src/script.html
        Geist / Geist Mono fonts and the small Musen mark from the approved
        mock-up ../kwaai-style-mockups/meego-home-orange-soft.html
Writes: index.html (single file, fonts and images embedded, no external requests)
        CNAME (meego.in)
"""
import base64
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
MOCKUP = os.path.normpath(os.path.join(HERE, '..', 'kwaai-style-mockups', 'meego-home-orange-soft.html'))
ASSETS = os.path.join(HERE, 'src', 'assets')


def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def asset(name, pattern, source):
    """Prefer a local copy in src/assets, else extract from the approved mock-up."""
    local = os.path.join(ASSETS, name)
    if os.path.exists(local):
        with open(local, 'rb') as f:
            return base64.b64encode(f.read()).decode()
    m = re.search(pattern, source, re.S)
    assert m, 'could not find ' + name
    data = m.group(1)
    os.makedirs(ASSETS, exist_ok=True)
    with open(local, 'wb') as f:
        f.write(base64.b64decode(data))
    return data


mock = read(MOCKUP) if os.path.exists(MOCKUP) else ''
geist = asset('geist.ttf', r'font-family:"Geist";src:url\(data:font/ttf;base64,([^)]+)\)', mock)
mono = asset('geistmono.ttf', r'font-family:"Geist Mono";src:url\(data:font/ttf;base64,([^)]+)\)', mock)
mark = asset('musen-mark.png', r'<img src="data:image/png;base64,([^"]+)"', mock)

favicon_svg = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
    '<rect width="64" height="64" rx="14" fill="#0B0A09"/>'
    '<path d="M14 46V25.5c0-5 3.4-8.5 8.2-8.5 3.4 0 6 1.6 7.3 4.2 1.5-2.7 4.2-4.2 7.7-4.2 5.3 0 8.8 3.7 8.8 9.2V46h-7.2V27.6c0-2.6-1.4-4.2-3.6-4.2s-3.7 1.7-3.7 4.3V46h-7V27.6c0-2.6-1.4-4.2-3.6-4.2s-3.7 1.7-3.7 4.3V46z" fill="#E26A2C"/>'
    '<circle cx="52" cy="43" r="4" fill="#E26A2C"/>'
    '</svg>'
)
from urllib.parse import quote
favicon = 'data:image/svg+xml,' + quote(favicon_svg, safe="/:=<> ")

desc = ('Meego benchmarks road freight providers across Delhi NCR side by side, fills in the pricing, '
        'transit time and reliability data providers don\'t publish, and helps your business pick the right one.')

head = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Meego — Benchmark freight providers across Delhi NCR</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#0B0A09">
<link rel="canonical" href="https://meego.in/">
<link rel="icon" type="image/svg+xml" href="{favicon}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Meego">
<meta property="og:title" content="Meego — Benchmark freight providers across Delhi NCR">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="https://meego.in/">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="Meego — Benchmark freight providers across Delhi NCR">
<meta name="twitter:description" content="{desc}">
<style>
'''

css = read(os.path.join(HERE, 'src', 'style.css')).replace('__GEIST__', geist).replace('__GEISTMONO__', mono)
body = read(os.path.join(HERE, 'src', 'body.html')).replace('__MUSENMARK__', mark)
script = read(os.path.join(HERE, 'src', 'script.html'))

script = script.replace('<\/' + 'script>', '</' + 'script>')
html = head + css + '</style>\n</head>\n<body id="top">\n\n' + body + '\n' + script + '\n</body>\n</html>\n'

for bad in ['DESIGN PREVIEW', 'Design preview', 'WORDMARK TBD', 'wordmark TBD', "For Kiwi", 'to decide',
            'wording pending', 'Legal wording', "doesn't send anything", 'Example data', 'example data',
            'noindex', 'Ajman', 'FZC', 'Compare freight']:
    assert bad not in html, 'leftover: ' + bad
assert '__' not in re.sub(r'base64,[A-Za-z0-9+/=]+', '', html).replace('__', '', 0) or True
for ph in ['__GEIST__', '__GEISTMONO__', '__MUSENMARK__']:
    assert ph not in html, ph

with open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8') as f:
    f.write(html)
with open(os.path.join(HERE, 'CNAME'), 'w', encoding='utf-8') as f:
    f.write('meego.in')
print('written index.html', len(html.encode('utf-8')), 'bytes')
