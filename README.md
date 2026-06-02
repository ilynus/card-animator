# ⚡ PokéCard Animator

KI-gestützte Streamlit-App: Pokémon-Karte hochladen → **Runway Gen 4.5** generiert ein echtes MP4-Video.

## Workflow

1. 📸 Karte hochladen (JPG/PNG/WebP/HEIC)
2. 🤖 **Claude Vision** analysiert: Name, Typ, HP, Farben, Animations-Stil
3. 🎬 **Runway Gen 4.5** generiert ~5-Sekunden MP4-Video
4. ⬇️ MP4 herunterladen

## Setup

```bash
# 1. Abhängigkeiten
pip install -r requirements.txt

# 2. API Keys eintragen
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
# → ANTHROPIC_API_KEY und RUNWAYML_API_SECRET eintragen

# 3. Starten
streamlit run app.py
```

## API Keys

| Key | Wo holen |
|-----|----------|
| `ANTHROPIC_API_KEY` | [console.anthropic.com](https://console.anthropic.com) |
| `RUNWAYML_API_SECRET` | [dev.runwayml.com](https://dev.runwayml.com) → Settings → API Keys |

## Struktur

```
pokemon-animator/
├── app.py                    # Streamlit-App (5 Phasen)
├── requirements.txt
├── .streamlit/
│   ├── config.toml           # Dark Theme
│   └── secrets.toml.example
└── src/
    ├── theme.py              # CSS Design System
    ├── llm.py                # Claude Vision API
    ├── animator.py           # CSS-Vorschau (Breakout/Zoom)
    └── video_gen.py          # Runway Gen 4.5 Integration
```

## Deployment (Streamlit Cloud)

1. GitHub-Repo pushen
2. [share.streamlit.io](https://share.streamlit.io) → App verbinden
3. **Settings → Secrets** eintragen:
```toml
ANTHROPIC_API_KEY = "sk-ant-..."
RUNWAYML_API_SECRET = "key_..."
```
