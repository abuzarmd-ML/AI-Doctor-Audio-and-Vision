import os
import logging
import platform
import subprocess
from gtts import gTTS
import elevenlabs
from elevenlabs.client import ElevenLabs
# from dotenv import load_dotenv

# ----------------------------
# Setup
# ----------------------------

# Load environment variables from .env
# load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

# Fetch ElevenLabs API key
ELEVENLABS_API_KEY = os.environ.get("ELEVEN_LABS_API_KEY")
if not ELEVENLABS_API_KEY:
    raise ValueError("ELEVEN_LABS_API_KEY not found in environment variables.")


# ----------------------------
# Text-to-Speech with gTTS
# ----------------------------
def text_to_speech_with_gtts(input_text: str, output_filepath: str, language: str = "en", play_audio: bool = False):
    """
    Convert text to speech using gTTS and save as an mp3 file.
    Optionally play audio after saving.
    """
    try:
        tts = gTTS(text=input_text, lang=language, slow=False)
        tts.save(output_filepath)
        logging.info(f"gTTS audio saved at: {output_filepath}")

        if play_audio:
            play_audio_file(output_filepath)

    except Exception as e:
        logging.error(f"Failed to generate gTTS audio: {e}")


# ----------------------------
# Text-to-Speech with ElevenLabs
# ----------------------------
def text_to_speech_with_elevenlabs(
    input_text: str,
    output_filepath: str,
    preferred_voice: str = "Rachel",
    model_id: str = "eleven_turbo_v2_5",
    play_audio_flag: bool = False
):
    """
    Convert text to speech using ElevenLabs API with automatic voice fallback.
    Optionally plays audio after saving.
    """
    try:
        client = ElevenLabs(api_key=ELEVENLABS_API_KEY)

        # Fetch all available voices
        voices_response = client.voices.get_all()
        voices = voices_response.voices
        if not voices:
            raise RuntimeError("No voices available in your ElevenLabs account.")

        # Select preferred voice, fallback to first available
        voice_id = None
        for v in voices:
            if v.name.lower() == preferred_voice.lower():
                voice_id = v.voice_id
                break
        if voice_id is None:
            voice_id = voices[0].voice_id
            logging.warning(f"Preferred voice '{preferred_voice}' not found. Using '{voices[0].name}' instead.")

        # Generate TTS audio (returns a generator)
        audio_stream = client.text_to_speech.convert(
            text=input_text,
            voice_id=voice_id,
            model_id=model_id
        )

        # Combine generator chunks into bytes
        audio_bytes = b"".join(audio_stream)

        # Save audio to file
        with open(output_filepath, "wb") as f:
            f.write(audio_bytes)

        logging.info(f"ElevenLabs audio saved at: {output_filepath}")

        # Optionally play audio
        if play_audio_flag:
            play_audio_file(output_filepath)

        return output_filepath

    except ApiError as api_err:
        logging.error(f"ElevenLabs API error: {api_err}")
    except Exception as e:
        logging.error(f"Failed to generate ElevenLabs audio: {e}")


# ----------------------------
# Cross-platform audio playback
# ----------------------------
def play_audio_file(output_filepath: str):
    """
    Plays an audio file on macOS, Windows, or Linux.
    """
    os_name = platform.system()
    try:
        if os_name == "Darwin":  # macOS
            subprocess.run(['afplay', output_filepath])
        elif os_name == "Windows":  # Windows
            subprocess.run(['powershell', '-c', f'(New-Object Media.SoundPlayer "{output_filepath}").PlaySync();'])
        elif os_name == "Linux":  # Linux
            subprocess.run(['aplay', output_filepath])  # or 'mpg123', 'ffplay'
        else:
            raise OSError("Unsupported operating system")
    except Exception as e:
        logging.error(f"An error occurred while trying to play the audio: {e}")


# ----------------------------
# Main
# ----------------------------
# if __name__ == "__main__":
#     input_text = "Hi, this is Doctor Audio and Vision Project!"

#     # Option 1: gTTS with playback
#     file_path = text_to_speech_with_gtts(input_text, output_filepath="gtts_testing.mp3", play_audio=True)

#     # Option 2: ElevenLabs TTS with playback
#     # file_path = text_to_speech_with_elevenlabs(input_text, output_filepath="elevenlabs_testing.mp3", play_audio_flag=True)
#     if file_path:
#         logging.info(f"Audio successfully created: {file_path}")
