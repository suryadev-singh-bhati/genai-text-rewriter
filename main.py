
from fastapi import FastAPI , HTTPException
from pydantic import BaseModel
from groq import Groq
from dotenv import load_dotenv
import os
import json

load_dotenv()

app = FastAPI()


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


@app.post("/rewrite")
def rewrite(data: Textinput):

    if not data.text.strip():
        raise HTTPException(
            status_code=400,
            detail="Text cannot be empty"
        )

    response = rewrite_text(data.text)

    return {
        "original": data.text,
        "simple": response["simple"],
        "normal": response["normal"],
        "professional": response["professional"]
    }
