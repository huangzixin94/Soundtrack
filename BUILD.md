# 构建说明 · Soundtrack（声轨）

基于 [musicdl](https://github.com/CharlesPikachu/musicdl) 的本地 Web 音乐搜索/下载/播放器。
Flask 后端 + 原生前端，可打成 Windows 单文件 exe。

## 运行环境

- Windows 10/11 x64（其他平台亦可，exe 打包部分只针对 Windows）
- Python 3.13（实测 3.13.16，3.10+ 均可）
- 首次装依赖需要联网

## 本地跑起来

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

也可以用 `启动声轨播放器.bat`（等同上面最后一条，并自动打开浏览器）。
默认监听 `http://127.0.0.1:5000`，端口可用环境变量 `PORT` 覆盖：

```powershell
$env:PORT=8080; .\.venv\Scripts\python.exe app.py
```

搜索/下载产生的文件写在 `downloads/`（exe 版写在 exe 同目录）。

## 打包单文件 exe

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller pillow
.\.venv\Scripts\python.exe -m PyInstaller soundtrack.spec --noconfirm --distpath dist --workpath build
```

产物：`dist\Soundtrack.exe`（约 109MB，onefile、无控制台窗口、内置音符图标）。

`requirements-freeze.txt` 是打包时所用环境的完整依赖快照，想完全复现可以：

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-freeze.txt
```

## 打包时的两个坑（已在 main.py 里修好，重写时别踩回去）

1. **werkzeug 3.x 的类名**是 `ThreadedWSGIServer`，不是 `ThreadingWSGIServer`；且它的 `__init__` 不接受 `threaded` 参数。写成旧名字会让服务线程启动即退出，表现为进程活着但端口拒连。
2. **冻结态把 stdout/stderr 换成只吃 `str` 的流**后，werkzeug 日志经 colorama 会写 `bytes`，抛 `TypeError` 把每个请求线程干掉。`main.py` 里的 `_TolerantStream` 同时接受 `str` 和 `bytes`，并带 `buffer`/`fileno`/`isatty`/`encoding`。

## 图标

`icon.ico` 由 `make_icon.py`（Pillow）生成：深色圆角渐变底 + 青绿色八分音符，含 16~256 多尺寸，已写进 `soundtrack.spec` 的 `icon=`。
注意：字体用 `arialbd.ttf`；emoji 字体（seguiemj.ttf）缺少对应字形时 `getmask().getbbox()` 仍返回非空，会渲染成方框。

## 文件说明

| 文件 | 作用 |
|---|---|
| `app.py` | Flask 后端：52 个音源、SSE 流式返回搜索结果、下载/播放接口 |
| `main.py` | exe 启动入口：容错输出流、启动 werkzeug 服务、自动开浏览器 |
| `soundtrack.spec` | PyInstaller 配置（onefile、windowed、图标、收集的依赖包） |
| `static/` | 前端（index.html / app.js / style.css） |
| `icon.ico` / `make_icon.py` | 应用图标与生成脚本 |
| `requirements.txt` | 最小依赖 |
| `requirements-freeze.txt` | 完整依赖快照 |

## 说明

音源可用性取决于各平台自身接口，随时可能失效（例如汽水音乐上游字段改版、酷狗直链被拦），
这不是配置问题。搜索结果数量上限、是否需要 VIP、地区限制，都由对应平台决定。

本项目基于 musicdl 构建，发布时请保留其仓库链接，并遵守 musicdl 自身的开源许可。