#!/usr/bin/env python3
"""
FastAPI wrapper around the renderer.
POST /render
Body JSON:
{
  "text": "Вашият български текст...",
  "output_filename": "out.mp4",
  "speaking_rate": 1.0
}
Response:
{
  "status": "started",
  "filename": "out.mp4",
  "message": "Rendered and saved locally"
}
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
import threading
from create_video_bg_google_tts import render_text_to_video

app = FastAPI(title="BG TTS Video Renderer")

class RenderRequest(BaseModel):
    text: str
    output_filename: str = "out.mp4"
    speaking_rate: float = 1.0

@app.post("/render")
def render(req: RenderRequest):
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Text is empty")
    out_path = os.path.abspath(req.output_filename)

    def worker(text, out, rate):
        try:
            render_text_to_video(text, out, speaking_rate=rate)
        except Exception as e:
            # In production, log to monitoring
            print("Render failed:", e)

    thread = threading.Thread(target=worker, args=(req.text, out_path, req.speaking_rate), daemon=True)
    thread.start()
    return {"status": "started", "filename": req.output_filename, "message": "Rendering in background"}

@app.get("/health")
def health():
    return {"status": "ok"}