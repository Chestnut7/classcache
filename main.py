from flask import Flask, render_template, request, redirect, send_from_directory
import os
import subprocess
import qrcode
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

VIDEO_FOLDER = os.getenv("VIDEO_FOLDER", "static/videos")
PORT = int(os.getenv("PORT", "8080"))

os.makedirs(VIDEO_FOLDER, exist_ok=True)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/download", methods=["POST"])
def download():
    urls = request.form["urls"].strip().splitlines()
    for url in urls:
        subprocess.call([
            "yt-dlp", "-P", VIDEO_FOLDER,
            "-o", "%(title)s.%(ext)s", url
        ])
    return redirect("/videos")

@app.route("/videos")
def videos():
    files = sorted(os.listdir(VIDEO_FOLDER))
    video_entries = []
    for filename in files:
        filepath = os.path.join(VIDEO_FOLDER, filename)
        if os.path.isfile(filepath):
            video_url = f"/{VIDEO_FOLDER}/{filename}"
            qr_path = os.path.join(VIDEO_FOLDER, f"{filename}.qr.png")
            if not os.path.exists(qr_path):
                img = qrcode.make(request.host_url.rstrip('/') + video_url)
                img.save(qr_path)
            video_entries.append({
                "filename": filename,
                "url": video_url,
                "qr": f"/{VIDEO_FOLDER}/{filename}.qr.png"
            })
    return render_template("videos.html", videos=video_entries)

@app.route(f"/{VIDEO_FOLDER}/<path:filename>")
def serve_video(filename):
    return send_from_directory(VIDEO_FOLDER, filename)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT)
