from groq import Groq

from app.core.config import get_groq_api_key
from app.core.prompt import build_prompt, build_competitive_prompt
import json


def analyze_startup(idea: str, language: str | None, mode: str = "Standard") -> str:
    api_key = get_groq_api_key()
    if not api_key:
        raise ValueError("GROQ_API_KEY is not set.")

    client = Groq(api_key=api_key)
    prompt = build_prompt(idea, language, mode)

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4,
    )

    text = response.choices[0].message.content if response.choices else ""
    if not text or not text.strip():
        raise RuntimeError("Empty response from Groq.")

    return text


def analyze_competition(idea: str, language: str | None) -> dict:
    api_key = get_groq_api_key()
    if not api_key:
        raise ValueError("GROQ_API_KEY is not set.")

    client = Groq(api_key=api_key)
    prompt = build_competitive_prompt(idea, language)

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )

    text = response.choices[0].message.content if response.choices else ""
    if not text or not text.strip():
        raise RuntimeError("Empty response from Groq.")

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {
            "summary": text.strip(),
            "competitors": [],
            "swot": {"strengths": [], "weaknesses": [], "opportunities": [], "threats": []},
        }
