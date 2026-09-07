"""LLM-based field extraction from structured resume sections."""

import json
from typing import Any, Dict

from openai import AsyncOpenAI

EXTRACTION_PROMPT = """
You are an expert resume parser. Given the resume text below, extract the following fields
and return a valid JSON object matching this schema exactly:

{
  "name": string,
  "email": string,
  "phone": string,
  "location": {"city": string, "country": string, "remote": bool},
  "summary": string,
  "experience": [{"company": string, "title": string, "start_date": string, "end_date": string, "description": string}],
  "education": [{"institution": string, "degree": string, "field": string, "start_year": int, "end_year": int}],
  "skills": [string],
  "certifications": [{"name": string, "issuer": string, "date": string}],
  "projects": [{"name": string, "description": string, "technologies": [string]}],
  "publications": [{"title": string, "venue": string, "year": int}]
}

Resume text:
{text}
"""


class FieldExtractor:
    def __init__(self, settings: Any) -> None:
        self._client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self._model = settings.OPENAI_MODEL
        self._temperature = settings.OPENAI_TEMPERATURE

    async def extract(self, raw_text: str, sections: Dict[str, str]) -> Dict[str, Any]:
        prompt = EXTRACTION_PROMPT.format(text=raw_text[:12000])
        response = await self._client.chat.completions.create(
            model=self._model,
            temperature=self._temperature,
            response_format={"type": "json_object"},
            messages=[{"role": "user", "content": prompt}],
        )
        return json.loads(response.choices[0].message.content)
