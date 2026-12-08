
from fastapi import FastAPI , HTTPException, Form, Request
from pydantic import BaseModel
from groq import Groq
from dotenv import load_dotenv
from fastapi.templating import Jinja2Templates
import os
import json

load_dotenv()

app = FastAPI()

results = {}

templates = Jinja2Templates(directory="templates")

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


class Textinput(BaseModel):
    text : str

def rewrite_text(text):

    prompt = f"""
    Rewrite the given text in three different styles:

    1. Simple:
       Use easy and simple words.

    2. Normal:
       Use natural and conversational language.

    3. Professional:
       Use polished and professional language.

    Maintain the original meaning.

    Return ONLY valid JSON in this format:

    {{
        "simple": "rewritten text",
        "normal": "rewritten text",
        "professional": "rewritten text"
    }}

    Text: {text}
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"}
    )

    return json.loads(
        response.choices[0].message.content
    )


@app.get("/")
def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )



@app.post("/rewrite")
def rewrite(request: Request, text: str = Form(" ")):
    
    if not text.strip():
        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={
                "error": "Text cannot be empty"
            }
        )
    print("error")

    response = rewrite_text(text)

    result = {
        "original": text,
        "simple": response["simple"],
        "normal": response["normal"],
        "professional": response["professional"]
    }

    results["latest"] = result

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "result": result
        }
    )


@app.get("/rewrite")
def get_rewrite(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "result": results.get("latest")
        }
    )

