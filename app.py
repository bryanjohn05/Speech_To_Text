import os
import json
import logging
import wave
import streamlit as st
from dotenv import load_dotenv
import azure.cognitiveservices.speech as speechsdk
from audiorecorder import audiorecorder
import numpy as np
import subprocess
import tempfile


LOG_FILE = "app.log"


# ==========================
# LOGGING
# ==========================
def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE, encoding="utf-8"),
            logging.StreamHandler()
        ]
    )


# ==========================
# AZURE INIT
# ==========================
def init_speech():
    load_dotenv()

    speech_key = os.getenv("SPEECH_KEY")
    speech_endpoint = os.getenv("SPEECH_ENDPOINT")

    if not speech_key or not speech_endpoint:
        st.error("Missing SPEECH_KEY or SPEECH_ENDPOINT")
        st.stop()

    speech_config = speechsdk.SpeechConfig(
        subscription=speech_key,
        endpoint=speech_endpoint
    )
    speech_config.speech_recognition_language = "en-US"
    speech_config.output_word_confidence = True

    logging.info("Azure Speech initialized successfully")
    return speech_config


# ==========================
# BROWSER MICROPHONE MODE
# ==========================
def mic_mode(speech_config):
    st.info("🎙️ Record audio in the browser, then it will be transcribed")

    audio = audiorecorder("▶ Start Recording", "⏹ Stop Recording")

    if len(audio) == 0:
        return []

    wav_path = "browser_mic.wav"

    # Save AudioSegment correctly
    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(audio.channels)
        wf.setsampwidth(audio.sample_width)   # usually 2 bytes
        wf.setframerate(audio.frame_rate)
        wf.writeframes(audio.raw_data)         # ✅ CORRECT

    logging.info("Browser microphone audio recorded")

    audio_config = speechsdk.AudioConfig(filename=wav_path)
    recognizer = speechsdk.SpeechRecognizer(
        speech_config=speech_config,
        audio_config=audio_config
    )

    st.info("🎧 Transcribing recorded audio...")
    logging.info("Transcription started (browser mic)")

    results = []

    while True:
        result = recognizer.recognize_once()

        if result.reason == speechsdk.ResultReason.RecognizedSpeech:
            logging.info(f"Recognized speech: {result.text}")
            results.append(result)

        elif result.reason in (
            speechsdk.ResultReason.NoMatch,
            speechsdk.ResultReason.Canceled
        ):
            break

    return results



# ==========================
# AUDIO FILE MODE
# ==========================
def convert_to_wav(input_path):
    """
    Convert audio to 16kHz mono PCM WAV for Azure compatibility
    """
    output_path = tempfile.mktemp(suffix=".wav")

    command = [
        "ffmpeg", "-y",
        "-i", input_path,
        "-ar", "16000",
        "-ac", "1",
        "-c:a", "pcm_s16le",
        output_path
    ]

    subprocess.run(
        command,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True
    )

    logging.info(f"Converted audio to WAV: {output_path}")
    return output_path

def file_mode(speech_config):
    uploaded_file = st.file_uploader(
        "Upload an audio file",
        type=["wav", "mp3", "m4a", "flac", "ogg"]
    )

    if not uploaded_file:
        return []

    # Save uploaded file with original extension
    suffix = os.path.splitext(uploaded_file.name)[1]
    temp_input = tempfile.mktemp(suffix=suffix)

    with open(temp_input, "wb") as f:
        f.write(uploaded_file.read())

    logging.info(f"Audio file uploaded: {uploaded_file.name}")

    try:
        # Convert to Azure-safe WAV
        wav_path = convert_to_wav(temp_input)

        audio_config = speechsdk.AudioConfig(filename=wav_path)
        recognizer = speechsdk.SpeechRecognizer(
            speech_config=speech_config,
            audio_config=audio_config
        )

    except Exception as e:
        logging.error(f"Audio conversion or recognizer creation failed: {e}")
        st.error("❌ This audio file cannot be processed. Please upload a speech-only audio file.")
        return []

    st.info("🎧 Processing audio file...")
    logging.info("Transcription started (audio file)")

    results = []

    while True:
        result = recognizer.recognize_once()

        if result.reason == speechsdk.ResultReason.RecognizedSpeech:
            logging.info(f"Recognized speech: {result.text}")
            results.append(result)

        elif result.reason in (
            speechsdk.ResultReason.NoMatch,
            speechsdk.ResultReason.Canceled
        ):
            break

    return results


# ==========================
# MAIN APP
# ==========================
def main():
    setup_logging()
    logging.info("Streamlit Speech-to-Text UI started")

    st.set_page_config(
        page_title="Azure Speech-to-Text",
        layout="centered"
    )

    st.title("🗣️ Azure Speech-to-Text Utility")

    speech_config = init_speech()

    mode = st.radio(
        "Choose input method",
        ["Microphone (browser recording)", "Audio file"]
    )

    all_results = []

    if mode == "Microphone (browser recording)":
        all_results = mic_mode(speech_config)
    else:
        all_results = file_mode(speech_config)

    if all_results:
        st.subheader("✅ Final Transcript")
        transcript = " ".join(r.text for r in all_results)
        st.write(transcript)

        logging.info("Transcript generated successfully")


if __name__ == "__main__":
    main()
