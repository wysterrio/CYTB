import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from flask import Flask, render_template, request, send_file, jsonify

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 500 * 1024 * 1024  # 500 MB upload limit
ALLOWED_EXTENSIONS = {
    ".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v",
    ".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac"
}

@app.get("/")
def index():
    return render_template("index.html")

@app.post("/convert")
def convert():
    uploaded = request.files.get("file")
    if not uploaded or not uploaded.filename:
        return jsonify(error="Выберите видео- или аудиофайл."), 400

    suffix = Path(uploaded.filename).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        return jsonify(error="Этот тип файла не поддерживается."), 400

    workdir = Path(tempfile.mkdtemp(prefix="mp3job_"))
    source = workdir / f"source{suffix}"
    output = workdir / "converted.mp3"

    try:
        uploaded.save(source)
        command = [
            "ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error",
            "-y", "-i", str(source), "-vn",
            "-codec:a", "libmp3lame", "-b:a", "320k",
            "-map_metadata", "0", str(output)
        ]
        result = subprocess.run(command, capture_output=True, text=True, timeout=1800)
        if result.returncode != 0 or not output.exists() or output.stat().st_size == 0:
            message = result.stderr[-1200:] if result.stderr else "FFmpeg не смог обработать файл."
            return jsonify(error=message), 422

        # send_file streams the result; cleanup happens after response is closed.
        response = send_file(
            output,
            mimetype="audio/mpeg",
            as_attachment=True,
            download_name=f"{Path(uploaded.filename).stem}.mp3"
        )
        response.call_on_close(lambda: shutil.rmtree(workdir, ignore_errors=True))
        return response

    except subprocess.TimeoutExpired:
        return jsonify(error="Превышено время обработки файла."), 408
    except Exception as exc:
        app.logger.exception("Conversion failed")
        return jsonify(error="Внутренняя ошибка обработки."), 500
    finally:
        # If the response has not taken ownership of the output directory,
        # remove it on errors. Successful response cleanup is registered above.
        pass

@app.errorhandler(413)
def too_large(_):
    return jsonify(error="Файл превышает лимит 500 MB."), 413

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
