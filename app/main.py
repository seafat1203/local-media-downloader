import os
import shlex
import subprocess
from pathlib import Path
from urllib.parse import urlsplit

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates


BASE_DIR = Path(__file__).resolve().parent.parent
DOWNLOADS_DIR = BASE_DIR / "downloads"
DOWNLOADS_DIR.mkdir(exist_ok=True)

app = FastAPI(title="Local Media Downloader")
app.mount("/static", StaticFiles(directory=BASE_DIR / "app" / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "app" / "templates")


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(request, "index.html")


@app.post("/download")
async def download_media(url: str = Form(""), download_type: str = Form("")):
    cleaned_url = url.strip()
    if not cleaned_url:
        return JSONResponse(
            status_code=400,
            content={"status": "error", "message": "Please enter a video URL."},
        )

    if download_type not in {"video", "audio"}:
        return JSONResponse(
            status_code=400,
            content={"status": "error", "message": "Invalid download type."},
        )

    output_template = str(DOWNLOADS_DIR / "%(title).200B [%(id)s].%(ext)s")
    command = [
        "yt-dlp",
        "--no-playlist",
        "-o",
        output_template,
    ]

    try:
        target = urlsplit(cleaned_url)
        host = target.hostname or ""
    except ValueError:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Invalid video URL."})

    youtube = host in {"youtube.com", "youtu.be"} or host.endswith(".youtube.com")
    browser = os.environ.get("YOUTUBE_COOKIES_FROM_BROWSER", "").strip()
    authenticated = youtube and target.scheme == "https" and bool(browser)
    if authenticated:
        command.extend(["--cookies-from-browser", browser])
    else:
        command.append("--no-check-certificate")

    if download_type == "video":
        command.extend(
            [
                "-f",
                "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/best",
                "--merge-output-format",
                "mp4",
            ]
        )
    else:
        command.extend(
            [
                "-f",
                "bestaudio/best",
                "-x",
                "--audio-format",
                "mp3",
                "--audio-quality",
                "192",
            ]
        )

    command.extend(["--", cleaned_url])
    print(f"Running command: {shlex.join(command)}", flush=True)

    try:
        subprocess.run(command, check=True, capture_output=True, text=True)

        return {
            "status": "success",
            "message": "Download complete. File saved in the downloads folder.",
        }
    except subprocess.CalledProcessError as exc:
        error_output = exc.stderr.strip() or exc.stdout.strip() or str(exc)
        if youtube and "sign in to confirm your age" in error_output.lower():
            message = (
                "Open this video in the configured browser profile and confirm you can play it, then retry."
                if authenticated else
                "YouTube requires age confirmation. Sign in to a browser profile that can play this video, "
                "then restart the app with YOUTUBE_COOKIES_FROM_BROWSER set to that browser "
                "(for example, chrome). Retry with the HTTPS video link."
            )
            return JSONResponse(status_code=403, content={"status": "error", "message": message})
        return JSONResponse(
            status_code=500,
            content={"status": "error", "message": f"Download failed: {error_output}"},
        )
    except Exception as exc:
        return JSONResponse(
            status_code=500,
            content={"status": "error", "message": f"Download failed: {exc}"},
        )
