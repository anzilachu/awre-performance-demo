# videodemo (Minimal Django + DRF)

A tiny Django app exposing one endpoint `/upload/` that accepts an mp4, saves it, extracts a thumbnail at 2s using ffmpeg, and returns JSON with the thumbnail filename and a fake S3-style signed URL.

## Prerequisites
- Python 3.10+
- pip
- ffmpeg installed

### Install ffmpeg
- macOS (Homebrew):
  ```bash
  brew install ffmpeg
  ```
- Ubuntu/Debian:
  ```bash
  sudo apt update && sudo apt install -y ffmpeg
  ```
- Windows:
  - Download from `https://ffmpeg.org/download.html` and ensure `ffmpeg` is on PATH.

## Setup
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 0.0.0.0:8000
```

## Usage
POST a multipart/form-data request to `/upload/` with field name `file` containing an `.mp4` file.

Example with `curl`:
```bash
curl -X POST http://127.0.0.1:8000/upload/ \
  -F "file=@/path/to/video.mp4" \
  -H "Accept: application/json"
```

Response:
```json
{
  "thumbnail": "thumbnail.jpg",
  "signed_url": "https://fake-s3.awre.com/thumbnail.jpg?expires=123456&sig=abcd"
}
```

## Notes
- Files are stored in `media/` at project root.
- Thumbnail is always saved as `media/thumbnail.jpg` and the uploaded video as `media/uploaded.mp4` (kept minimal by design).
- Signed URL is simulated only; there is no AWS integration.
