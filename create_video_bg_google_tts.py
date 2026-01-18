#!/usr/bin/env python3
"""
CLI renderer using Google Cloud Text-to-Speech + MoviePy.
Usage:
  python create_video_bg_google_tts.py --input text.txt --out output.mp4 [--rate 1.0]
This script is also imported by app.py.
"""
import argparse
import os
from google.cloud import texttospeech
from moviepy.editor import ColorClip, AudioFileClip
from pydub import AudioSegment
import tempfile

# Defaults
WIDTH = 1920
HEIGHT = 1080
FPS = 24
BG_COLOR = (18, 18, 24)  # dark slate

def synthesize_text_to_mp3(text: str, out_path: str, speaking_rate: float = 1.0):
    client = texttospeech.TextToSpeechClient()
    synthesis_input = texttospeech.SynthesisInput(text=text)
    voice = texttospeech.VoiceSelectionParams(
        language_code="bg-BG",
        # A Wavenet voice is preferred; if unavailable, remove name parameter.
        name="bg-BG-Wavenet-A",
        ssml_gender=texttospeech.SsmlVoiceGender.MALE,
    )
    audio_config = texttospeech.AudioConfig(
        audio_encoding=texttospeech.AudioEncoding.MP3,
        speaking_rate=speaking_rate,
        pitch=0.0,
    )
    response = client.synthesize_speech(input=synthesis_input, voice=voice, audio_config=audio_config)
    with open(out_path, "wb") as f:
        f.write(response.audio_content)
    return out_path

def build_video_from_audio(audio_path: str, out_video: str, width=WIDTH, height=HEIGHT, fps=FPS, bg_color=BG_COLOR):
    audio = AudioFileClip(audio_path)
    duration = audio.duration
    bg = ColorClip(size=(width, height), color=bg_color).set_duration(duration).set_fps(fps)
    bg = bg.set_audio(audio)
    bg.write_videofile(out_video, codec="libx264", audio_codec="aac", fps=fps, threads=4, preset="medium")
    return out_video

def render_text_to_video(text: str, out_video: str, speaking_rate: float = 1.0):
    if not os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
        raise RuntimeError("Set GOOGLE_APPLICATION_CREDENTIALS to your service account JSON path.")
    with tempfile.TemporaryDirectory() as td:
        audio_path = os.path.join(td, "narration.mp3")
        synthesize_text_to_mp3(text, audio_path, speaking_rate=speaking_rate)
        return build_video_from_audio(audio_path, out_video)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", "-i", required=True, help="Input text file (UTF-8)")
    parser.add_argument("--out", "-o", default="output_video.mp4", help="Output mp4 file")
    parser.add_argument("--rate", "-r", default=1.0, type=float, help="Speaking rate (e.g., 0.95 slower, 1.0 default)")
    args = parser.parse_args()
    with open(args.input, "r", encoding="utf-8") as f:
        text = f.read().strip()
    print("Rendering video — this may take some time...")
    out = render_text_to_video(text, args.out, speaking_rate=args.rate)
    print("Done:", out)

if __name__ == "__main__":
    main()