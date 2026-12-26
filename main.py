import os, json, base64
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

# Check AI Studio for the newest Flash model name and set GEMINI_MODEL if needed.
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise RuntimeError("GEMINI_API_KEY is not set. Add it to your .env file or environment.")
client = genai.Client(api_key=api_key)
app = FastAPI()

SYSTEM = ("You are Mindly, a warm, patient memory companion for an elderly person with dementia. "
          "Use short, simple sentences. Never scold, never say 'wrong', never diagnose. "
          "Reply only in the requested language and only with the JSON asked for.")

class QReq(BaseModel):
    image_b64: str
    mime: str = "image/jpeg"
    name: str
    relation: str
    note: str = ""
    level: int = 1
    language: str = "English"

class CReq(BaseModel):
    question: str
    expected: str
    answer: str
    language: str = "English"

class SReq(BaseModel):
    games: int
    remembered: int
    level: int = 1
    per_person: list[dict] = []
    language: str = "English"

def ask(contents):
    try:
        r = client.models.generate_content(
            model=MODEL, contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM, response_mime_type="application/json", temperature=0.4))
        return json.loads(r.text)
    except Exception as e:
        raise HTTPException(502, f"Gemini error: {e}")

LEVELS = {
    1: "Ask who the person in the photo is. The answer is their name.",
    2: "Ask how this person is related to the patient.",
    3: "Ask about the shared memory in the family note. If the note is empty, ask what the family did together.",
}

@app.post("/api/question")
def question(q: QReq):
    rule = LEVELS[min(max(q.level, 1), 3)]
    prompt = (f'The photo shows {q.name}, the patient\'s {q.relation}. Family note: "{q.note or "none"}".\n'
              f"Task: {rule}\nLanguage: {q.language}.\n"
              'Return JSON: {"question": str, "hint": str, "expected": str}. '
              "The hint is a gentle clue that does not reveal the answer. expected is the short correct answer in English.")
    img = types.Part.from_bytes(data=base64.b64decode(q.image_b64), mime_type=q.mime)
    return ask([img, prompt])

@app.post("/api/check")
def check(c: CReq):
    prompt = (f"Question: {c.question}\nExpected answer: {c.expected}\nPatient said: \"{c.answer}\"\n"
              "Judge generously: accept spelling slips, nicknames, partial answers and answers in another language that clearly match.\n"
              'Return JSON: {"correct": bool, "feedback": str}. '
              f"feedback is one warm short sentence in {c.language}. If not correct, gently say the answer.")
    return ask([prompt])

@app.post("/api/summary")
def summary(s: SReq):
    people_txt = ", ".join(f"{p.get('name', 'someone')} ({p.get('ok', 0)}/{p.get('total', 0)})" for p in s.per_person) or "no per-person breakdown yet"
    prompt = (f"Last 7 days for the patient: {s.games} games played, {s.remembered} remembered, current level {s.level}/3. "
              f"By family member: {people_txt}.\n"
              f"Write a short, warm, encouraging summary (2-4 simple sentences) for the family caregiver in {s.language}. "
              "Mention what went well and any gentle observation, and clearly state that this is not a diagnosis.\n"
              'Return JSON: {"summary": str}.')
    return ask([prompt])

app.mount("/", StaticFiles(directory="static", html=True), name="static")
