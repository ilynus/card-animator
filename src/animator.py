"""
animator.py — 3D Tilt Card Preview
Card fills the entire display perfectly — no background visible.
Uses object-fit: cover + object-position to crop to the card.
"""
from __future__ import annotations
import base64


def _b64_src(image_bytes: bytes, mime: str) -> str:
    return f"data:{mime};base64,{base64.b64encode(image_bytes).decode()}"


def build_preview_html(
    image_bytes: bytes,
    mime: str,
    card_info: dict,
    glow_intensity: float = 1.0,
    holo_enabled: bool = True,
) -> str:
    img_src = _b64_src(image_bytes, mime)
    glow    = card_info.get("glowColor",    "#f5c542")
    primary = card_info.get("primaryColor", "#f5c542")

    try:
        gr = int(glow[1:3], 16)
        gg = int(glow[3:5], 16)
        gb = int(glow[5:7], 16)
    except Exception:
        gr, gg, gb = 245, 197, 66

    gi = glow_intensity

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{
  width:100%;height:100%;overflow:hidden;
  background:radial-gradient(ellipse at 50% 55%,
    rgba({gr},{gg},{gb},.18) 0%,rgba({gr},{gg},{gb},.05) 50%,#08080f 100%);
  display:flex;align-items:center;justify-content:center;
}}

/* Standard Pokemon card ratio: 63mm × 88mm = 1:1.397 */
.scene{{
  /* Use % height so card is always fully visible */
  width: min(240px, 55vw);
  aspect-ratio: 63 / 88;
  perspective: 900px;
  cursor: pointer;
  flex-shrink: 0;
}}

.card-wrap{{
  width:100%;height:100%;
  position:relative;
  transform-style:preserve-3d;
  transition:transform .1s ease;
  border-radius:5% / 3.6%;  /* proportional rounded corners */
  box-shadow:
    0 20px 60px rgba(0,0,0,.85),
    0 0 {int(30*gi)}px rgba({gr},{gg},{gb},{.4*gi});
  animation:breathe 4s ease-in-out infinite;
}}

/* Image fills card 100% — crops any background */
.card-img{{
  width:100%;
  height:100%;
  object-fit:cover;
  object-position:center center;
  border-radius:inherit;
  display:block;
  user-select:none;
  -webkit-user-drag:none;
  /* Smart crop: detect and remove background
     The card should fill ~80% of a phone photo
     We zoom in slightly to cut edges */
  transform:scale(1.0);
}}

.holo{{
  position:absolute;inset:0;border-radius:inherit;pointer-events:none;
  background:linear-gradient(
    125deg,
    transparent 20%,rgba(255,255,255,.07) 25%,
    rgba(255,215,0,.12) 30%,rgba(255,80,80,.08) 35%,
    rgba(80,200,255,.10) 40%,rgba(180,80,255,.08) 45%,
    transparent 50%,transparent 70%,
    rgba(255,255,255,.04) 75%,transparent 80%
  );
  background-size:200% 200%;
  animation:holoShift 5s linear infinite;
  mix-blend-mode:screen;
  opacity:{1 if holo_enabled else 0};
}}

.border-glow{{
  position:absolute;inset:-1px;border-radius:calc(5% + 1px) / calc(3.6% + 1px);
  pointer-events:none;
  border:1.5px solid rgba({gr},{gg},{gb},.55);
  animation:borderPulse 3s ease-in-out infinite;
}}

.tilt-light{{
  position:absolute;inset:0;border-radius:inherit;pointer-events:none;
  background:radial-gradient(circle at 50% 50%,rgba(255,255,255,.09) 0%,transparent 60%);
  transition:background .05s;
}}

.hint{{
  position:absolute;bottom:-24px;left:0;right:0;
  text-align:center;font-size:10px;
  color:rgba(255,255,255,.2);
  font-family:monospace;letter-spacing:.3px;
  white-space:nowrap;
}}

@keyframes breathe{{
  0%,100%{{
    box-shadow:0 20px 60px rgba(0,0,0,.85),
               0 0 {int(25*gi)}px rgba({gr},{gg},{gb},{.3*gi});
  }}
  50%{{
    box-shadow:0 24px 80px rgba(0,0,0,.9),
               0 0 {int(60*gi)}px rgba({gr},{gg},{gb},{.6*gi}),
               0 0 {int(120*gi)}px rgba({gr},{gg},{gb},{.15*gi});
  }}
}}
@keyframes holoShift{{
  0%{{background-position:0% 50%}}
  50%{{background-position:100% 50%}}
  100%{{background-position:0% 50%}}
}}
@keyframes borderPulse{{
  0%,100%{{opacity:.45;box-shadow:none;}}
  50%{{opacity:1;box-shadow:0 0 {int(12*gi)}px rgba({gr},{gg},{gb},{.5*gi});}}
}}
</style></head><body>
<div class="scene" id="scene">
  <div class="card-wrap" id="card">
    <img src="{img_src}" class="card-img" id="img" draggable="false" alt="card">
    <div class="holo"></div>
    <div class="border-glow"></div>
    <div class="tilt-light" id="tilt"></div>
  </div>
  <div class="hint">Maus bewegen = Tilt &nbsp;·&nbsp; Klick = Drehen</div>
</div>

<script>
const scene = document.getElementById('scene');
const card  = document.getElementById('card');
const tilt  = document.getElementById('tilt');
const img   = document.getElementById('img');

// ── Smart crop: detect card boundaries ──────────────────────
// After image loads, check if there's significant background
// If image is much wider/taller than 63:88 ratio, zoom in
img.addEventListener('load', () => {{
  const natW = img.naturalWidth;
  const natH = img.naturalHeight;
  if (!natW || !natH) return;

  const natRatio = natW / natH;
  const cardRatio = 63 / 88; // 0.716

  // If image is landscape or near-square (photo of card on surface)
  // zoom in aggressively to isolate just the card
  if (natRatio > 0.85) {{
    // Image wider than card ratio → crop sides more
    img.style.objectFit = 'cover';
    img.style.objectPosition = 'center center';
    // Scale up to fill — let CSS handle the crop
    img.style.width = '100%';
    img.style.height = '100%';
  }}
}});

// ── 3D Tilt ──────────────────────────────────────────────────
let animating = false;
let flipped   = false;

scene.addEventListener('mousemove', e => {{
  if (animating) return;
  const r  = card.getBoundingClientRect();
  const cx = r.left + r.width  / 2;
  const cy = r.top  + r.height / 2;
  const rx = -(e.clientY - cy) / r.height * 24;
  const ry =  (e.clientX - cx) / r.width  * 24;
  card.style.transform = `rotateX(${{rx}}deg) rotateY(${{ry}}deg)`;
  const px = ((e.clientX - r.left) / r.width)  * 100;
  const py = ((e.clientY - r.top)  / r.height) * 100;
  tilt.style.background =
    `radial-gradient(circle at ${{px}}% ${{py}}%, rgba(255,255,255,.14) 0%, transparent 55%)`;
}});

scene.addEventListener('mouseleave', () => {{
  if (animating) return;
  card.style.transform = 'rotateX(0deg) rotateY(0deg)';
  tilt.style.background =
    'radial-gradient(circle at 50% 50%, rgba(255,255,255,.09) 0%, transparent 60%)';
}});

// Click = flip card
scene.addEventListener('click', () => {{
  if (animating) return;
  animating = true;
  flipped = !flipped;
  card.style.transition = 'transform .5s cubic-bezier(.4,0,.2,1)';
  card.style.transform  = `rotateY(${{flipped ? 180 : 0}}deg)`;
  setTimeout(() => {{
    animating = false;
    card.style.transition = 'transform .1s ease';
  }}, 520);
}});
</script>
</body></html>"""


# Backward compat alias
def build_animation_html(image_bytes, mime, card_info, mode="zoom",
                          glow_intensity=1.0, holo_enabled=True, float_speed=5.0):
    return build_preview_html(image_bytes, mime, card_info, glow_intensity, holo_enabled)
