import os
import uuid
from flask import Flask, render_template, request, redirect, url_for, send_from_directory, flash
from werkzeug.utils import secure_filename
from faster_whisper import WhisperModel

UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "outputs"
ALLOWED_EXTENSIONS = {"mp4", "mov", "avi", "mkv", "webm"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["OUTPUT_FOLDER"] = OUTPUT_FOLDER
app.secret_key = os.urandom(24)

# Load model (choose "tiny", "base", "small", "medium", "large-v2")
# device="cuda" if you have GPU, otherwise "cpu"
model = WhisperModel("base", device="cpu", compute_type="int8")

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def seconds_to_srt_timestamp(s):
    hours = int(s // 3600)
    minutes = int((s % 3600) // 60)
    seconds = int(s % 60)
    msec = int((s - int(s)) * 1000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{msec:03d}"

def seconds_to_vtt_timestamp(s):
    hours = int(s // 3600)
    minutes = int((s % 3600) // 60)
    seconds = int(s % 60)
    msec = int((s - int(s)) * 1000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}.{msec:03d}"

def write_srt(segments, filepath):
    with open(filepath, "w", encoding="utf-8") as f:
        for i, seg in enumerate(segments, 1):
            start = seconds_to_srt_timestamp(seg.start)
            end = seconds_to_srt_timestamp(seg.end)
            text = seg.text.strip()
            f.write(f"{i}\n{start} --> {end}\n{text}\n\n")

def write_vtt(segments, filepath):
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("WEBVTT\n\n")
        for seg in segments:
            start = seconds_to_vtt_timestamp(seg.start)
            end = seconds_to_vtt_timestamp(seg.end)
            text = seg.text.strip()
            f.write(f"{start} --> {end}\n{text}\n\n")

def transcribe_video(video_path, output_basename):
    segments, info = model.transcribe(video_path, beam_size=5)
    text = ""
    seg_list = []
    for seg in segments:
        seg_list.append(seg)
        text += seg.text + " "

    vtt_path = os.path.join(app.config["OUTPUT_FOLDER"], output_basename + ".vtt")
    srt_path = os.path.join(app.config["OUTPUT_FOLDER"], output_basename + ".srt")
    txt_path = os.path.join(app.config["OUTPUT_FOLDER"], output_basename + ".txt")

    write_vtt(seg_list, vtt_path)
    write_srt(seg_list, srt_path)
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(text.strip())

    return {"vtt": vtt_path, "srt": srt_path, "txt": txt_path, "text": text.strip()}

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload():
    if "video" not in request.files:
        flash("No file part")
        return redirect(url_for("index"))
    file = request.files["video"]
    if file.filename == "":
        flash("No selected file")
        return redirect(url_for("index"))
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        uid = uuid.uuid4().hex[:8]
        saved_name = f"{uid}_{filename}"
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], saved_name)
        file.save(filepath)

        outputs = transcribe_video(filepath, uid)

        video_url = url_for("uploaded_file", filename=saved_name)
        vtt_url = url_for("output_file", filename=os.path.basename(outputs["vtt"]))
        srt_url = url_for("output_file", filename=os.path.basename(outputs["srt"]))
        txt_url = url_for("output_file", filename=os.path.basename(outputs["txt"]))

        return render_template(
            "index.html",
            video_url=video_url,
            vtt_url=vtt_url,
            srt_url=srt_url,
            txt_url=txt_url,
            transcript=outputs["text"],
        )
    else:
        flash("Unsupported file type")
        return redirect(url_for("index"))

@app.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

@app.route("/outputs/<filename>")
def output_file(filename):
    return send_from_directory(app.config["OUTPUT_FOLDER"], filename, as_attachment=True)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)