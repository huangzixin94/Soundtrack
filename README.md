<div align="right">

**English** · [简体中文](README.zh-CN.md)

</div>

# Soundtrack · 声轨

A self-hosted web music **search / stream / download** player that runs entirely on your own machine, built on top of [musicdl](https://github.com/CharlesPikachu/musicdl).

52 music sources behind one search box. No account, no cloud, no telemetry — the local Flask server only talks to the upstream platforms on your behalf, and everything you download stays on your disk.

![screenshot](screenshot.png)

## Download (Windows)

Get `Soundtrack.exe` from the [Releases](../../releases) page — one file, no Python install required.

1. Put it in a normal folder such as Desktop or Documents. **Not** `C:\Program Files` — it creates a `downloads\` folder next to itself.
2. Double-click it. The browser opens `http://127.0.0.1:5000` about two seconds later.
3. The exe is **not code-signed**. If SmartScreen appears, click **More info → Run anyway**.
4. Want a shortcut with the note icon? Right-click the exe → Send to → Desktop (create shortcut).

Change the port with an environment variable:

```bat
set PORT=8080
Soundtrack.exe
```

## Why it doesn't freeze

musicdl's search is slow by design: for every single result it resolves the **real audio URL**, which costs several network round-trips. Calling `music_client.search()` and waiting is what makes naive wrappers hang for 10–30 seconds with a blank screen.

This project never blocks on that:

- **Streaming results (SSE).** `/api/search` returns `text/event-stream` and pushes each track the moment it is resolved, so the first result shows up in well under a second while the rest keep coming.
- **Per-source watchdog.** Every source runs in its own thread with a 35 s budget (`PER_SOURCE_TIMEOUT`). A source that hangs is abandoned and reported as `timeout` — one broken platform can never freeze the UI.
- **Bounded workload.** At most 8 tracks are resolved per source (`SEARCH_SIZE_PER_SOURCE`), so selecting all 52 sources doesn't turn into a 400-request storm.
- **Range-aware audio proxy.** Playback and seeking go through `/api/stream/<token>`, which forwards the browser's `Range` header upstream. No CORS problems, no broken seeking on long tracks.
- **Live download progress.** Chunked downloads report downloaded MB and speed in real time.

## Sources (52)

Only **咪咕音乐 (Migu)** is enabled on first launch. Everything else is one click away in the source panel.

**Domestic mainstream (12)**

| Source | Client |
|---|---|
| 咪咕音乐 Migu | `MiguMusicClient` |
| QQ音乐 | `QQMusicClient` |
| 网易云音乐 NetEase | `NeteaseMusicClient` |
| 酷我音乐 Kuwo | `KuwoMusicClient` |
| 酷狗音乐 Kugou | `KugouMusicClient` |
| 汽水音乐 Soda | `SodaMusicClient` |
| B站音乐 Bilibili | `BilibiliMusicClient` |
| 波点音乐 | `BodianMusicClient` |
| 千千音乐 | `QianqianMusicClient` |
| 街声 StreetVoice | `StreetVoiceMusicClient` |
| 5SING | `FiveSingMusicClient` |
| MOOV | `MOOVMusicClient` |

**International / independent (15)**

`YouTubeMusicClient`, `SpotifyMusicClient`, `AppleMusicClient`, `SoundCloudMusicClient`, `DeezerMusicClient`, `QobuzMusicClient`, `JooxMusicClient`, `JamendoMusicClient`, `FMAMusicClient`, `JioSaavnMusicClient`, `OpenGameArtMusicClient`, `SunoMusicClient`, `WikimediaCommonsMusicClient`, `AudiusMusicClient`, `CCMixterMusicClient`

**Audiobooks & radio (5)**

`XimalayaMusicClient` (喜马拉雅), `LizhiMusicClient` (荔枝FM), `QingtingMusicClient` (蜻蜓FM), `LRTSMusicClient` (懒人听书), `ITunesMusicClient`

**Aggregators (6)**

`MP3JuiceMusicClient`, `TuneHubMusicClient`, `GDStudioMusicClient`, `MyFreeMP3MusicClient`, `JBSouMusicClient`, `XiaoBaiMusicClient`

**Third-party lossless / download sites (14)**

`MituMusicClient`, `BuguyyMusicClient`, `GequbaoMusicClient`, `YinyuedaoMusicClient`, `FangpiMusicClient`, `GequhaiMusicClient`, `HTQYYMusicClient`, `TwoT58MusicClient`, `YinyuekuMusicClient`, `GequkeMusicClient`, `MGMP3MusicClient`, `LeedodoMusicClient`, `SgogoMusicClient`, `XMFWAVMusicClient`

### What actually works (measured, not promised)

Tested with the query `晴天`, 8 tracks attempted per source:

| Source | Result | Note |
|---|---|---|
| 咪咕音乐 | ✅ 8/8 | default source, most stable |
| 酷我音乐 | ✅ 8/8 | |
| QQ音乐 | ✅ 8/8 | |
| B站音乐 | ✅ 8/8 | |
| 网易云音乐 | ⚠️ 1/8 | upstream returns very little |
| 汽水音乐 | ❌ 0 | upstream schema changed, `result_groups` field gone |
| 酷狗音乐 | ❌ 0 | direct audio links blocked |

Everything else was not exhaustively tested — these clients are community-maintained scrapers and rot when a platform changes its API or starts blocking. A source returning 0 results is usually the platform's doing, not a configuration mistake. Five clients are deliberately **not** exposed because they fail hard on init: `TIDALMusicClient`, `XiagebaMusicClient`, `FiveSongMusicClient`, `KKWSMusicClient`, `HeishanMusicClient` (the last four need Quark Drive parser cookies).

## Run from source

Requires Python 3.10+ (built and tested on 3.13).

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

On Windows you can also just run `启动声轨播放器.bat`, which does the same and opens the browser for you.

## Build the standalone exe

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller pillow
.\.venv\Scripts\python.exe -m PyInstaller soundtrack.spec --noconfirm --distpath dist --workpath build
```

Output: `dist\Soundtrack.exe`, ~109 MB, onefile, windowed, with the note icon baked in.

`requirements-freeze.txt` pins the exact environment the shipped exe was built from, if you want a byte-for-byte reproduction. See [BUILD.md](BUILD.md) for the two werkzeug traps that will bite you if you rewrite the entry point.

## HTTP API

| Endpoint | Method | Purpose |
|---|---|---|
| `/` | GET | Web UI |
| `/api/sources` | GET | List of 52 sources with labels and default flag |
| `/api/search?q=晴天&sources=MiguMusicClient,QQMusicClient` | GET | SSE stream of resolved tracks; omitting `sources` uses the defaults |
| `/api/stream/<token>` | GET | Audio proxy with `Range` support (playback / seeking) |
| `/api/cover/<token>` | GET | Cover image proxy |
| `/api/lyric/<token>` | GET | Lyrics text |
| `/api/download` | POST | Start a download, body `{"token": "..."}` → `{"download_id": "..."}` |
| `/api/download/<id>/progress` | GET | SSE progress (`downloaded` / `total` / `status`) |
| `/api/file/<id>` | GET | Serve the finished file from `downloads/` |

Tokens are per-search and expire; if you get `曲目已过期，请重新搜索`, just search again.

## Notes

- This tool only reorganizes access to audio the upstream platforms already serve publicly. Respect copyright and each platform's terms; don't redistribute what you download.
- Availability is inherently fragile. Clients are community-maintained scrapers, and platforms change things without warning.
- Built on [musicdl](https://github.com/CharlesPikachu/musicdl) by CharlesPikachu.

## License

[Apache License 2.0](LICENSE). Use it, modify it, ship it commercially or not — just keep the license text and the attribution notices, which are collected in [NOTICE](NOTICE).

Bundled third-party packages (Flask, Werkzeug, requests, musicdl and its dependencies) remain under their own licenses; the full list is pinned in `requirements-freeze.txt`.

> Copyright © 2026 huangzixin94.