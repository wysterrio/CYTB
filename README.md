# MP3 Converter backend

This starter converts user-uploaded media files to MP3 320 kbps using FFmpeg.

## Run locally
Requires Python 3.12+ and FFmpeg installed and available as `ffmpeg`.

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open http://localhost:5000

## Deploy
The included Dockerfile and render.yaml are a starting point for a Docker-capable host.
Free hosting tiers may sleep, impose execution/storage limits, or change availability.
Do not assume this workload will fit a free tier for large files.

## Important scope
This project deliberately accepts uploaded files only. It does not download arbitrary YouTube URLs or bypass YouTube's access controls/terms. For YouTube-origin content, use an official download/export route or a source that explicitly authorizes downloading, then upload that file here.

Temporary job folders are removed after the response closes in normal successful use. For production, add a scheduled stale-temp cleanup and stronger resource limits.
