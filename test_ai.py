import os
from dotenv import load_dotenv
from google import genai

load_dotenv()  # reads the .env file

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

MODEL = "gemini-3.5-flash-lite"  # see the note below

response = client.models.generate_content(
    model=MODEL,
    contents="Give me the basic structure for self introduction for a final year MCA student",
)
print(response.text)