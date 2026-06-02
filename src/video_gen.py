"""
video_gen.py — Runway Gen 4 Turbo — max 1000 chars prompt
"""
from __future__ import annotations
import base64
import time
from typing import Callable

import streamlit as st


def _get_runway_key() -> str:
    try:
        k = str(st.secrets["RUNWAYML_API_SECRET"]).strip()
        if k and not k.startswith("key_..."):
            return k
    except Exception:
        pass
    import os
    k = os.environ.get("RUNWAYML_API_SECRET", "").strip()
    if k:
        return k
    raise ValueError(
        "RUNWAYML_API_SECRET nicht gesetzt.\n"
        'Füge in .streamlit/secrets.toml ein:\nRUNWAYML_API_SECRET = "key_..."'
    )


def _client():
    try:
        from runwayml import RunwayML
    except ImportError:
        raise ImportError("pip install runwayml")
    return RunwayML(api_key=_get_runway_key())


# Type → compact FX string (fits budget)
_FX = {
    "Feuer":   "fire embers swirl, heat shimmer, orange-red glow pulses, warm rim light flickers",
    "Wasser":  "water ripples radiate, bubbles rise, blue caustic light dances, mist drifts",
    "Elektro": "electric arcs crackle, sparks scatter, neon yellow strobe, fur stands on end",
    "Pflanze": "leaves sway, glowing spores float, dappled sunlight shifts, vines breathe",
    "Psycho":  "energy rings pulse outward, particles orbit, violet glow blooms and fades",
    "Unlicht": "shadow tendrils coil, dark mist rolls, cold backlight silhouette, eyes glow red",
    "Drache":  "wind whips debris, scales shimmer iridescent, aura surges, wings fan slowly",
    "Eis":     "ice crystals orbit, frost breath clouds air, cold blue specular highlights flash",
    "Kampf":   "shockwaves burst, dust kicks up, power aura flares, muscles ripple",
    "Geist":   "spectral wisps spiral, body phases in-out, eerie green-purple glow flickers",
    "Stahl":   "metallic gleam shifts, sparks fly, chrome reflections slide across surface",
    "Fee":     "pastel sparkles swirl, soft glowing orbs float, magical shimmer pulses",
    "Boden":   "earth and dust rise, rocks shift, deep amber glow pulses from below",
    "Flug":    "wind trails visible, feathers drift, sky light shifts, graceful movement",
    "Gift":    "purple vapour drifts, toxic glow pulses, dark mist swirls slowly",
    "Normal":  "soft ambient particles float, gentle energy shimmer, warm light breathes",
}


def build_prompt(card_info: dict, mode: str, user_hints: str = "") -> str:
    desc  = card_info.get("artworkDescription",
            "a fantasy creature in a dramatic natural environment")
    ptype = card_info.get("type", "Normal")
    fx    = _FX.get(ptype, "energy aura pulses, particles drift, dramatic lighting")

    if mode == "breakout":
        cam = "Camera pushes in fast — creature bursts through card frame toward lens, depth-of-field racks to subject."
    else:
        cam = "Slow cinematic push-in, subtle parallax, eases to creature with shallow depth of field."

    # Core prompt — keep tight
    prompt = (
        f"Vertical 9:16 cinematic video. Trading card artwork comes alive. "
        f"{cam} "
        f"Scene: {desc}. "
        f"Creature breathes and moves naturally. {fx}. "
        f"Holographic foil sheen sweeps card surface, iridescent rainbow caustics scatter. "
        f"Card border glows. Cinematic color grade, volumetric light, 4K quality. "
        f"No text, no UI."
    )

    # Add user hints only if they fit
    if user_hints and user_hints.strip():
        hint = user_hints.strip()[:120]
        candidate = prompt + f" {hint}"
        if len(candidate) <= 990:
            prompt = candidate

    # Hard truncate to 990 to leave margin
    if len(prompt) > 990:
        prompt = prompt[:987] + "..."

    return prompt


def generate_video(
    image_bytes:  bytes,
    mime_type:    str,
    card_info:    dict,
    mode:         str,
    user_hints:   str = "",
    duration:     int = 5,
    progress_cb:  Callable[[str, int], None] | None = None,
) -> bytes:
    def prog(msg: str, pct: int):
        if progress_cb:
            progress_cb(msg, pct)

    prog("Runway wird initialisiert…", 5)
    client = _client()

    b64      = base64.b64encode(image_bytes).decode()
    data_uri = f"data:{mime_type};base64,{b64}"
    prompt   = build_prompt(card_info, mode, user_hints)

    prog(f"Task senden ({len(prompt)} Zeichen)…", 15)
    try:
        task = client.image_to_video.create(
            model        = "gen4_turbo",
            prompt_image = data_uri,
            prompt_text  = prompt,
            ratio        = "720:1280",
            duration     = duration,
        )
    except Exception as e:
        raise RuntimeError(f"Runway API Fehler: {e}")

    task_id = task.id
    prog(f"Task läuft ({task_id[:16]}…)", 22)

    max_wait = 360
    interval = 5
    elapsed  = 0
    msgs = [
        "Creature-Animation wird gerendert…",
        "Partikeleffekte werden berechnet…",
        "Holo-Sheen wird hinzugefügt…",
        "Cinematisches Color Grading…",
        "Lichteffekte werden gerendert…",
        "Finale Frames…",
    ]

    while elapsed < max_wait:
        time.sleep(interval)
        elapsed += interval
        try:
            task = client.tasks.retrieve(task_id)
        except Exception:
            continue

        status = getattr(task, "status", "")
        pct    = min(22 + int((elapsed / max_wait) * 72), 93)
        prog(msgs[min(elapsed // 50, len(msgs)-1)], pct)

        if status == "SUCCEEDED":
            prog("Video fertig — wird heruntergeladen…", 97)
            output = getattr(task, "output", None)
            if output:
                url = output[0] if isinstance(output, list) else output
                import requests as req
                r = req.get(url, timeout=120)
                r.raise_for_status()
                prog("Fertig! 🎬", 100)
                return r.content
            raise RuntimeError("Keine Video-URL in der Antwort")

        elif status == "FAILED":
            failure = getattr(task, "failure", "")
            code    = getattr(task, "failureCode", "")
            if "moderation" in str(failure).lower():
                raise RuntimeError(
                    "Runway Moderation geblockt.\n"
                    "Tipp: Trage in 'Eigene Hinweise' eine neutralere Beschreibung ein, "
                    "z.B. 'small green forest creature, tree branch, nature scene'."
                )
            raise RuntimeError(f"Runway fehlgeschlagen: {failure or code or 'Unbekannt'}")

    raise RuntimeError("Timeout nach 6 Minuten.")
