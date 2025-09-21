
# 🎬 Video Captioning App (Faster-Whisper + Flask)

This Flask app allows you to **upload a video** and generate captions using **Faster-Whisper**, a fast and efficient local transcription model.  

The app outputs:

- `.txt` transcript  
- `.srt` captions  
- `.vtt` captions  
- Video preview in browser  

The UI is modern, supports **drag-and-drop uploads**, and displays captions in a scrollable box.

---

## Project Structure

```
video-captioning/
├─ app.py                 # Flask backend
├─ requirements.txt       # Python dependencies
├─ templates/
│  └─ index.html          # Frontend HTML
├─ static/
│  ├─ css/
│  │  └─ styles.css       # Styles for frontend
│  └─ js/
│     └─ script.js        # Frontend JS
├─ uploads/               # (runtime) uploaded videos
└─ outputs/               # (runtime) generated captions
```

---

## 1. System Requirements

- Python **3.8+**  
- `ffmpeg` installed on system  
- Optional: NVIDIA GPU for faster transcription  

### Install ffmpeg

**Ubuntu/Debian**
```bash
sudo apt update
sudo apt install -y ffmpeg
```

**macOS (Homebrew)**
```bash
brew install ffmpeg
```

**Windows**
- Download from [ffmpeg.org](https://ffmpeg.org/download.html)  
- Add the bin folder to your system PATH  

Check installation:
```bash
ffmpeg -version
```

---

## 2. Setup Python Environment

1. **Create a virtual environment**
```bash
python3 -m venv venv
```

2. **Activate virtual environment**

- **Linux/macOS**
```bash
source venv/bin/activate
```

- **Windows (cmd)**
```cmd
venv\Scripts\activate.bat
```

- **Windows (PowerShell)**
```powershell
venv\Scripts\Activate.ps1
```

3. **Upgrade pip**
```bash
pip install --upgrade pip
```

---

## 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

**OR manually:**
```bash
pip install flask faster-whisper
```

**Explanation:**
- `flask` → backend web framework  
- `faster-whisper` → local, fast transcription model  

---

## 4. Project Folders

Create runtime folders (if not already present):

```bash
mkdir uploads outputs
```

- `uploads/` → stores uploaded video files  
- `outputs/` → stores generated `.txt`, `.srt`, `.vtt` files  

---

## 5. Run the App

```bash
python app.py
```

**Output:**
```
* Running on http://127.0.0.1:5000/ (Press CTRL+C to quit)
```

Open the above URL in your browser.

---

## 6. Using the App

1. Click **drag-and-drop area** or **browse** to select a video  
2. Click **Generate Captions**  
3. Wait for the transcription (depends on model and CPU/GPU)  
4. You will see:
   - Video preview  
   - Captions in the scrollable box  
   - Links to download `.txt`, `.srt`, `.vtt` files  

---

## 7. Model Selection (Faster-Whisper)

You can change model size in `app.py`:

```python
from faster_whisper import WhisperModel

# Options: "tiny", "base", "small", "medium", "large-v2"
model = WhisperModel("small", device="cpu", compute_type="int8")
```

- `device="cuda"` → uses NVIDIA GPU if available  
- `compute_type="int8"` → reduces memory usage (CPU-friendly)  

---

## 8. Optional: Using GPU for Faster Transcription

1. Install CUDA-enabled PyTorch (see https://pytorch.org/get-started/locally/)  

Example for CUDA 12.2 + Linux:
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu122
```

2. Update `app.py`:
```python
model = WhisperModel("small", device="cuda", compute_type="float16")
```

---

## 9. Cleaning up

To remove uploaded videos and outputs:
```bash
rm -r uploads/* outputs/*
```

---

## 10. Troubleshooting

- **`ffmpeg` not found** → install and add to PATH  
- **Slow transcription** → use `"tiny"` or `"base"` models for CPU  
- **Memory issues** → use `int8` compute_type or smaller models  

---

## 11. Useful Commands Summary

| Task                       | Command |
|-----------------------------|---------|
| Create venv                 | `python3 -m venv venv` |
| Activate venv (Linux/macOS) | `source venv/bin/activate` |
| Activate venv (Windows)     | `venv\Scripts\activate.bat` |
| Install dependencies        | `pip install -r requirements.txt` |
| Run Flask app               | `python app.py` |
| Clear uploaded/output files | `rm -r uploads/* outputs/*` |
| Check ffmpeg version        | `ffmpeg -version` |

---

## ✅ Next Improvements (Optional)

- AJAX submission to update captions without page reload  
- Progress bar while transcription runs  
- Multiple video support  
