from google import genai
from dotenv import load_dotenv
import os


load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key= api_key, http_options={"api_version": "v1beta"})
model = "gemini-3.5-flash"


