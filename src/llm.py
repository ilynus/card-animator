"""
llm.py — Claude Vision für maximale Artwork-Extraktion
"""
from __future__ import annotations
import base64
import json
import re

import anthropic
import streamlit as st


@st.cache_resource(show_spinner=False)
def _client() -> anthropic.Anthropic:
    api_key = st.secrets.get("ANTHROPIC_API_KEY", "")
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY nicht gesetzt")
    return anthropic.Anthropic(api_key=api_key)


MODEL = "claude-sonnet-4-20250514"


def analyze_card(image_bytes: bytes, mime_type: str) -> dict:
    b64 = base64.b64encode(image_bytes).decode()

    prompt = """Analysiere diese Trading Card sehr genau. Antworte NUR mit einem JSON-Objekt, keine Backticks.

{
  "name": "Name des Charakters/Wesens auf der Karte (kein Markenname wie Pokemon)",
  "nameOriginal": "Name exakt wie auf der Karte steht",
  "hp": HP-Zahl oder null,
  "type": "Typ auf Deutsch: Feuer/Wasser/Pflanze/Elektro/Psycho/Normal/Unlicht/Stahl/Drache/Fee/Eis/Kampf/Geist/Gift/Boden/Flug",
  "rarity": "Normal/Rare/Holo Rare/ex/EX/V/VMAX/GX/Secret Rare",
  "isEx": true/false,
  "isHolo": true/false,
  "set": "Set-Name",
  "number": "Kartennummer",
  "language": "DE/EN/JP",
  "primaryColor": "#RRGGBB (dominante Farbe des Artworks)",
  "glowColor": "#RRGGBB (Leuchtfarbe passend zum Typ)",
  "accentColor": "#RRGGBB (Akzentfarbe)",
  "artworkDescription": "Sehr detaillierte visuelle Beschreibung des Artworks für eine Video-KI: Beschreibe das Wesen (Form, Farbe, Körperbau, besondere Merkmale), die Umgebung/Hintergrund, die Pose/Aktion, die Stimmung/Atmosphäre. 2-3 Sätze. Kein Markenname.",
  "creatureDescription": "Nur das Wesen beschreiben: Farbe, Größe, Körperform, Augen, besondere Körperteile, Textur (Fell/Schuppen/Federn). 1 Satz.",
  "backgroundDescription": "Nur den Hintergrund: Umgebung, Wetter, Tageszeit, Vegetation, Atmosphäre. 1 Satz.",
  "animationMode": "breakout oder zoom",
  "artworkMood": "dark/energetic/calm/cute/mystical/fierce",
  "zoomLevel": 2.5,
  "zoomX": 0,
  "zoomY": -8,
  "numPokemon": Anzahl sichtbarer Wesen,
  "attacks": ["Attackenname 1 (Schaden)", "Attackenname 2 (Schaden)"],
  "flavorText": "Poetic 1-sentence German description, max 12 words"
}

Wichtig für artworkDescription: Beschreibe das Wesen SO detailliert, dass eine Video-KI es animieren kann.
Beispiel: "A small fox-like creature with cream-colored fur and six tails, sitting alertly in a sunlit meadow with cherry blossom trees, surrounded by floating sparkles."
animationMode: 'breakout' wenn das Wesen action-reich/dramatisch ist; 'zoom' wenn mehrere Wesen oder ruhige Szene."""

    try:
        resp = _client().messages.create(
            model=MODEL,
            max_tokens=1000,
            messages=[{
                "role": "user",
                "content": [
                    {"type": "image", "source": {"type": "base64", "media_type": mime_type, "data": b64}},
                    {"type": "text", "text": prompt},
                ],
            }],
        )
        raw = resp.content[0].text if resp.content else "{}"
        raw = re.sub(r"```json|```", "", raw).strip()
        return json.loads(raw)
    except Exception:
        return {
            "name": "Fantasy Creature",
            "nameOriginal": "Unknown",
            "hp": None,
            "type": "Normal",
            "rarity": "Rare",
            "isEx": False,
            "isHolo": True,
            "set": "",
            "number": "",
            "language": "JP",
            "primaryColor": "#f5c542",
            "glowColor": "#f5c542",
            "accentColor": "#ff9800",
            "artworkDescription": "A powerful fantasy creature with vibrant colors in a dynamic pose, surrounded by energy effects in a dramatic environment.",
            "creatureDescription": "A colorful creature with distinctive features and an expressive face.",
            "backgroundDescription": "A dramatic natural environment with atmospheric lighting.",
            "animationMode": "zoom",
            "artworkMood": "energetic",
            "zoomLevel": 2.5,
            "zoomX": 0,
            "zoomY": -8,
            "numPokemon": 1,
            "attacks": [],
            "flavorText": "Eine mächtige Kreatur voller mystischer Kraft.",
        }
