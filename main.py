# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 huangzixin94
'''
Standalone launcher for the Soundtrack (musicdl) web player.

When frozen by PyInstaller:
  - bundled static/ lives in the unpacked _MEIPASS resource dir;
  - downloads/ and musicdl_outputs/ are written beside the executable;
  - stdout/stderr are mirrored to soundtrack.log next to the exe (no console window).
'''
import os
import sys
import threading
import time
import traceback
import webbrowser


def _resolve_dirs():
    if getattr(sys, 'frozen', False):
        appdir = os.path.dirname(sys.executable)
        resdir = getattr(sys, '_MEIPASS', appdir)
    else:
        appdir = os.path.dirname(os.path.abspath(__file__))
        resdir = appdir
    return appdir, resdir


APPDIR, RESDIR = _resolve_dirs()
os.chdir(APPDIR)

for _d in ('downloads', 'musicdl_outputs'):
    os.makedirs(os.path.join(APPDIR, _d), exist_ok=True)


class _TolerantStream:
    '''Accepts both str and bytes; frozen stdout/stderr mirror.'''
    def __init__(self, path):
        self._f = open(path, 'ab')
        self.buffer = self

    def write(self, data):
        if data is None:
            return 0
        if isinstance(data, str):
            data = data.encode('utf-8', 'replace')
        self._f.write(data)
        self._f.flush()
        return len(data)

    def flush(self):
        self._f.flush()

    def isatty(self):
        return False

    def fileno(self):
        return self._f.fileno()

    @property
    def encoding(self):
        return 'utf-8'

    def __getattr__(self, name):
        return getattr(self._f, name)


if getattr(sys, 'frozen', False):
    try:
        _stream = _TolerantStream(os.path.join(APPDIR, 'soundtrack.log'))
        sys.stdout = _stream
        sys.stderr = _stream
    except Exception:
        pass

import app as appmod  # noqa: E402

# Bundle read-only static from resources; keep downloads/outputs beside the exe.
appmod.STATIC_DIR = os.path.join(RESDIR, 'static')
appmod.DOWNLOAD_DIR = os.path.join(APPDIR, 'downloads')

PORT = int(os.environ.get('PORT', '5000'))


def _write_crash():
    try:
        with open(os.path.join(APPDIR, 'soundtrack_crash.log'), 'w', encoding='utf-8') as f:
            f.write(traceback.format_exc())
    except Exception:
        pass


def _serve():
    try:
        from werkzeug.serving import ThreadedWSGIServer

        def wrapped(environ, start_response):
            try:
                return appmod.app(environ, start_response)
            except BaseException:
                _write_crash()
                raise

        class Server(ThreadedWSGIServer):
            def handle_error(self, request, client_address):
                _write_crash()

        srv = Server('127.0.0.1', PORT, wrapped)
        srv.serve_forever()
    except BaseException:
        traceback.print_exc()
        _write_crash()


def _open_browser():
    time.sleep(1.8)
    try:
        webbrowser.open(f'http://127.0.0.1:{PORT}')
    except Exception:
        traceback.print_exc()


if __name__ == '__main__':
    threading.Thread(target=_serve, daemon=True).start()
    threading.Thread(target=_open_browser, daemon=True).start()
    while True:
        time.sleep(1)
