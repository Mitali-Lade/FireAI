import os, json
from dotenv import load_dotenv
load_dotenv()
from google import genai

SYSTEM = "Extract only explicitly stated Indian salary-tax facts. Return JSON shaped as {facts: {TaxInput fields}, clarification_questions: [], evidence_quotes: {field: exact_quote}}. Unknown facts must be null; never calculate tax or infer missing facts."

def parse_with_gemini(text: str) -> dict:
    key=os.getenv("GEMINI_API_KEY")
    if not key: raise RuntimeError("Set GEMINI_API_KEY to run LLM parser")
    client=genai.Client(api_key=key)
    response=client.models.generate_content(model=os.getenv("GEMINI_MODEL","gemini-3.8-flash"),contents=SYSTEM+"\nUSER_TEXT:\n"+text,config={"response_mime_type":"application/json"})
    return json.loads(response.text)
