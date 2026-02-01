import json
import os

# Define path to resources
RESOURCE_DIR = os.path.join(os.path.dirname(__file__), "resources")
THEME_FILE = os.path.join(RESOURCE_DIR, "themes.json")
CSS_FILE = os.path.join(RESOURCE_DIR, "style.css")
JS_FILE = os.path.join(RESOURCE_DIR, "script.js")

# Load Configuration on module import
try:
    with open(THEME_FILE, "r", encoding="utf-8") as f:
        config = json.load(f)
        THEMES = config.get("THEMES", {})
        FONTS = config.get("FONTS", {})
        TRANSITIONS = config.get("TRANSITIONS", {})
except (FileNotFoundError, json.JSONDecodeError):
    # Fallback if files missing
    print("Warning: themes.json not found. Using defaults.")
    THEMES = {"Rose (Default)": {"primary": "#fff0f5", "accent": "#e11d48", "glass": "rgba(255,255,255,0.8)", "bg_grad": "white", "anim_grad": "pink", "text_col": "#333", "btn_text": "white", "frame_bg": "white"}}
    FONTS = {"Modern Sans": "sans-serif"}
    TRANSITIONS = {"Classic Fade": ""}

def get_css(theme_name, font_name, transition_name):
    try:
        with open(CSS_FILE, "r", encoding="utf-8") as f:
            template = f.read()
    except FileNotFoundError:
        return "<style>body{background:red; color:white}</style>" # Error indicator

    t = THEMES.get(theme_name, list(THEMES.values())[0])
    font_family = FONTS.get(font_name, list(FONTS.values())[0])
    transition_css = TRANSITIONS.get(transition_name, list(TRANSITIONS.values())[0])

    # Replace placeholders
    css = template.replace("{{PRIMARY}}", t['primary']) \
                  .replace("{{ACCENT}}", t['accent']) \
                  .replace("{{GLASS}}", t['glass']) \
                  .replace("{{TEXT_COL}}", t['text_col']) \
                  .replace("{{BTN_TEXT}}", t['btn_text']) \
                  .replace("{{FRAME_BG}}", t['frame_bg']) \
                  .replace("{{BG_GRAD}}", t['bg_grad']) \
                  .replace("{{ANIM_GRAD}}", t['anim_grad']) \
                  .replace("{{FONT_FAMILY}}", font_family) \
                  .replace("{{TRANSITION_CSS}}", transition_css)
    
    return f"<style>{css}</style>"

def get_js(encrypted_blob, total_pages, audio_b64, effect_type):
    try:
        with open(JS_FILE, "r", encoding="utf-8") as f:
            template = f.read()
    except FileNotFoundError:
        return "<script>alert('Error loading script.js');</script>"

    # Effect logic
    effect_call = ""
    if effect_type != "None":
        effect_call = f"createParticles('{effect_type.lower()}');"

    js = template.replace("{{ENCRYPTED_BLOB}}", encrypted_blob) \
                 .replace("{{TOTAL_PAGES}}", str(total_pages)) \
                 .replace("{{AUDIO_SRC}}", audio_b64 if audio_b64 else "") \
                 .replace("{{EFFECTS_JS}}", effect_call)

    return f"<script>{js}</script>"