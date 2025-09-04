import os
import gradio as gr
from brain_of_the_doctor import encode_image, analyze_image_with_query
from voice_of_the_patient import record_audio, transcribe_with_groq
from voice_of_the_doctor import text_to_speech_with_elevenlabs

# System prompt for the doctor AI
system_prompt = """You have to act as a professional doctor. 
What's in this image? Do you find anything wrong medically? 
Suggest remedies. Do not add any numbers or special characters. 
Answer concisely (max 2 sentences). Always respond as if to a real patient."""

# Main processing function
def process_inputs(audio_filepath, image_filepath=None):
    print("Audio file received:", audio_filepath)
    
    # Transcribe audio
    speech_to_text_output = transcribe_with_groq(
        GROQ_API_KEY=os.environ.get("GROQ_API_KEY"),
        audio_filepath=audio_filepath,
        stt_model="whisper-large-v3"
    )
    print("Transcription:", speech_to_text_output)

    # Analyze image if provided
    if image_filepath:
        encoded_img = encode_image(image_filepath)
        doctor_response = analyze_image_with_query(
            query=system_prompt + " " + speech_to_text_output,
            encoded_image=encoded_img,
            model="meta-llama/llama-4-scout-17b-16e-instruct"
        )
    else:
        doctor_response = speech_to_text_output + " (No image provided)"

    # Convert response to audio
    audio_output_path = "doctor_response.mp3"
    text_to_speech_with_elevenlabs(doctor_response, audio_output_path)

    return speech_to_text_output, doctor_response, audio_output_path


# Create Gradio interface
iface = gr.Interface(
    fn=process_inputs,
    inputs=[
        gr.Audio(sources=["microphone"], type="filepath", label="Record your question"),
        gr.Image(type="filepath", label="Upload a medical image (optional)")
    ],
    outputs=[
        gr.Textbox(label="Transcribed Speech"),
        gr.Textbox(label="Doctor's Response"),
        gr.Audio(label="Doctor's Voice")
    ],
    title="AI Doctor with Vision and Voice",
    description="Ask a question using your voice and optionally upload an image for analysis."
)

# Launch interface with shareable link (useful if localhost is blocked)
iface.launch(share=True, debug=True)
