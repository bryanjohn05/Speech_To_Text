
# 🎙️ Azure Speech-to-Text Utility (Streamlit + Python)

This project is a **Speech-to-Text utility** built using **Python**, **Streamlit**, and **Azure Speech Services (Azure AI Foundry)**.

It supports:
- 🎤 **Browser-based microphone recording**
- 📂 **Audio file upload (WAV / MP3 / M4A / FLAC / OGG)**
- 🔄 **Automatic audio normalization (MP3 → WAV)**
- 📜 **Clean transcription output**
- 🪵 **Structured logging for debugging**

---

## 🚀 Features

- **Two input modes**
  - Microphone (browser recording via Streamlit)
  - Audio file upload
- **Azure Speech-to-Text**
  - Uses Foundry API key and endpoint
- **Robust audio handling**
  - Converts all audio to `16 kHz, mono, PCM WAV`
  - Prevents `SPXERR_INVALID_HEADER`
- **Logging**
  - Console + `app.log`
- **Single-file implementation**
  - Easy to understand & submit

---

## 🛠️ Tech Stack

- Python 3.10+
- Streamlit
- Azure Cognitive Services Speech SDK
- FFmpeg
- audiorecorder
- pydub (dependency)
- python-dotenv

---

## 📦 Installation

### 1️⃣ Clone / Download Project
Place `app.py` in a folder of your choice.

---

### 2️⃣ Install Python Dependencies

```bash
pip install streamlit azure-cognitiveservices-speech python-dotenv streamlit-audiorecorder numpy pydub
```

---

### 3️⃣ Install FFmpeg (REQUIRED)

FFmpeg is required for decoding and converting audio files.

#### Windows
1. Download from: https://www.gyan.dev/ffmpeg/builds/
2. Extract to: `C:\ffmpeg`
3. Add `C:\ffmpeg\bin` to **System PATH**
4. Restart terminal

Verify:
```bash
ffmpeg -version
```

---

### 4️⃣ Azure Configuration

Create a `.env` file in the project folder:

```env
SPEECH_KEY=your_azure_speech_key
SPEECH_ENDPOINT=https://<your-resource>.cognitiveservices.azure.com/
```

> These values are obtained from **Azure AI Foundry / Azure Portal**.

---

## ▶️ Run the Application

```bash
streamlit run app.py
```

The app will open in your browser.

---

## 🧭 How It Works

### 🎤 Microphone Mode
- Uses **browser-based audio recording**
- Audio is saved as WAV
- Sent to Azure Speech-to-Text

> Direct OS microphone access is **not supported in Streamlit**, so browser recording is used.

---

### 📂 Audio File Mode
- Accepts WAV / MP3 / M4A / FLAC / OGG
- Automatically converts to:
  - 16 kHz
  - Mono
  - PCM WAV
- Ensures Azure compatibility

---

## ⚠️ Important Notes

- Azure Speech-to-Text works best with **spoken voice**
- Music or corrupted audio may fail
- Confidence scores are **not guaranteed** for all inputs
- OGG files must use **Opus codec**

---

## 🪵 Logging

Logs are written to:

```
app.log
```

Includes:
- Mode selection
- Audio processing steps
- Azure errors
- Transcription output

---

## 🎓 Assignment Explanation (Suggested)

> “The system supports both browser-based microphone input and audio file uploads. All audio is normalized to a 16 kHz mono PCM WAV format before being sent to Azure Speech-to-Text to ensure compatibility and avoid header-related errors.”

---

## ✅ Status

✔ Working  
✔ Robust  
✔ Assignment-ready  
✔ Production-style handling  

---


