import google.generativeai as genai
from dotenv import load_dotenv
import os

load_dotenv()


genai.configure(api_key=os.getenv("GEMENI_API_KEY"))
model = genai.GenerativeModel("gemini-2.0-flash")

def generate_answer(question:str, context : str):
    prompt = f"""
    Context : {context} Question :{question}
    explain clearly using simple words.
    give an example if useful"""

    responce = model.generate_content(prompt)
    return responce.text

    