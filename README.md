# Bulgarian TTS Video Renderer

This repository provides:

- create_video_bg_google_tts.py — command-line renderer using Google Cloud Text-to-Speech + MoviePy
- app.py — FastAPI service that exposes POST /render to create a video from Bulgarian text
- Dockerfile — container image for the app
- GitHub Actions workflow for build/test and push

Prerequisites

- Python 3.8+
- ffmpeg installed
- Google Cloud project with Text-to-Speech API enabled
- Service account JSON key with Text-to-Speech permissions (and Storage permissions if you upload to GCS)
- Set `GOOGLE_APPLICATION_CREDENTIALS` to point to the JSON key

Quick local run (recommended)

1. Install dependencies:
   pip install -r requirements.txt

2. Run the CLI renderer:
   python create_video_bg_google_tts.py --input text.txt --out video.mp4

Example FastAPI usage (local)

1. Run:
   uvicorn app:app --host 0.0.0.0 --port 8080

2. POST to:
   POST http://localhost:8080/render
   JSON body: {"text": "<your Bulgarian text>", "output_filename": "out.mp4", "speaking_rate": 1.0}

Docker (build & run)

1. Build:
   docker build -t bg-tts-video .
2. Run:
   docker run -v /path/to/key.json:/secrets/key.json -e GOOGLE_APPLICATION_CREDENTIALS=/secrets/key.json -p 8080:8080 bg-tts-video

Google Cloud (deploy to Cloud Run)

1. gcloud builds submit --tag gcr.io/PROJECT_ID/bg-tts-video
2. gcloud run deploy bg-tts-video --image gcr.io/PROJECT_ID/bg-tts-video --platform managed --region europe-west1 --allow-unauthenticated

Notes

- No subtitles and no background music are included (per your request). The output is a solid colored 1920×1080 MP4 whose duration exactly matches the synthesized audio.
- If you want outputs stored in Google Cloud Storage, enable the storage API and give the service account `roles/storage.objectAdmin`. Add the upload snippet in `app.py`.
