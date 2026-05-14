import shlex
import subprocess
from pathlib import Path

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
        "--no-check-certificate",
        "--no-playlist",
        "-o",
        output_template,
    ]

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

    command.append(cleaned_url)
    print(f"Running command: {shlex.join(command)}", flush=True)

    try:
        subprocess.run(command, check=True, capture_output=True, text=True)

        return {
            "status": "success",
            "message": "Download complete. File saved in the downloads folder.",
        }
    except subprocess.CalledProcessError as exc:
        error_output = exc.stderr.strip() or exc.stdout.strip() or str(exc)
        return JSONResponse(
            status_code=500,
            content={"status": "error", "message": f"Download failed: {error_output}"},
        )
    except Exception as exc:
        return JSONResponse(
            status_code=500,
            content={"status": "error", "message": f"Download failed: {exc}"},
        )
