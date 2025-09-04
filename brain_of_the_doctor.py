# if you dont use pipenv uncomment the following:
# from dotenv import load_dotenv
# load_dotenv()
import os
from groq import Groq
import base64

#Step1: Setup GROQ API key
GROQ_API_KEY=os.environ.get("GROQ_API_KEY")

#Step2: Convert image to required format
def encode_image(image_path):   
    image_file=open(image_path, "rb")
    return base64.b64encode(image_file.read()).decode('utf-8')

#Step3: Setup Multimodal LLM 
def analyze_image_with_query(encoded_image, query, model):
     client=Groq() 
     messages=[
        {
            "role": "user",
            "content": [
                {
                    "type": "text", 
                    "text": query
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{encoded_image}",
                    },
                },
            ],
        }]

     chat_completion=client.chat.completions.create(
        messages=messages,
        model=model
    )
     return chat_completion.choices[0].message.content

query="Is there something wrong with my face?"
model="meta-llama/llama-4-scout-17b-16e-instruct"

# image_path="acne.jpg"
# encoded_image = encode_image(image_path=image_path)
# response=analyze_image_with_query(encoded_image, query, model)
# print("Response: ", response)