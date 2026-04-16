from fastapi import FastAPI, Query
from fastapi.responses import StreamingResponse
import subprocess, os, uuid

app = FastAPI()

DOWNLOAD_DIR = "/tmp/downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

@app.get("/download")
def download(url: str = Query(...), format: str = "mp3"):
    file_id = str(uuid.uuid4())
    output_template = f"{DOWNLOAD_DIR}/{file_id}.%(ext)s"

    command = [
        "yt-dlp",
        "--no-playlist",
        "--js-runtimes", "node",
        "--remote-components", "ejs:github",
        "-f", "bestaudio",
        "--extract-audio",
        "--audio-format", format,
        "--audio-quality", "0",
        "-o", output_template,
        url
    ]

    subprocess.run(command, check=True)

    for file in os.listdir(DOWNLOAD_DIR):
        if file.startswith(file_id):
            path = os.path.join(DOWNLOAD_DIR, file)

            def stream():
                with open(path, "rb") as f:
                    yield from f
                os.remove(path)  # 🔥 auto delete

            return StreamingResponse(
                stream(),
                media_type="application/octet-stream",
                headers={
                    "Content-Disposition": f'attachment; filename="{file}"'
                }
            )

    return {"error": "Download failed"}