"""
PokéCard Animator — app.py
Streamlit entry point with Runway Gen 4.5 video generation.
"""
from __future__ import annotations
import time
from io import BytesIO

import streamlit as st
import streamlit.components.v1 as components
from PIL import Image

st.set_page_config(
    page_title="PokéCard Animator",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from src.theme import (
    apply_theme, page_header, section_header, stat_badge,
    info_box, phase_pills, gold_divider,
)
from src.llm import analyze_card
from src.animator import build_preview_html

apply_theme()

# ── Session state ──────────────────────────────────────────────
def _init():
    defaults = {
        "phase": "upload",      # upload|analyzing|ready|generating|done
        "image_bytes": None,
        "mime_type": None,
        "card_info": None,
        "anim_mode": None,
        "glow_intensity": 1.0,
        "holo_enabled": True,
        "float_speed": 5.0,
        "video_bytes": None,    # final MP4 bytes
        "gen_error": None,
        "user_hints": "",       # extra prompt hints from user
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

_init()

TYPE_COLORS = {
    "Feuer": "#ff6b35", "Wasser": "#4299e1", "Pflanze": "#48bb78",
    "Elektro": "#f6e05e", "Psycho": "#ed64a6", "Eis": "#76e4f7",
    "Kampf": "#c05621", "Normal": "#a0aec0", "Gift": "#9b2c2c",
    "Boden": "#d69e2e", "Flug": "#90cdf4", "Geist": "#553c9a",
    "Drache": "#6b46c1", "Unlicht": "#4a5568", "Stahl": "#718096",
    "Fee": "#fed7e2", "Keine": "#a0aec0",
}

# ── Sidebar ────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        """<div style="padding:.4rem 0 .6rem">
        <div style="font-family:'Bebas Neue',sans-serif;font-size:1.3rem;
          letter-spacing:3px;color:#f5c542">⚡ POKÉCARD ANIMATOR</div>
        <div style="font-size:10px;color:rgba(239,239,239,.4);
          font-family:'Space Mono',monospace;letter-spacing:1px;margin-top:2px">
          CLAUDE VISION · RUNWAY GEN 4</div></div>""",
        unsafe_allow_html=True,
    )
    st.divider()

    if st.session_state.phase in ("ready", "generating", "done") and st.session_state.card_info:
        info = st.session_state.card_info
        section_header("KARTEN-INFO", "🃏")

        primary_col = info.get("primaryColor", "#f5c542")
        accent_col  = info.get("accentColor", "#ff9800")
        st.markdown(
            f"""<div style="font-family:'Bebas Neue',sans-serif;font-size:2rem;
              line-height:1;margin-bottom:4px;
              background:linear-gradient(135deg,{primary_col},{accent_col});
              -webkit-background-clip:text;-webkit-text-fill-color:transparent">
              {info.get('name','Pokémon')}</div>
            <div style="font-size:11px;color:rgba(239,239,239,.4);
              font-family:'Space Mono',monospace;margin-bottom:12px">
              {info.get('nameOriginal','')}</div>""",
            unsafe_allow_html=True,
        )

        type_color = TYPE_COLORS.get(info.get("type","Normal"), "#a0aec0")
        hp_val = str(info.get("hp")) if info.get("hp") else "—"
        ex_col = "#ffd700" if info.get("isEx") else "#a0aec0"
        ho_col = "#ffd700" if info.get("isHolo") else "#a0aec0"
        sb = (
            '<div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-bottom:12px">' +
            stat_badge("Typ", info.get("type","—"), type_color) +
            stat_badge("HP", hp_val, "#fc8181") +
            stat_badge("Seltenheit", info.get("rarity","—"), "#f5c542") +
            stat_badge("Sprache", info.get("language","—")) +
            stat_badge("ex/EX", "✨ Ja" if info.get("isEx") else "Nein", ex_col) +
            stat_badge("Holo", "✨ Ja" if info.get("isHolo") else "Nein", ho_col) +
            '</div>'
        )
        st.markdown(sb, unsafe_allow_html=True)

        if info.get("flavorText"):
            st.markdown(
                f"""<div style="border-left:2px solid rgba(245,197,66,.4);
                  padding:8px 12px;margin-bottom:12px;font-style:italic;
                  font-size:12px;color:rgba(239,239,239,.55);line-height:1.5">
                  "{info['flavorText']}"</div>""",
                unsafe_allow_html=True,
            )

        gold_divider()
        section_header("ANIMATIONS-MODUS", "🎬")

        mode_options = {"💥 Breakout": "breakout", "🎥 Kamera-Zoom": "zoom"}
        mode_labels = list(mode_options.keys())
        cur = [k for k, v in mode_options.items() if v == st.session_state.anim_mode]
        cur_idx = mode_labels.index(cur[0]) if cur else 0
        selected = st.radio("Modus", mode_labels, index=cur_idx, label_visibility="collapsed")
        new_mode = mode_options[selected]
        if new_mode != st.session_state.anim_mode:
            st.session_state.anim_mode = new_mode
            st.session_state.phase = "ready"
            st.session_state.video_bytes = None
            st.rerun()

        ai_rec = info.get("animationMode", "zoom")
        st.markdown(
            f'<div style="font-size:10px;color:rgba(80,200,255,.7);margin-top:-6px;margin-bottom:8px">'
            f'🤖 KI-Empfehlung: {"💥 Breakout" if ai_rec=="breakout" else "🎥 Zoom"}</div>',
            unsafe_allow_html=True,
        )

        gold_divider()
        section_header("EFFEKTE", "✨")
        st.session_state.glow_intensity = st.slider("💡 Glow", 0.0, 2.5, st.session_state.glow_intensity, 0.1)
        st.session_state.float_speed    = st.slider("🌊 Holo-Speed", 1.0, 12.0, st.session_state.float_speed, 0.5)
        st.session_state.holo_enabled   = st.checkbox("✨ Holografik", st.session_state.holo_enabled)

        gold_divider()
        if st.button("📁 Neue Karte", use_container_width=True):
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            _init()
            st.rerun()
    else:
        st.markdown(
            """<div style="color:rgba(239,239,239,.4);font-size:12px;line-height:2">
            <b style="color:rgba(245,197,66,.7)">Workflow</b><br>
            1️⃣ Karte hochladen<br>
            2️⃣ Claude analysiert (Vision)<br>
            3️⃣ Runway Gen 4 generiert Video<br>
            4️⃣ MP4 herunterladen<br><br>
            <b style="color:rgba(245,197,66,.7)">Formate</b><br>
            JPG · PNG · WebP · HEIC
            </div>""",
            unsafe_allow_html=True,
        )

# ── Header ─────────────────────────────────────────────────────
page_header(
    "POKÉCARD ANIMATOR",
    "Claude Vision analysiert · Runway Gen 4.5 generiert das Video",
    "⚡",
)

phase_map = {
    "upload": "upload", "analyzing": "analyze",
    "ready": "preview", "generating": "animate", "done": "animate",
}
phase_pills(phase_map.get(st.session_state.phase, "upload"))
st.markdown("<div style='margin-top:1.4rem'></div>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# PHASE 1 — UPLOAD
# ══════════════════════════════════════════════════════════════
if st.session_state.phase == "upload":
    col_l, col_c, col_r = st.columns([1, 2, 1])
    with col_c:
        st.markdown(
            """<div style="text-align:center;margin-bottom:2rem">
            <div style="font-family:'Bebas Neue',sans-serif;font-size:clamp(36px,5vw,58px);
              line-height:1;background:linear-gradient(135deg,#f5c542,#ff9800,#ff4444);
              -webkit-background-clip:text;-webkit-text-fill-color:transparent;
              margin-bottom:12px">GIB DEINER KARTE LEBEN</div>
            <p style="color:rgba(239,239,239,.5);font-size:15px;line-height:1.7;margin:0">
              Lade eine Pokémon-Karte hoch.<br>
              Claude analysiert sie — Runway Gen 4.5 macht daraus ein <strong style="color:#f5c542">echtes KI-Video</strong>.
            </p></div>""",
            unsafe_allow_html=True,
        )

        uploaded = st.file_uploader(
            "Karte hochladen",
            type=["jpg", "jpeg", "png", "webp", "bmp", "heic", "heif"],
            label_visibility="collapsed",
        )

        if uploaded is not None:
            uploaded.seek(0)
            raw = uploaded.read()
            name = uploaded.name.lower()

            if name.endswith((".heic", ".heif")):
                try:
                    import io as _io
                    from PIL import Image as PILImage
                    try:
                        import pillow_heif
                        pillow_heif.register_heif_opener()
                    except ImportError:
                        pass
                    img_pil = PILImage.open(_io.BytesIO(raw)).convert("RGB")
                    buf = _io.BytesIO()
                    img_pil.save(buf, format="JPEG", quality=95)
                    raw = buf.getvalue()
                    mime = "image/jpeg"
                    st.info("📱 HEIC erkannt → automatisch konvertiert")
                except Exception as e:
                    st.error(f"HEIC-Fehler: {e}"); raw = None; mime = None
            elif name.endswith(".png"):
                mime = "image/png"
            elif name.endswith(".webp"):
                mime = "image/webp"
            else:
                mime = "image/jpeg"

            if raw:
                st.markdown("<div style='margin-top:1.2rem'></div>", unsafe_allow_html=True)
                c1, c2 = st.columns([1, 1], gap="large")
                with c1:
                    st.image(raw, use_container_width=True, caption="📸 Vorschau")
                with c2:
                    st.markdown(
                        """<div style="height:20px"></div>
                        <div style="background:rgba(245,197,66,.06);border:1px solid rgba(245,197,66,.2);
                          border-radius:12px;padding:18px;margin-bottom:16px">
                          <div style="font-size:13px;color:rgba(239,239,239,.75);line-height:1.9">
                            <b style="color:#f5c542">Was passiert:</b><br>
                            🤖 Claude Vision analysiert die Karte<br>
                            🎬 Runway Gen 4.5 generiert ~5s Video<br>
                            ⬇️ MP4 zum Download bereit
                          </div>
                        </div>
                        <div style="font-size:10px;color:rgba(239,239,239,.3);margin-bottom:8px;text-align:center">
                          ⏱️ Dauer: ~1-2 Min. · Runway API Key nötig
                        </div>""",
                        unsafe_allow_html=True,
                    )
                    if st.button("⚡ Video generieren", type="primary",
                                 use_container_width=True, key="start_btn"):
                        st.session_state.image_bytes = raw
                        st.session_state.mime_type   = mime
                        st.session_state.phase       = "analyzing"
                        st.rerun()

        # Mode preview cards
        st.markdown("<div style='margin-top:2rem'></div>", unsafe_allow_html=True)
        gold_divider()
        section_header("ANIMATIONS-MODI", "🎬")
        f1, f2 = st.columns(2)
        with f1:
            st.markdown(
                """<div class="poke-card" style="border-color:rgba(255,100,80,.2);background:rgba(255,100,80,.04)">
                <div style="font-size:26px;margin-bottom:8px">💥</div>
                <div style="font-weight:700;font-size:14px;color:#ff8c70;margin-bottom:5px">Breakout</div>
                <div style="font-size:12px;color:rgba(239,239,239,.5);line-height:1.6">
                  Pokémon bricht dramatisch aus der Karte heraus.<br>
                  Karte verblasst — Artwork explodiert ins Bild.
                </div></div>""",
                unsafe_allow_html=True,
            )
        with f2:
            st.markdown(
                """<div class="poke-card" style="border-color:rgba(80,200,255,.2);background:rgba(80,200,255,.04)">
                <div style="font-size:26px;margin-bottom:8px">🎥</div>
                <div style="font-weight:700;font-size:14px;color:#7ed6f7;margin-bottom:5px">Kamera-Zoom</div>
                <div style="font-size:12px;color:rgba(239,239,239,.5);line-height:1.6">
                  Kamera taucht cinematisch ins Artwork.<br>
                  Pokémon bewegt sich, holografischer Schimmer.
                </div></div>""",
                unsafe_allow_html=True,
            )

# ══════════════════════════════════════════════════════════════
# PHASE 2 — ANALYZING (Claude Vision)
# ══════════════════════════════════════════════════════════════
elif st.session_state.phase == "analyzing":
    col_l, col_c, col_r = st.columns([1, 1.5, 1])
    with col_c:
        st.markdown(
            """<div style="text-align:center;margin-bottom:1.5rem">
            <div style="font-size:50px;margin-bottom:10px">🤖</div>
            <div style="font-family:'Bebas Neue',sans-serif;font-size:34px;
              letter-spacing:3px;color:#f5c542;margin-bottom:6px">CLAUDE ANALYSIERT</div>
            <p style="color:rgba(239,239,239,.45);font-size:13px">
              Vision-KI erkennt Pokémon, Typ, Farben und wählt den Animations-Stil
            </p></div>""",
            unsafe_allow_html=True,
        )

        if st.session_state.image_bytes:
            c1, c2, c3 = st.columns([1,1,1])
            with c2:
                st.image(BytesIO(st.session_state.image_bytes), use_container_width=True)

        st.markdown("<div style='margin-top:1.2rem'></div>", unsafe_allow_html=True)
        pbar = st.progress(0)
        ptxt = st.empty()

        for i, msg in enumerate([
            "Originalbild wird gesichert…",
            "Claude Vision: Pokémon-Erkennung…",
            "Farbpalette wird extrahiert…",
        ]):
            pbar.progress(int(i / 3 * 40))
            ptxt.markdown(
                f'<p style="text-align:center;font-size:12px;'
                f'font-family:\'Space Mono\',monospace;color:#f5c542">{msg}</p>',
                unsafe_allow_html=True,
            )
            time.sleep(0.5)

        pbar.progress(45)
        ptxt.markdown(
            '<p style="text-align:center;font-size:12px;'
            'font-family:\'Space Mono\',monospace;color:#f5c542">Claude Vision API…</p>',
            unsafe_allow_html=True,
        )

        card_info = analyze_card(st.session_state.image_bytes, st.session_state.mime_type)

        pbar.progress(90)
        ptxt.markdown(
            '<p style="text-align:center;font-size:12px;'
            'font-family:\'Space Mono\',monospace;color:#f5c542">Animations-Prompt wird erstellt…</p>',
            unsafe_allow_html=True,
        )
        time.sleep(0.3)
        pbar.progress(100)
        ptxt.markdown(
            '<p style="text-align:center;font-size:12px;'
            'font-family:\'Space Mono\',monospace;color:#48bb78">✅ Analyse abgeschlossen!</p>',
            unsafe_allow_html=True,
        )
        time.sleep(0.4)

        st.session_state.card_info = card_info
        st.session_state.anim_mode = card_info.get("animationMode", "zoom")
        st.session_state.phase     = "ready"
        st.rerun()

# ══════════════════════════════════════════════════════════════
# PHASE 3 — READY (Vorschau + Video starten)
# ══════════════════════════════════════════════════════════════
elif st.session_state.phase == "ready":
    info = st.session_state.card_info or {}
    mode = st.session_state.anim_mode or "zoom"
    glow_col    = info.get("glowColor", "#f5c542")
    primary_col = info.get("primaryColor", "#f5c542")
    accent_col  = info.get("accentColor", "#ff9800")
    type_color  = TYPE_COLORS.get(info.get("type","Normal"), "#a0aec0")

    col_stage, col_info = st.columns([1, 1], gap="large")

    with col_stage:
        section_header("CSS-VORSCHAU", "👁️")
        st.markdown(
            '<div style="font-size:11px;color:rgba(239,239,239,.35);margin-bottom:8px">'
            'Interaktive Vorschau — das echte Video wird von Runway Gen 4.5 erstellt</div>',
            unsafe_allow_html=True,
        )
        if st.session_state.image_bytes:
            html_content = build_preview_html(
                image_bytes    = st.session_state.image_bytes,
                mime           = st.session_state.mime_type,
                card_info      = info,
                glow_intensity = st.session_state.glow_intensity,
                holo_enabled   = st.session_state.holo_enabled,
            )
            components.html(html_content, height=460, scrolling=False)

        st.markdown("<div style='margin-top:0.8rem'></div>", unsafe_allow_html=True)
        b1, b2 = st.columns(2)
        with b1:
            if st.button("🔄 Vorschau-Replay", use_container_width=True):
                st.rerun()
        with b2:
            swap = "🎥 Zu Zoom" if mode == "breakout" else "💥 Zu Breakout"
            if st.button(swap, use_container_width=True):
                st.session_state.anim_mode = "zoom" if mode == "breakout" else "breakout"
                st.rerun()

    with col_info:
        section_header("ERKANNTE KARTE", "🃏")

        st.markdown(
            f"""<div style="margin-bottom:14px">
            <div style="font-family:'Bebas Neue',sans-serif;font-size:46px;line-height:1;
              background:linear-gradient(135deg,{primary_col},{accent_col});
              -webkit-background-clip:text;-webkit-text-fill-color:transparent">
              {info.get('name','Pokémon')}</div>
            <div style="font-size:11px;color:rgba(239,239,239,.35);
              font-family:'Space Mono',monospace;margin-top:2px">
              {info.get('nameOriginal','')}</div>
            </div>""",
            unsafe_allow_html=True,
        )

        if info.get("flavorText"):
            st.markdown(
                f"""<div style="border-left:2px solid {glow_col}60;
                  padding:10px 14px;margin-bottom:14px;font-style:italic;
                  font-size:13px;color:rgba(239,239,239,.55);line-height:1.55">
                  "{info['flavorText']}"</div>""",
                unsafe_allow_html=True,
            )

        if info.get("artworkDescription"):
            st.markdown(
                f"""<div style="background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.07);
                  border-radius:10px;padding:12px 14px;margin-bottom:14px;
                  font-size:13px;color:rgba(239,239,239,.65);line-height:1.55">
                  🎨 {info['artworkDescription']}</div>""",
                unsafe_allow_html=True,
            )

        hp_val2 = str(info.get("hp")) if info.get("hp") else "—"
        ex_c = "#ffd700" if info.get("isEx") else "#666"
        ho_c = "#ffd700" if info.get("isHolo") else "#666"
        st.markdown(
            '<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:18px">' +
            stat_badge("Typ", info.get("type","—"), type_color) +
            stat_badge("HP", hp_val2, "#fc8181") +
            stat_badge("Seltenheit", info.get("rarity","—"), "#f5c542") +
            stat_badge("ex/EX", "✨ Ja" if info.get("isEx") else "Nein", ex_c) +
            stat_badge("Holo", "✨ Ja" if info.get("isHolo") else "Nein", ho_c) +
            stat_badge("Pokémon", str(info.get("numPokemon","—"))) +
            '</div>',
            unsafe_allow_html=True,
        )

        gold_divider()

        # ── VIDEO GENERATION SECTION ──────────────────────────
        section_header("KI-VIDEO GENERIEREN", "🎬")

        from src.video_gen import build_prompt

        # User hints input
        st.markdown(
            '''<div style="font-size:11px;color:rgba(239,239,239,.5);margin-bottom:6px;
              font-family:'Space Mono',monospace;letter-spacing:.5px">
              EIGENE HINWEISE (optional) — z.B. "dark forest background, raining, dramatic"
            </div>''',
            unsafe_allow_html=True,
        )
        user_hints = st.text_area(
            "Hinweise",
            value=st.session_state.get("user_hints", ""),
            placeholder="z.B.: slow motion, dark dramatic lighting, heavy rain, close-up on face...",
            height=80,
            label_visibility="collapsed",
            key="hints_input",
        )
        st.session_state.user_hints = user_hints

        # Prompt preview
        preview_prompt = build_prompt(info, mode, user_hints)
        with st.expander("📝 Generierten Runway-Prompt ansehen"):
            st.markdown(
                f'<div style="font-size:11px;color:rgba(239,239,239,.55);'
                f'line-height:1.65;font-style:italic;font-family:monospace;'
                f'background:rgba(0,0,0,.3);padding:10px;border-radius:8px">'
                f'{preview_prompt}</div>',
                unsafe_allow_html=True,
            )

        st.markdown(
            """<div style="background:rgba(245,197,66,.05);border:1px solid rgba(245,197,66,.18);
              border-left:3px solid #f5c542;border-radius:10px;padding:12px 14px;margin:10px 0 14px">
              <div style="font-size:12px;color:rgba(239,239,239,.75);line-height:1.9">
                🎬 <b style="color:#f5c542">Runway Gen 4 Turbo</b> — Hochkant 720×1280<br>
                ⏱️ ~60–120 Sek. &nbsp;·&nbsp; 📥 MP4 5 Sek.
              </div>
            </div>""",
            unsafe_allow_html=True,
        )

        if st.button("🚀 Runway Video generieren", type="primary", use_container_width=True):
            st.session_state.phase = "generating"
            st.rerun()

# ══════════════════════════════════════════════════════════════
# PHASE 4 — GENERATING (Runway API call)
# ══════════════════════════════════════════════════════════════
elif st.session_state.phase == "generating":
    info = st.session_state.card_info or {}
    mode = st.session_state.anim_mode or "zoom"
    primary_col = info.get("primaryColor", "#f5c542")
    glow_col    = info.get("glowColor", "#f5c542")

    col_l, col_c, col_r = st.columns([1, 1.5, 1])
    with col_c:
        st.markdown(
            f"""<div style="text-align:center;margin-bottom:1.5rem">
            <div style="font-size:52px;margin-bottom:10px">🎬</div>
            <div style="font-family:'Bebas Neue',sans-serif;font-size:36px;
              letter-spacing:3px;color:#f5c542;margin-bottom:6px">RUNWAY GEN 4.5</div>
            <p style="color:rgba(239,239,239,.45);font-size:13px">
              KI generiert dein Pokémon-Video…
            </p></div>""",
            unsafe_allow_html=True,
        )

        if st.session_state.image_bytes:
            c1, c2, c3 = st.columns([1,1,1])
            with c2:
                st.image(BytesIO(st.session_state.image_bytes), use_container_width=True)

        st.markdown("<div style='margin-top:1.2rem'></div>", unsafe_allow_html=True)
        pbar = st.progress(0)
        ptxt = st.empty()

        # Run generation
        from src.video_gen import generate_video

        gen_error = None
        video_bytes = None

        def progress_cb(msg: str, pct: int):
            pbar.progress(pct)
            ptxt.markdown(
                f'<p style="text-align:center;font-size:12px;'
                f'font-family:\'Space Mono\',monospace;color:#f5c542">{msg}</p>',
                unsafe_allow_html=True,
            )

        try:
            video_bytes = generate_video(
                image_bytes  = st.session_state.image_bytes,
                mime_type    = st.session_state.mime_type,
                card_info    = info,
                mode         = mode,
                user_hints   = st.session_state.get("user_hints", ""),
                duration     = 5,
                progress_cb  = progress_cb,
            )
        except Exception as e:
            gen_error = str(e)

        if gen_error:
            st.session_state.gen_error  = gen_error
            st.session_state.video_bytes = None
        else:
            st.session_state.video_bytes = video_bytes
            st.session_state.gen_error   = None

        st.session_state.phase = "done"
        st.rerun()

# ══════════════════════════════════════════════════════════════
# PHASE 5 — DONE (Download)
# ══════════════════════════════════════════════════════════════
elif st.session_state.phase == "done":
    info        = st.session_state.card_info or {}
    mode        = st.session_state.anim_mode or "zoom"
    primary_col = info.get("primaryColor", "#f5c542")
    accent_col  = info.get("accentColor", "#ff9800")
    glow_col    = info.get("glowColor", "#f5c542")
    name        = info.get("name", "Pokemon")

    # ── Error state ───────────────────────────────────────────
    if st.session_state.gen_error:
        col_l, col_c, col_r = st.columns([1, 2, 1])
        with col_c:
            st.markdown(
                """<div style="text-align:center;margin-bottom:1rem">
                <div style="font-size:48px;margin-bottom:10px">⚠️</div>
                <div style="font-family:'Bebas Neue',sans-serif;font-size:30px;
                  color:#fc8181;letter-spacing:2px">GENERATION FEHLGESCHLAGEN</div>
                </div>""",
                unsafe_allow_html=True,
            )
            st.error(st.session_state.gen_error)
            st.markdown("<div style='margin-top:1rem'></div>", unsafe_allow_html=True)

            # Targeted help per error type
            e_low = st.session_state.gen_error.lower()
            if any(x in e_low for x in ["unbalanced", "parsing", "toml", "runwayml_api_secret", "not set", "nicht gesetzt"]):
                st.markdown(
                    '''<div style="background:rgba(245,197,66,.07);border:1px solid rgba(245,197,66,.3);
                      border-left:3px solid #f5c542;border-radius:10px;padding:16px;margin:10px 0">
                      <div style="font-weight:700;color:#f5c542;margin-bottom:8px">
                        🔑 secrets.toml richtig befuellen
                      </div>
                      <div style="font-size:12px;color:rgba(239,239,239,.8);line-height:2">
                        Datei <code>.streamlit/secrets.toml</code> — genau so, ohne Kommentare in der Zeile:
                      </div>
                      <pre style="background:rgba(0,0,0,.5);border-radius:8px;padding:10px;
                        font-size:12px;color:#f5c542;margin:8px 0">ANTHROPIC_API_KEY = "sk-ant-..."
RUNWAYML_API_SECRET = "key_..."</pre>
                      <div style="font-size:11px;color:rgba(239,239,239,.5)">
                        Kein # Kommentar nach dem Wert. Kein Sonderzeichen im Key.<br>
                        Key holen: dev.runwayml.com - Settings - API Keys
                      </div>
                    </div>''',
                    unsafe_allow_html=True,
                )
            elif any(x in e_low for x in ["install", "import", "module"]):
                st.markdown(
                    '<pre style="background:rgba(0,0,0,.4);border-radius:8px;padding:10px;'
                    'font-size:12px;color:#f5c542;margin:8px 0">pip install runwayml</pre>',
                    unsafe_allow_html=True,
                )

            b1, b2 = st.columns(2)
            with b1:
                if st.button("🔄 Erneut versuchen", type="primary", use_container_width=True):
                    st.session_state.phase = "generating"
                    st.rerun()
            with b2:
                if st.button("◀ Zurück zur Vorschau", use_container_width=True):
                    st.session_state.phase = "ready"
                    st.rerun()
        st.stop()

    # ── Success state ─────────────────────────────────────────
    col_l, col_dl, col_r = st.columns([1, 2, 1])

    with col_dl:
        section_header("VIDEO FERTIG", "🎬")

        st.markdown(
            f"""<div style="text-align:center;margin:1rem 0 1.5rem">
            <div style="font-size:56px;margin-bottom:8px">✅</div>
            <div style="font-family:'Bebas Neue',sans-serif;font-size:42px;line-height:1;
              background:linear-gradient(135deg,{primary_col},{accent_col});
              -webkit-background-clip:text;-webkit-text-fill-color:transparent;
              margin-bottom:6px">{name}</div>
            <div style="font-size:13px;color:rgba(239,239,239,.5)">
              Runway Gen 4.5 · 5 Sekunden · MP4 · 720×1280
            </div></div>""",
            unsafe_allow_html=True,
        )

        # ── DOWNLOAD BUTTON ───────────────────────────────────
        safe_name = name.lower().replace(" ", "_").replace("/", "_")
        filename  = f"pokemon_{safe_name}_{mode}.mp4"

        st.markdown(
            f"""<div style="background:linear-gradient(135deg,rgba(245,197,66,.08),rgba(255,152,0,.05));
              border:1.5px solid rgba(245,197,66,.35);border-radius:16px;
              padding:24px;text-align:center;margin-bottom:20px">
              <div style="font-size:36px;margin-bottom:8px">⬇️</div>
              <div style="font-family:'Bebas Neue',sans-serif;font-size:22px;
                color:#f5c542;letter-spacing:2px;margin-bottom:4px">VIDEO HERUNTERLADEN</div>
              <div style="font-size:12px;color:rgba(239,239,239,.45)">
                {filename} · {len(st.session_state.video_bytes)/1024/1024:.1f} MB
              </div>
            </div>""",
            unsafe_allow_html=True,
        )

        st.download_button(
            label       = "⬇️ MP4 herunterladen",
            data        = st.session_state.video_bytes,
            file_name   = filename,
            mime        = "video/mp4",
            use_container_width = True,
            type        = "primary",
        )

        st.markdown("<div style='margin-top:1rem'></div>", unsafe_allow_html=True)

        gold_divider()

        # Generation details
        section_header("DETAILS", "📋")
        from src.video_gen import build_prompt
        used_prompt = build_prompt(info, mode, st.session_state.get("user_hints", ""))
        with st.expander("📝 Verwendeter Runway-Prompt"):
            st.markdown(
                f'<div style="font-size:12px;color:rgba(239,239,239,.6);'
                f'line-height:1.6;font-style:italic">{used_prompt}</div>',
                unsafe_allow_html=True,
            )

        # Info box
        info_box(
            "🎬 <b style='color:#f5c542'>Runway Gen 4.5</b> — Cinematischer Zoom / Breakout-Effekt, "
            "Pokémon-Bewegung mit typspezifischen Partikeleffekten, holografischer Schimmer.",
        )

        st.markdown("<div style='margin-top:1rem'></div>", unsafe_allow_html=True)

        b1, b2 = st.columns(2)
        with b1:
            if st.button("🔄 Neues Video", use_container_width=True):
                st.session_state.phase = "generating"
                st.session_state.video_bytes = None
                st.rerun()
        with b2:
            if st.button("📁 Neue Karte", use_container_width=True):
                for k in list(st.session_state.keys()):
                    del st.session_state[k]
                _init()
                st.rerun()

# ── Footer ──────────────────────────────────────────────────
st.markdown("<div style='margin-top:2rem'></div>", unsafe_allow_html=True)
st.markdown(
    """<hr style="border:none;height:1px;background:linear-gradient(90deg,transparent,rgba(245,197,66,.2),transparent)">
    <div style="display:flex;justify-content:space-between;align-items:center;
      padding:0.6rem 0;font-size:10px;color:rgba(239,239,239,.25);font-family:'Space Mono',monospace">
      <span>⚡ POKÉCARD ANIMATOR · Claude Vision · Runway Gen 4.5</span>
      <span>Originalbild: <span style="color:#48bb78">✓ Unverändert</span></span>
    </div>""",
    unsafe_allow_html=True,
)
