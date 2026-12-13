<div align="right">

[English](README.md) · **简体中文**

</div>

# 声轨 · Soundtrack

一个跑在你自己电脑上的 Web 音乐 **搜索 / 在线播放 / 下载** 播放器，基于 [musicdl](https://github.com/CharlesPikachu/musicdl) 构建。

一个搜索框后面接了 **52 个音源**。不需要账号，不经过任何服务器，没有遥测——本地 Flask 服务只代替你去请求上游平台，下载的文件全部留在你自己硬盘上。

![界面截图](screenshot.png)

## 下载（Windows）

到 [Releases](../../releases) 页面下载 `Soundtrack.exe`，单文件，不用装 Python。

1. 放到普通目录（桌面、文档都行）。**不要放 `C:\Program Files`**——它会在自己旁边创建 `downloads\` 存歌。
2. 双击运行，约两秒后浏览器自动打开 `http://127.0.0.1:5000`。
3. exe **没有代码签名**。如果弹出 SmartScreen，点「更多信息」→「仍要运行」。
4. 想要带音符图标的桌面快捷方式：右键 exe → 发送到 → 桌面快捷方式。

换端口：

```bat
set PORT=8080
Soundtrack.exe
```

## 为什么不会卡死

musicdl 的搜索天生慢：它要为**每一条结果**解析出真实音频直链，中间是好几次网络往返。直接调 `music_client.search()` 等它返回，界面就会白屏卡 10–30 秒——大部分简易封装都死在这里。

这个项目一次都不等：

- **流式返回（SSE）。** `/api/search` 返回 `text/event-stream`，哪首歌解析完就立刻推给浏览器，第一条结果通常一秒内出现，其余的边解析边滚出来。
- **每个音源独立看门狗。** 每个源跑在自己的线程里，预算 35 秒（`PER_SOURCE_TIMEOUT`）。超时就被丢弃并标记为 `timeout`，任何一个平台抽风都拖不住整个界面。
- **工作量有上限。** 每个源最多解析 8 首（`SEARCH_SIZE_PER_SOURCE`），全选 52 个源也不会变成四百个请求一起打。
- **支持 Range 的音频代理。** 播放和拖动进度都走 `/api/stream/<token>`，把浏览器的 `Range` 头原样转给上游。没有跨域问题，长音频也能正常拖。
- **下载进度实时。** 分块下载，实时显示已下 MB 和速度。

## 音源（52 个）

首次打开只启用 **咪咕音乐**，其余在顶部音源面板里一键勾选。

**国内主流（12）**

| 音源 | 客户端 |
|---|---|
| 咪咕音乐 | `MiguMusicClient` |
| QQ音乐 | `QQMusicClient` |
| 网易云音乐 | `NeteaseMusicClient` |
| 酷我音乐 | `KuwoMusicClient` |
| 酷狗音乐 | `KugouMusicClient` |
| 汽水音乐 | `SodaMusicClient` |
| B站音乐 | `BilibiliMusicClient` |
| 波点音乐 | `BodianMusicClient` |
| 千千音乐 | `QianqianMusicClient` |
| 街声 StreetVoice | `StreetVoiceMusicClient` |
| 5SING | `FiveSingMusicClient` |
| MOOV | `MOOVMusicClient` |

**国际 / 独立音乐（15）**

`YouTubeMusicClient`、`SpotifyMusicClient`、`AppleMusicClient`、`SoundCloudMusicClient`、`DeezerMusicClient`、`QobuzMusicClient`、`JooxMusicClient`、`JamendoMusicClient`、`FMAMusicClient`、`JioSaavnMusicClient`、`OpenGameArtMusicClient`、`SunoMusicClient`、`WikimediaCommonsMusicClient`、`AudiusMusicClient`、`CCMixterMusicClient`

**有声书 / 电台（5）**

`XimalayaMusicClient`（喜马拉雅）、`LizhiMusicClient`（荔枝FM）、`QingtingMusicClient`（蜻蜓FM）、`LRTSMusicClient`（懒人听书）、`ITunesMusicClient`

**聚合搜索（6）**

`MP3JuiceMusicClient`、`TuneHubMusicClient`、`GDStudioMusicClient`、`MyFreeMP3MusicClient`、`JBSouMusicClient`、`XiaoBaiMusicClient`

**第三方无损 / 下载站（14）**

`MituMusicClient`、`BuguyyMusicClient`、`GequbaoMusicClient`、`YinyuedaoMusicClient`、`FangpiMusicClient`、`GequhaiMusicClient`、`HTQYYMusicClient`、`TwoT58MusicClient`、`YinyuekuMusicClient`、`GequkeMusicClient`、`MGMP3MusicClient`、`LeedodoMusicClient`、`SgogoMusicClient`、`XMFWAVMusicClient`

### 实际能用的（实测，不是承诺）

用关键词「晴天」测试，每个源尝试 8 首：

| 音源 | 结果 | 说明 |
|---|---|---|
| 咪咕音乐 | ✅ 8/8 | 默认源，最稳 |
| 酷我音乐 | ✅ 8/8 | |
| QQ音乐 | ✅ 8/8 | |
| B站音乐 | ✅ 8/8 | |
| 网易云音乐 | ⚠️ 1/8 | 上游返回极少 |
| 汽水音乐 | ❌ 0 | 上游接口改版，`result_groups` 字段没了 |
| 酷狗音乐 | ❌ 0 | 直链被拦 |

其余音源没有逐个穷举测试——这些客户端本质是社区维护的爬虫，平台一改接口或开始封就直接失效。某个源返回 0 条，通常是平台那边的变化，不是配置错了。另有 5 个客户端是**故意不暴露**的，因为它们一初始化就硬报错：`TIDALMusicClient`、`XiagebaMusicClient`、`FiveSongMusicClient`、`KKWSMusicClient`、`HeishanMusicClient`（后四个需要夸克网盘解析 cookie）。

## 从源码运行

需要 Python 3.10+（在 3.13 上构建和测试）。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Windows 上也可以直接双击 `启动声轨播放器.bat`，效果一样，并且会顺手打开浏览器。

## 打包单文件 exe

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller pillow
.\.venv\Scripts\python.exe -m PyInstaller soundtrack.spec --noconfirm --distpath dist --workpath build
```

产物 `dist\Soundtrack.exe`，约 109MB，onefile、无控制台窗口、图标已内嵌。

`requirements-freeze.txt` 固化了打这个 exe 时的完整依赖环境，想完全复现可以照着装。改写启动入口前请先看 [BUILD.md](BUILD.md)，里面记了 werkzeug 的两个坑。

## HTTP 接口

| 接口 | 方法 | 用途 |
|---|---|---|
| `/` | GET | 网页界面 |
| `/api/sources` | GET | 返回 52 个音源及标签、默认开关 |
| `/api/search?q=晴天&sources=MiguMusicClient,QQMusicClient` | GET | SSE 流式返回解析好的曲目；不传 `sources` 用默认源 |
| `/api/stream/<token>` | GET | 音频代理，支持 `Range`（播放 / 拖动进度） |
| `/api/cover/<token>` | GET | 封面代理 |
| `/api/lyric/<token>` | GET | 歌词文本 |
| `/api/download` | POST | 开始下载，body `{"token": "..."}` → `{"download_id": "..."}` |
| `/api/download/<id>/progress` | GET | SSE 下载进度（`downloaded` / `total` / `status`） |
| `/api/file/<id>` | GET | 提供 `downloads/` 里下好的文件 |

token 是按次搜索生成的，会过期；看到「曲目已过期，请重新搜索」重新搜一次即可。

## 说明

- 本工具只是重新组织了上游平台本就公开提供的音频访问方式。请尊重版权和各平台条款，下载内容不要二次分发。
- 音源可用性天然脆弱：客户端是社区维护的爬虫，平台随时可能改接口。
- 基于 CharlesPikachu 的 [musicdl](https://github.com/CharlesPikachu/musicdl) 构建。

## 许可证

[Apache License 2.0](LICENSE)。商用、修改、再分发都可以，前提是保留许可证原文和署名声明——署名都收在 [NOTICE](NOTICE) 里。

打包进去的第三方依赖（Flask、Werkzeug、requests、musicdl 及其依赖）各自遵循原许可证，完整清单见 `requirements-freeze.txt`。

> 版权归 © 2026 huangzixin94 所有。