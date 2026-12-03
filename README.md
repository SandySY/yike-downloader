# 一刻相册批量下载器（yike-downloader）

把百度一刻相册（`photo.baidu.com`）与百度网盘文件夹里的全部照片、视频批量下载到本地，支持 **Windows** 与 **macOS**。

> **只读云端**：本工具仅读取清单并下载文件，**不会删除或修改云端任何照片和视频**。

---

## 为什么需要它

一刻相册网页版单次最多只能全选 100 张，面对几千张、上百 GB 的历史照片几乎无法手动备份。  
本工具直接调用网页版自身的分页接口，通过 `cursor` 游标拉取完整时间轴清单，再多线程并发下载并支持断点续传。

---

## 核心功能

- **双来源支持**：支持一刻相册（`photo.baidu.com`）与百度网盘文件夹（`pan.baidu.com`），两站 Cookie 按域名隔离保存。
- **灵活登录**：支持本机 Chrome / Edge 扫码登录，也支持直接粘贴浏览器 Cookie。
- **突破 100 张限制**：游标分页拉取全量清单，记录存入本地 SQLite 任务库。
- **断点续传与分批下载**：
  - 支持随时暂停、停止、失败重试，断电或强关后重启自动从断点恢复（HTTP Range）。
  - 支持按拍摄时间、数量、大小上限挑选批次下载；已移走备份的文件可标记“已归档”，避免重复下载。
- **自动整理与时间回写**：
  - 按 `年月`、`日期` 或 `不分类` 自动归档。
  - 下载完成后自动回写文件修改/拍摄时间（优先读取 EXIF 拍摄时间），支持本地文件大小 / MD5 校验。
- **大任务保障**：
  - 下载期间自动阻止系统睡眠（Windows / macOS 均支持）。
  - 支持下载完成后自动关机（60 秒倒计时，可随时取消）。
  - 网盘通道内置动态并发保护，被限流掐断时自动降速退避。
- **GUI + CLI 双模式**：提供图形界面（`app.py`）和无界面命令行下载脚本（`download_cli.py`），两者共用同一个任务库。

---

## 快速开始

### 方式一：Windows 直接使用（推荐）

直接运行 `dist/YikeAlbumDownloader.exe`（需要本机装有 Chrome 或 Edge 用于扫码登录，或使用手动粘贴 Cookie）。

如需从源码运行：

```bat
python -m pip install -r requirements.txt
python app.py
```

### 方式二：macOS 源码运行

```bash
git clone git@github.com:SandySY/yike-downloader.git
cd yike-downloader

python3 -m venv .venv
# 仅使用“手动粘贴 Cookie”时只需安装 httpx；需要扫码登录则同时安装 playwright
.venv/bin/pip install httpx playwright

# 启动图形界面
.venv/bin/python app.py
```

### 命令行批量下载（无界面，macOS / Windows 通用）

如果已经通过界面保存了 Cookie 并拉取了清单，也可以在终端后台运行命令行下载：

```bash
.venv/bin/python download_cli.py          # 开始或继续断点续传
.venv/bin/python download_cli.py --retry  # 先把失败项放回队列再下载
```

> 命令行模式与图形界面共用同一个任务库，请勿同时开启两者下载。

---

## 使用步骤

1. **登录账号**
   - 点击 **扫码登录**，在弹出的浏览器中完成扫码；或点击 **手动粘贴 Cookie**。
   - 获取 Cookie 方法：浏览器登录 `photo.baidu.com`（网盘则登录 `pan.baidu.com/disk/main`）→ 打开开发者工具（Windows 按 `F12`，macOS 按 `⌥⌘I`）→ 切到 **Network / 网络** → 随便点击一个请求 → 复制 Request Headers 里整行 `Cookie`（一刻相册需含 `BDUSS`，百度网盘需同时含 `BDUSS` 和 `STOKEN`）。
2. **设置保存目录**
   - 选择目标文件夹（外置硬盘请确认剩余空间充足；macOS 外置盘路径通常在 `/Volumes/<盘名>/...`）。
3. **获取完整清单**
   - 点击 **① 获取完整清单**，等待分页拉取完成（仅读取元数据，不下载文件内容）。
4. **开始下载**
   - 点击 **开始下载**（全量）或设置条件后点击 **开始下载本批**。

更详细的功能介绍与常见问题请参阅 [操作说明.md](操作说明.md)。

---

## Windows 与 macOS 差异说明

| 项目 | Windows | macOS |
| --- | --- | --- |
| 运行方式 | `dist/YikeAlbumDownloader.exe` 或源码 | 源码运行（`app.py` / `download_cli.py`） |
| 数据目录（Cookie / 任务库 / 日志） | `%APPDATA%\YikeAlbumDownloader` | `~/Library/Application Support/YikeAlbumDownloader` |
| 默认保存目录 | `D:\一刻相册备份` | `~/Pictures/一刻相册备份` |
| 下载期间防休眠 | `SetThreadExecutionState` | `caffeinate -i`（合盖仍会休眠，请插电并保持开盖） |
| 自动关机 | `shutdown /s /t 60` | `System Events`（首次需点击“允许”授权） |
| 版本更新 | 内置检查与一键替换 exe | 源码目录执行 `git pull` |

---

## 项目结构

| 文件 | 说明 |
| --- | --- |
| `app.py` | Tkinter 图形界面入口 |
| `download_cli.py` | 无界面命令行批量下载入口 |
| `core.py` | 接口请求、分页清单、SQLite 任务库、并发下载引擎与跨平台适配 |
| `updater.py` | Windows 版本检查、镜像竞速、分段下载与自替换更新 |
| `selftest.py` | 无账号本地自测脚本（分页、断点续传、分批、限流、时间回写等） |
| `version.json` | Windows 自动更新清单 |
| `build.bat` | Windows PyInstaller 一键打包脚本 |
| `操作说明.md` | 面向普通用户的图文操作手册与 FAQ |
| `CHANGELOG.md` | 版本更新记录 |

---

## 开发与打包

### 运行本地自测

```bash
python selftest.py
```

### Windows 打包 exe

修改 `build.bat` 中的 Python 路径后执行：

```bat
build.bat
```

打包产物位于 `dist/YikeAlbumDownloader.exe`。

---

## 注意事项与隐私

- **会员限制**：大视频或原画质文件可能需要百度网盘 / 一刻相册会员；无会员时会单独标记失败并提示 `errno=50007`，不影响其他文件下载。
- **硬盘空间与格式**：几百 GB 备份请预留充足空间；macOS 使用外置硬盘建议格式化为 APFS 或 exFAT（NTFS 默认只读）。
- **隐私安全**：Cookie 仅保存在本机数据目录，不会上传到任何第三方。请妥善保管 Cookie，共用电脑下载完成后可点击 **清除登录**。
- 本项目仅供备份个人云端照片与视频使用。

---

## 作者

- **SandySY**
- 邮箱：`lshfyy@163.com` / `lshfyysandy@gmail.com`
