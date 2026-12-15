# Local Media Downloader

## 1. 项目简介

这是一个本地运行的网页下载工具，基于 `yt-dlp`。

它支持：

- 下载视频为 MP4
- 下载音频为 MP3

项目只在本机使用，不包含登录、数据库、浏览器插件或 Docker。

## 2. 环境依赖

在 macOS 上需要准备：

- Python
- yt-dlp
- ffmpeg
- deno

其中 `ffmpeg` 用于合并 MP4 视频和转换 MP3 音频。

## 3. 第一次安装

进入项目目录后，依次执行：

```bash
brew install yt-dlp
brew install ffmpeg
brew install deno
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 4. 每次开机后如何启动

1. 进入项目目录：

```bash
cd /Users/junyangzhao/IdeaProjects/local-media-downloader
```

2. 激活 Python 虚拟环境：

```bash
source venv/bin/activate
```

3. 启动本地服务：

```bash
uvicorn app.main:app --reload
```

4. 打开浏览器访问：

```text
http://127.0.0.1:8000
```

## 5. 如何使用

1. 粘贴视频 URL。
2. 选择下载格式：MP4 或 MP3。
3. 点击 `Download`。
4. 等待页面显示成功或失败信息。

## 6. 下载文件位置

下载完成后的文件保存在：

```text
downloads/
```

## 7. 常见问题

### YouTube 提示 “Sign in to confirm your age”

先用浏览器登录 YouTube，确认该账号可以播放目标视频。停止本地服务，再用同一浏览器的登录状态启动服务。例如，使用 Chrome 时运行：

```bash
YOUTUBE_COOKIES_FROM_BROWSER=chrome uvicorn app.main:app --reload
```

使用 Firefox 或 Safari 时，将 `chrome` 换为 `firefox` 或 `safari`。使用特定 Chrome 配置文件时可填写 `'chrome:Profile 1'`。重新提交视频的 YouTube HTTPS 链接即可，MP4 和 MP3 均适用。

### SSL CERTIFICATE_VERIFY_FAILED

匿名下载时，后端会给 `yt-dlp` 加上以下选项。使用浏览器登录状态时会启用证书校验。

```bash
--no-check-certificate
```

如果仍然失败，可以先在终端确认 `yt-dlp` 命令本身是否能正常下载。

### ffmpeg not found

说明系统找不到 `ffmpeg`。安装：

```bash
brew install ffmpeg
```

安装后重新启动本地服务。

### 更新 yt-dlp

如果网站规则变化导致下载失败，可以更新 `yt-dlp`：

```bash
yt-dlp -U
```
