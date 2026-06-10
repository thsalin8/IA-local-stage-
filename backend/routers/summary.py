import httpx
import json
from backend.config import settings

OLLAMA_API = f"{settings.OLLAMA_URL}/api/generate"

async def _ask_ollama(prompt: str) -> str:
    async with httpx.AsyncClient(timeout=300.0) as client:
        response = await client.post(OLLAMA_API, json={"model": settings.OLLAMA_MODEL, "prompt": prompt, "stream": False})
        response.raise_for_status()
        return response.json()["response"].strip()

async def generate_summary(transcription: str) -> str:
    prompt = f"""Tu es un assistant spécialisé dans la rédaction de comptes-rendus professionnels en français.

Transcription :
---
{transcription}
---

Rédige un compte-rendu structuré avec :
1. **Résumé exécutif** (3-5 phrases)
2. **Points principaux discutés**
3. **Contexte et enjeux**

Sois concis et professionnel."""
    return await _ask_ollama(prompt)

async def extract_action_items(transcription: str) -> list[dict]:
    prompt = f"""Extrais les actions à réaliser depuis cette transcription.

Transcription :
---
{transcription}
---

Réponds UNIQUEMENT avec un tableau JSON valide :
[{{"action": "...", "responsable": "...", "deadline": "..."}}]
Si aucune action : []"""
    raw = await _ask_ollama(prompt)
    try:
        clean = raw.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
        return json.loads(clean)
    except json.JSONDecodeError:
        return []

async def extract_decisions(transcription: str) -> list[str]:
    prompt = f"""Liste les décisions prises dans cette transcription.

Transcription :
---
{transcription}
---

Réponds UNIQUEMENT avec un tableau JSON : ["Décision 1", "Décision 2"]
Si aucune décision : []"""
    raw = await _ask_ollama(prompt)
    try:
        clean = raw.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
        return json.loads(clean)
    except json.JSONDecodeError:
        return []
