from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
from rag_engine import RAGEngine
import speech_recognition as sr
from gtts import gTTS
import tempfile
import base64

app = FastAPI()
rag = RAGEngine()


#TEXT REQUEST
class Query(BaseModel):
    question: str


@app.post("/chat")
def chat(req: Query):
    answer = rag.chat(req.question)

    audio_bytes = text_to_speech(answer)

    audio_base64 = base64.b64encode(audio_bytes).decode("utf-8")

    return {
        "question": req.question,
        "answer": answer,
        "audio": audio_base64
    }


#SPEECH TO TEXT
def speech_to_text(audio_path):
    r = sr.Recognizer()

    try:
        with sr.AudioFile(audio_path) as source:
            audio = r.record(source)

        return r.recognize_google(audio)

    except:
        return ""


#TEXT TO SPEECH
def text_to_speech(text):
    tts = gTTS(text=text)

    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    tts.save(temp_file.name)

    with open(temp_file.name, "rb") as f:
        return f.read()


#VOICE CHAT
@app.post("/voice-chat")
async def voice_chat(file: UploadFile = File(...)):
    temp_audio = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
    temp_audio.write(await file.read())
    temp_audio.close()

    question = speech_to_text(temp_audio.name)

    if not question:
        return {
            "question": "",
            "answer": "Sorry, I could not understand your audio.",
            "audio": None
        }

    answer = rag.chat(question)

    audio_bytes = text_to_speech(answer)
    audio_base64 = base64.b64encode(audio_bytes).decode("utf-8")

    return {
        "question": question,
        "answer": answer,
        "audio": audio_base64
    }