# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec: standalone onefile Soundtrack web player.
import os
from PyInstaller.utils.hooks import collect_all

datas, binaries, hiddenimports = [], [], []

COLLECT = [
    'musicdl', 'av', 'nodejs_wheel', 'curl_cffi', 'pywidevine',
    'ytmusicapi', 'm3u8', 'cryptography', 'lxml', 'rich', 'beautifulsoup4',
    'fake_useragent', 'pycryptodome', 'pycryptodomex', 'aigpy', 'orjson',
    'tinytag', 'mutagen', 'bs4', 'soupsieve', 'jinja2', 'werkzeug', 'flask',
    'requests', 'certifi', 'charset_normalizer', 'idna', 'urllib3',
]
for pkg in COLLECT:
    try:
        d, b, h = collect_all(pkg)
        datas += d
        binaries += b
        hiddenimports += h
    except Exception as e:
        print('[collect] skip', pkg, e)

# Bundle the frontend static assets.
datas += [('static', 'static')]

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    runtime_hooks=[],
    excludes=['tkinter', 'matplotlib', 'pytest', 'IPython', 'pandas'],
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='Soundtrack',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    onefile=True,
    icon=os.path.join(SPECPATH, 'icon.ico'),
)
