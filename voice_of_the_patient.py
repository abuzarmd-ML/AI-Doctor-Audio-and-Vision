# Uncomment the following if not using pipenv:
# from dotenv import load_dotenv
# load_dotenv()

import os
import logging
from io import BytesIO

import speech_recognition as sr
from pydub import AudioSegment
from groq import Groq

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# =========================
# Step 1: Record Audio
# =========================

def record_audio(file_path: str, phrase_time_limit, timeout: int = 10) -> None:
    """
    Record audio from the microphone and save it as an MP3 file.
    """
    recognizer = sr.Recognizer()

    try:
        with sr.Microphone() as source:
            logging.info("Adjusting for ambient noise...")
            recognizer.adjust_for_ambient_noise(source, duration=1)
            logging.info("Start speaking now...")

            # Record the audio
            audio_data = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            logging.info("Recording complete.")

            # Convert to MP3 using pydub
            wav_data = audio_data.get_wav_data()
            audio_segment = AudioSegment.from_wav(BytesIO(wav_data))
            audio_segment.export(file_path, format="mp3", bitrate="128k")

            logging.info(f"Audio saved to {file_path}")

    except Exception as e:
        logging.error(f"Error recording audio: {e}")


# =========================
# Step 2: Transcribe Audio
# =========================

def transcribe_with_groq(model: str, audio_filepath: str, api_key: str):
    """
    Transcribe an audio file using Groq's Whisper model.
    """
    try:
        client = Groq(api_key=api_key)
        with open(audio_filepath, "rb") as audio_file:
            transcription = client.audio.transcriptions.create(
                model=model,
                file=audio_file,
                language="en"
            )
        return transcription.text

    except Exception as e:
        logging.error(f"Error during transcription: {e}")
        return None


# =========================
# Execution Flow
# # =========================

audio_file_path = "patient_query.mp3"
record_audio(file_path=audio_file_path, phrase_time_limit=5)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
stt_model = "whisper-large-v3"

if not GROQ_API_KEY:
    logging.error("Missing GROQ_API_KEY. Set it in your environment.")
else:
    transcription = transcribe_with_groq(stt_model, audio_file_path, GROQ_API_KEY)
    if transcription:
        logging.info(f"Transcription: {transcription}")
    else:
        logging.error("Failed to transcribe audio.")
