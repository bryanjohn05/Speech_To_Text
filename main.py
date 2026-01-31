import os
import json
import time
import logging
from dotenv import load_dotenv
import azure.cognitiveservices.speech as speechsdk
import subprocess
import tempfile

def convert_to_wav(input_path):
    output_path = tempfile.mktemp(suffix=".wav")
    cmd = [
        "ffmpeg", "-y",
        "-i", input_path,
        "-ar", "16000",
        "-ac", "1",
        "-c:a", "pcm_s16le",
        output_path
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return output_path


CONFIDENCE_THRESHOLD = 0.75
LOG_FILE = "app.log"


def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE, encoding="utf-8"),
            logging.StreamHandler()
        ]
    )


def main():
    setup_logging()
    logging.info("Speech-to-Text application started")

    load_dotenv()

    speech_key = os.getenv("SPEECH_KEY")
    speech_endpoint = os.getenv("SPEECH_ENDPOINT")

    if not speech_key or not speech_endpoint:
        logging.error("Missing SPEECH_KEY or SPEECH_ENDPOINT")
        raise RuntimeError("Missing SPEECH_KEY or SPEECH_ENDPOINT")

    logging.info("Azure credentials loaded successfully")

    speech_config = speechsdk.SpeechConfig(
        subscription=speech_key,
        endpoint=speech_endpoint
    )

    speech_config.speech_recognition_language = "en-US"
    speech_config.output_word_confidence = True

    print("Choose input method:")
    print("1️⃣ Microphone (push-to-talk)")
    print("2️⃣ Audio file")

    choice = input("Enter choice (1/2): ").strip()
    logging.info(f"User selected input method: {choice}")

    all_results = []

    # ==========================
    # MICROPHONE MODE
    # ==========================
    if choice == "1":
        logging.info("Microphone mode selected")

        audio_config = speechsdk.AudioConfig(use_default_microphone=True)
        recognizer = speechsdk.SpeechRecognizer(
            speech_config=speech_config,
            audio_config=audio_config
        )

        def recognized_handler(evt):
            if evt.result.reason == speechsdk.ResultReason.RecognizedSpeech:
                logging.info(f"Recognized speech: {evt.result.text}")
                print("📝", evt.result.text)
                all_results.append(evt.result)

        recognizer.recognized.connect(recognized_handler)

        input("🎙️ Press ENTER to start speaking...\n")
        logging.info("Microphone recording started")
        recognizer.start_continuous_recognition()

        input("⏹️ Press ENTER to stop speaking...\n")
        recognizer.stop_continuous_recognition()
        logging.info("Microphone recording stopped")

    # ==========================
    # AUDIO FILE MODE
    # ==========================
    elif choice == "2":
        logging.info("Audio file mode selected")

        file_path = input("📂 Enter path to audio file: \n").strip()
        logging.info(f"Audio file provided: {file_path}")

        if file_path.lower().endswith((".mp3", ".m4a", ".ogg")):
            logging.info("Converting audio to WAV for Azure compatibility")
            file_path = convert_to_wav(file_path)

        if not os.path.exists(file_path):
            logging.error("Audio file not found")
            print("❌ File not found")
            return

        audio_config = speechsdk.AudioConfig(filename=file_path)
        recognizer = speechsdk.SpeechRecognizer(
            speech_config=speech_config,
            audio_config=audio_config
        )

        print("🎧 Processing audio file...")
        logging.info("Audio file processing started")



        while True:
            result = recognizer.recognize_once()

            if result.reason == speechsdk.ResultReason.RecognizedSpeech:
                logging.info(f"Recognized speech: {result.text}")
                print("📝", result.text)
                all_results.append(result)

            elif result.reason == speechsdk.ResultReason.NoMatch:
                logging.warning("NoMatch: no more speech detected")
                break

            elif result.reason == speechsdk.ResultReason.Canceled:
                details = result.cancellation_details
                logging.error(f"Recognition canceled: {details.reason}")
                if details.error_details:
                    logging.error(f"Azure error details: {details.error_details}")
                break

    else:
        logging.error("Invalid input method selected")
        print("❌ Invalid choice")
        return

    # ==========================
    # FINAL OUTPUT
    # ==========================
    logging.info("Generating final transcript")

    print("\n✅ Final Transcript:")
    final_text = " ".join([r.text for r in all_results])
    print(final_text if final_text else "(No speech recognized)")

    logging.info("Application finished successfully")


if __name__ == "__main__":
    main()
