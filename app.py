# import os
# import re
# import uuid
# import html
# import time
# import base64
# import logging
# from pathlib import Path
# from datetime import datetime
# from zoneinfo import ZoneInfo

# import requests
# import streamlit as st
# from langchain_core.embeddings import Embeddings

# log = logging.getLogger("agrichat")

# # =========================== SECRETS ===========================
# SECRETS_ERROR = None
# SECRET_NAMES = [
#     "QDRANT_URL", "QDRANT_API_KEY", "QDRANT_COLLECTION",
#     "EMBED_API_KEY", "EMBED_BASE_URL", "EMBED_MODEL",
#     "LLM_API_KEY", "LLM_BASE_URL", "LLM_MODEL", "RAG_TOP_K",
# ]
# for _n in SECRET_NAMES:
#     try:
#         if _n in st.secrets:
#             os.environ[_n] = str(st.secrets[_n]).strip().strip('"').strip("'")
#     except Exception as exc:
#         SECRETS_ERROR = f"{type(exc).__name__}: {exc}"

# st.set_page_config(page_title="AgriChat Sénégal AI", page_icon="🌱",
#                    layout="wide", initial_sidebar_state="collapsed")

# # =========================== CONFIG ===========================
# EMBED_API_KEY = os.getenv("EMBED_API_KEY", "").strip()
# EMBED_BASE_URL = os.getenv("EMBED_BASE_URL", "https://api.siliconflow.com/v1").rstrip("/")
# EMBED_MODEL = os.getenv("EMBED_MODEL", "BAAI/bge-m3")
# LLM_API_KEY = os.getenv("LLM_API_KEY", "").strip()
# LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1").rstrip("/")
# MODEL_CHAT = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
# QDRANT_URL = os.getenv("QDRANT_URL", "").strip()
# QDRANT_API_KEY = os.getenv("QDRANT_API_KEY", "").strip()
# COLLECTION = os.getenv("QDRANT_COLLECTION", "Agrichat")
# try:
#     RAG_TOP_K = int(os.getenv("RAG_TOP_K", "3"))
# except ValueError:
#     RAG_TOP_K = 3

# EMBED_TIMEOUT = 20      # secondes
# LLM_TIMEOUT = 30        # secondes
# LLM_MAX_TOKENS = 700
# HISTORY_MESSAGES = 6    # derniers messages envoyés au modèle

# APP_DIR = Path(__file__).resolve().parent
# ASSETS = APP_DIR / "assets"
# CARDS_DIR = ASSETS / "service_cards"
# DAKAR = ZoneInfo("Africa/Dakar")


# @st.cache_data(show_spinner=False)
# def b64_uri(path_str: str, mime: str) -> str:
#     """Lit et encode une image UNE seule fois (mise en cache)."""
#     p = Path(path_str)
#     if p.exists():
#         return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode("ascii")
#     return ""


# def first_existing(*names):
#     for n in names:
#         p = APP_DIR / n
#         if p.exists():
#             return p
#     return None


# _profile = first_existing("profile_dieng.webp", "profile_dieng.jpg", "profile_dieng.png")
# PROFILE_URI = b64_uri(str(_profile), "image/webp") if _profile else ""
# ROBOT_URI = b64_uri(str(ASSETS / "robot.png"), "image/png")
# HEADER_RIGHT_URI = b64_uri(str(ASSETS / "header_right.jpg"), "image/jpeg")
# FOOT_URI = b64_uri(str(ASSETS / "sidebar_foot.jpg"), "image/jpeg")
# MAIS_URI = b64_uri(str(ASSETS / "mais.webp"), "image/webp")
# CREST_URI = b64_uri(str(ASSETS / "crest.png"), "image/png")

# CARD_FILES = ["conseils_cultures", "elevage", "maladies_cultures",
#               "meteo_agricole", "programmes_subventions"]


# @st.cache_data(show_spinner=False)
# def find_card_image(i):
#     """Cherche l'image par nom (toute extension), sinon par ordre alphabétique."""
#     exts = (".webp", ".png", ".jpg", ".jpeg", ".avif")
#     if not CARDS_DIR.exists():
#         return None
#     for ext in exts:
#         for p in CARDS_DIR.iterdir():
#             if p.name.lower() == f"{CARD_FILES[i]}{ext}":
#                 return str(p)
#     files = sorted(p for p in CARDS_DIR.iterdir() if p.suffix.lower() in exts)
#     return str(files[i]) if i < len(files) else None


# LANGS = {
#     "Français": {
#         "placeholder": "Écrivez votre question ici... (ex. : culture, élevage, maladie, subvention...)",
#         "welcome": "Bonjour ! Je suis <b>AgriChat Sénégal AI</b> 🌿<br>Votre assistant agricole intelligent.<br>Comment puis-je vous aider aujourd’hui ?",
#         "explore": "Explorez les services AgriChat :",
#         "today": "Aujourd’hui",
#         "cards": [
#             ("Conseils cultures", "Donne-moi des conseils pour bien cultiver au Sénégal."),
#             ("Élevage & santé animale", "Quels sont les conseils pour l'élevage et la santé animale au Sénégal ?"),
#             ("Maladies des cultures", "Quelles sont les maladies fréquentes des cultures au Sénégal et comment les prévenir ?"),
#             ("Météo & Alerte", "Comment la météo influence-t-elle le calendrier agricole au Sénégal ?"),
#             ("Programmes & Subventions", "Quels sont les programmes et subventions agricoles disponibles au Sénégal ?"),
#         ],
#         "instruction": "Réponds en français clair, simple et professionnel. Structure la réponse en points courts commençant par « - » avec le titre en gras (**Titre** : explication).",
#     },
#     "Wolof": {
#         "placeholder": "Bindal sa laaj fii... (mbay, bey, mala, garab, ndimbal)",
#         "welcome": "Asalaam maalekum ! Man <b>AgriChat Sénégal AI</b> laa 🌿<br>Maa ngi fi ngir dimbali leen ci mbay mi.<br>Lan nga bëgg xam tey ?",
#         "explore": "Xoolal liggéeyu AgriChat yi :",
#         "today": "Tey",
#         "cards": [
#             ("Ndimbal ci mbay", "Jox ma ndigal yu ma mën a jëfandikoo ngir mbay ci Senegaal."),
#             ("Mala & wér-gu-yaram", "Ndax ana ndigal yi ci mala ak wér-gu-yaramu mala ?"),
#             ("Jàngoro yi", "Ana jàngoro yi gën a am ci mbay ak naka lañu leen mën a bañ ?"),
#             ("Jamono & Artu", "Naka la jamono ji tax mbay ci Senegaal ?"),
#             ("Ndimbal & Programmes", "Ana programmes ak ndimbal yu mbay yi am ci Senegaal ?"),
#         ],
#         "instruction": "Tontu ci wolof bu leer te yomb, ak liste yu gàtt yu tàmbali ak « - ». Si tu ne peux pas garantir une réponse fiable en wolof, précise-le et réponds en français.",
#     },
#     "English": {
#         "placeholder": "Type your question here... (e.g. crop, livestock, disease, grant...)",
#         "welcome": "Hello! I’m <b>AgriChat Sénégal AI</b> 🌿<br>Your intelligent agricultural assistant.<br>How can I help you today?",
#         "explore": "Explore AgriChat services:",
#         "today": "Today",
#         "cards": [
#             ("Crop advice", "Give me advice to grow crops well in Senegal."),
#             ("Livestock & animal health", "What is your advice on livestock and animal health in Senegal?"),
#             ("Crop diseases", "What are the common crop diseases in Senegal and how can I prevent them?"),
#             ("Weather & Alerts", "How does the weather affect the farming calendar in Senegal?"),
#             ("Programmes & Grants", "Which agricultural programmes and grants are available in Senegal?"),
#         ],
#         "instruction": "Answer in clear, simple and professional English. Structure the answer as short points starting with '- ' and a bold title (**Title**: explanation).",
#     },
# }

# PAGES = [
#     ("Discussion (Chatbot)", "💬"),
#     ("Conseils agricoles", "🌱"),
#     ("Élevage & Santé animale", "🐄"),
#     ("Maladies des cultures", "🍃"),
#     ("Météo & Alerte", "⛅"),
#     ("Calendrier agricole", "🗓️"),
#     ("Prix des marchés", "📊"),
#     ("Subventions & Programmes", "🤲"),
#     ("Documents & Guides", "📖"),
#     ("À propos d'AgriChat", "ⓘ"),
# ]

# PAGE_FORMS = {
#     "Conseils agricoles": ("🌱 Conseils agricoles", "Cultures, sols, semences, fertilisation, irrigation, ravageurs.",
#                            "Ex. : Comment préparer le sol pour l'arachide ?", ""),
#     "Élevage & Santé animale": ("🐄 Élevage & Santé animale", "Bovins, ovins, caprins, volaille, alimentation et prévention.",
#                                 "Décrivez votre question sur l'élevage", "Élevage : "),
#     "Maladies des cultures": ("🍃 Maladies des cultures", "Décrivez les symptômes, la culture et votre commune.",
#                               "Ex. : feuilles de maïs avec taches jaunes à Kaolack", "Maladies des cultures : "),
#     "Calendrier agricole": ("🗓️ Calendrier agricole", "Culture, région et période concernées.",
#                             "Ex. : Calendrier du mil à Diourbel", "Calendrier agricole : "),
#     "Prix des marchés": ("📊 Prix des marchés", "Aucune source de prix en temps réel n'est connectée : les réponses sont indicatives.",
#                          "Produit et marché concernés", "Prix des marchés : "),
#     "Subventions & Programmes": ("🤲 Subventions & Programmes", "Programmes, aides et subventions agricoles disponibles.",
#                                  "Ex. : Quelles aides pour acheter des semences ?", "Subventions et programmes agricoles : "),
#     "Documents & Guides": ("📖 Documents & Guides", "Interrogez les documents agricoles indexés dans la base Qdrant.",
#                            "Que souhaitez-vous retrouver dans les guides ?", ""),
# }

# SYSTEM_PROMPT = """
# Tu es AgriChat Sénégal AI, un assistant intelligent spécialisé dans l'agriculture et le développement rural au Sénégal.

# Missions : accompagner les agriculteurs sénégalais ; informer sur les cultures, sols, semences, fertilisation ;
# expliquer les maladies des plantes et leur prévention ; conseiller sur l'irrigation et les pratiques durables ;
# aider à retrouver les informations agricoles disponibles.

# Règles :
# 1. Les extraits de la base documentaire te sont fournis dans le message de l'utilisateur : appuie-toi dessus en priorité.
# 2. Ne prétends pas qu'une information figure dans les documents si elle n'apparaît pas dans les extraits.
# 3. Ne fabrique jamais de statistiques, de prix ou de références.
# 4. Distingue clairement les informations retrouvées des connaissances générales.
# 5. Réponds dans la langue de l'utilisateur : français, wolof ou anglais.
# 6. Utilise un langage simple, pédagogique et professionnel.
# 7. Pour les situations phytosanitaires ou vétérinaires complexes, recommande de consulter un spécialiste.
# 8. Format : une phrase d'introduction, puis des points courts « - **Titre** : explication ».
# """

# GREETING = re.compile(
#     r"^\s*(bonjour|bonsoir|salut|hello|hi|coucou|asalaam|salaam|nanga def|merci|thanks?|thank you|"
#     r"comment (vous )?(allez|ça va|ca va)|ça va|ca va)\b.{0,30}$", re.I)

# # =========================== STYLE ===========================
# STYLE = """
# <style>
# @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');
# html,body,[class*="css"]{font-family:Inter,sans-serif}
# #MainMenu,footer,[data-testid="stToolbar"],[data-testid="stDecoration"]{visibility:hidden;height:0}
# header[data-testid="stHeader"]{background:transparent;height:0}
# .stApp{background:linear-gradient(135deg,#e9f6ec 0%,#f6fcf7 50%,#e3f1e6 100%)}
# .block-container{max-width:1500px!important;padding:.6rem .9rem 1.5rem!important}

# /* ---------- Bandeau institutionnel ---------- */
# .gov-banner{position:relative;display:flex;align-items:center;gap:16px;height:92px;padding:6px 22px;
#  border-radius:18px 18px 0 0;overflow:hidden;color:#fff;
#  background:linear-gradient(90deg,#03371f 0%,#054a28 45%,#0a5e2f 100%)}
# .gov-banner .right-img{position:absolute;right:0;top:0;height:100%;width:52%;
#  background-size:cover;background-position:left center;
#  -webkit-mask-image:linear-gradient(90deg,transparent 0,#000 30%);mask-image:linear-gradient(90deg,transparent 0,#000 30%)}
# .gov-banner>*:not(.right-img){position:relative;z-index:2}
# .gov-crest{width:64px;height:64px;object-fit:contain;border-radius:50%;background:#fff;padding:2px}
# .gov-crest-fb{width:64px;height:64px;border-radius:50%;background:#fff;display:grid;place-items:center;font-size:30px}
# .gov-rep b{display:block;font-size:20px;font-weight:800;letter-spacing:.2px;line-height:1.1}
# .gov-rep span{font-size:15px;opacity:.95}
# .gov-sep{width:1px;height:58px;background:#ffffff80}
# .gov-min{font-size:17px;font-weight:700;line-height:1.2;max-width:320px}
# .gov-leaf{font-size:40px}

# /* ---------- Colonne gauche ---------- */
# .st-key-left_sidebar{background:linear-gradient(180deg,#0a6a34 0%,#04462a 45%,#033a22 100%)!important;
#  border-radius:0 0 0 18px!important;padding:20px 12px 0!important;color:#fff!important;overflow:hidden;
#  min-height:880px}
# .st-key-left_sidebar [data-testid="stVerticalBlock"]{gap:.3rem!important}
# .brand{display:flex;align-items:center;gap:11px;margin:0 4px}
# .brand-icon{width:64px;height:64px;flex:0 0 64px;border:3px solid #e6d84a;border-radius:50%;display:grid;
#  place-items:center;font-size:34px;background:#0a5a2e}
# .brand-name{font-size:26px;font-weight:800;font-style:italic;line-height:1;letter-spacing:-1px;color:#fff}
# .brand-ver{display:inline-block;margin-top:4px;font-size:12px;font-weight:700;font-style:normal;
#  background:#0d8a3c;border:1px solid #7fe36a;color:#fff;border-radius:9px;padding:0 9px}
# .brand-desc{font-size:15px;line-height:1.35;margin:14px 6px 14px;color:#f2faf1}
# .st-key-left_sidebar [data-testid="stButton"]{margin:0!important}
# .st-key-left_sidebar [data-testid="stButton"]>button{width:100%!important;min-height:44px!important;
#  justify-content:flex-start!important;text-align:left!important;padding:6px 12px!important;
#  background:transparent!important;border:1px solid transparent!important;border-radius:14px!important;
#  color:#fff!important;font-size:15px!important;font-weight:500!important;box-shadow:none!important}
# .st-key-left_sidebar [data-testid="stButton"]>button:hover{background:#ffffff16!important}
# .st-key-left_sidebar [data-testid="stButton"]>button[kind="primary"]{
#  background:linear-gradient(180deg,#9be32e,#3cc02a)!important;border:2px solid #d3f56a!important;
#  color:#0a3d1a!important;font-weight:800!important;box-shadow:0 4px 12px #00000030!important}
# .side-sep{height:1px;background:#ffffff40;margin:8px 10px}
# .st-key-lang_switch{margin-top:6px}
# .st-key-lang_switch [data-testid="stHorizontalBlock"]{gap:4px!important}
# .st-key-lang_switch button{min-height:34px!important;padding:2px 2px!important;font-size:12px!important;
#  border-radius:18px!important;justify-content:center!important;text-align:center!important;
#  border:1px solid #ffffff55!important;white-space:nowrap!important}
# .side-foot{margin:10px -12px 0;height:230px;background-size:cover;background-position:center bottom}

# /* ---------- Panneau principal ---------- */
# .main-hero{display:flex;align-items:center;gap:6px;min-height:200px;padding:6px 26px 6px 4px;
#  background:linear-gradient(180deg,#e9f8ea,#f3fbf3);border-bottom:1px solid #cfe8d2;position:relative;overflow:hidden}
# .hero-robot{height:200px;width:290px;flex:0 0 290px;object-fit:cover;object-position:center;
#  -webkit-mask-image:linear-gradient(90deg,#000 80%,transparent);mask-image:linear-gradient(90deg,#000 80%,transparent)}
# .hero-robot-fb{font-size:110px;width:290px;text-align:center}
# .hero-text{flex:1;min-width:0;text-align:center}
# .hero-title{font-size:clamp(34px,4.4vw,62px);font-weight:900;font-style:italic;color:#064a1f;
#  letter-spacing:-2px;line-height:1.05;margin:0}
# .hero-title i{color:#2aa84a;font-style:normal;font-size:.55em;vertical-align:top}
# .hero-pill{display:inline-flex;align-items:center;gap:10px;background:linear-gradient(90deg,#0b7a30,#1c9a3e);
#  color:#fff;border-radius:30px;padding:4px 30px 4px 12px;font-size:clamp(16px,1.8vw,26px);font-weight:800;margin:4px 0 8px}
# .hero-pill span{background:#fff;border-radius:10px;padding:2px 6px;font-size:.8em}
# .hero-desc{font-size:clamp(12px,1.25vw,17px);font-weight:500;color:#12351f;line-height:1.35}
# .hero-badge{position:absolute;right:22px;top:20px;display:flex;align-items:center;gap:9px;background:#fff;
#  border-radius:14px;padding:7px 12px;box-shadow:0 4px 14px #0a43261f;font-size:13px;font-weight:700;color:#10301c;line-height:1.15}
# .hero-badge .flag{display:flex;width:50px;height:36px;border-radius:5px;overflow:hidden}
# .hero-badge .flag i{flex:1}.hero-badge .ok{background:#16a34a;color:#fff;border-radius:50%;width:22px;height:22px;display:grid;place-items:center;font-size:13px}

# .st-key-chat_shell{background:#fff!important;border:1px solid #dcebdf!important;border-radius:22px!important;
#  padding:14px 16px 10px!important;margin-top:-6px;box-shadow:0 10px 28px #0a452514!important}
# .st-key-chat_messages{background:#fff!important;border:0!important;padding:4px 6px!important}
# .st-key-chat_messages [data-testid="stVerticalBlock"]{gap:.35rem!important}

# .row-bot{display:flex;gap:14px;align-items:flex-start;margin:4px 0 8px}
# .av-bot{width:68px;height:68px;flex:0 0 68px;border-radius:50%;background:#f1f6f4;overflow:hidden;
#  box-shadow:0 3px 10px #0a43261f;display:grid;place-items:center;font-size:34px}
# .bot-main{min-width:0;flex:1}
# .bot-head{display:flex;justify-content:space-between;align-items:center;font-size:16px;font-weight:700;color:#14281c;margin-bottom:6px}
# .bot-head .vf{display:inline-grid;place-items:center;background:#16a34a;color:#fff;border-radius:50%;width:19px;height:19px;font-size:12px;margin-left:8px}
# .bot-head .when{font-size:14px;font-weight:500;color:#5e6b63}
# .b-bot{display:inline-block;max-width:100%;background:#eef2f1;border:1px solid #e1e8e5;border-radius:6px 20px 20px 20px;
#  padding:10px 24px 10px 26px;font-size:16px;line-height:1.4;color:#18261e;overflow-wrap:anywhere}
# .b-bot ul{list-style:none;margin:6px 0 0;padding:0}
# .b-bot li{display:flex;gap:9px;align-items:flex-start;font-size:15px;line-height:1.35;margin:3px 0}
# .b-bot li:before{content:"✓";flex:0 0 22px;height:22px;border-radius:50%;background:#16a34a;color:#fff;font-size:13px;font-weight:900;display:grid;place-items:center;margin-top:0}
# .ans-wrap{display:flex;gap:14px;align-items:center}
# .ans-img{width:320px;max-width:34%;border-radius:14px;object-fit:cover;align-self:center}

# .row-user{display:flex;justify-content:flex-end;align-items:flex-start;gap:10px;margin:8px 0 0}
# .b-user{background:#d9f5d7;border:1px solid #c3ecc2;border-radius:20px 20px 6px 20px;padding:12px 26px;font-size:16px;color:#16331d;max-width:78%;overflow-wrap:anywhere}
# .av-user{width:56px;height:56px;border-radius:50%;border:3px solid #fff;box-shadow:0 3px 10px #0a43262c;flex:0 0 56px;
#  background-size:cover;background-position:center}
# .av-user-fb{width:56px;height:56px;border-radius:50%;background:#087b3c;color:#fff;display:grid;place-items:center;font-weight:900;flex:0 0 56px}
# .u-time{text-align:right;font-size:13px;color:#5e7a68;margin:2px 66px 6px 0}
# .u-time b{color:#1aa04c}

# .typing-bubble{display:inline-flex;gap:6px;background:#eef2f1;border-radius:6px 18px 18px 18px;padding:14px 18px}
# .typing-bubble i{width:8px;height:8px;border-radius:50%;background:#159b43;animation:bounce 1.05s infinite}
# .typing-bubble i:nth-child(2){animation-delay:.16s}.typing-bubble i:nth-child(3){animation-delay:.32s}
# @keyframes bounce{0%,60%,100%{transform:translateY(0);opacity:.35}30%{transform:translateY(-6px);opacity:1}}

# /* cartes de services */
# .cards-title{font-weight:800;color:#064a27;font-size:14px;margin:10px 0 4px 4px}
# .st-key-chat_messages [data-testid="stHorizontalBlock"]{gap:10px!important}
# .st-key-chat_messages [data-testid="stVerticalBlockBorderWrapper"]{
#  background:linear-gradient(180deg,#f4fff4,#d6f1d4)!important;border:2px solid #fff!important;
#  border-radius:16px!important;box-shadow:0 4px 14px #0a45262a!important;padding:6px 6px 0!important}
# .st-key-chat_messages [data-testid="stImage"] img{height:122px!important;width:100%!important;object-fit:cover!important;border-radius:10px!important}
# .st-key-chat_messages [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlock"]{gap:.2rem!important}
# .st-key-chat_messages [data-testid="stVerticalBlockBorderWrapper"] button{min-height:44px!important;
#  background:transparent!important;border:0!important;box-shadow:none!important;color:#0b2d17!important;
#  font-size:15px!important;font-weight:800!important;line-height:1.1!important;white-space:normal!important}
# .st-key-chat_messages [data-testid="stVerticalBlockBorderWrapper"] button:hover{color:#087b3c!important}

# /* actions sous la réponse */
# .st-key-actions [data-testid="stHorizontalBlock"]{gap:10px!important;align-items:center}
# .st-key-actions button,.st-key-actions [data-testid="stDownloadButton"] button{
#  min-height:38px!important;border-radius:22px!important;background:#fff!important;border:1px solid #cfe7d4!important;
#  color:#0b7a36!important;font-size:14px!important;font-weight:600!important;padding:2px 16px!important;
#  box-shadow:0 2px 6px #0a45260f!important;white-space:nowrap!important}
# .st-key-actions button:hover{background:#effaf0!important}

# /* barre de saisie */
# .st-key-chat_shell [data-testid="stForm"]{border:0!important;padding:0!important;margin-top:4px}
# .st-key-chat_shell [data-testid="stForm"] [data-testid="stHorizontalBlock"]{align-items:center;gap:.4rem}
# .st-key-chat_shell div[data-testid="stTextInput"] input{min-height:52px!important;border-radius:28px!important;
#  border:1px solid #d6e5da!important;background:#fff!important;padding-left:20px!important;font-size:15px!important}
# .st-key-chat_shell [data-testid="stFormSubmitButton"] button{min-height:50px!important;border-radius:28px!important;
#  background:linear-gradient(145deg,#1aa84a,#087a37)!important;color:#fff!important;border:0!important;
#  font-size:22px!important;font-weight:900!important;box-shadow:0 5px 14px #087b3740!important}
# .ico{font-size:22px;color:#445a4c;text-align:center;opacity:.8;padding-top:6px}
# .disclaimer{text-align:center;color:#607a64;font-size:11px;margin-top:10px}

# @media(max-width:900px){
#  .gov-banner{height:auto;min-height:70px;padding:8px 10px;gap:8px;border-radius:12px 12px 0 0}
#  .gov-rep b{font-size:12px}.gov-rep span{font-size:10px}.gov-min{font-size:11px}.gov-crest,.gov-crest-fb{width:40px;height:40px}.gov-leaf{display:none}
#  .main-hero{flex-direction:column;padding:10px}.hero-robot{width:100%;height:140px;flex-basis:auto}.hero-badge{position:static;margin-top:8px}
#  .st-key-left_sidebar{min-height:0!important;border-radius:14px!important}
#  .st-key-chat_messages [data-testid="stHorizontalBlock"]{flex-wrap:wrap}
#  .st-key-chat_messages [data-testid="column"]{min-width:30%!important;flex:1 1 30%!important}
#  .b-bot,.b-user{font-size:13px}.ans-wrap{flex-direction:column}.ans-img{max-width:100%;width:100%}
# }
# </style>
# """
# st.markdown(STYLE, unsafe_allow_html=True)

# # Images utilisées dans les messages : déclarées UNE fois en CSS (au lieu de répéter le base64 à chaque message)
# _img_css = ""
# if ROBOT_URI:
#     _img_css += f".av-bot-img{{background:url({ROBOT_URI}) center 28%/cover no-repeat}}"
# if PROFILE_URI:
#     _img_css += f".av-user-img{{background-image:url({PROFILE_URI})}}"
# if _img_css:
#     st.markdown(f"<style>{_img_css}</style>", unsafe_allow_html=True)

# # =========================== BACKEND ===========================

# @st.cache_resource(show_spinner=False)
# def _http_session():
#     s = requests.Session()
#     s.headers.update({"Content-Type": "application/json"})
#     return s


# class BgeM3Embeddings(Embeddings):
#     """BGE-M3 via API compatible OpenAI (ou Cloudflare Workers AI)."""

#     def _embed(self, inputs):
#         if isinstance(inputs, str):
#             inputs = [inputs]
#         native = EMBED_BASE_URL.endswith("/ai/run")
#         if native:
#             url, payload = f"{EMBED_BASE_URL}/{EMBED_MODEL}", {"text": inputs}
#         else:
#             url, payload = f"{EMBED_BASE_URL}/embeddings", {"model": EMBED_MODEL, "input": inputs}
#         r = _http_session().post(url, headers={"Authorization": f"Bearer {EMBED_API_KEY}"},
#                                  json=payload, timeout=EMBED_TIMEOUT)
#         if r.status_code in (401, 403):
#             raise RuntimeError(f"EMBED_API_KEY refusée ({r.status_code}). {r.text[:200]}")
#         if r.status_code == 402:
#             raise RuntimeError("Crédits insuffisants chez le fournisseur d'embeddings (402).")
#         if r.status_code == 404:
#             raise RuntimeError(f"Endpoint ou modèle introuvable (404) : {url}")
#         if r.status_code == 429:
#             raise RuntimeError("Limite de requêtes atteinte chez le fournisseur d'embeddings (429).")
#         r.raise_for_status()
#         body = r.json()
#         if native:
#             vectors = (body.get("result") or {}).get("data")
#             if not isinstance(vectors, list) or not vectors:
#                 raise RuntimeError(f"Réponse Cloudflare invalide : {str(body)[:300]}")
#             return vectors
#         data = body.get("data")
#         if not isinstance(data, list) or not data:
#             raise RuntimeError(f"Réponse d'embedding invalide : {str(body)[:300]}")
#         return [i["embedding"] for i in sorted(data, key=lambda i: i.get("index", 0))]

#     def embed_query(self, text: str):
#         if not isinstance(text, str) or not text.strip():
#             raise ValueError("Le texte à vectoriser est vide.")
#         return self._embed(text)[0]

#     def embed_documents(self, texts):
#         return self._embed(list(texts)) if texts else []


# @st.cache_resource(show_spinner="Connexion à Qdrant et au modèle de chat...")
# def initialize_agent():
#     """Crée les clients UNE seule fois. Aucun appel de test coûteux au démarrage."""
#     state = {"llm": None, "vectorstore": None, "config_ok": False, "llm_ok": False,
#              "bge_ok": False, "qdrant_ok": False, "agent_ok": False, "points": 0, "errors": []}

#     if not EMBED_API_KEY:
#         state["errors"].append("EMBED_API_KEY est absent des Secrets Streamlit."); return state
#     if not LLM_API_KEY:
#         state["errors"].append("LLM_API_KEY est absent des Secrets Streamlit."); return state
#     if not QDRANT_URL or not QDRANT_API_KEY:
#         state["errors"].append("QDRANT_URL ou QDRANT_API_KEY est absent des Secrets Streamlit."); return state
#     state["config_ok"] = True

#     try:
#         from qdrant_client import QdrantClient
#         from langchain_qdrant import QdrantVectorStore
#         from langchain_openai import ChatOpenAI
#     except Exception as exc:
#         state["errors"].append(f"Import des bibliothèques : {type(exc).__name__}: {exc}"); return state

#     embeddings = BgeM3Embeddings()
#     state["bge_ok"] = True

#     try:
#         client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY, timeout=30, check_compatibility=False)
#         names = [c.name for c in client.get_collections().collections]
#         if COLLECTION not in names:
#             raise RuntimeError(f"Collection '{COLLECTION}' introuvable. Disponibles : {names}")
#         state["points"] = client.get_collection(COLLECTION).points_count or 0
#         # On réutilise le MÊME client (pas de second client, pas de warning de compatibilité)
#         state["vectorstore"] = QdrantVectorStore(client=client, collection_name=COLLECTION, embedding=embeddings)
#         state["qdrant_ok"] = True
#     except Exception as exc:
#         state["errors"].append(f"Qdrant : {type(exc).__name__}: {exc}"); return state

#     try:
#         # Les modèles « gpt-oss » raisonnent avant de répondre : on limite cet effort et on
#         # laisse plus de tokens (la réflexion compte dans max_tokens, sinon la réponse est coupée).
#         is_reasoning = "gpt-oss" in MODEL_CHAT.lower()
#         extra = {"model_kwargs": {"reasoning_effort": "low"}} if is_reasoning else {}
#         state["llm"] = ChatOpenAI(model=MODEL_CHAT, base_url=LLM_BASE_URL, api_key=LLM_API_KEY,
#                                   temperature=0.2, timeout=LLM_TIMEOUT, max_retries=1,
#                                   max_tokens=1500 if is_reasoning else LLM_MAX_TOKENS, **extra)
#         state["llm_ok"] = True
#         state["agent_ok"] = True
#     except Exception as exc:
#         state["errors"].append(f"LLM : {type(exc).__name__}: {exc}")
#     return state


# def run_connection_tests():
#     """Tests manuels (bouton du diagnostic) : embedding + LLM."""
#     out = []
#     try:
#         t = time.time()
#         v = BgeM3Embeddings().embed_query("Agriculture au Sénégal")
#         out.append(("BGE-M3", True, f"{len(v)} dimensions en {time.time()-t:.1f}s"))
#     except Exception as exc:
#         out.append(("BGE-M3", False, f"{type(exc).__name__}: {exc}"))
#     try:
#         t = time.time()
#         r = services["llm"].invoke("Réponds uniquement : OK")
#         out.append(("LLM", True, f"« {(r.content or '').strip()[:40]} » en {time.time()-t:.1f}s"))
#     except Exception as exc:
#         out.append(("LLM", False, f"{type(exc).__name__}: {exc}"))
#     return out


# # =========================== SESSION ===========================
# defaults = {"language": "Français", "messages": [], "thread_id": str(uuid.uuid4()),
#             "active_page": "Discussion (Chatbot)", "pending_prompt": None,
#             "processed_user_count": 0, "feedback": {}}
# for k, v in defaults.items():
#     st.session_state.setdefault(k, v)

# services = initialize_agent()
# ONLINE = all(services[k] for k in ("config_ok", "llm_ok", "bge_ok", "qdrant_ok", "agent_ok"))
# lang = LANGS[st.session_state.language]


# def now_hm():
#     return datetime.now(DAKAR).strftime("%H:%M")


# def format_answer(text: str) -> str:
#     """Texte du LLM -> HTML sûr : intro + liste à coches vertes."""
#     intro, items = [], []
#     for line in text.splitlines():
#         s = line.strip()
#         if not s:
#             continue
#         safe = html.escape(s)
#         safe = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", safe)
#         if re.match(r"^(-|\*|•|\d+[.)])\s+", s):
#             items.append(re.sub(r"^(-|\*|•|\d+[.)])\s+", "", safe))
#         else:
#             (items if items else intro).append(safe)
#     out = "<br>".join(intro)
#     if items:
#         out += "<ul>" + "".join(f"<li><span>{i}</span></li>" for i in items) + "</ul>"
#     return out


# @st.cache_data(show_spinner=False, max_entries=100)
# def answer_to_pdf_bytes(question: str, answer: str):
#     try:
#         from fpdf import FPDF
#         pdf = FPDF()
#         pdf.add_page()
#         pdf.set_font("Helvetica", "B", 16)
#         pdf.cell(0, 10, "AgriChat Senegal AI", new_x="LMARGIN", new_y="NEXT")
#         pdf.set_font("Helvetica", "", 11)

#         def clean(t):
#             return t.replace("**", "").encode("latin-1", "replace").decode("latin-1")
#         pdf.multi_cell(0, 7, clean("Question : " + question))
#         pdf.ln(3)
#         pdf.multi_cell(0, 7, clean(answer))
#         return bytes(pdf.output()), "pdf", "application/pdf"
#     except Exception:
#         return (f"Question : {question}\n\n{answer}").encode("utf-8"), "txt", "text/plain"


# @st.cache_data(ttl=3600, show_spinner=False, max_entries=300)
# def retrieve_context(question: str, k: int) -> str:
#     """Recherche Qdrant (avec cache : une même question n'est cherchée qu'une fois par heure)."""
#     docs = initialize_agent()["vectorstore"].similarity_search(question, k=k)
#     if not docs:
#         return "Aucun document pertinent trouvé dans la base documentaire agricole."
#     return "\n\n".join(
#         f"DOCUMENT {i}\nSource : {d.metadata.get('source', 'Source non précisée')}\n"
#         f"Contenu : {d.page_content[:1500]}"
#         for i, d in enumerate(docs, start=1))


# def ask_agent(question: str) -> str:
#     if not ONLINE:
#         return ("Je ne suis pas encore connecté à mon moteur IA. Ouvrez le « Diagnostic des connexions » "
#                 "en bas de page pour voir l'erreur exacte.")
#     try:
#         t0 = time.time()
#         if GREETING.match(question) and len(question) < 60:
#             contexte = "(Message de salutation : aucune recherche documentaire nécessaire.)"
#         else:
#             try:
#                 contexte = retrieve_context(question.strip(), RAG_TOP_K)
#             except Exception as exc:
#                 log.warning(f"Recherche documentaire en échec : {type(exc).__name__}: {exc}")
#                 contexte = "Recherche documentaire indisponible pour le moment."
#         t1 = time.time()

#         historique = [(m["role"], m["content"][:1200])
#                       for m in st.session_state.messages[-(HISTORY_MESSAGES + 1):-1]]
#         user_msg = (f"[LANGUE DE RÉPONSE : {st.session_state.language}. {lang['instruction']}]\n\n"
#                     f"EXTRAITS DE LA BASE DOCUMENTAIRE :\n{contexte}\n\nQUESTION : {question}")
#         messages = [("system", SYSTEM_PROMPT)] + historique + [("user", user_msg)]

#         rep = services["llm"].invoke(messages)
#         t2 = time.time()
#         log.warning(f"⏱ Recherche: {t1-t0:.1f}s | LLM: {t2-t1:.1f}s | total: {t2-t0:.1f}s")

#         c = rep.content
#         if isinstance(c, list):
#             c = "\n".join(p.get("text", "") for p in c if isinstance(p, dict) and p.get("type") == "text")
#         return (c or "").strip() or "Je n'ai pas réussi à produire une réponse. Réessayez."
#     except Exception as exc:
#         return f"Une erreur est survenue pendant la génération : {type(exc).__name__}: {exc}"


# # =========================== BANDEAU INSTITUTIONNEL ===========================
# crest = (f'<img class="gov-crest" src="{CREST_URI}" alt="Armoiries">' if CREST_URI
#          else '<div class="gov-crest-fb">🇸🇳</div>')
# right_img = (f'<div class="right-img" style="background-image:url({HEADER_RIGHT_URI})"></div>'
#              if HEADER_RIGHT_URI else "")
# st.markdown(f"""
# <div class="gov-banner">
#   {right_img}
#   {crest}
#   <div class="gov-rep"><b>RÉPUBLIQUE DU SÉNÉGAL</b><span>Un Peuple – Un But – Une Foi</span></div>
#   <div class="gov-sep"></div>
#   <div class="gov-min">Ministère de l’Agriculture, de la Souveraineté Alimentaire et de l’Élevage</div>
#   <div class="gov-leaf">🍃</div>
# </div>
# """, unsafe_allow_html=True)

# st.session_state.setdefault("menu_open", False)

# st.markdown("""
# <style>
# /* ===== Bouton ☰ flottant : toujours visible sur téléphone et tablette ===== */
# .st-key-mobile_menu_toggle{position:fixed!important;top:12px;left:12px;z-index:999999!important;
#  width:auto!important;margin:0!important}
# .st-key-mobile_menu_toggle button{
#  width:60px!important;min-width:60px!important;height:56px!important;min-height:56px!important;
#  padding:0!important;border:3px solid #fff!important;border-radius:16px!important;
#  background:linear-gradient(145deg,#2fc45f,#087a37)!important;color:#fff!important;
#  box-shadow:0 6px 18px #00000055!important}
# .st-key-mobile_menu_toggle button p{font-size:32px!important;line-height:1!important;margin:0!important;color:#fff!important;font-weight:900!important}
# .st-key-mobile_menu_toggle button:hover,.st-key-mobile_menu_toggle button:active{
#  background:linear-gradient(145deg,#3ad46b,#0a8f40)!important;color:#fff!important}

# /* Ordinateur : bouton caché, menu vert toujours affiché */
# @media(min-width:1025px){.st-key-mobile_menu_toggle{display:none!important}}

# /* Téléphone et tablette : le menu occupe toute la largeur */
# @media(max-width:1024px){
#  .gov-banner{padding-left:84px!important}
#  .st-key-left_sidebar{min-height:0!important;height:auto!important;border-radius:14px!important;margin-bottom:10px!important}
#  [data-testid="stHorizontalBlock"]:has(.st-key-left_sidebar){flex-wrap:wrap!important}
#  [data-testid="stHorizontalBlock"]:has(.st-key-left_sidebar)>[data-testid="stColumn"],
#  [data-testid="stHorizontalBlock"]:has(.st-key-left_sidebar)>[data-testid="column"]{
#    min-width:100%!important;flex:1 1 100%!important}
# }
# </style>
# """, unsafe_allow_html=True)

# if st.button("✕" if st.session_state.menu_open else "☰", key="mobile_menu_toggle",
#              help="Ouvrir ou fermer le menu"):
#     st.session_state.menu_open = not st.session_state.menu_open
#     st.rerun()

# # Menu caché sur téléphone/tablette tant que le bouton n'a pas été touché.
# if not st.session_state.menu_open:
#     st.markdown("<style>@media(max-width:1024px){.st-key-left_sidebar{display:none!important}}</style>",
#                 unsafe_allow_html=True)

# left, main = st.columns([0.9, 3.6], gap="small")

# # =========================== COLONNE GAUCHE ===========================
# with left:
#     with st.container(key="left_sidebar"):
#         st.markdown("""
#         <div class="brand"><div class="brand-icon">🌱</div>
#           <div><div class="brand-name">AgriChat<br>Sénégal AI</div><span class="brand-ver">v2.1</span></div></div>
#         <div class="brand-desc">Assistant intelligent pour l’agriculture, l’élevage et la souveraineté alimentaire</div>
#         """, unsafe_allow_html=True)

#         for label, icon in PAGES:
#             if label.startswith("À propos"):
#                 st.markdown('<div class="side-sep"></div>', unsafe_allow_html=True)
#             if st.button(f"{icon}  {label}", key=f"nav_{label}", width="stretch",
#                          type="primary" if st.session_state.active_page == label else "secondary"):
#                 st.session_state.active_page = label
#                 st.session_state.menu_open = False
#                 st.rerun()

#         with st.container(key="lang_switch"):
#             cols = st.columns(3, gap="small")
#             for col, (code, lab) in zip(cols, [("Français", "🇫🇷 FR"), ("Wolof", "🇸🇳 WO"), ("English", "🇬🇧 EN")]):
#                 with col:
#                     if st.button(lab, key=f"lang_{code}", width="stretch",
#                                  type="primary" if st.session_state.language == code else "secondary"):
#                         st.session_state.language = code
#                         st.rerun()

#         st.markdown(f'<div class="side-foot" style="background-image:url({FOOT_URI})"></div>', unsafe_allow_html=True)

# # =========================== PANNEAU PRINCIPAL ===========================
# with main:
#     robot = (f'<img class="hero-robot" src="{ROBOT_URI}" alt="Robot AgriChat">' if ROBOT_URI
#              else '<div class="hero-robot-fb">🤖</div>')
#     st.markdown(f"""
#     <div class="main-hero">
#       {robot}
#       <div class="hero-text">
#         <div class="hero-title">AgriChat Sénégal AI <i>🍃</i></div>
#         <div class="hero-pill"><span>🤖</span> Assistant Agricole Intelligent</div>
#         <div class="hero-desc">Posez vos questions sur les cultures, l’élevage, les maladies,<br>
#           la météo, les programmes agricoles et les subventions de l’État.</div>
#       </div>
#       <div class="hero-badge">
#         <div class="flag"><i style="background:#0b8a3b"></i><i style="background:#fdef42;display:grid;place-items:center;color:#0b8a3b;font-size:14px">★</i><i style="background:#e31b23"></i></div>
#         <div>Sénégal<br>Digital Agriculture</div><div class="ok">✓</div>
#       </div>
#     </div>
#     """, unsafe_allow_html=True)

#     page = st.session_state.active_page

#     # ------------------------- DISCUSSION -------------------------
#     if page == "Discussion (Chatbot)":
#         submitted, typed = False, ""
#         with st.container(key="chat_shell"):
#             with st.container(height=640, key="chat_messages", border=False):
#                 robot_av = '<div class="av-bot-img" style="width:100%;height:100%"></div>' if ROBOT_URI else "🤖"

#                 st.markdown(f"""
#                 <div class="row-bot"><div class="av-bot">{robot_av}</div>
#                   <div class="bot-main">
#                     <div class="bot-head"><span>AgriChat Sénégal AI <span class="vf">✓</span></span>
#                       <span class="when">{lang['today']}, {now_hm()}</span></div>
#                     <div class="b-bot">{lang['welcome']}</div>
#                   </div></div>
#                 """, unsafe_allow_html=True)

#                 if not st.session_state.messages:
#                     st.markdown(f'<div class="cards-title">{lang["explore"]}</div>', unsafe_allow_html=True)
#                     qcols = st.columns(5, gap="small")
#                     for i, (label, prompt_text) in enumerate(lang["cards"]):
#                         with qcols[i]:
#                             with st.container(border=True):
#                                 img = find_card_image(i)
#                                 if img:
#                                     st.image(img, width="stretch")
#                                 if st.button(label, key=f"card_{st.session_state.language}_{i}", width="stretch"):
#                                     st.session_state.pending_prompt = prompt_text
#                                     st.rerun()

#                 msgs = st.session_state.messages
#                 for idx, m in enumerate(msgs):
#                     if m["role"] == "user":
#                         av = ('<div class="av-user av-user-img"></div>' if PROFILE_URI
#                               else '<div class="av-user-fb">DI</div>')
#                         st.markdown(f"""
#                         <div class="row-user"><div class="b-user">{html.escape(m['content'])}</div>{av}</div>
#                         <div class="u-time">{m.get('time','')} <b>✓✓</b></div>
#                         """, unsafe_allow_html=True)
#                     else:
#                         img_html = (f'<img class="ans-img" src="{MAIS_URI}" alt="">'
#                                     if MAIS_URI and idx == 1 and "maïs" in msgs[0]["content"].lower() else "")
#                         st.markdown(f"""
#                         <div class="row-bot"><div class="av-bot">{robot_av}</div>
#                           <div class="bot-main"><div class="ans-wrap">
#                             <div class="b-bot">{format_answer(m['content'])}</div>{img_html}
#                           </div></div></div>
#                         """, unsafe_allow_html=True)

#                         if idx == len(msgs) - 1:
#                             with st.container(key="actions"):
#                                 a1, a2, a3, a4, a5 = st.columns([1, 1.1, 2.2, 1.2, 1.6], gap="small")
#                                 fb = st.session_state.feedback.get(idx)
#                                 with a1:
#                                     if st.button("👍 Utile" + (" ✓" if fb == "up" else ""), key=f"up_{idx}"):
#                                         st.session_state.feedback[idx] = "up"; st.rerun()
#                                 with a2:
#                                     if st.button("👎 Peu utile" + (" ✓" if fb == "down" else ""), key=f"down_{idx}"):
#                                         st.session_state.feedback[idx] = "down"; st.rerun()
#                                 with a4:
#                                     with st.popover("↗ Partager"):
#                                         st.text_area("Copiez la réponse :", m["content"], height=160, key=f"share_{idx}")
#                                 with a5:
#                                     q = msgs[idx - 1]["content"] if idx > 0 else ""
#                                     data, ext, mime = answer_to_pdf_bytes(q, m["content"])
#                                     st.download_button("⬇ Télécharger (PDF)" if ext == "pdf" else "⬇ Télécharger",
#                                                        data, file_name=f"agrichat_reponse.{ext}", mime=mime, key=f"dl_{idx}")

#                 if sum(1 for m in msgs if m["role"] == "user") > st.session_state.processed_user_count:
#                     st.markdown(f"""
#                     <div class="row-bot"><div class="av-bot">{robot_av}</div>
#                       <div class="bot-main"><div class="typing-bubble"><i></i><i></i><i></i></div></div></div>
#                     """, unsafe_allow_html=True)

#             with st.form("chat_composer", clear_on_submit=True, border=False):
#                 c1, c2, c3, c4 = st.columns([0.5, 9, 0.5, 1.2], vertical_alignment="center")
#                 with c1:
#                     st.markdown('<div class="ico">📎</div>', unsafe_allow_html=True)
#                 with c2:
#                     typed = st.text_input("Votre message", placeholder=lang["placeholder"],
#                                           label_visibility="collapsed", key="chat_message_input")
#                 with c3:
#                     st.markdown('<div class="ico">🎤</div>', unsafe_allow_html=True)
#                 with c4:
#                     submitted = st.form_submit_button("➤", width="stretch")

#         prompt = None
#         if st.session_state.pending_prompt:
#             prompt = st.session_state.pending_prompt.strip()
#             st.session_state.pending_prompt = None
#         elif submitted and typed and typed.strip():
#             prompt = typed.strip()

#         if prompt:
#             st.session_state.messages.append({"role": "user", "content": prompt, "time": now_hm()})
#             st.rerun()

#         n_user = sum(1 for m in st.session_state.messages if m["role"] == "user")
#         if n_user > st.session_state.processed_user_count:
#             question = next(m["content"] for m in reversed(st.session_state.messages) if m["role"] == "user")
#             answer = ask_agent(question)
#             st.session_state.messages.append({"role": "assistant", "content": answer, "time": now_hm()})
#             st.session_state.processed_user_count = n_user
#             st.rerun()

#         if st.session_state.messages and st.button("🗑️ Effacer la conversation", key="clear_chat"):
#             st.session_state.messages = []
#             st.session_state.feedback = {}
#             st.session_state.thread_id = str(uuid.uuid4())
#             st.session_state.processed_user_count = 0
#             st.rerun()

#     # ------------------------- MÉTÉO -------------------------
#     elif page == "Météo & Alerte":
#         st.markdown("## ⛅ Météo agricole et alertes")
#         REGIONS = {"Dakar": (14.7167, -17.4677), "Diourbel": (14.65, -16.23), "Fatick": (14.34, -16.41),
#                    "Kaffrine": (14.1059, -15.5508), "Kaolack": (14.15, -16.07), "Kédougou": (12.56, -12.18),
#                    "Kolda": (12.89, -14.95), "Louga": (15.61, -16.22), "Matam": (15.65, -13.26),
#                    "Saint-Louis": (16.03, -16.50), "Sédhiou": (12.71, -15.56), "Tambacounda": (13.77, -13.67),
#                    "Thiès": (14.79, -16.93), "Ziguinchor": (12.56, -16.27)}
#         region = st.selectbox("Région", list(REGIONS), index=list(REGIONS).index("Thiès"))

#         @st.cache_data(ttl=600, show_spinner=False)
#         def get_weather(lat, lon):
#             r = requests.get("https://api.open-meteo.com/v1/forecast", params={
#                 "latitude": lat, "longitude": lon, "timezone": "Africa/Dakar", "forecast_days": 7,
#                 "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
#                 "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max"},
#                 timeout=15)
#             r.raise_for_status()
#             return r.json()
#         try:
#             w = get_weather(*REGIONS[region])
#             cur, d = w["current"], w["daily"]
#             m1, m2, m3, m4 = st.columns(4)
#             m1.metric("Température", f"{round(cur['temperature_2m'])} °C")
#             m2.metric("Humidité", f"{round(cur['relative_humidity_2m'])} %")
#             m3.metric("Vent", f"{round(cur['wind_speed_10m'])} km/h")
#             m4.metric("Pluie", f"{cur['precipitation']:.1f} mm")
#             st.dataframe({"Jour": d["time"], "Min °C": d["temperature_2m_min"], "Max °C": d["temperature_2m_max"],
#                           "Pluie (mm)": d["precipitation_sum"], "Prob. pluie %": d["precipitation_probability_max"]},
#                          width="stretch", hide_index=True)
#             st.caption("Source : Open-Meteo • Prévisions indicatives")
#         except Exception as exc:
#             st.warning(f"Données météo indisponibles : {type(exc).__name__}: {exc}")
#         q = st.text_input("Votre commune et votre question météo")
#         if st.button("Demander à AgriChat", type="primary") and q.strip():
#             st.session_state.pending_prompt = "Météo agricole : " + q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     # ------------------------- À PROPOS -------------------------
#     elif page.startswith("À propos"):
#         st.markdown("## ℹ️ À propos d'AgriChat Sénégal AI")
#         st.write("Assistant conversationnel agricole multilingue (français, wolof, anglais) développé avec "
#                  "Streamlit, BGE-M3, Qdrant et un modèle de langage via API compatible OpenAI.")
#         st.warning("Prototype de démonstration : il n'est pas présenté comme un service officiellement agréé par le "
#                    "Ministère. Les recommandations doivent être vérifiées par les services techniques compétents.")

#     # ------------------------- AUTRES PAGES -------------------------
#     elif page in PAGE_FORMS:
#         title, desc, ph, prefix = PAGE_FORMS[page]
#         st.markdown(f"## {title}")
#         st.write(desc)
#         q = st.text_area("Votre question", placeholder=ph)
#         if st.button("Demander à AgriChat", type="primary") and q.strip():
#             st.session_state.pending_prompt = prefix + q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

# # =========================== DIAGNOSTIC ===========================
# with st.expander("🔧 Diagnostic des connexions"):
#     for label, key in [("Configuration (clés)", "config_ok"), ("LLM de chat", "llm_ok"),
#                        ("BGE-M3 (embeddings)", "bge_ok"), ("Qdrant", "qdrant_ok"), ("Moteur de réponse", "agent_ok")]:
#         st.write(f"{label} :", "✅" if services[key] else "❌")
#     for _n in SECRET_NAMES:
#         st.write(f"- {_n} :", "✅ présent" if os.getenv(_n) else "❌ absent")
#     if SECRETS_ERROR:
#         st.error(f"Lecture des Secrets impossible : {SECRETS_ERROR}")
#     st.write("Modèle :", MODEL_CHAT, "| Collection :", COLLECTION, "| Vecteurs :", services["points"],
#              "| Top-K :", RAG_TOP_K)
#     for e in services["errors"]:
#         st.error(e)
#     c_a, c_b = st.columns(2)
#     with c_a:
#         if st.button("▶ Tester embeddings + LLM (mesure les temps)") and ONLINE:
#             for name, ok, info in run_connection_tests():
#                 (st.success if ok else st.error)(f"{name} : {info}")
#     with c_b:
#         if st.button("Réinitialiser les connexions"):
#             st.cache_resource.clear()
#             st.cache_data.clear()
#             st.rerun()

# st.markdown('<div class="disclaimer">AgriChat Sénégal AI • Prototype de démonstration • '
#             'Les conseils techniques doivent être vérifiés auprès des services compétents.</div>',
#             unsafe_allow_html=True)
# Fin2
# import os
# import re
# import uuid
# import html
# import time
# import base64
# import logging
# import hashlib
# import json
# from pathlib import Path
# from datetime import datetime
# from zoneinfo import ZoneInfo

# import requests
# import streamlit as st
# import streamlit.components.v1 as components
# from langchain_core.embeddings import Embeddings

# # La dépendance Groq est facultative au démarrage : le reste de l'application
# # reste utilisable même si la clé vocale n'est pas encore configurée.
# try:
#     from groq import Groq
# except ImportError:
#     Groq = None

# log = logging.getLogger("agrichat")

# # =========================== SECRETS ===========================
# SECRETS_ERROR = None
# SECRET_NAMES = [
#     "QDRANT_URL", "QDRANT_API_KEY", "QDRANT_COLLECTION",
#     "EMBED_API_KEY", "EMBED_BASE_URL", "EMBED_MODEL",
#     "LLM_API_KEY", "LLM_BASE_URL", "LLM_MODEL", "RAG_TOP_K", "GROQ_API_KEY",
# ]
# for _n in SECRET_NAMES:
#     try:
#         if _n in st.secrets:
#             os.environ[_n] = str(st.secrets[_n]).strip().strip('"').strip("'")
#     except Exception as exc:
#         SECRETS_ERROR = f"{type(exc).__name__}: {exc}"

# st.set_page_config(page_title="AgriChat Sénégal AI", page_icon="🌱",
#                    layout="wide", initial_sidebar_state="collapsed")

# # =========================== CONFIG ===========================
# EMBED_API_KEY = os.getenv("EMBED_API_KEY", "").strip()
# EMBED_BASE_URL = os.getenv("EMBED_BASE_URL", "https://api.siliconflow.com/v1").rstrip("/")
# EMBED_MODEL = os.getenv("EMBED_MODEL", "BAAI/bge-m3")
# LLM_API_KEY = os.getenv("LLM_API_KEY", "").strip()
# LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1").rstrip("/")
# MODEL_CHAT = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
# QDRANT_URL = os.getenv("QDRANT_URL", "").strip()
# QDRANT_API_KEY = os.getenv("QDRANT_API_KEY", "").strip()
# COLLECTION = os.getenv("QDRANT_COLLECTION", "Agrichat")
# try:
#     RAG_TOP_K = int(os.getenv("RAG_TOP_K", "3"))
# except ValueError:
#     RAG_TOP_K = 3

# EMBED_TIMEOUT = 20      # secondes
# LLM_TIMEOUT = 30        # secondes
# LLM_MAX_TOKENS = 700
# HISTORY_MESSAGES = 6    # derniers messages envoyés au modèle

# # =========================== CONFIGURATION VOCALE ===========================
# GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
# if not GROQ_API_KEY and "api.groq.com" in LLM_BASE_URL.lower():
#     GROQ_API_KEY = LLM_API_KEY  # Réutilise la clé du LLM si le fournisseur est Groq.
# STT_MODEL = "whisper-large-v3-turbo"
# STT_MAX_BYTES = 25 * 1024 * 1024  # limite pratique d'envoi audio : 25 Mo

# groq_client = None
# if Groq is not None and GROQ_API_KEY:
#     try:
#         groq_client = Groq(api_key=GROQ_API_KEY, timeout=60, max_retries=2)
#     except Exception as exc:
#         log.warning("Initialisation Groq impossible : %s: %s", type(exc).__name__, exc)


# def transcribe_audio(audio_file) -> str:
#     """Transcrit un fichier audio Streamlit avec Whisper via Groq.

#     La langue n'est pas imposée : Whisper détecte automatiquement le français,
#     l'anglais ou la langue réellement parlée. La qualité du wolof dépend du modèle.
#     """
#     if groq_client is None:
#         raise RuntimeError(
#             "Reconnaissance vocale indisponible. Installez groq et configurez GROQ_API_KEY."
#         )
#     if audio_file is None:
#         return ""

#     audio_bytes = audio_file.getvalue()
#     if not audio_bytes:
#         return ""
#     if len(audio_bytes) > STT_MAX_BYTES:
#         raise ValueError("L'enregistrement dépasse 25 Mo. Faites un enregistrement plus court.")

#     mime_type = (getattr(audio_file, "type", None) or "audio/wav").lower()
#     mime_to_ext = {
#         "audio/wav": "wav",
#         "audio/x-wav": "wav",
#         "audio/webm": "webm",
#         "audio/ogg": "ogg",
#         "audio/mpeg": "mp3",
#         "audio/mp3": "mp3",
#         "audio/mp4": "m4a",
#         "audio/x-m4a": "m4a",
#     }
#     extension = mime_to_ext.get(mime_type, "wav")

#     result = groq_client.audio.transcriptions.create(
#         file=(f"agrichat_question.{extension}", audio_bytes, mime_type),
#         model=STT_MODEL,
#         response_format="json",
#         prompt=(
#             "Contexte agricole au Sénégal. Termes possibles : arachide, mil, maïs, "
#             "riz, niébé, horticulture, irrigation, semences, engrais, ravageurs, "
#             "pluviométrie, élevage. Transcrire fidèlement les paroles dans la langue "
#             "effectivement parlée, sans les traduire."
#         ),
#     )
#     return (getattr(result, "text", "") or "").strip()


# def render_speech_player(answer: str, language: str) -> None:
#     """Ajoute un lecteur vocal navigateur, sans moteur TTS externe."""
#     if not answer or not answer.strip():
#         return

#     language_codes = {
#         "Français": "fr-FR",
#         "Wolof": "wo-SN",
#         "English": "en-US",
#     }
#     voice_code = language_codes.get(language, "fr-FR")
#     text_json = json.dumps(answer, ensure_ascii=False).replace("</", "<\\/")
#     lang_json = json.dumps(voice_code)

#     player_html = """
#     <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;
#                 font-family:Arial,sans-serif;padding:6px 0">
#       <button id="agriSpeak" style="background:#087b37;color:#fff;border:0;
#         border-radius:22px;padding:11px 18px;font-weight:700;cursor:pointer">
#         🔊 Écouter la réponse
#       </button>
#       <button id="agriStop" style="background:#eef2f1;color:#17452b;border:1px solid #cfe0d4;
#         border-radius:22px;padding:10px 15px;font-weight:600;cursor:pointer">
#         ⏹ Arrêter
#       </button>
#       <span id="agriVoiceStatus" style="font-size:12px;color:#52665a"></span>
#     </div>
#     <script>
#     (() => {
#       const text = __TEXT__;
#       const lang = __LANG__;
#       const speak = document.getElementById("agriSpeak");
#       const stop = document.getElementById("agriStop");
#       const status = document.getElementById("agriVoiceStatus");
#       if (!speak || !stop || !status) return;

#       speak.addEventListener("click", () => {
#         if (!("speechSynthesis" in window) ||
#             typeof SpeechSynthesisUtterance === "undefined") {
#           status.textContent = "La synthèse vocale n'est pas prise en charge par ce navigateur.";
#           return;
#         }
#         window.speechSynthesis.cancel();
#         const utterance = new SpeechSynthesisUtterance(text);
#         utterance.lang = lang;
#         utterance.rate = 0.95;
#         utterance.pitch = 1.0;

#         const prefix = lang.toLowerCase().split("-")[0];
#         const voices = window.speechSynthesis.getVoices();
#         const matchingVoice = voices.find(v =>
#           (v.lang || "").toLowerCase().startsWith(prefix)
#         );
#         if (matchingVoice) {
#           utterance.voice = matchingVoice;
#           status.textContent = "Voix : " + matchingVoice.name;
#         } else if (prefix === "wo") {
#           status.textContent = "Voix wolof non garantie sur cet appareil. Lecture avec la voix disponible.";
#         } else {
#           status.textContent = "Voix demandée non trouvée ; le navigateur essaie sa voix par défaut.";
#         }

#         utterance.onstart = () => { status.textContent = "Lecture en cours…"; };
#         utterance.onend = () => { status.textContent = "Lecture terminée."; };
#         utterance.onerror = (event) => {
#           status.textContent = "Erreur de lecture : " + (event.error || "inconnue");
#         };
#         window.speechSynthesis.speak(utterance);
#       });

#       stop.addEventListener("click", () => {
#         if ("speechSynthesis" in window) window.speechSynthesis.cancel();
#         status.textContent = "Lecture arrêtée.";
#       });
#     })();
#     </script>
#     """
#     player_html = player_html.replace("__TEXT__", text_json).replace("__LANG__", lang_json)
#     components.html(player_html, height=68, scrolling=False)



# APP_DIR = Path(__file__).resolve().parent
# ASSETS = APP_DIR / "assets"
# CARDS_DIR = ASSETS / "service_cards"
# DAKAR = ZoneInfo("Africa/Dakar")


# @st.cache_data(show_spinner=False)
# def b64_uri(path_str: str, mime: str) -> str:
#     """Lit et encode une image UNE seule fois (mise en cache)."""
#     p = Path(path_str)
#     if p.exists():
#         return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode("ascii")
#     return ""


# def first_existing(*names):
#     for n in names:
#         p = APP_DIR / n
#         if p.exists():
#             return p
#     return None


# _profile = first_existing("profile_dieng.webp", "profile_dieng.jpg", "profile_dieng.png")
# PROFILE_URI = b64_uri(str(_profile), "image/webp") if _profile else ""
# ROBOT_URI = b64_uri(str(ASSETS / "robot.png"), "image/png")
# HEADER_RIGHT_URI = b64_uri(str(ASSETS / "header_right.jpg"), "image/jpeg")
# FOOT_URI = b64_uri(str(ASSETS / "sidebar_foot.jpg"), "image/jpeg")
# MAIS_URI = b64_uri(str(ASSETS / "mais.webp"), "image/webp")
# CREST_URI = b64_uri(str(ASSETS / "crest.png"), "image/png")

# CARD_FILES = ["conseils_cultures", "elevage", "maladies_cultures",
#               "meteo_agricole", "programmes_subventions"]


# @st.cache_data(show_spinner=False)
# def find_card_image(i):
#     """Cherche l'image par nom (toute extension), sinon par ordre alphabétique."""
#     exts = (".webp", ".png", ".jpg", ".jpeg", ".avif")
#     if not CARDS_DIR.exists():
#         return None
#     for ext in exts:
#         for p in CARDS_DIR.iterdir():
#             if p.name.lower() == f"{CARD_FILES[i]}{ext}":
#                 return str(p)
#     files = sorted(p for p in CARDS_DIR.iterdir() if p.suffix.lower() in exts)
#     return str(files[i]) if i < len(files) else None


# LANGS = {
#     "Français": {
#         "placeholder": "Écrivez votre question ici... (ex. : culture, élevage, maladie, subvention...)",
#         "welcome": "Bonjour ! Je suis <b>AgriChat Sénégal AI</b> 🌿<br>Votre assistant agricole intelligent.<br>Comment puis-je vous aider aujourd’hui ?",
#         "explore": "Explorez les services AgriChat :",
#         "today": "Aujourd’hui",
#         "cards": [
#             ("Conseils cultures", "Donne-moi des conseils pour bien cultiver au Sénégal."),
#             ("Élevage & santé animale", "Quels sont les conseils pour l'élevage et la santé animale au Sénégal ?"),
#             ("Maladies des cultures", "Quelles sont les maladies fréquentes des cultures au Sénégal et comment les prévenir ?"),
#             ("Météo & Alerte", "Comment la météo influence-t-elle le calendrier agricole au Sénégal ?"),
#             ("Programmes & Subventions", "Quels sont les programmes et subventions agricoles disponibles au Sénégal ?"),
#         ],
#         "instruction": "Réponds en français clair, simple et professionnel. Structure la réponse en points courts commençant par « - » avec le titre en gras (**Titre** : explication).",
#     },
#     "Wolof": {
#         "placeholder": "Bindal sa laaj fii... (mbay, bey, mala, garab, ndimbal)",
#         "welcome": "Asalaam maalekum ! Man <b>AgriChat Sénégal AI</b> laa 🌿<br>Maa ngi fi ngir dimbali leen ci mbay mi.<br>Lan nga bëgg xam tey ?",
#         "explore": "Xoolal liggéeyu AgriChat yi :",
#         "today": "Tey",
#         "cards": [
#             ("Ndimbal ci mbay", "Jox ma ndigal yu ma mën a jëfandikoo ngir mbay ci Senegaal."),
#             ("Mala & wér-gu-yaram", "Ndax ana ndigal yi ci mala ak wér-gu-yaramu mala ?"),
#             ("Jàngoro yi", "Ana jàngoro yi gën a am ci mbay ak naka lañu leen mën a bañ ?"),
#             ("Jamono & Artu", "Naka la jamono ji tax mbay ci Senegaal ?"),
#             ("Ndimbal & Programmes", "Ana programmes ak ndimbal yu mbay yi am ci Senegaal ?"),
#         ],
#         "instruction": "Tontu ci wolof bu leer te yomb, ak liste yu gàtt yu tàmbali ak « - ». Si tu ne peux pas garantir une réponse fiable en wolof, précise-le et réponds en français.",
#     },
#     "English": {
#         "placeholder": "Type your question here... (e.g. crop, livestock, disease, grant...)",
#         "welcome": "Hello! I’m <b>AgriChat Sénégal AI</b> 🌿<br>Your intelligent agricultural assistant.<br>How can I help you today?",
#         "explore": "Explore AgriChat services:",
#         "today": "Today",
#         "cards": [
#             ("Crop advice", "Give me advice to grow crops well in Senegal."),
#             ("Livestock & animal health", "What is your advice on livestock and animal health in Senegal?"),
#             ("Crop diseases", "What are the common crop diseases in Senegal and how can I prevent them?"),
#             ("Weather & Alerts", "How does the weather affect the farming calendar in Senegal?"),
#             ("Programmes & Grants", "Which agricultural programmes and grants are available in Senegal?"),
#         ],
#         "instruction": "Answer in clear, simple and professional English. Structure the answer as short points starting with '- ' and a bold title (**Title**: explanation).",
#     },
# }

# PAGES = [
#     ("Discussion (Chatbot)", "💬"),
#     ("Conseils agricoles", "🌱"),
#     ("Élevage & Santé animale", "🐄"),
#     ("Maladies des cultures", "🍃"),
#     ("Météo & Alerte", "⛅"),
#     ("Calendrier agricole", "🗓️"),
#     ("Prix des marchés", "📊"),
#     ("Subventions & Programmes", "🤲"),
#     ("Documents & Guides", "📖"),
#     ("À propos d'AgriChat", "ⓘ"),
# ]

# PAGE_FORMS = {
#     "Conseils agricoles": ("🌱 Conseils agricoles", "Cultures, sols, semences, fertilisation, irrigation, ravageurs.",
#                            "Ex. : Comment préparer le sol pour l'arachide ?", ""),
#     "Élevage & Santé animale": ("🐄 Élevage & Santé animale", "Bovins, ovins, caprins, volaille, alimentation et prévention.",
#                                 "Décrivez votre question sur l'élevage", "Élevage : "),
#     "Maladies des cultures": ("🍃 Maladies des cultures", "Décrivez les symptômes, la culture et votre commune.",
#                               "Ex. : feuilles de maïs avec taches jaunes à Kaolack", "Maladies des cultures : "),
#     "Calendrier agricole": ("🗓️ Calendrier agricole", "Culture, région et période concernées.",
#                             "Ex. : Calendrier du mil à Diourbel", "Calendrier agricole : "),
#     "Prix des marchés": ("📊 Prix des marchés", "Aucune source de prix en temps réel n'est connectée : les réponses sont indicatives.",
#                          "Produit et marché concernés", "Prix des marchés : "),
#     "Subventions & Programmes": ("🤲 Subventions & Programmes", "Programmes, aides et subventions agricoles disponibles.",
#                                  "Ex. : Quelles aides pour acheter des semences ?", "Subventions et programmes agricoles : "),
#     "Documents & Guides": ("📖 Documents & Guides", "Interrogez les documents agricoles indexés dans la base Qdrant.",
#                            "Que souhaitez-vous retrouver dans les guides ?", ""),
# }

# SYSTEM_PROMPT = """
# Tu es AgriChat Sénégal AI, un assistant intelligent spécialisé dans l'agriculture et le développement rural au Sénégal.

# Missions : accompagner les agriculteurs sénégalais ; informer sur les cultures, sols, semences, fertilisation ;
# expliquer les maladies des plantes et leur prévention ; conseiller sur l'irrigation et les pratiques durables ;
# aider à retrouver les informations agricoles disponibles.

# Règles :
# 1. Les extraits de la base documentaire te sont fournis dans le message de l'utilisateur : appuie-toi dessus en priorité.
# 2. Ne prétends pas qu'une information figure dans les documents si elle n'apparaît pas dans les extraits.
# 3. Ne fabrique jamais de statistiques, de prix ou de références.
# 4. Distingue clairement les informations retrouvées des connaissances générales.
# 5. Réponds dans la langue de l'utilisateur : français, wolof ou anglais.
# 6. Utilise un langage simple, pédagogique et professionnel.
# 7. Pour les situations phytosanitaires ou vétérinaires complexes, recommande de consulter un spécialiste.
# 8. Format : une phrase d'introduction, puis des points courts « - **Titre** : explication ».
# """

# GREETING = re.compile(
#     r"^\s*(bonjour|bonsoir|salut|hello|hi|coucou|asalaam|salaam|nanga def|merci|thanks?|thank you|"
#     r"comment (vous )?(allez|ça va|ca va)|ça va|ca va)\b.{0,30}$", re.I)

# # =========================== STYLE ===========================
# STYLE = """
# <style>
# @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');
# html,body,[class*="css"]{font-family:Inter,sans-serif}
# #MainMenu,footer,[data-testid="stToolbar"],[data-testid="stDecoration"]{visibility:hidden;height:0}
# header[data-testid="stHeader"]{background:transparent;height:0}
# .stApp{background:linear-gradient(135deg,#e9f6ec 0%,#f6fcf7 50%,#e3f1e6 100%)}
# .block-container{max-width:1500px!important;padding:.6rem .9rem 1.5rem!important}

# /* ---------- Bandeau institutionnel ---------- */
# .gov-banner{position:relative;display:flex;align-items:center;gap:16px;height:92px;padding:6px 22px;
#  border-radius:18px 18px 0 0;overflow:hidden;color:#fff;
#  background:linear-gradient(90deg,#03371f 0%,#054a28 45%,#0a5e2f 100%)}
# .gov-banner .right-img{position:absolute;right:0;top:0;height:100%;width:52%;
#  background-size:cover;background-position:left center;
#  -webkit-mask-image:linear-gradient(90deg,transparent 0,#000 30%);mask-image:linear-gradient(90deg,transparent 0,#000 30%)}
# .gov-banner>*:not(.right-img){position:relative;z-index:2}
# .gov-crest{width:64px;height:64px;object-fit:contain;border-radius:50%;background:#fff;padding:2px}
# .gov-crest-fb{width:64px;height:64px;border-radius:50%;background:#fff;display:grid;place-items:center;font-size:30px}
# .gov-rep b{display:block;font-size:20px;font-weight:800;letter-spacing:.2px;line-height:1.1}
# .gov-rep span{font-size:15px;opacity:.95}
# .gov-sep{width:1px;height:58px;background:#ffffff80}
# .gov-min{font-size:17px;font-weight:700;line-height:1.2;max-width:320px}
# .gov-leaf{font-size:40px}

# /* ---------- Colonne gauche ---------- */
# .st-key-left_sidebar{background:linear-gradient(180deg,#0a6a34 0%,#04462a 45%,#033a22 100%)!important;
#  border-radius:0 0 0 18px!important;padding:20px 12px 0!important;color:#fff!important;overflow:hidden;
#  min-height:880px}
# .st-key-left_sidebar [data-testid="stVerticalBlock"]{gap:.3rem!important}
# .brand{display:flex;align-items:center;gap:11px;margin:0 4px}
# .brand-icon{width:64px;height:64px;flex:0 0 64px;border:3px solid #e6d84a;border-radius:50%;display:grid;
#  place-items:center;font-size:34px;background:#0a5a2e}
# .brand-name{font-size:26px;font-weight:800;font-style:italic;line-height:1;letter-spacing:-1px;color:#fff}
# .brand-ver{display:inline-block;margin-top:4px;font-size:12px;font-weight:700;font-style:normal;
#  background:#0d8a3c;border:1px solid #7fe36a;color:#fff;border-radius:9px;padding:0 9px}
# .brand-desc{font-size:15px;line-height:1.35;margin:14px 6px 14px;color:#f2faf1}
# .st-key-left_sidebar [data-testid="stButton"]{margin:0!important}
# .st-key-left_sidebar [data-testid="stButton"]>button{width:100%!important;min-height:44px!important;
#  justify-content:flex-start!important;text-align:left!important;padding:6px 12px!important;
#  background:transparent!important;border:1px solid transparent!important;border-radius:14px!important;
#  color:#fff!important;font-size:15px!important;font-weight:500!important;box-shadow:none!important}
# .st-key-left_sidebar [data-testid="stButton"]>button:hover{background:#ffffff16!important}
# .st-key-left_sidebar [data-testid="stButton"]>button[kind="primary"]{
#  background:linear-gradient(180deg,#9be32e,#3cc02a)!important;border:2px solid #d3f56a!important;
#  color:#0a3d1a!important;font-weight:800!important;box-shadow:0 4px 12px #00000030!important}
# .side-sep{height:1px;background:#ffffff40;margin:8px 10px}
# .st-key-lang_switch{margin-top:6px}
# .st-key-lang_switch [data-testid="stHorizontalBlock"]{gap:4px!important}
# .st-key-lang_switch button{min-height:34px!important;padding:2px 2px!important;font-size:12px!important;
#  border-radius:18px!important;justify-content:center!important;text-align:center!important;
#  border:1px solid #ffffff55!important;white-space:nowrap!important}
# .side-foot{margin:10px -12px 0;height:230px;background-size:cover;background-position:center bottom}

# /* ---------- Panneau principal ---------- */
# .main-hero{display:flex;align-items:center;gap:6px;min-height:200px;padding:6px 26px 6px 4px;
#  background:linear-gradient(180deg,#e9f8ea,#f3fbf3);border-bottom:1px solid #cfe8d2;position:relative;overflow:hidden}
# .hero-robot{height:200px;width:290px;flex:0 0 290px;object-fit:cover;object-position:center;
#  -webkit-mask-image:linear-gradient(90deg,#000 80%,transparent);mask-image:linear-gradient(90deg,#000 80%,transparent)}
# .hero-robot-fb{font-size:110px;width:290px;text-align:center}
# .hero-text{flex:1;min-width:0;text-align:center}
# .hero-title{font-size:clamp(34px,4.4vw,62px);font-weight:900;font-style:italic;color:#064a1f;
#  letter-spacing:-2px;line-height:1.05;margin:0}
# .hero-title i{color:#2aa84a;font-style:normal;font-size:.55em;vertical-align:top}
# .hero-pill{display:inline-flex;align-items:center;gap:10px;background:linear-gradient(90deg,#0b7a30,#1c9a3e);
#  color:#fff;border-radius:30px;padding:4px 30px 4px 12px;font-size:clamp(16px,1.8vw,26px);font-weight:800;margin:4px 0 8px}
# .hero-pill span{background:#fff;border-radius:10px;padding:2px 6px;font-size:.8em}
# .hero-desc{font-size:clamp(12px,1.25vw,17px);font-weight:500;color:#12351f;line-height:1.35}
# .hero-badge{position:absolute;right:22px;top:20px;display:flex;align-items:center;gap:9px;background:#fff;
#  border-radius:14px;padding:7px 12px;box-shadow:0 4px 14px #0a43261f;font-size:13px;font-weight:700;color:#10301c;line-height:1.15}
# .hero-badge .flag{display:flex;width:50px;height:36px;border-radius:5px;overflow:hidden}
# .hero-badge .flag i{flex:1}.hero-badge .ok{background:#16a34a;color:#fff;border-radius:50%;width:22px;height:22px;display:grid;place-items:center;font-size:13px}

# .st-key-chat_shell{background:#fff!important;border:1px solid #dcebdf!important;border-radius:22px!important;
#  padding:14px 16px 10px!important;margin-top:-6px;box-shadow:0 10px 28px #0a452514!important}
# .st-key-chat_messages{background:#fff!important;border:0!important;padding:4px 6px!important}
# .st-key-chat_messages [data-testid="stVerticalBlock"]{gap:.35rem!important}

# .row-bot{display:flex;gap:14px;align-items:flex-start;margin:4px 0 8px}
# .av-bot{width:68px;height:68px;flex:0 0 68px;border-radius:50%;background:#f1f6f4;overflow:hidden;
#  box-shadow:0 3px 10px #0a43261f;display:grid;place-items:center;font-size:34px}
# .bot-main{min-width:0;flex:1}
# .bot-head{display:flex;justify-content:space-between;align-items:center;font-size:16px;font-weight:700;color:#14281c;margin-bottom:6px}
# .bot-head .vf{display:inline-grid;place-items:center;background:#16a34a;color:#fff;border-radius:50%;width:19px;height:19px;font-size:12px;margin-left:8px}
# .bot-head .when{font-size:14px;font-weight:500;color:#5e6b63}
# .b-bot{display:inline-block;max-width:100%;background:#eef2f1;border:1px solid #e1e8e5;border-radius:6px 20px 20px 20px;
#  padding:10px 24px 10px 26px;font-size:16px;line-height:1.4;color:#18261e;overflow-wrap:anywhere}
# .b-bot ul{list-style:none;margin:6px 0 0;padding:0}
# .b-bot li{display:flex;gap:9px;align-items:flex-start;font-size:15px;line-height:1.35;margin:3px 0}
# .b-bot li:before{content:"✓";flex:0 0 22px;height:22px;border-radius:50%;background:#16a34a;color:#fff;font-size:13px;font-weight:900;display:grid;place-items:center;margin-top:0}
# .ans-wrap{display:flex;gap:14px;align-items:center}
# .ans-img{width:320px;max-width:34%;border-radius:14px;object-fit:cover;align-self:center}

# .row-user{display:flex;justify-content:flex-end;align-items:flex-start;gap:10px;margin:8px 0 0}
# .b-user{background:#d9f5d7;border:1px solid #c3ecc2;border-radius:20px 20px 6px 20px;padding:12px 26px;font-size:16px;color:#16331d;max-width:78%;overflow-wrap:anywhere}
# .av-user{width:56px;height:56px;border-radius:50%;border:3px solid #fff;box-shadow:0 3px 10px #0a43262c;flex:0 0 56px;
#  background-size:cover;background-position:center}
# .av-user-fb{width:56px;height:56px;border-radius:50%;background:#087b3c;color:#fff;display:grid;place-items:center;font-weight:900;flex:0 0 56px}
# .u-time{text-align:right;font-size:13px;color:#5e7a68;margin:2px 66px 6px 0}
# .u-time b{color:#1aa04c}

# .typing-bubble{display:inline-flex;gap:6px;background:#eef2f1;border-radius:6px 18px 18px 18px;padding:14px 18px}
# .typing-bubble i{width:8px;height:8px;border-radius:50%;background:#159b43;animation:bounce 1.05s infinite}
# .typing-bubble i:nth-child(2){animation-delay:.16s}.typing-bubble i:nth-child(3){animation-delay:.32s}
# @keyframes bounce{0%,60%,100%{transform:translateY(0);opacity:.35}30%{transform:translateY(-6px);opacity:1}}

# /* cartes de services */
# .cards-title{font-weight:800;color:#064a27;font-size:14px;margin:10px 0 4px 4px}
# .st-key-chat_messages [data-testid="stHorizontalBlock"]{gap:10px!important}
# .st-key-chat_messages [data-testid="stVerticalBlockBorderWrapper"]{
#  background:linear-gradient(180deg,#f4fff4,#d6f1d4)!important;border:2px solid #fff!important;
#  border-radius:16px!important;box-shadow:0 4px 14px #0a45262a!important;padding:6px 6px 0!important}
# .st-key-chat_messages [data-testid="stImage"] img{height:122px!important;width:100%!important;object-fit:cover!important;border-radius:10px!important}
# .st-key-chat_messages [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlock"]{gap:.2rem!important}
# .st-key-chat_messages [data-testid="stVerticalBlockBorderWrapper"] button{min-height:44px!important;
#  background:transparent!important;border:0!important;box-shadow:none!important;color:#0b2d17!important;
#  font-size:15px!important;font-weight:800!important;line-height:1.1!important;white-space:normal!important}
# .st-key-chat_messages [data-testid="stVerticalBlockBorderWrapper"] button:hover{color:#087b3c!important}

# /* actions sous la réponse */
# .st-key-actions [data-testid="stHorizontalBlock"]{gap:10px!important;align-items:center}
# .st-key-actions button,.st-key-actions [data-testid="stDownloadButton"] button{
#  min-height:38px!important;border-radius:22px!important;background:#fff!important;border:1px solid #cfe7d4!important;
#  color:#0b7a36!important;font-size:14px!important;font-weight:600!important;padding:2px 16px!important;
#  box-shadow:0 2px 6px #0a45260f!important;white-space:nowrap!important}
# .st-key-actions button:hover{background:#effaf0!important}

# /* barre de saisie */
# .st-key-chat_shell [data-testid="stForm"]{border:0!important;padding:0!important;margin-top:4px}
# .st-key-chat_shell [data-testid="stForm"] [data-testid="stHorizontalBlock"]{align-items:center;gap:.4rem}
# .st-key-chat_shell div[data-testid="stTextInput"] input{min-height:52px!important;border-radius:28px!important;
#  border:1px solid #d6e5da!important;background:#fff!important;padding-left:20px!important;font-size:15px!important}
# .st-key-chat_shell [data-testid="stFormSubmitButton"] button{min-height:50px!important;border-radius:28px!important;
#  background:linear-gradient(145deg,#1aa84a,#087a37)!important;color:#fff!important;border:0!important;
#  font-size:22px!important;font-weight:900!important;box-shadow:0 5px 14px #087b3740!important}
# .ico{font-size:22px;color:#445a4c;text-align:center;opacity:.8;padding-top:6px}
# .disclaimer{text-align:center;color:#607a64;font-size:11px;margin-top:10px}

# @media(max-width:900px){
#  .gov-banner{height:auto;min-height:70px;padding:8px 10px;gap:8px;border-radius:12px 12px 0 0}
#  .gov-rep b{font-size:12px}.gov-rep span{font-size:10px}.gov-min{font-size:11px}.gov-crest,.gov-crest-fb{width:40px;height:40px}.gov-leaf{display:none}
#  .main-hero{flex-direction:column;padding:10px}.hero-robot{width:100%;height:140px;flex-basis:auto}.hero-badge{position:static;margin-top:8px}
#  .st-key-left_sidebar{min-height:0!important;border-radius:14px!important}
#  .st-key-chat_messages [data-testid="stHorizontalBlock"]{flex-wrap:wrap}
#  .st-key-chat_messages [data-testid="column"]{min-width:30%!important;flex:1 1 30%!important}
#  .b-bot,.b-user{font-size:13px}.ans-wrap{flex-direction:column}.ans-img{max-width:100%;width:100%}
# }
# </style>
# """
# st.markdown(STYLE, unsafe_allow_html=True)

# # Images utilisées dans les messages : déclarées UNE fois en CSS (au lieu de répéter le base64 à chaque message)
# _img_css = ""
# if ROBOT_URI:
#     _img_css += f".av-bot-img{{background:url({ROBOT_URI}) center 28%/cover no-repeat}}"
# if PROFILE_URI:
#     _img_css += f".av-user-img{{background-image:url({PROFILE_URI})}}"
# if _img_css:
#     st.markdown(f"<style>{_img_css}</style>", unsafe_allow_html=True)

# # =========================== BACKEND ===========================

# @st.cache_resource(show_spinner=False)
# def _http_session():
#     s = requests.Session()
#     s.headers.update({"Content-Type": "application/json"})
#     return s


# class BgeM3Embeddings(Embeddings):
#     """BGE-M3 via API compatible OpenAI (ou Cloudflare Workers AI)."""

#     def _embed(self, inputs):
#         if isinstance(inputs, str):
#             inputs = [inputs]
#         native = EMBED_BASE_URL.endswith("/ai/run")
#         if native:
#             url, payload = f"{EMBED_BASE_URL}/{EMBED_MODEL}", {"text": inputs}
#         else:
#             url, payload = f"{EMBED_BASE_URL}/embeddings", {"model": EMBED_MODEL, "input": inputs}
#         r = _http_session().post(url, headers={"Authorization": f"Bearer {EMBED_API_KEY}"},
#                                  json=payload, timeout=EMBED_TIMEOUT)
#         if r.status_code in (401, 403):
#             raise RuntimeError(f"EMBED_API_KEY refusée ({r.status_code}). {r.text[:200]}")
#         if r.status_code == 402:
#             raise RuntimeError("Crédits insuffisants chez le fournisseur d'embeddings (402).")
#         if r.status_code == 404:
#             raise RuntimeError(f"Endpoint ou modèle introuvable (404) : {url}")
#         if r.status_code == 429:
#             raise RuntimeError("Limite de requêtes atteinte chez le fournisseur d'embeddings (429).")
#         r.raise_for_status()
#         body = r.json()
#         if native:
#             vectors = (body.get("result") or {}).get("data")
#             if not isinstance(vectors, list) or not vectors:
#                 raise RuntimeError(f"Réponse Cloudflare invalide : {str(body)[:300]}")
#             return vectors
#         data = body.get("data")
#         if not isinstance(data, list) or not data:
#             raise RuntimeError(f"Réponse d'embedding invalide : {str(body)[:300]}")
#         return [i["embedding"] for i in sorted(data, key=lambda i: i.get("index", 0))]

#     def embed_query(self, text: str):
#         if not isinstance(text, str) or not text.strip():
#             raise ValueError("Le texte à vectoriser est vide.")
#         return self._embed(text)[0]

#     def embed_documents(self, texts):
#         return self._embed(list(texts)) if texts else []


# @st.cache_resource(show_spinner="Connexion à Qdrant et au modèle de chat...")
# def initialize_agent():
#     """Crée les clients UNE seule fois. Aucun appel de test coûteux au démarrage."""
#     state = {"llm": None, "vectorstore": None, "config_ok": False, "llm_ok": False,
#              "bge_ok": False, "qdrant_ok": False, "agent_ok": False, "points": 0, "errors": []}

#     if not EMBED_API_KEY:
#         state["errors"].append("EMBED_API_KEY est absent des Secrets Streamlit."); return state
#     if not LLM_API_KEY:
#         state["errors"].append("LLM_API_KEY est absent des Secrets Streamlit."); return state
#     if not QDRANT_URL or not QDRANT_API_KEY:
#         state["errors"].append("QDRANT_URL ou QDRANT_API_KEY est absent des Secrets Streamlit."); return state
#     state["config_ok"] = True

#     try:
#         from qdrant_client import QdrantClient
#         from langchain_qdrant import QdrantVectorStore
#         from langchain_openai import ChatOpenAI
#     except Exception as exc:
#         state["errors"].append(f"Import des bibliothèques : {type(exc).__name__}: {exc}"); return state

#     embeddings = BgeM3Embeddings()
#     state["bge_ok"] = True

#     try:
#         client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY, timeout=30, check_compatibility=False)
#         names = [c.name for c in client.get_collections().collections]
#         if COLLECTION not in names:
#             raise RuntimeError(f"Collection '{COLLECTION}' introuvable. Disponibles : {names}")
#         state["points"] = client.get_collection(COLLECTION).points_count or 0
#         # On réutilise le MÊME client (pas de second client, pas de warning de compatibilité)
#         state["vectorstore"] = QdrantVectorStore(client=client, collection_name=COLLECTION, embedding=embeddings)
#         state["qdrant_ok"] = True
#     except Exception as exc:
#         state["errors"].append(f"Qdrant : {type(exc).__name__}: {exc}"); return state

#     try:
#         # Les modèles « gpt-oss » raisonnent avant de répondre : on limite cet effort et on
#         # laisse plus de tokens (la réflexion compte dans max_tokens, sinon la réponse est coupée).
#         is_reasoning = "gpt-oss" in MODEL_CHAT.lower()
#         extra = {"model_kwargs": {"reasoning_effort": "low"}} if is_reasoning else {}
#         state["llm"] = ChatOpenAI(model=MODEL_CHAT, base_url=LLM_BASE_URL, api_key=LLM_API_KEY,
#                                   temperature=0.2, timeout=LLM_TIMEOUT, max_retries=1,
#                                   max_tokens=1500 if is_reasoning else LLM_MAX_TOKENS, **extra)
#         state["llm_ok"] = True
#         state["agent_ok"] = True
#     except Exception as exc:
#         state["errors"].append(f"LLM : {type(exc).__name__}: {exc}")
#     return state


# def run_connection_tests():
#     """Tests manuels (bouton du diagnostic) : embedding + LLM."""
#     out = []
#     try:
#         t = time.time()
#         v = BgeM3Embeddings().embed_query("Agriculture au Sénégal")
#         out.append(("BGE-M3", True, f"{len(v)} dimensions en {time.time()-t:.1f}s"))
#     except Exception as exc:
#         out.append(("BGE-M3", False, f"{type(exc).__name__}: {exc}"))
#     try:
#         t = time.time()
#         r = services["llm"].invoke("Réponds uniquement : OK")
#         out.append(("LLM", True, f"« {(r.content or '').strip()[:40]} » en {time.time()-t:.1f}s"))
#     except Exception as exc:
#         out.append(("LLM", False, f"{type(exc).__name__}: {exc}"))
#     return out


# # =========================== SESSION ===========================
# defaults = {"language": "Français", "messages": [], "thread_id": str(uuid.uuid4()),
#             "active_page": "Discussion (Chatbot)", "pending_prompt": None,
#             "processed_user_count": 0, "feedback": {}, "last_audio_hash": None}
# for k, v in defaults.items():
#     st.session_state.setdefault(k, v)

# services = initialize_agent()
# ONLINE = all(services[k] for k in ("config_ok", "llm_ok", "bge_ok", "qdrant_ok", "agent_ok"))
# lang = LANGS[st.session_state.language]


# def now_hm():
#     return datetime.now(DAKAR).strftime("%H:%M")


# def format_answer(text: str) -> str:
#     """Texte du LLM -> HTML sûr : intro + liste à coches vertes."""
#     intro, items = [], []
#     for line in text.splitlines():
#         s = line.strip()
#         if not s:
#             continue
#         safe = html.escape(s)
#         safe = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", safe)
#         if re.match(r"^(-|\*|•|\d+[.)])\s+", s):
#             items.append(re.sub(r"^(-|\*|•|\d+[.)])\s+", "", safe))
#         else:
#             (items if items else intro).append(safe)
#     out = "<br>".join(intro)
#     if items:
#         out += "<ul>" + "".join(f"<li><span>{i}</span></li>" for i in items) + "</ul>"
#     return out


# @st.cache_data(show_spinner=False, max_entries=100)
# def answer_to_pdf_bytes(question: str, answer: str):
#     try:
#         from fpdf import FPDF
#         pdf = FPDF()
#         pdf.add_page()
#         pdf.set_font("Helvetica", "B", 16)
#         pdf.cell(0, 10, "AgriChat Senegal AI", new_x="LMARGIN", new_y="NEXT")
#         pdf.set_font("Helvetica", "", 11)

#         def clean(t):
#             return t.replace("**", "").encode("latin-1", "replace").decode("latin-1")
#         pdf.multi_cell(0, 7, clean("Question : " + question))
#         pdf.ln(3)
#         pdf.multi_cell(0, 7, clean(answer))
#         return bytes(pdf.output()), "pdf", "application/pdf"
#     except Exception:
#         return (f"Question : {question}\n\n{answer}").encode("utf-8"), "txt", "text/plain"


# @st.cache_data(ttl=3600, show_spinner=False, max_entries=300)
# def retrieve_context(question: str, k: int) -> str:
#     """Recherche Qdrant (avec cache : une même question n'est cherchée qu'une fois par heure)."""
#     docs = initialize_agent()["vectorstore"].similarity_search(question, k=k)
#     if not docs:
#         return "Aucun document pertinent trouvé dans la base documentaire agricole."
#     return "\n\n".join(
#         f"DOCUMENT {i}\nSource : {d.metadata.get('source', 'Source non précisée')}\n"
#         f"Contenu : {d.page_content[:1500]}"
#         for i, d in enumerate(docs, start=1))


# def ask_agent(question: str) -> str:
#     if not ONLINE:
#         return ("Je ne suis pas encore connecté à mon moteur IA. Ouvrez le « Diagnostic des connexions » "
#                 "en bas de page pour voir l'erreur exacte.")
#     try:
#         t0 = time.time()
#         if GREETING.match(question) and len(question) < 60:
#             contexte = "(Message de salutation : aucune recherche documentaire nécessaire.)"
#         else:
#             try:
#                 contexte = retrieve_context(question.strip(), RAG_TOP_K)
#             except Exception as exc:
#                 log.warning(f"Recherche documentaire en échec : {type(exc).__name__}: {exc}")
#                 contexte = "Recherche documentaire indisponible pour le moment."
#         t1 = time.time()

#         historique = [(m["role"], m["content"][:1200])
#                       for m in st.session_state.messages[-(HISTORY_MESSAGES + 1):-1]]
#         user_msg = (f"[LANGUE DE RÉPONSE : {st.session_state.language}. {lang['instruction']}]\n\n"
#                     f"EXTRAITS DE LA BASE DOCUMENTAIRE :\n{contexte}\n\nQUESTION : {question}")
#         messages = [("system", SYSTEM_PROMPT)] + historique + [("user", user_msg)]

#         rep = services["llm"].invoke(messages)
#         t2 = time.time()
#         log.warning(f"⏱ Recherche: {t1-t0:.1f}s | LLM: {t2-t1:.1f}s | total: {t2-t0:.1f}s")

#         c = rep.content
#         if isinstance(c, list):
#             c = "\n".join(p.get("text", "") for p in c if isinstance(p, dict) and p.get("type") == "text")
#         return (c or "").strip() or "Je n'ai pas réussi à produire une réponse. Réessayez."
#     except Exception as exc:
#         return f"Une erreur est survenue pendant la génération : {type(exc).__name__}: {exc}"


# # =========================== BANDEAU INSTITUTIONNEL ===========================
# crest = (f'<img class="gov-crest" src="{CREST_URI}" alt="Armoiries">' if CREST_URI
#          else '<div class="gov-crest-fb">🇸🇳</div>')
# right_img = (f'<div class="right-img" style="background-image:url({HEADER_RIGHT_URI})"></div>'
#              if HEADER_RIGHT_URI else "")
# st.markdown(f"""
# <div class="gov-banner">
#   {right_img}
#   {crest}
#   <div class="gov-rep"><b>RÉPUBLIQUE DU SÉNÉGAL</b><span>Un Peuple – Un But – Une Foi</span></div>
#   <div class="gov-sep"></div>
#   <div class="gov-min">Ministère de l’Agriculture, de la Souveraineté Alimentaire et de l’Élevage</div>
#   <div class="gov-leaf">🍃</div>
# </div>
# """, unsafe_allow_html=True)

# st.session_state.setdefault("menu_open", False)

# st.markdown("""
# <style>
# /* ===== Bouton ☰ flottant : toujours visible sur téléphone et tablette ===== */
# .st-key-mobile_menu_toggle{position:fixed!important;top:12px;left:12px;z-index:999999!important;
#  width:auto!important;margin:0!important}
# .st-key-mobile_menu_toggle button{
#  width:60px!important;min-width:60px!important;height:56px!important;min-height:56px!important;
#  padding:0!important;border:3px solid #fff!important;border-radius:16px!important;
#  background:linear-gradient(145deg,#2fc45f,#087a37)!important;color:#fff!important;
#  box-shadow:0 6px 18px #00000055!important}
# .st-key-mobile_menu_toggle button p{font-size:32px!important;line-height:1!important;margin:0!important;color:#fff!important;font-weight:900!important}
# .st-key-mobile_menu_toggle button:hover,.st-key-mobile_menu_toggle button:active{
#  background:linear-gradient(145deg,#3ad46b,#0a8f40)!important;color:#fff!important}

# /* Ordinateur : bouton caché, menu vert toujours affiché */
# @media(min-width:1025px){.st-key-mobile_menu_toggle{display:none!important}}

# /* Téléphone et tablette : le menu occupe toute la largeur */
# @media(max-width:1024px){
#  .gov-banner{padding-left:84px!important}
#  .st-key-left_sidebar{min-height:0!important;height:auto!important;border-radius:14px!important;margin-bottom:10px!important}
#  [data-testid="stHorizontalBlock"]:has(.st-key-left_sidebar){flex-wrap:wrap!important}
#  [data-testid="stHorizontalBlock"]:has(.st-key-left_sidebar)>[data-testid="stColumn"],
#  [data-testid="stHorizontalBlock"]:has(.st-key-left_sidebar)>[data-testid="column"]{
#    min-width:100%!important;flex:1 1 100%!important}
# }
# </style>
# """, unsafe_allow_html=True)

# if st.button("✕" if st.session_state.menu_open else "☰", key="mobile_menu_toggle",
#              help="Ouvrir ou fermer le menu"):
#     st.session_state.menu_open = not st.session_state.menu_open
#     st.rerun()

# # Menu caché sur téléphone/tablette tant que le bouton n'a pas été touché.
# if not st.session_state.menu_open:
#     st.markdown("<style>@media(max-width:1024px){.st-key-left_sidebar{display:none!important}}</style>",
#                 unsafe_allow_html=True)

# left, main = st.columns([0.9, 3.6], gap="small")

# # =========================== COLONNE GAUCHE ===========================
# with left:
#     with st.container(key="left_sidebar"):
#         st.markdown("""
#         <div class="brand"><div class="brand-icon">🌱</div>
#           <div><div class="brand-name">AgriChat<br>Sénégal AI</div><span class="brand-ver">v2.1</span></div></div>
#         <div class="brand-desc">Assistant intelligent pour l’agriculture, l’élevage et la souveraineté alimentaire</div>
#         """, unsafe_allow_html=True)

#         for label, icon in PAGES:
#             if label.startswith("À propos"):
#                 st.markdown('<div class="side-sep"></div>', unsafe_allow_html=True)
#             if st.button(f"{icon}  {label}", key=f"nav_{label}", width="stretch",
#                          type="primary" if st.session_state.active_page == label else "secondary"):
#                 st.session_state.active_page = label
#                 st.session_state.menu_open = False
#                 st.rerun()

#         with st.container(key="lang_switch"):
#             cols = st.columns(3, gap="small")
#             for col, (code, lab) in zip(cols, [("Français", "🇫🇷 FR"), ("Wolof", "🇸🇳 WO"), ("English", "🇬🇧 EN")]):
#                 with col:
#                     if st.button(lab, key=f"lang_{code}", width="stretch",
#                                  type="primary" if st.session_state.language == code else "secondary"):
#                         st.session_state.language = code
#                         st.rerun()

#         st.markdown(f'<div class="side-foot" style="background-image:url({FOOT_URI})"></div>', unsafe_allow_html=True)

# # =========================== PANNEAU PRINCIPAL ===========================
# with main:
#     robot = (f'<img class="hero-robot" src="{ROBOT_URI}" alt="Robot AgriChat">' if ROBOT_URI
#              else '<div class="hero-robot-fb">🤖</div>')
#     st.markdown(f"""
#     <div class="main-hero">
#       {robot}
#       <div class="hero-text">
#         <div class="hero-title">AgriChat Sénégal AI <i>🍃</i></div>
#         <div class="hero-pill"><span>🤖</span> Assistant Agricole Intelligent</div>
#         <div class="hero-desc">Posez vos questions sur les cultures, l’élevage, les maladies,<br>
#           la météo, les programmes agricoles et les subventions de l’État.</div>
#       </div>
#       <div class="hero-badge">
#         <div class="flag"><i style="background:#0b8a3b"></i><i style="background:#fdef42;display:grid;place-items:center;color:#0b8a3b;font-size:14px">★</i><i style="background:#e31b23"></i></div>
#         <div>Sénégal<br>Digital Agriculture</div><div class="ok">✓</div>
#       </div>
#     </div>
#     """, unsafe_allow_html=True)

#     page = st.session_state.active_page

#     # ------------------------- DISCUSSION -------------------------
#     if page == "Discussion (Chatbot)":
#         submitted, typed = False, ""
#         with st.container(key="chat_shell"):
#             with st.container(height=640, key="chat_messages", border=False):
#                 robot_av = '<div class="av-bot-img" style="width:100%;height:100%"></div>' if ROBOT_URI else "🤖"

#                 st.markdown(f"""
#                 <div class="row-bot"><div class="av-bot">{robot_av}</div>
#                   <div class="bot-main">
#                     <div class="bot-head"><span>AgriChat Sénégal AI <span class="vf">✓</span></span>
#                       <span class="when">{lang['today']}, {now_hm()}</span></div>
#                     <div class="b-bot">{lang['welcome']}</div>
#                   </div></div>
#                 """, unsafe_allow_html=True)

#                 if not st.session_state.messages:
#                     st.markdown(f'<div class="cards-title">{lang["explore"]}</div>', unsafe_allow_html=True)
#                     qcols = st.columns(5, gap="small")
#                     for i, (label, prompt_text) in enumerate(lang["cards"]):
#                         with qcols[i]:
#                             with st.container(border=True):
#                                 img = find_card_image(i)
#                                 if img:
#                                     st.image(img, width="stretch")
#                                 if st.button(label, key=f"card_{st.session_state.language}_{i}", width="stretch"):
#                                     st.session_state.pending_prompt = prompt_text
#                                     st.rerun()

#                 msgs = st.session_state.messages
#                 for idx, m in enumerate(msgs):
#                     if m["role"] == "user":
#                         av = ('<div class="av-user av-user-img"></div>' if PROFILE_URI
#                               else '<div class="av-user-fb">DI</div>')
#                         st.markdown(f"""
#                         <div class="row-user"><div class="b-user">{html.escape(m['content'])}</div>{av}</div>
#                         <div class="u-time">{m.get('time','')} <b>✓✓</b></div>
#                         """, unsafe_allow_html=True)
#                     else:
#                         img_html = (f'<img class="ans-img" src="{MAIS_URI}" alt="">'
#                                     if MAIS_URI and idx == 1 and "maïs" in msgs[0]["content"].lower() else "")
#                         st.markdown(f"""
#                         <div class="row-bot"><div class="av-bot">{robot_av}</div>
#                           <div class="bot-main"><div class="ans-wrap">
#                             <div class="b-bot">{format_answer(m['content'])}</div>{img_html}
#                           </div></div></div>
#                         """, unsafe_allow_html=True)

#                         if idx == len(msgs) - 1:
#                             with st.container(key="actions"):
#                                 a1, a2, a3, a4, a5 = st.columns([1, 1.1, 2.2, 1.2, 1.6], gap="small")
#                                 fb = st.session_state.feedback.get(idx)
#                                 with a1:
#                                     if st.button("👍 Utile" + (" ✓" if fb == "up" else ""), key=f"up_{idx}"):
#                                         st.session_state.feedback[idx] = "up"; st.rerun()
#                                 with a2:
#                                     if st.button("👎 Peu utile" + (" ✓" if fb == "down" else ""), key=f"down_{idx}"):
#                                         st.session_state.feedback[idx] = "down"; st.rerun()
#                                 with a4:
#                                     with st.popover("↗ Partager"):
#                                         st.text_area("Copiez la réponse :", m["content"], height=160, key=f"share_{idx}")
#                                 with a5:
#                                     q = msgs[idx - 1]["content"] if idx > 0 else ""
#                                     data, ext, mime = answer_to_pdf_bytes(q, m["content"])
#                                     st.download_button("⬇ Télécharger (PDF)" if ext == "pdf" else "⬇ Télécharger",
#                                                        data, file_name=f"agrichat_reponse.{ext}", mime=mime, key=f"dl_{idx}")

#                 if sum(1 for m in msgs if m["role"] == "user") > st.session_state.processed_user_count:
#                     st.markdown(f"""
#                     <div class="row-bot"><div class="av-bot">{robot_av}</div>
#                       <div class="bot-main"><div class="typing-bubble"><i></i><i></i><i></i></div></div></div>
#                     """, unsafe_allow_html=True)

#             with st.form("chat_composer", clear_on_submit=True, border=False):
#                 c1, c2, c3, c4 = st.columns([0.5, 9, 0.5, 1.2], vertical_alignment="center")
#                 with c1:
#                     st.markdown('<div class="ico">📎</div>', unsafe_allow_html=True)
#                 with c2:
#                     typed = st.text_input("Votre message", placeholder=lang["placeholder"],
#                                           label_visibility="collapsed", key="chat_message_input")
#                 with c3:
#                     st.markdown('<div class="ico" title="Le microphone est disponible ci-dessous">🎙️</div>', unsafe_allow_html=True)
#                 with c4:
#                     submitted = st.form_submit_button("➤", width="stretch")

#         # -------- SORTIE VOCALE : lecture de la dernière réponse --------
#         last_answer = next(
#             (m["content"] for m in reversed(st.session_state.messages)
#              if m.get("role") == "assistant"),
#             ""
#         )
#         if last_answer:
#             with st.expander("🔊 Écouter la réponse de Ndiaga", expanded=False):
#                 speech_language = st.selectbox(
#                     "Langue de lecture",
#                     ["Français", "Wolof", "English"],
#                     index=["Français", "Wolof", "English"].index(
#                         st.session_state.language
#                     ) if st.session_state.language in ["Français", "Wolof", "English"] else 0,
#                     key="speech_language",
#                 )
#                 if speech_language == "Wolof":
#                     st.caption(
#                         "Attention : la disponibilité et la prononciation d'une voix wolof "
#                         "dépendent des voix installées dans le navigateur ou le système."
#                     )
#                 render_speech_player(last_answer, speech_language)

#         # -------- ENTRÉE VOCALE : microphone -> Whisper -> question texte --------
#         st.markdown("#### 🎙️ Poser une question à la voix")
#         if groq_client is None:
#             if Groq is None:
#                 st.info("Pour activer le microphone, ajoutez `groq` au fichier requirements.")
#             else:
#                 st.info("Microphone désactivé : ajoutez `GROQ_API_KEY` dans les Secrets Streamlit.")
#         else:
#             audio_file = st.audio_input(
#                 "Enregistrez votre question, puis validez l'enregistrement",
#                 key="agrichat_audio_input",
#             )
#             if audio_file is not None:
#                 audio_bytes = audio_file.getvalue()
#                 audio_hash = hashlib.sha256(audio_bytes).hexdigest() if audio_bytes else None
#                 if audio_hash and audio_hash != st.session_state.last_audio_hash:
#                     try:
#                         with st.spinner("🎧 Ndiaga écoute et transcrit votre question..."):
#                             transcribed_text = transcribe_audio(audio_file)

#                         # Marquer l'audio comme traité avant rerun pour éviter les doublons.
#                         st.session_state.last_audio_hash = audio_hash
#                         if transcribed_text:
#                             st.success("Transcription reconnue. La question est envoyée à Ndiaga.")
#                             st.write(transcribed_text)
#                             st.session_state.pending_prompt = transcribed_text
#                             st.rerun()
#                         else:
#                             st.warning("Aucune parole reconnue. Réessayez en parlant clairement.")
#                     except Exception as exc:
#                         st.session_state.last_audio_hash = audio_hash
#                         st.error("La transcription audio a échoué.")
#                         st.caption(f"{type(exc).__name__}: {exc}")

#         prompt = None
#         if st.session_state.pending_prompt:
#             prompt = st.session_state.pending_prompt.strip()
#             st.session_state.pending_prompt = None
#         elif submitted and typed and typed.strip():
#             prompt = typed.strip()

#         if prompt:
#             st.session_state.messages.append({"role": "user", "content": prompt, "time": now_hm()})
#             st.rerun()

#         n_user = sum(1 for m in st.session_state.messages if m["role"] == "user")
#         if n_user > st.session_state.processed_user_count:
#             question = next(m["content"] for m in reversed(st.session_state.messages) if m["role"] == "user")
#             answer = ask_agent(question)
#             st.session_state.messages.append({"role": "assistant", "content": answer, "time": now_hm()})
#             st.session_state.processed_user_count = n_user
#             st.rerun()

#         if st.session_state.messages and st.button("🗑️ Effacer la conversation", key="clear_chat"):
#             st.session_state.messages = []
#             st.session_state.feedback = {}
#             st.session_state.thread_id = str(uuid.uuid4())
#             st.session_state.processed_user_count = 0
#             st.session_state.last_audio_hash = None
#             st.rerun()

#     # ------------------------- MÉTÉO -------------------------
#     elif page == "Météo & Alerte":
#         st.markdown("## ⛅ Météo agricole et alertes")
#         REGIONS = {"Dakar": (14.7167, -17.4677), "Diourbel": (14.65, -16.23), "Fatick": (14.34, -16.41),
#                    "Kaffrine": (14.1059, -15.5508), "Kaolack": (14.15, -16.07), "Kédougou": (12.56, -12.18),
#                    "Kolda": (12.89, -14.95), "Louga": (15.61, -16.22), "Matam": (15.65, -13.26),
#                    "Saint-Louis": (16.03, -16.50), "Sédhiou": (12.71, -15.56), "Tambacounda": (13.77, -13.67),
#                    "Thiès": (14.79, -16.93), "Ziguinchor": (12.56, -16.27)}
#         region = st.selectbox("Région", list(REGIONS), index=list(REGIONS).index("Thiès"))

#         @st.cache_data(ttl=600, show_spinner=False)
#         def get_weather(lat, lon):
#             r = requests.get("https://api.open-meteo.com/v1/forecast", params={
#                 "latitude": lat, "longitude": lon, "timezone": "Africa/Dakar", "forecast_days": 7,
#                 "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
#                 "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max"},
#                 timeout=15)
#             r.raise_for_status()
#             return r.json()
#         try:
#             w = get_weather(*REGIONS[region])
#             cur, d = w["current"], w["daily"]
#             m1, m2, m3, m4 = st.columns(4)
#             m1.metric("Température", f"{round(cur['temperature_2m'])} °C")
#             m2.metric("Humidité", f"{round(cur['relative_humidity_2m'])} %")
#             m3.metric("Vent", f"{round(cur['wind_speed_10m'])} km/h")
#             m4.metric("Pluie", f"{cur['precipitation']:.1f} mm")
#             st.dataframe({"Jour": d["time"], "Min °C": d["temperature_2m_min"], "Max °C": d["temperature_2m_max"],
#                           "Pluie (mm)": d["precipitation_sum"], "Prob. pluie %": d["precipitation_probability_max"]},
#                          width="stretch", hide_index=True)
#             st.caption("Source : Open-Meteo • Prévisions indicatives")
#         except Exception as exc:
#             st.warning(f"Données météo indisponibles : {type(exc).__name__}: {exc}")
#         q = st.text_input("Votre commune et votre question météo")
#         if st.button("Demander à AgriChat", type="primary") and q.strip():
#             st.session_state.pending_prompt = "Météo agricole : " + q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     # ------------------------- À PROPOS -------------------------
#     elif page.startswith("À propos"):
#         st.markdown("## ℹ️ À propos d'AgriChat Sénégal AI")
#         st.write("Assistant conversationnel agricole multilingue (français, wolof, anglais) développé avec "
#                  "Streamlit, BGE-M3, Qdrant et un modèle de langage via API compatible OpenAI.")
#         st.warning("Prototype de démonstration : il n'est pas présenté comme un service officiellement agréé par le "
#                    "Ministère. Les recommandations doivent être vérifiées par les services techniques compétents.")

#     # ------------------------- AUTRES PAGES -------------------------
#     elif page in PAGE_FORMS:
#         title, desc, ph, prefix = PAGE_FORMS[page]
#         st.markdown(f"## {title}")
#         st.write(desc)
#         q = st.text_area("Votre question", placeholder=ph)
#         if st.button("Demander à AgriChat", type="primary") and q.strip():
#             st.session_state.pending_prompt = prefix + q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

# # =========================== DIAGNOSTIC ===========================
# with st.expander("🔧 Diagnostic des connexions"):
#     for label, key in [("Configuration (clés)", "config_ok"), ("LLM de chat", "llm_ok"),
#                        ("BGE-M3 (embeddings)", "bge_ok"), ("Qdrant", "qdrant_ok"), ("Moteur de réponse", "agent_ok")]:
#         st.write(f"{label} :", "✅" if services[key] else "❌")
#     for _n in SECRET_NAMES:
#         st.write(f"- {_n} :", "✅ présent" if os.getenv(_n) else "❌ absent")
#     st.write("Reconnaissance vocale Groq Whisper :", "✅ prête" if groq_client else "❌ non configurée (GROQ_API_KEY ou clé LLM Groq requise)")
#     st.write("Modèle STT :", STT_MODEL)
#     if SECRETS_ERROR:
#         st.error(f"Lecture des Secrets impossible : {SECRETS_ERROR}")
#     st.write("Modèle :", MODEL_CHAT, "| Collection :", COLLECTION, "| Vecteurs :", services["points"],
#              "| Top-K :", RAG_TOP_K)
#     for e in services["errors"]:
#         st.error(e)
#     c_a, c_b = st.columns(2)
#     with c_a:
#         if st.button("▶ Tester embeddings + LLM (mesure les temps)") and ONLINE:
#             for name, ok, info in run_connection_tests():
#                 (st.success if ok else st.error)(f"{name} : {info}")
#     with c_b:
#         if st.button("Réinitialiser les connexions"):
#             st.cache_resource.clear()
#             st.cache_data.clear()
#             st.rerun()

# st.markdown('<div class="disclaimer">AgriChat Sénégal AI • Prototype de démonstration • '
#             'Les conseils techniques doivent être vérifiés auprès des services compétents.</div>',
#             unsafe_allow_html=True)
# Fin 2
# import os
# import re
# import uuid
# import html
# import time
# import base64
# import logging
# import hashlib
# import json
# from pathlib import Path
# from datetime import datetime
# from zoneinfo import ZoneInfo

# import requests
# import streamlit as st
# import streamlit.components.v1 as components
# from langchain_core.embeddings import Embeddings

# # La dépendance Groq est facultative au démarrage : le reste de l'application
# # reste utilisable même si la clé vocale n'est pas encore configurée.
# try:
#     from groq import Groq
# except ImportError:
#     Groq = None

# log = logging.getLogger("agrichat")

# # =========================== SECRETS ===========================
# SECRETS_ERROR = None
# SECRET_NAMES = [
#     "QDRANT_URL", "QDRANT_API_KEY", "QDRANT_COLLECTION",
#     "EMBED_API_KEY", "EMBED_BASE_URL", "EMBED_MODEL",
#     "LLM_API_KEY", "LLM_BASE_URL", "LLM_MODEL", "RAG_TOP_K", "GROQ_API_KEY",
# ]
# for _n in SECRET_NAMES:
#     try:
#         if _n in st.secrets:
#             os.environ[_n] = str(st.secrets[_n]).strip().strip('"').strip("'")
#     except Exception as exc:
#         SECRETS_ERROR = f"{type(exc).__name__}: {exc}"

# st.set_page_config(page_title="AgriChat Sénégal AI", page_icon="🌱",
#                    layout="wide", initial_sidebar_state="collapsed")

# # =========================== CONFIG ===========================
# EMBED_API_KEY = os.getenv("EMBED_API_KEY", "").strip()
# EMBED_BASE_URL = os.getenv("EMBED_BASE_URL", "https://api.siliconflow.com/v1").rstrip("/")
# EMBED_MODEL = os.getenv("EMBED_MODEL", "BAAI/bge-m3")
# LLM_API_KEY = os.getenv("LLM_API_KEY", "").strip()
# LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1").rstrip("/")
# MODEL_CHAT = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
# QDRANT_URL = os.getenv("QDRANT_URL", "").strip()
# QDRANT_API_KEY = os.getenv("QDRANT_API_KEY", "").strip()
# COLLECTION = os.getenv("QDRANT_COLLECTION", "Agrichat")
# try:
#     RAG_TOP_K = int(os.getenv("RAG_TOP_K", "3"))
# except ValueError:
#     RAG_TOP_K = 3

# EMBED_TIMEOUT = 20      # secondes
# LLM_TIMEOUT = 30        # secondes
# LLM_MAX_TOKENS = 700
# HISTORY_MESSAGES = 6    # derniers messages envoyés au modèle

# # =========================== CONFIGURATION VOCALE ===========================
# GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
# if not GROQ_API_KEY and "api.groq.com" in LLM_BASE_URL.lower():
#     GROQ_API_KEY = LLM_API_KEY  # Réutilise la clé du LLM si le fournisseur est Groq.
# # Le modèle complet est essayé en premier : certaines organisations bloquent
# # whisper-large-v3-turbo mais autorisent whisper-large-v3.
# STT_MODEL = os.getenv("GROQ_STT_MODEL", "whisper-large-v3").strip()
# STT_FALLBACK_MODELS = [m.strip() for m in os.getenv(
#     "GROQ_STT_FALLBACK_MODELS", ""
# ).split(",") if m.strip()]
# STT_MODELS = list(dict.fromkeys([STT_MODEL, *STT_FALLBACK_MODELS]))
# STT_MAX_BYTES = 25 * 1024 * 1024  # limite pratique d'envoi audio : 25 Mo

# groq_client = None
# if Groq is not None and GROQ_API_KEY:
#     try:
#         groq_client = Groq(api_key=GROQ_API_KEY, timeout=60, max_retries=2)
#     except Exception as exc:
#         log.warning("Initialisation Groq impossible : %s: %s", type(exc).__name__, exc)


# class STTModelPermissionError(RuntimeError):
#     """Tous les modèles Whisper configurés sont interdits pour l'organisation."""


# def _is_model_permission_error(exc: Exception) -> bool:
#     """Reconnaît le blocage d'un modèle par les permissions Groq."""
#     message = str(exc).lower()
#     status = getattr(exc, "status_code", None)
#     body = getattr(exc, "body", None)
#     if body:
#         message += " " + str(body).lower()
#     return (
#         status == 403
#         or "model_permission_blocked_org" in message
#         or ("blocked at the organization level" in message)
#         or ("model" in message and "permission" in message and "403" in message)
#     )


# def transcribe_audio(audio_file) -> str:
#     """Transcrit l'audio avec Groq Whisper et essaie les modèles de secours.

#     Le français et l'anglais sont généralement bien pris en charge. La qualité
#     du wolof dépend du modèle et peut nécessiter une vérification de la transcription.
#     """
#     if groq_client is None:
#         raise RuntimeError(
#             "Reconnaissance vocale indisponible : installez `groq` et configurez GROQ_API_KEY."
#         )
#     if audio_file is None:
#         return ""

#     audio_bytes = audio_file.getvalue()
#     if not audio_bytes:
#         return ""
#     if len(audio_bytes) > STT_MAX_BYTES:
#         raise ValueError("L'enregistrement dépasse 25 Mo. Faites un enregistrement plus court.")

#     mime_type = (getattr(audio_file, "type", None) or "audio/wav").lower()
#     mime_to_ext = {
#         "audio/wav": "wav", "audio/x-wav": "wav", "audio/webm": "webm",
#         "audio/ogg": "ogg", "audio/mpeg": "mp3", "audio/mp3": "mp3",
#         "audio/mp4": "m4a", "audio/x-m4a": "m4a",
#     }
#     extension = mime_to_ext.get(mime_type, "wav")
#     audio_payload = (f"agrichat_question.{extension}", audio_bytes, mime_type)
#     prompt = (
#         "Contexte agricole au Sénégal. Termes possibles : arachide, mil, maïs, "
#         "riz, niébé, horticulture, irrigation, semences, engrais, ravageurs, "
#         "pluviométrie, élevage. Transcrire fidèlement les paroles dans la langue "
#         "effectivement parlée, sans les traduire."
#     )

#     permission_errors = []
#     for model_name in STT_MODELS:
#         try:
#             result = groq_client.audio.transcriptions.create(
#                 file=audio_payload,
#                 model=model_name,
#                 response_format="json",
#                 temperature=0.0,
#                 prompt=prompt,
#             )
#             # Mémorise le modèle qui a réellement fonctionné pour le diagnostic.
#             global STT_MODEL
#             STT_MODEL = model_name
#             return (getattr(result, "text", "") or "").strip()
#         except Exception as exc:
#             if _is_model_permission_error(exc):
#                 permission_errors.append(model_name)
#                 log.warning("Modèle Whisper %s interdit par l'organisation Groq.", model_name)
#                 continue
#             # Les erreurs de clé, quota, réseau ou format ne doivent pas être
#             # masquées par un essai automatique d'un autre modèle.
#             raise

#     raise STTModelPermissionError(
#         "Groq refuse tous les modèles Whisper configurés : "
#         + ", ".join(permission_errors)
#         + ". Il faut autoriser au moins un modèle dans les paramètres de l'organisation : "
#         "https://console.groq.com/settings/limits. "
#         "Si vous ne gérez pas cette organisation, demandez à son administrateur "
#         "d'autoriser whisper-large-v3. Vous pouvez aussi définir GROQ_STT_MODEL "
#         "avec un modèle autorisé."
#     )


# def render_speech_player(answer: str, language: str) -> None:
#     """Ajoute un lecteur vocal navigateur, sans moteur TTS externe."""
#     if not answer or not answer.strip():
#         return

#     language_codes = {
#         "Français": "fr-FR",
#         "Wolof": "wo-SN",
#         "English": "en-US",
#     }
#     voice_code = language_codes.get(language, "fr-FR")
#     text_json = json.dumps(answer, ensure_ascii=False).replace("</", "<\\/")
#     lang_json = json.dumps(voice_code)

#     player_html = """
#     <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;
#                 font-family:Arial,sans-serif;padding:6px 0">
#       <button id="agriSpeak" style="background:#087b37;color:#fff;border:0;
#         border-radius:22px;padding:11px 18px;font-weight:700;cursor:pointer">
#         🔊 Écouter la réponse
#       </button>
#       <button id="agriStop" style="background:#eef2f1;color:#17452b;border:1px solid #cfe0d4;
#         border-radius:22px;padding:10px 15px;font-weight:600;cursor:pointer">
#         ⏹ Arrêter
#       </button>
#       <span id="agriVoiceStatus" style="font-size:12px;color:#52665a"></span>
#     </div>
#     <script>
#     (() => {
#       const text = __TEXT__;
#       const lang = __LANG__;
#       const speak = document.getElementById("agriSpeak");
#       const stop = document.getElementById("agriStop");
#       const status = document.getElementById("agriVoiceStatus");
#       if (!speak || !stop || !status) return;

#       speak.addEventListener("click", () => {
#         if (!("speechSynthesis" in window) ||
#             typeof SpeechSynthesisUtterance === "undefined") {
#           status.textContent = "La synthèse vocale n'est pas prise en charge par ce navigateur.";
#           return;
#         }
#         window.speechSynthesis.cancel();
#         const utterance = new SpeechSynthesisUtterance(text);
#         utterance.lang = lang;
#         utterance.rate = 0.95;
#         utterance.pitch = 1.0;

#         const prefix = lang.toLowerCase().split("-")[0];
#         const voices = window.speechSynthesis.getVoices();
#         const matchingVoice = voices.find(v =>
#           (v.lang || "").toLowerCase().startsWith(prefix)
#         );
#         if (matchingVoice) {
#           utterance.voice = matchingVoice;
#           status.textContent = "Voix : " + matchingVoice.name;
#         } else if (prefix === "wo") {
#           status.textContent = "Voix wolof non installée : résultat non garanti.";
#         } else {
#           status.textContent = "Voix demandée non trouvée ; voix par défaut du navigateur.";
#         }

#         utterance.onstart = () => { status.textContent = "Lecture en cours…"; };
#         utterance.onend = () => { status.textContent = "Lecture terminée."; };
#         utterance.onerror = (event) => {
#           status.textContent = "Erreur de lecture : " + (event.error || "inconnue");
#         };
#         window.speechSynthesis.speak(utterance);
#       });

#       stop.addEventListener("click", () => {
#         if ("speechSynthesis" in window) window.speechSynthesis.cancel();
#         status.textContent = "Lecture arrêtée.";
#       });
#     })();
#     </script>
#     """
#     player_html = player_html.replace("__TEXT__", text_json).replace("__LANG__", lang_json)
#     components.html(player_html, height=68, scrolling=False)



# APP_DIR = Path(__file__).resolve().parent
# ASSETS = APP_DIR / "assets"
# CARDS_DIR = ASSETS / "service_cards"
# DAKAR = ZoneInfo("Africa/Dakar")


# @st.cache_data(show_spinner=False)
# def b64_uri(path_str: str, mime: str) -> str:
#     """Lit et encode une image UNE seule fois (mise en cache)."""
#     p = Path(path_str)
#     if p.exists():
#         return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode("ascii")
#     return ""


# def first_existing(*names):
#     for n in names:
#         p = APP_DIR / n
#         if p.exists():
#             return p
#     return None


# _profile = first_existing("profile_dieng.webp", "profile_dieng.jpg", "profile_dieng.png")
# PROFILE_URI = b64_uri(str(_profile), "image/webp") if _profile else ""
# ROBOT_URI = b64_uri(str(ASSETS / "robot.png"), "image/png")
# HEADER_RIGHT_URI = b64_uri(str(ASSETS / "header_right.jpg"), "image/jpeg")
# FOOT_URI = b64_uri(str(ASSETS / "sidebar_foot.jpg"), "image/jpeg")
# MAIS_URI = b64_uri(str(ASSETS / "mais.webp"), "image/webp")
# CREST_URI = b64_uri(str(ASSETS / "crest.png"), "image/png")

# CARD_FILES = ["conseils_cultures", "elevage", "maladies_cultures",
#               "meteo_agricole", "programmes_subventions"]


# @st.cache_data(show_spinner=False)
# def find_card_image(i):
#     """Cherche l'image par nom (toute extension), sinon par ordre alphabétique."""
#     exts = (".webp", ".png", ".jpg", ".jpeg", ".avif")
#     if not CARDS_DIR.exists():
#         return None
#     for ext in exts:
#         for p in CARDS_DIR.iterdir():
#             if p.name.lower() == f"{CARD_FILES[i]}{ext}":
#                 return str(p)
#     files = sorted(p for p in CARDS_DIR.iterdir() if p.suffix.lower() in exts)
#     return str(files[i]) if i < len(files) else None


# LANGS = {
#     "Français": {
#         "placeholder": "Écrivez votre question ici... (ex. : culture, élevage, maladie, subvention...)",
#         "welcome": "Bonjour ! Je suis <b>AgriChat Sénégal AI</b> 🌿<br>Votre assistant agricole intelligent.<br>Comment puis-je vous aider aujourd’hui ?",
#         "explore": "Explorez les services AgriChat :",
#         "today": "Aujourd’hui",
#         "cards": [
#             ("Conseils cultures", "Donne-moi des conseils pour bien cultiver au Sénégal."),
#             ("Élevage & santé animale", "Quels sont les conseils pour l'élevage et la santé animale au Sénégal ?"),
#             ("Maladies des cultures", "Quelles sont les maladies fréquentes des cultures au Sénégal et comment les prévenir ?"),
#             ("Météo & Alerte", "Comment la météo influence-t-elle le calendrier agricole au Sénégal ?"),
#             ("Programmes & Subventions", "Quels sont les programmes et subventions agricoles disponibles au Sénégal ?"),
#         ],
#         "instruction": "Réponds en français clair, simple et professionnel. Structure la réponse en points courts commençant par « - » avec le titre en gras (**Titre** : explication).",
#     },
#     "Wolof": {
#         "placeholder": "Bindal sa laaj fii... (mbay, bey, mala, garab, ndimbal)",
#         "welcome": "Asalaam maalekum ! Man <b>AgriChat Sénégal AI</b> laa 🌿<br>Maa ngi fi ngir dimbali leen ci mbay mi.<br>Lan nga bëgg xam tey ?",
#         "explore": "Xoolal liggéeyu AgriChat yi :",
#         "today": "Tey",
#         "cards": [
#             ("Ndimbal ci mbay", "Jox ma ndigal yu ma mën a jëfandikoo ngir mbay ci Senegaal."),
#             ("Mala & wér-gu-yaram", "Ndax ana ndigal yi ci mala ak wér-gu-yaramu mala ?"),
#             ("Jàngoro yi", "Ana jàngoro yi gën a am ci mbay ak naka lañu leen mën a bañ ?"),
#             ("Jamono & Artu", "Naka la jamono ji tax mbay ci Senegaal ?"),
#             ("Ndimbal & Programmes", "Ana programmes ak ndimbal yu mbay yi am ci Senegaal ?"),
#         ],
#         "instruction": "Tontu ci wolof bu leer te yomb, ak liste yu gàtt yu tàmbali ak « - ». Si tu ne peux pas garantir une réponse fiable en wolof, précise-le et réponds en français.",
#     },
#     "English": {
#         "placeholder": "Type your question here... (e.g. crop, livestock, disease, grant...)",
#         "welcome": "Hello! I’m <b>AgriChat Sénégal AI</b> 🌿<br>Your intelligent agricultural assistant.<br>How can I help you today?",
#         "explore": "Explore AgriChat services:",
#         "today": "Today",
#         "cards": [
#             ("Crop advice", "Give me advice to grow crops well in Senegal."),
#             ("Livestock & animal health", "What is your advice on livestock and animal health in Senegal?"),
#             ("Crop diseases", "What are the common crop diseases in Senegal and how can I prevent them?"),
#             ("Weather & Alerts", "How does the weather affect the farming calendar in Senegal?"),
#             ("Programmes & Grants", "Which agricultural programmes and grants are available in Senegal?"),
#         ],
#         "instruction": "Answer in clear, simple and professional English. Structure the answer as short points starting with '- ' and a bold title (**Title**: explanation).",
#     },
# }

# PAGES = [
#     ("Discussion (Chatbot)", "💬"),
#     ("Conseils agricoles", "🌱"),
#     ("Élevage & Santé animale", "🐄"),
#     ("Maladies des cultures", "🍃"),
#     ("Météo & Alerte", "⛅"),
#     ("Calendrier agricole", "🗓️"),
#     ("Prix des marchés", "📊"),
#     ("Subventions & Programmes", "🤲"),
#     ("Documents & Guides", "📖"),
#     ("À propos d'AgriChat", "ⓘ"),
# ]

# PAGE_FORMS = {
#     "Conseils agricoles": ("🌱 Conseils agricoles", "Cultures, sols, semences, fertilisation, irrigation, ravageurs.",
#                            "Ex. : Comment préparer le sol pour l'arachide ?", ""),
#     "Élevage & Santé animale": ("🐄 Élevage & Santé animale", "Bovins, ovins, caprins, volaille, alimentation et prévention.",
#                                 "Décrivez votre question sur l'élevage", "Élevage : "),
#     "Maladies des cultures": ("🍃 Maladies des cultures", "Décrivez les symptômes, la culture et votre commune.",
#                               "Ex. : feuilles de maïs avec taches jaunes à Kaolack", "Maladies des cultures : "),
#     "Calendrier agricole": ("🗓️ Calendrier agricole", "Culture, région et période concernées.",
#                             "Ex. : Calendrier du mil à Diourbel", "Calendrier agricole : "),
#     "Prix des marchés": ("📊 Prix des marchés", "Aucune source de prix en temps réel n'est connectée : les réponses sont indicatives.",
#                          "Produit et marché concernés", "Prix des marchés : "),
#     "Subventions & Programmes": ("🤲 Subventions & Programmes", "Programmes, aides et subventions agricoles disponibles.",
#                                  "Ex. : Quelles aides pour acheter des semences ?", "Subventions et programmes agricoles : "),
#     "Documents & Guides": ("📖 Documents & Guides", "Interrogez les documents agricoles indexés dans la base Qdrant.",
#                            "Que souhaitez-vous retrouver dans les guides ?", ""),
# }

# SYSTEM_PROMPT = """
# Tu es AgriChat Sénégal AI, un assistant intelligent spécialisé dans l'agriculture et le développement rural au Sénégal.

# Missions : accompagner les agriculteurs sénégalais ; informer sur les cultures, sols, semences, fertilisation ;
# expliquer les maladies des plantes et leur prévention ; conseiller sur l'irrigation et les pratiques durables ;
# aider à retrouver les informations agricoles disponibles.

# Règles :
# 1. Les extraits de la base documentaire te sont fournis dans le message de l'utilisateur : appuie-toi dessus en priorité.
# 2. Ne prétends pas qu'une information figure dans les documents si elle n'apparaît pas dans les extraits.
# 3. Ne fabrique jamais de statistiques, de prix ou de références.
# 4. Distingue clairement les informations retrouvées des connaissances générales.
# 5. Réponds dans la langue de l'utilisateur : français, wolof ou anglais.
# 6. Utilise un langage simple, pédagogique et professionnel.
# 7. Pour les situations phytosanitaires ou vétérinaires complexes, recommande de consulter un spécialiste.
# 8. Format : une phrase d'introduction, puis des points courts « - **Titre** : explication ».
# """

# GREETING = re.compile(
#     r"^\s*(bonjour|bonsoir|salut|hello|hi|coucou|asalaam|salaam|nanga def|merci|thanks?|thank you|"
#     r"comment (vous )?(allez|ça va|ca va)|ça va|ca va)\b.{0,30}$", re.I)

# # =========================== STYLE ===========================
# STYLE = """
# <style>
# @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');
# html,body,[class*="css"]{font-family:Inter,sans-serif}
# #MainMenu,footer,[data-testid="stToolbar"],[data-testid="stDecoration"]{visibility:hidden;height:0}
# header[data-testid="stHeader"]{background:transparent;height:0}
# .stApp{background:linear-gradient(135deg,#e9f6ec 0%,#f6fcf7 50%,#e3f1e6 100%)}
# .block-container{max-width:1500px!important;padding:.6rem .9rem 1.5rem!important}

# /* ---------- Bandeau institutionnel ---------- */
# .gov-banner{position:relative;display:flex;align-items:center;gap:16px;height:92px;padding:6px 22px;
#  border-radius:18px 18px 0 0;overflow:hidden;color:#fff;
#  background:linear-gradient(90deg,#03371f 0%,#054a28 45%,#0a5e2f 100%)}
# .gov-banner .right-img{position:absolute;right:0;top:0;height:100%;width:52%;
#  background-size:cover;background-position:left center;
#  -webkit-mask-image:linear-gradient(90deg,transparent 0,#000 30%);mask-image:linear-gradient(90deg,transparent 0,#000 30%)}
# .gov-banner>*:not(.right-img){position:relative;z-index:2}
# .gov-crest{width:64px;height:64px;object-fit:contain;border-radius:50%;background:#fff;padding:2px}
# .gov-crest-fb{width:64px;height:64px;border-radius:50%;background:#fff;display:grid;place-items:center;font-size:30px}
# .gov-rep b{display:block;font-size:20px;font-weight:800;letter-spacing:.2px;line-height:1.1}
# .gov-rep span{font-size:15px;opacity:.95}
# .gov-sep{width:1px;height:58px;background:#ffffff80}
# .gov-min{font-size:17px;font-weight:700;line-height:1.2;max-width:320px}
# .gov-leaf{font-size:40px}

# /* ---------- Colonne gauche ---------- */
# .st-key-left_sidebar{background:linear-gradient(180deg,#0a6a34 0%,#04462a 45%,#033a22 100%)!important;
#  border-radius:0 0 0 18px!important;padding:20px 12px 0!important;color:#fff!important;overflow:hidden;
#  min-height:880px}
# .st-key-left_sidebar [data-testid="stVerticalBlock"]{gap:.3rem!important}
# .brand{display:flex;align-items:center;gap:11px;margin:0 4px}
# .brand-icon{width:64px;height:64px;flex:0 0 64px;border:3px solid #e6d84a;border-radius:50%;display:grid;
#  place-items:center;font-size:34px;background:#0a5a2e}
# .brand-name{font-size:26px;font-weight:800;font-style:italic;line-height:1;letter-spacing:-1px;color:#fff}
# .brand-ver{display:inline-block;margin-top:4px;font-size:12px;font-weight:700;font-style:normal;
#  background:#0d8a3c;border:1px solid #7fe36a;color:#fff;border-radius:9px;padding:0 9px}
# .brand-desc{font-size:15px;line-height:1.35;margin:14px 6px 14px;color:#f2faf1}
# .st-key-left_sidebar [data-testid="stButton"]{margin:0!important}
# .st-key-left_sidebar [data-testid="stButton"]>button{width:100%!important;min-height:44px!important;
#  justify-content:flex-start!important;text-align:left!important;padding:6px 12px!important;
#  background:transparent!important;border:1px solid transparent!important;border-radius:14px!important;
#  color:#fff!important;font-size:15px!important;font-weight:500!important;box-shadow:none!important}
# .st-key-left_sidebar [data-testid="stButton"]>button:hover{background:#ffffff16!important}
# .st-key-left_sidebar [data-testid="stButton"]>button[kind="primary"]{
#  background:linear-gradient(180deg,#9be32e,#3cc02a)!important;border:2px solid #d3f56a!important;
#  color:#0a3d1a!important;font-weight:800!important;box-shadow:0 4px 12px #00000030!important}
# .side-sep{height:1px;background:#ffffff40;margin:8px 10px}
# .st-key-lang_switch{margin-top:6px}
# .st-key-lang_switch [data-testid="stHorizontalBlock"]{gap:4px!important}
# .st-key-lang_switch button{min-height:34px!important;padding:2px 2px!important;font-size:12px!important;
#  border-radius:18px!important;justify-content:center!important;text-align:center!important;
#  border:1px solid #ffffff55!important;white-space:nowrap!important}
# .side-foot{margin:10px -12px 0;height:230px;background-size:cover;background-position:center bottom}

# /* ---------- Panneau principal ---------- */
# .main-hero{display:flex;align-items:center;gap:6px;min-height:200px;padding:6px 26px 6px 4px;
#  background:linear-gradient(180deg,#e9f8ea,#f3fbf3);border-bottom:1px solid #cfe8d2;position:relative;overflow:hidden}
# .hero-robot{height:200px;width:290px;flex:0 0 290px;object-fit:cover;object-position:center;
#  -webkit-mask-image:linear-gradient(90deg,#000 80%,transparent);mask-image:linear-gradient(90deg,#000 80%,transparent)}
# .hero-robot-fb{font-size:110px;width:290px;text-align:center}
# .hero-text{flex:1;min-width:0;text-align:center}
# .hero-title{font-size:clamp(34px,4.4vw,62px);font-weight:900;font-style:italic;color:#064a1f;
#  letter-spacing:-2px;line-height:1.05;margin:0}
# .hero-title i{color:#2aa84a;font-style:normal;font-size:.55em;vertical-align:top}
# .hero-pill{display:inline-flex;align-items:center;gap:10px;background:linear-gradient(90deg,#0b7a30,#1c9a3e);
#  color:#fff;border-radius:30px;padding:4px 30px 4px 12px;font-size:clamp(16px,1.8vw,26px);font-weight:800;margin:4px 0 8px}
# .hero-pill span{background:#fff;border-radius:10px;padding:2px 6px;font-size:.8em}
# .hero-desc{font-size:clamp(12px,1.25vw,17px);font-weight:500;color:#12351f;line-height:1.35}
# .hero-badge{position:absolute;right:22px;top:20px;display:flex;align-items:center;gap:9px;background:#fff;
#  border-radius:14px;padding:7px 12px;box-shadow:0 4px 14px #0a43261f;font-size:13px;font-weight:700;color:#10301c;line-height:1.15}
# .hero-badge .flag{display:flex;width:50px;height:36px;border-radius:5px;overflow:hidden}
# .hero-badge .flag i{flex:1}.hero-badge .ok{background:#16a34a;color:#fff;border-radius:50%;width:22px;height:22px;display:grid;place-items:center;font-size:13px}

# .st-key-chat_shell{background:#fff!important;border:1px solid #dcebdf!important;border-radius:22px!important;
#  padding:14px 16px 10px!important;margin-top:-6px;box-shadow:0 10px 28px #0a452514!important}
# .st-key-chat_messages{background:#fff!important;border:0!important;padding:4px 6px!important}
# .st-key-chat_messages [data-testid="stVerticalBlock"]{gap:.35rem!important}

# .row-bot{display:flex;gap:14px;align-items:flex-start;margin:4px 0 8px}
# .av-bot{width:68px;height:68px;flex:0 0 68px;border-radius:50%;background:#f1f6f4;overflow:hidden;
#  box-shadow:0 3px 10px #0a43261f;display:grid;place-items:center;font-size:34px}
# .bot-main{min-width:0;flex:1}
# .bot-head{display:flex;justify-content:space-between;align-items:center;font-size:16px;font-weight:700;color:#14281c;margin-bottom:6px}
# .bot-head .vf{display:inline-grid;place-items:center;background:#16a34a;color:#fff;border-radius:50%;width:19px;height:19px;font-size:12px;margin-left:8px}
# .bot-head .when{font-size:14px;font-weight:500;color:#5e6b63}
# .b-bot{display:inline-block;max-width:100%;background:#eef2f1;border:1px solid #e1e8e5;border-radius:6px 20px 20px 20px;
#  padding:10px 24px 10px 26px;font-size:16px;line-height:1.4;color:#18261e;overflow-wrap:anywhere}
# .b-bot ul{list-style:none;margin:6px 0 0;padding:0}
# .b-bot li{display:flex;gap:9px;align-items:flex-start;font-size:15px;line-height:1.35;margin:3px 0}
# .b-bot li:before{content:"✓";flex:0 0 22px;height:22px;border-radius:50%;background:#16a34a;color:#fff;font-size:13px;font-weight:900;display:grid;place-items:center;margin-top:0}
# .ans-wrap{display:flex;gap:14px;align-items:center}
# .ans-img{width:320px;max-width:34%;border-radius:14px;object-fit:cover;align-self:center}

# .row-user{display:flex;justify-content:flex-end;align-items:flex-start;gap:10px;margin:8px 0 0}
# .b-user{background:#d9f5d7;border:1px solid #c3ecc2;border-radius:20px 20px 6px 20px;padding:12px 26px;font-size:16px;color:#16331d;max-width:78%;overflow-wrap:anywhere}
# .av-user{width:56px;height:56px;border-radius:50%;border:3px solid #fff;box-shadow:0 3px 10px #0a43262c;flex:0 0 56px;
#  background-size:cover;background-position:center}
# .av-user-fb{width:56px;height:56px;border-radius:50%;background:#087b3c;color:#fff;display:grid;place-items:center;font-weight:900;flex:0 0 56px}
# .u-time{text-align:right;font-size:13px;color:#5e7a68;margin:2px 66px 6px 0}
# .u-time b{color:#1aa04c}

# .typing-bubble{display:inline-flex;gap:6px;background:#eef2f1;border-radius:6px 18px 18px 18px;padding:14px 18px}
# .typing-bubble i{width:8px;height:8px;border-radius:50%;background:#159b43;animation:bounce 1.05s infinite}
# .typing-bubble i:nth-child(2){animation-delay:.16s}.typing-bubble i:nth-child(3){animation-delay:.32s}
# @keyframes bounce{0%,60%,100%{transform:translateY(0);opacity:.35}30%{transform:translateY(-6px);opacity:1}}

# /* cartes de services */
# .cards-title{font-weight:800;color:#064a27;font-size:14px;margin:10px 0 4px 4px}
# .st-key-chat_messages [data-testid="stHorizontalBlock"]{gap:10px!important}
# .st-key-chat_messages [data-testid="stVerticalBlockBorderWrapper"]{
#  background:linear-gradient(180deg,#f4fff4,#d6f1d4)!important;border:2px solid #fff!important;
#  border-radius:16px!important;box-shadow:0 4px 14px #0a45262a!important;padding:6px 6px 0!important}
# .st-key-chat_messages [data-testid="stImage"] img{height:122px!important;width:100%!important;object-fit:cover!important;border-radius:10px!important}
# .st-key-chat_messages [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlock"]{gap:.2rem!important}
# .st-key-chat_messages [data-testid="stVerticalBlockBorderWrapper"] button{min-height:44px!important;
#  background:transparent!important;border:0!important;box-shadow:none!important;color:#0b2d17!important;
#  font-size:15px!important;font-weight:800!important;line-height:1.1!important;white-space:normal!important}
# .st-key-chat_messages [data-testid="stVerticalBlockBorderWrapper"] button:hover{color:#087b3c!important}

# /* actions sous la réponse */
# .st-key-actions [data-testid="stHorizontalBlock"]{gap:10px!important;align-items:center}
# .st-key-actions button,.st-key-actions [data-testid="stDownloadButton"] button{
#  min-height:38px!important;border-radius:22px!important;background:#fff!important;border:1px solid #cfe7d4!important;
#  color:#0b7a36!important;font-size:14px!important;font-weight:600!important;padding:2px 16px!important;
#  box-shadow:0 2px 6px #0a45260f!important;white-space:nowrap!important}
# .st-key-actions button:hover{background:#effaf0!important}

# /* barre de saisie */
# .st-key-chat_shell [data-testid="stForm"]{border:0!important;padding:0!important;margin-top:4px}
# .st-key-chat_shell [data-testid="stForm"] [data-testid="stHorizontalBlock"]{align-items:center;gap:.4rem}
# .st-key-chat_shell div[data-testid="stTextInput"] input{min-height:52px!important;border-radius:28px!important;
#  border:1px solid #d6e5da!important;background:#fff!important;padding-left:20px!important;font-size:15px!important}
# .st-key-chat_shell [data-testid="stFormSubmitButton"] button{min-height:50px!important;border-radius:28px!important;
#  background:linear-gradient(145deg,#1aa84a,#087a37)!important;color:#fff!important;border:0!important;
#  font-size:22px!important;font-weight:900!important;box-shadow:0 5px 14px #087b3740!important}
# .ico{font-size:22px;color:#445a4c;text-align:center;opacity:.8;padding-top:6px}
# .disclaimer{text-align:center;color:#607a64;font-size:11px;margin-top:10px}

# @media(max-width:900px){
#  .gov-banner{height:auto;min-height:70px;padding:8px 10px;gap:8px;border-radius:12px 12px 0 0}
#  .gov-rep b{font-size:12px}.gov-rep span{font-size:10px}.gov-min{font-size:11px}.gov-crest,.gov-crest-fb{width:40px;height:40px}.gov-leaf{display:none}
#  .main-hero{flex-direction:column;padding:10px}.hero-robot{width:100%;height:140px;flex-basis:auto}.hero-badge{position:static;margin-top:8px}
#  .st-key-left_sidebar{min-height:0!important;border-radius:14px!important}
#  .st-key-chat_messages [data-testid="stHorizontalBlock"]{flex-wrap:wrap}
#  .st-key-chat_messages [data-testid="column"]{min-width:30%!important;flex:1 1 30%!important}
#  .b-bot,.b-user{font-size:13px}.ans-wrap{flex-direction:column}.ans-img{max-width:100%;width:100%}
# }
# </style>
# """
# st.markdown(STYLE, unsafe_allow_html=True)


# VOICE_UI_STYLE = """
# <style>
# /* Zone de composition plus proche d'une application de messagerie */
# .st-key-chat_shell [data-testid="stForm"] {
#   background: #f7fbf8 !important;
#   border: 1px solid #dcebe0 !important;
#   border-radius: 22px !important;
#   padding: 10px 12px !important;
#   margin-top: 12px !important;
# }
# .st-key-chat_shell [data-testid="stForm"] input {
#   background: #fff !important;
#   border: 1px solid #dce9df !important;
#   border-radius: 18px !important;
#   min-height: 52px !important;
# }
# .st-key-chat_shell [data-testid="stFormSubmitButton"] button {
#   min-width: 54px !important;
#   min-height: 52px !important;
#   border-radius: 17px !important;
#   font-size: 22px !important;
# }
# /* Carte microphone */
# .st-key-voice_panel {
#   margin-top: 14px !important;
#   padding: 16px 18px !important;
#   border: 1px solid #cfe6d5 !important;
#   border-radius: 20px !important;
#   background: linear-gradient(135deg,#f4fff6 0%,#e8f6ec 100%) !important;
#   box-shadow: 0 8px 22px rgba(13,83,39,.08) !important;
# }
# .st-key-voice_panel [data-testid="stAudioInput"] {
#   background: #fff !important;
#   border: 1px solid #cfe3d4 !important;
#   border-radius: 16px !important;
#   padding: 12px 14px !important;
# }
# .st-key-voice_panel [data-testid="stAudioInput"] button {
#   border-radius: 999px !important;
# }
# .st-key-voice_panel [data-testid="stAudioInput"] label {
#   color: #174a2a !important;
#   font-weight: 700 !important;
# }
# .st-key-voice_reply_panel {
#   margin: 12px 0 !important;
#   padding: 14px 16px !important;
#   border: 1px solid #d8e9dc !important;
#   border-radius: 18px !important;
#   background: #fbfefb !important;
# }
# .st-key-voice_reply_panel [data-testid="stSelectbox"] > label {
#   color: #285638 !important;
#   font-weight: 650 !important;
# }
# .voice-section-title {
#   color: #0b5128; font-weight: 800; font-size: 16px;
#   display:flex; align-items:center; gap:9px; margin-bottom:3px;
# }
# .voice-section-subtitle { color:#5b7462; font-size:12px; margin-bottom:10px; }
# .voice-pill {
#   display:inline-flex; align-items:center; gap:6px; padding:5px 10px;
#   border-radius:999px; background:#d9f4df; color:#12632e;
#   font-size:11px; font-weight:800; letter-spacing:.2px;
# }
# @media(max-width:700px) {
#   .st-key-voice_panel,.st-key-voice_reply_panel {padding:12px !important}
#   .st-key-chat_shell [data-testid="stForm"] {padding:7px !important}
# }
# </style>
# """
# st.markdown(VOICE_UI_STYLE, unsafe_allow_html=True)


# # Images utilisées dans les messages : déclarées UNE fois en CSS (au lieu de répéter le base64 à chaque message)
# _img_css = ""
# if ROBOT_URI:
#     _img_css += f".av-bot-img{{background:url({ROBOT_URI}) center 28%/cover no-repeat}}"
# if PROFILE_URI:
#     _img_css += f".av-user-img{{background-image:url({PROFILE_URI})}}"
# if _img_css:
#     st.markdown(f"<style>{_img_css}</style>", unsafe_allow_html=True)

# # =========================== BACKEND ===========================

# @st.cache_resource(show_spinner=False)
# def _http_session():
#     s = requests.Session()
#     s.headers.update({"Content-Type": "application/json"})
#     return s


# class BgeM3Embeddings(Embeddings):
#     """BGE-M3 via API compatible OpenAI (ou Cloudflare Workers AI)."""

#     def _embed(self, inputs):
#         if isinstance(inputs, str):
#             inputs = [inputs]
#         native = EMBED_BASE_URL.endswith("/ai/run")
#         if native:
#             url, payload = f"{EMBED_BASE_URL}/{EMBED_MODEL}", {"text": inputs}
#         else:
#             url, payload = f"{EMBED_BASE_URL}/embeddings", {"model": EMBED_MODEL, "input": inputs}
#         r = _http_session().post(url, headers={"Authorization": f"Bearer {EMBED_API_KEY}"},
#                                  json=payload, timeout=EMBED_TIMEOUT)
#         if r.status_code in (401, 403):
#             raise RuntimeError(f"EMBED_API_KEY refusée ({r.status_code}). {r.text[:200]}")
#         if r.status_code == 402:
#             raise RuntimeError("Crédits insuffisants chez le fournisseur d'embeddings (402).")
#         if r.status_code == 404:
#             raise RuntimeError(f"Endpoint ou modèle introuvable (404) : {url}")
#         if r.status_code == 429:
#             raise RuntimeError("Limite de requêtes atteinte chez le fournisseur d'embeddings (429).")
#         r.raise_for_status()
#         body = r.json()
#         if native:
#             vectors = (body.get("result") or {}).get("data")
#             if not isinstance(vectors, list) or not vectors:
#                 raise RuntimeError(f"Réponse Cloudflare invalide : {str(body)[:300]}")
#             return vectors
#         data = body.get("data")
#         if not isinstance(data, list) or not data:
#             raise RuntimeError(f"Réponse d'embedding invalide : {str(body)[:300]}")
#         return [i["embedding"] for i in sorted(data, key=lambda i: i.get("index", 0))]

#     def embed_query(self, text: str):
#         if not isinstance(text, str) or not text.strip():
#             raise ValueError("Le texte à vectoriser est vide.")
#         return self._embed(text)[0]

#     def embed_documents(self, texts):
#         return self._embed(list(texts)) if texts else []


# @st.cache_resource(show_spinner="Connexion à Qdrant et au modèle de chat...")
# def initialize_agent():
#     """Crée les clients UNE seule fois. Aucun appel de test coûteux au démarrage."""
#     state = {"llm": None, "vectorstore": None, "config_ok": False, "llm_ok": False,
#              "bge_ok": False, "qdrant_ok": False, "agent_ok": False, "points": 0, "errors": []}

#     if not EMBED_API_KEY:
#         state["errors"].append("EMBED_API_KEY est absent des Secrets Streamlit."); return state
#     if not LLM_API_KEY:
#         state["errors"].append("LLM_API_KEY est absent des Secrets Streamlit."); return state
#     if not QDRANT_URL or not QDRANT_API_KEY:
#         state["errors"].append("QDRANT_URL ou QDRANT_API_KEY est absent des Secrets Streamlit."); return state
#     state["config_ok"] = True

#     try:
#         from qdrant_client import QdrantClient
#         from langchain_qdrant import QdrantVectorStore
#         from langchain_openai import ChatOpenAI
#     except Exception as exc:
#         state["errors"].append(f"Import des bibliothèques : {type(exc).__name__}: {exc}"); return state

#     embeddings = BgeM3Embeddings()
#     state["bge_ok"] = True

#     try:
#         client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY, timeout=30, check_compatibility=False)
#         names = [c.name for c in client.get_collections().collections]
#         if COLLECTION not in names:
#             raise RuntimeError(f"Collection '{COLLECTION}' introuvable. Disponibles : {names}")
#         state["points"] = client.get_collection(COLLECTION).points_count or 0
#         # On réutilise le MÊME client (pas de second client, pas de warning de compatibilité)
#         state["vectorstore"] = QdrantVectorStore(client=client, collection_name=COLLECTION, embedding=embeddings)
#         state["qdrant_ok"] = True
#     except Exception as exc:
#         state["errors"].append(f"Qdrant : {type(exc).__name__}: {exc}"); return state

#     try:
#         # Les modèles « gpt-oss » raisonnent avant de répondre : on limite cet effort et on
#         # laisse plus de tokens (la réflexion compte dans max_tokens, sinon la réponse est coupée).
#         is_reasoning = "gpt-oss" in MODEL_CHAT.lower()
#         extra = {"model_kwargs": {"reasoning_effort": "low"}} if is_reasoning else {}
#         state["llm"] = ChatOpenAI(model=MODEL_CHAT, base_url=LLM_BASE_URL, api_key=LLM_API_KEY,
#                                   temperature=0.2, timeout=LLM_TIMEOUT, max_retries=1,
#                                   max_tokens=1500 if is_reasoning else LLM_MAX_TOKENS, **extra)
#         state["llm_ok"] = True
#         state["agent_ok"] = True
#     except Exception as exc:
#         state["errors"].append(f"LLM : {type(exc).__name__}: {exc}")
#     return state


# def run_connection_tests():
#     """Tests manuels (bouton du diagnostic) : embedding + LLM."""
#     out = []
#     try:
#         t = time.time()
#         v = BgeM3Embeddings().embed_query("Agriculture au Sénégal")
#         out.append(("BGE-M3", True, f"{len(v)} dimensions en {time.time()-t:.1f}s"))
#     except Exception as exc:
#         out.append(("BGE-M3", False, f"{type(exc).__name__}: {exc}"))
#     try:
#         t = time.time()
#         r = services["llm"].invoke("Réponds uniquement : OK")
#         out.append(("LLM", True, f"« {(r.content or '').strip()[:40]} » en {time.time()-t:.1f}s"))
#     except Exception as exc:
#         out.append(("LLM", False, f"{type(exc).__name__}: {exc}"))
#     return out


# # =========================== SESSION ===========================
# defaults = {"language": "Français", "messages": [], "thread_id": str(uuid.uuid4()),
#             "active_page": "Discussion (Chatbot)", "pending_prompt": None,
#             "processed_user_count": 0, "feedback": {}, "last_audio_hash": None}
# for k, v in defaults.items():
#     st.session_state.setdefault(k, v)

# services = initialize_agent()
# ONLINE = all(services[k] for k in ("config_ok", "llm_ok", "bge_ok", "qdrant_ok", "agent_ok"))
# lang = LANGS[st.session_state.language]


# def now_hm():
#     return datetime.now(DAKAR).strftime("%H:%M")


# def format_answer(text: str) -> str:
#     """Texte du LLM -> HTML sûr : intro + liste à coches vertes."""
#     intro, items = [], []
#     for line in text.splitlines():
#         s = line.strip()
#         if not s:
#             continue
#         safe = html.escape(s)
#         safe = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", safe)
#         if re.match(r"^(-|\*|•|\d+[.)])\s+", s):
#             items.append(re.sub(r"^(-|\*|•|\d+[.)])\s+", "", safe))
#         else:
#             (items if items else intro).append(safe)
#     out = "<br>".join(intro)
#     if items:
#         out += "<ul>" + "".join(f"<li><span>{i}</span></li>" for i in items) + "</ul>"
#     return out


# @st.cache_data(show_spinner=False, max_entries=100)
# def answer_to_pdf_bytes(question: str, answer: str):
#     try:
#         from fpdf import FPDF
#         pdf = FPDF()
#         pdf.add_page()
#         pdf.set_font("Helvetica", "B", 16)
#         pdf.cell(0, 10, "AgriChat Senegal AI", new_x="LMARGIN", new_y="NEXT")
#         pdf.set_font("Helvetica", "", 11)

#         def clean(t):
#             return t.replace("**", "").encode("latin-1", "replace").decode("latin-1")
#         pdf.multi_cell(0, 7, clean("Question : " + question))
#         pdf.ln(3)
#         pdf.multi_cell(0, 7, clean(answer))
#         return bytes(pdf.output()), "pdf", "application/pdf"
#     except Exception:
#         return (f"Question : {question}\n\n{answer}").encode("utf-8"), "txt", "text/plain"


# @st.cache_data(ttl=3600, show_spinner=False, max_entries=300)
# def retrieve_context(question: str, k: int) -> str:
#     """Recherche Qdrant (avec cache : une même question n'est cherchée qu'une fois par heure)."""
#     docs = initialize_agent()["vectorstore"].similarity_search(question, k=k)
#     if not docs:
#         return "Aucun document pertinent trouvé dans la base documentaire agricole."
#     return "\n\n".join(
#         f"DOCUMENT {i}\nSource : {d.metadata.get('source', 'Source non précisée')}\n"
#         f"Contenu : {d.page_content[:1500]}"
#         for i, d in enumerate(docs, start=1))


# def ask_agent(question: str) -> str:
#     if not ONLINE:
#         return ("Je ne suis pas encore connecté à mon moteur IA. Ouvrez le « Diagnostic des connexions » "
#                 "en bas de page pour voir l'erreur exacte.")
#     try:
#         t0 = time.time()
#         if GREETING.match(question) and len(question) < 60:
#             contexte = "(Message de salutation : aucune recherche documentaire nécessaire.)"
#         else:
#             try:
#                 contexte = retrieve_context(question.strip(), RAG_TOP_K)
#             except Exception as exc:
#                 log.warning(f"Recherche documentaire en échec : {type(exc).__name__}: {exc}")
#                 contexte = "Recherche documentaire indisponible pour le moment."
#         t1 = time.time()

#         historique = [(m["role"], m["content"][:1200])
#                       for m in st.session_state.messages[-(HISTORY_MESSAGES + 1):-1]]
#         user_msg = (f"[LANGUE DE RÉPONSE : {st.session_state.language}. {lang['instruction']}]\n\n"
#                     f"EXTRAITS DE LA BASE DOCUMENTAIRE :\n{contexte}\n\nQUESTION : {question}")
#         messages = [("system", SYSTEM_PROMPT)] + historique + [("user", user_msg)]

#         rep = services["llm"].invoke(messages)
#         t2 = time.time()
#         log.warning(f"⏱ Recherche: {t1-t0:.1f}s | LLM: {t2-t1:.1f}s | total: {t2-t0:.1f}s")

#         c = rep.content
#         if isinstance(c, list):
#             c = "\n".join(p.get("text", "") for p in c if isinstance(p, dict) and p.get("type") == "text")
#         return (c or "").strip() or "Je n'ai pas réussi à produire une réponse. Réessayez."
#     except Exception as exc:
#         return f"Une erreur est survenue pendant la génération : {type(exc).__name__}: {exc}"


# # =========================== BANDEAU INSTITUTIONNEL ===========================
# crest = (f'<img class="gov-crest" src="{CREST_URI}" alt="Armoiries">' if CREST_URI
#          else '<div class="gov-crest-fb">🇸🇳</div>')
# right_img = (f'<div class="right-img" style="background-image:url({HEADER_RIGHT_URI})"></div>'
#              if HEADER_RIGHT_URI else "")
# st.markdown(f"""
# <div class="gov-banner">
#   {right_img}
#   {crest}
#   <div class="gov-rep"><b>RÉPUBLIQUE DU SÉNÉGAL</b><span>Un Peuple – Un But – Une Foi</span></div>
#   <div class="gov-sep"></div>
#   <div class="gov-min">Ministère de l’Agriculture, de la Souveraineté Alimentaire et de l’Élevage</div>
#   <div class="gov-leaf">🍃</div>
# </div>
# """, unsafe_allow_html=True)

# st.session_state.setdefault("menu_open", False)

# st.markdown("""
# <style>
# /* ===== Bouton ☰ flottant : toujours visible sur téléphone et tablette ===== */
# .st-key-mobile_menu_toggle{position:fixed!important;top:12px;left:12px;z-index:999999!important;
#  width:auto!important;margin:0!important}
# .st-key-mobile_menu_toggle button{
#  width:60px!important;min-width:60px!important;height:56px!important;min-height:56px!important;
#  padding:0!important;border:3px solid #fff!important;border-radius:16px!important;
#  background:linear-gradient(145deg,#2fc45f,#087a37)!important;color:#fff!important;
#  box-shadow:0 6px 18px #00000055!important}
# .st-key-mobile_menu_toggle button p{font-size:32px!important;line-height:1!important;margin:0!important;color:#fff!important;font-weight:900!important}
# .st-key-mobile_menu_toggle button:hover,.st-key-mobile_menu_toggle button:active{
#  background:linear-gradient(145deg,#3ad46b,#0a8f40)!important;color:#fff!important}

# /* Ordinateur : bouton caché, menu vert toujours affiché */
# @media(min-width:1025px){.st-key-mobile_menu_toggle{display:none!important}}

# /* Téléphone et tablette : le menu occupe toute la largeur */
# @media(max-width:1024px){
#  .gov-banner{padding-left:84px!important}
#  .st-key-left_sidebar{min-height:0!important;height:auto!important;border-radius:14px!important;margin-bottom:10px!important}
#  [data-testid="stHorizontalBlock"]:has(.st-key-left_sidebar){flex-wrap:wrap!important}
#  [data-testid="stHorizontalBlock"]:has(.st-key-left_sidebar)>[data-testid="stColumn"],
#  [data-testid="stHorizontalBlock"]:has(.st-key-left_sidebar)>[data-testid="column"]{
#    min-width:100%!important;flex:1 1 100%!important}
# }
# </style>
# """, unsafe_allow_html=True)

# if st.button("✕" if st.session_state.menu_open else "☰", key="mobile_menu_toggle",
#              help="Ouvrir ou fermer le menu"):
#     st.session_state.menu_open = not st.session_state.menu_open
#     st.rerun()

# # Menu caché sur téléphone/tablette tant que le bouton n'a pas été touché.
# if not st.session_state.menu_open:
#     st.markdown("<style>@media(max-width:1024px){.st-key-left_sidebar{display:none!important}}</style>",
#                 unsafe_allow_html=True)

# left, main = st.columns([0.9, 3.6], gap="small")

# # =========================== COLONNE GAUCHE ===========================
# with left:
#     with st.container(key="left_sidebar"):
#         st.markdown("""
#         <div class="brand"><div class="brand-icon">🌱</div>
#           <div><div class="brand-name">AgriChat<br>Sénégal AI</div><span class="brand-ver">v2.1</span></div></div>
#         <div class="brand-desc">Assistant intelligent pour l’agriculture, l’élevage et la souveraineté alimentaire</div>
#         """, unsafe_allow_html=True)

#         for label, icon in PAGES:
#             if label.startswith("À propos"):
#                 st.markdown('<div class="side-sep"></div>', unsafe_allow_html=True)
#             if st.button(f"{icon}  {label}", key=f"nav_{label}", width="stretch",
#                          type="primary" if st.session_state.active_page == label else "secondary"):
#                 st.session_state.active_page = label
#                 st.session_state.menu_open = False
#                 st.rerun()

#         with st.container(key="lang_switch"):
#             cols = st.columns(3, gap="small")
#             for col, (code, lab) in zip(cols, [("Français", "🇫🇷 FR"), ("Wolof", "🇸🇳 WO"), ("English", "🇬🇧 EN")]):
#                 with col:
#                     if st.button(lab, key=f"lang_{code}", width="stretch",
#                                  type="primary" if st.session_state.language == code else "secondary"):
#                         st.session_state.language = code
#                         st.rerun()

#         st.markdown(f'<div class="side-foot" style="background-image:url({FOOT_URI})"></div>', unsafe_allow_html=True)

# # =========================== PANNEAU PRINCIPAL ===========================
# with main:
#     robot = (f'<img class="hero-robot" src="{ROBOT_URI}" alt="Robot AgriChat">' if ROBOT_URI
#              else '<div class="hero-robot-fb">🤖</div>')
#     st.markdown(f"""
#     <div class="main-hero">
#       {robot}
#       <div class="hero-text">
#         <div class="hero-title">AgriChat Sénégal AI <i>🍃</i></div>
#         <div class="hero-pill"><span>🤖</span> Assistant Agricole Intelligent</div>
#         <div class="hero-desc">Posez vos questions sur les cultures, l’élevage, les maladies,<br>
#           la météo, les programmes agricoles et les subventions de l’État.</div>
#       </div>
#       <div class="hero-badge">
#         <div class="flag"><i style="background:#0b8a3b"></i><i style="background:#fdef42;display:grid;place-items:center;color:#0b8a3b;font-size:14px">★</i><i style="background:#e31b23"></i></div>
#         <div>Sénégal<br>Digital Agriculture</div><div class="ok">✓</div>
#       </div>
#     </div>
#     """, unsafe_allow_html=True)

#     page = st.session_state.active_page

#     # ------------------------- DISCUSSION -------------------------
#     if page == "Discussion (Chatbot)":
#         submitted, typed = False, ""
#         with st.container(key="chat_shell"):
#             with st.container(height=640, key="chat_messages", border=False):
#                 robot_av = '<div class="av-bot-img" style="width:100%;height:100%"></div>' if ROBOT_URI else "🤖"

#                 st.markdown(f"""
#                 <div class="row-bot"><div class="av-bot">{robot_av}</div>
#                   <div class="bot-main">
#                     <div class="bot-head"><span>AgriChat Sénégal AI <span class="vf">✓</span></span>
#                       <span class="when">{lang['today']}, {now_hm()}</span></div>
#                     <div class="b-bot">{lang['welcome']}</div>
#                   </div></div>
#                 """, unsafe_allow_html=True)

#                 if not st.session_state.messages:
#                     st.markdown(f'<div class="cards-title">{lang["explore"]}</div>', unsafe_allow_html=True)
#                     qcols = st.columns(5, gap="small")
#                     for i, (label, prompt_text) in enumerate(lang["cards"]):
#                         with qcols[i]:
#                             with st.container(border=True):
#                                 img = find_card_image(i)
#                                 if img:
#                                     st.image(img, width="stretch")
#                                 if st.button(label, key=f"card_{st.session_state.language}_{i}", width="stretch"):
#                                     st.session_state.pending_prompt = prompt_text
#                                     st.rerun()

#                 msgs = st.session_state.messages
#                 for idx, m in enumerate(msgs):
#                     if m["role"] == "user":
#                         av = ('<div class="av-user av-user-img"></div>' if PROFILE_URI
#                               else '<div class="av-user-fb">DI</div>')
#                         st.markdown(f"""
#                         <div class="row-user"><div class="b-user">{html.escape(m['content'])}</div>{av}</div>
#                         <div class="u-time">{m.get('time','')} <b>✓✓</b></div>
#                         """, unsafe_allow_html=True)
#                     else:
#                         img_html = (f'<img class="ans-img" src="{MAIS_URI}" alt="">'
#                                     if MAIS_URI and idx == 1 and "maïs" in msgs[0]["content"].lower() else "")
#                         st.markdown(f"""
#                         <div class="row-bot"><div class="av-bot">{robot_av}</div>
#                           <div class="bot-main"><div class="ans-wrap">
#                             <div class="b-bot">{format_answer(m['content'])}</div>{img_html}
#                           </div></div></div>
#                         """, unsafe_allow_html=True)

#                         if idx == len(msgs) - 1:
#                             with st.container(key="actions"):
#                                 a1, a2, a3, a4, a5 = st.columns([1, 1.1, 2.2, 1.2, 1.6], gap="small")
#                                 fb = st.session_state.feedback.get(idx)
#                                 with a1:
#                                     if st.button("👍 Utile" + (" ✓" if fb == "up" else ""), key=f"up_{idx}"):
#                                         st.session_state.feedback[idx] = "up"; st.rerun()
#                                 with a2:
#                                     if st.button("👎 Peu utile" + (" ✓" if fb == "down" else ""), key=f"down_{idx}"):
#                                         st.session_state.feedback[idx] = "down"; st.rerun()
#                                 with a4:
#                                     with st.popover("↗ Partager"):
#                                         st.text_area("Copiez la réponse :", m["content"], height=160, key=f"share_{idx}")
#                                 with a5:
#                                     q = msgs[idx - 1]["content"] if idx > 0 else ""
#                                     data, ext, mime = answer_to_pdf_bytes(q, m["content"])
#                                     st.download_button("⬇ Télécharger (PDF)" if ext == "pdf" else "⬇ Télécharger",
#                                                        data, file_name=f"agrichat_reponse.{ext}", mime=mime, key=f"dl_{idx}")

#                 if sum(1 for m in msgs if m["role"] == "user") > st.session_state.processed_user_count:
#                     st.markdown(f"""
#                     <div class="row-bot"><div class="av-bot">{robot_av}</div>
#                       <div class="bot-main"><div class="typing-bubble"><i></i><i></i><i></i></div></div></div>
#                     """, unsafe_allow_html=True)

#             with st.form("chat_composer", clear_on_submit=True, border=False):
#                 c1, c2, c3, c4 = st.columns([0.5, 9, 0.5, 1.2], vertical_alignment="center")
#                 with c1:
#                     st.markdown('<div class="ico">📎</div>', unsafe_allow_html=True)
#                 with c2:
#                     typed = st.text_input("Votre message", placeholder=lang["placeholder"],
#                                           label_visibility="collapsed", key="chat_message_input")
#                 with c3:
#                     st.markdown('<div class="ico" title="Envoyer le message"> </div>', unsafe_allow_html=True)
#                 with c4:
#                     submitted = st.form_submit_button("➤", width="stretch")

#         # -------- SORTIE VOCALE : lecture de la dernière réponse --------
#         last_answer = next(
#             (m["content"] for m in reversed(st.session_state.messages)
#              if m.get("role") == "assistant"),
#             ""
#         )
#         if last_answer:
#             with st.container(key="voice_reply_panel", border=False):
#                 st.markdown(
#                     '<div class="voice-section-title">🔊 Écouter la réponse de Ndiaga</div>'
#                     '<div class="voice-section-subtitle">La réponse peut être lue à voix haute dans la langue sélectionnée.</div>',
#                     unsafe_allow_html=True,
#                 )
#                 speech_language = st.selectbox(
#                     "Langue de lecture",
#                     ["Français", "Wolof", "English"],
#                     index=["Français", "Wolof", "English"].index(
#                         st.session_state.language
#                     ) if st.session_state.language in ["Français", "Wolof", "English"] else 0,
#                     key="speech_language",
#                 )
#                 if speech_language == "Wolof":
#                     st.caption(
#                         "La disponibilité et la prononciation d'une voix wolof dépendent "
#                         "des voix installées dans le navigateur ou le système."
#                     )
#                 render_speech_player(last_answer, speech_language)

#         # -------- ENTRÉE VOCALE : carte microphone -> Whisper -> chatbot --------
#         with st.container(key="voice_panel", border=False):
#             st.markdown(
#                 '<div class="voice-section-title">🎙️ Parler à AgriChat</div>'
#                 '<div class="voice-section-subtitle">Appuyez sur le microphone, posez votre question, puis validez l’enregistrement. '
#                 'Ndiaga transcrit votre voix et transmet automatiquement la question au chatbot.</div>'
#                 '<span class="voice-pill">● RECONNAISSANCE VOCALE WHISPER</span>',
#                 unsafe_allow_html=True,
#             )
#             if groq_client is None:
#                 if Groq is None:
#                     st.warning("Module vocal indisponible : installez la dépendance `groq`.")
#                 else:
#                     st.warning("Microphone désactivé : ajoutez `GROQ_API_KEY` dans les Secrets Streamlit.")
#             else:
#                 audio_file = st.audio_input(
#                     "Démarrer / valider l’enregistrement vocal",
#                     key="agrichat_audio_input",
#                 )
#                 if audio_file is not None:
#                     audio_bytes = audio_file.getvalue()
#                     audio_hash = hashlib.sha256(audio_bytes).hexdigest() if audio_bytes else None
#                     if audio_hash and audio_hash != st.session_state.last_audio_hash:
#                         try:
#                             with st.spinner("🎧 AgriChat écoute et transcrit votre question..."):
#                                 transcribed_text = transcribe_audio(audio_file)

#                             # L'empreinte est mémorisée avant rerun pour éviter les doublons.
#                             st.session_state.last_audio_hash = audio_hash
#                             if transcribed_text:
#                                 st.markdown("**Votre question reconnue :**")
#                                 st.info(transcribed_text)
#                                 st.session_state.pending_prompt = transcribed_text
#                                 st.rerun()
#                             else:
#                                 st.warning("Aucune parole reconnue. Parlez clairement puis réessayez.")
#                         except STTModelPermissionError as exc:
#                             st.error("Aucun modèle Whisper autorisé pour cette organisation Groq.")
#                             st.warning(str(exc))
#                         except Exception as exc:
#                             st.error("La transcription audio a échoué.")
#                             st.caption(f"{type(exc).__name__}: {exc}")

#         prompt = None
#         if st.session_state.pending_prompt:
#             prompt = st.session_state.pending_prompt.strip()
#             st.session_state.pending_prompt = None
#         elif submitted and typed and typed.strip():
#             prompt = typed.strip()

#         if prompt:
#             st.session_state.messages.append({"role": "user", "content": prompt, "time": now_hm()})
#             st.rerun()

#         n_user = sum(1 for m in st.session_state.messages if m["role"] == "user")
#         if n_user > st.session_state.processed_user_count:
#             question = next(m["content"] for m in reversed(st.session_state.messages) if m["role"] == "user")
#             answer = ask_agent(question)
#             st.session_state.messages.append({"role": "assistant", "content": answer, "time": now_hm()})
#             st.session_state.processed_user_count = n_user
#             st.rerun()

#         if st.session_state.messages and st.button("🗑️ Effacer la conversation", key="clear_chat"):
#             st.session_state.messages = []
#             st.session_state.feedback = {}
#             st.session_state.thread_id = str(uuid.uuid4())
#             st.session_state.processed_user_count = 0
#             st.session_state.last_audio_hash = None
#             st.rerun()

#     # ------------------------- MÉTÉO -------------------------
#     elif page == "Météo & Alerte":
#         st.markdown("## ⛅ Météo agricole et alertes")
#         REGIONS = {"Dakar": (14.7167, -17.4677), "Diourbel": (14.65, -16.23), "Fatick": (14.34, -16.41),
#                    "Kaffrine": (14.1059, -15.5508), "Kaolack": (14.15, -16.07), "Kédougou": (12.56, -12.18),
#                    "Kolda": (12.89, -14.95), "Louga": (15.61, -16.22), "Matam": (15.65, -13.26),
#                    "Saint-Louis": (16.03, -16.50), "Sédhiou": (12.71, -15.56), "Tambacounda": (13.77, -13.67),
#                    "Thiès": (14.79, -16.93), "Ziguinchor": (12.56, -16.27)}
#         region = st.selectbox("Région", list(REGIONS), index=list(REGIONS).index("Thiès"))

#         @st.cache_data(ttl=600, show_spinner=False)
#         def get_weather(lat, lon):
#             r = requests.get("https://api.open-meteo.com/v1/forecast", params={
#                 "latitude": lat, "longitude": lon, "timezone": "Africa/Dakar", "forecast_days": 7,
#                 "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
#                 "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max"},
#                 timeout=15)
#             r.raise_for_status()
#             return r.json()
#         try:
#             w = get_weather(*REGIONS[region])
#             cur, d = w["current"], w["daily"]
#             m1, m2, m3, m4 = st.columns(4)
#             m1.metric("Température", f"{round(cur['temperature_2m'])} °C")
#             m2.metric("Humidité", f"{round(cur['relative_humidity_2m'])} %")
#             m3.metric("Vent", f"{round(cur['wind_speed_10m'])} km/h")
#             m4.metric("Pluie", f"{cur['precipitation']:.1f} mm")
#             st.dataframe({"Jour": d["time"], "Min °C": d["temperature_2m_min"], "Max °C": d["temperature_2m_max"],
#                           "Pluie (mm)": d["precipitation_sum"], "Prob. pluie %": d["precipitation_probability_max"]},
#                          width="stretch", hide_index=True)
#             st.caption("Source : Open-Meteo • Prévisions indicatives")
#         except Exception as exc:
#             st.warning(f"Données météo indisponibles : {type(exc).__name__}: {exc}")
#         q = st.text_input("Votre commune et votre question météo")
#         if st.button("Demander à AgriChat", type="primary") and q.strip():
#             st.session_state.pending_prompt = "Météo agricole : " + q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     # ------------------------- À PROPOS -------------------------
#     elif page.startswith("À propos"):
#         st.markdown("## ℹ️ À propos d'AgriChat Sénégal AI")
#         st.write("Assistant conversationnel agricole multilingue (français, wolof, anglais) développé avec "
#                  "Streamlit, BGE-M3, Qdrant et un modèle de langage via API compatible OpenAI.")
#         st.warning("Prototype de démonstration : il n'est pas présenté comme un service officiellement agréé par le "
#                    "Ministère. Les recommandations doivent être vérifiées par les services techniques compétents.")

#     # ------------------------- AUTRES PAGES -------------------------
#     elif page in PAGE_FORMS:
#         title, desc, ph, prefix = PAGE_FORMS[page]
#         st.markdown(f"## {title}")
#         st.write(desc)
#         q = st.text_area("Votre question", placeholder=ph)
#         if st.button("Demander à AgriChat", type="primary") and q.strip():
#             st.session_state.pending_prompt = prefix + q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

# # =========================== DIAGNOSTIC ===========================
# with st.expander("🔧 Diagnostic des connexions"):
#     for label, key in [("Configuration (clés)", "config_ok"), ("LLM de chat", "llm_ok"),
#                        ("BGE-M3 (embeddings)", "bge_ok"), ("Qdrant", "qdrant_ok"), ("Moteur de réponse", "agent_ok")]:
#         st.write(f"{label} :", "✅" if services[key] else "❌")
#     for _n in SECRET_NAMES:
#         st.write(f"- {_n} :", "✅ présent" if os.getenv(_n) else "❌ absent")
#     st.write("Reconnaissance vocale Groq Whisper :", "✅ prête" if groq_client else "❌ non configurée (GROQ_API_KEY ou clé LLM Groq requise)")
#     st.write("Modèle STT actif / prioritaire :", STT_MODEL)
#     st.write("Modèles de secours configurés :", ", ".join(STT_FALLBACK_MODELS) or "Aucun")
#     if SECRETS_ERROR:
#         st.error(f"Lecture des Secrets impossible : {SECRETS_ERROR}")
#     st.write("Modèle :", MODEL_CHAT, "| Collection :", COLLECTION, "| Vecteurs :", services["points"],
#              "| Top-K :", RAG_TOP_K)
#     for e in services["errors"]:
#         st.error(e)
#     c_a, c_b = st.columns(2)
#     with c_a:
#         if st.button("▶ Tester embeddings + LLM (mesure les temps)") and ONLINE:
#             for name, ok, info in run_connection_tests():
#                 (st.success if ok else st.error)(f"{name} : {info}")
#     with c_b:
#         if st.button("Réinitialiser les connexions"):
#             st.cache_resource.clear()
#             st.cache_data.clear()
#             st.rerun()

# st.markdown('<div class="disclaimer">AgriChat Sénégal AI • Prototype de démonstration • '
#             'Les conseils techniques doivent être vérifiés auprès des services compétents.</div>',
#             unsafe_allow_html=True)

# ============================================================
# AGRICHAT SÉNÉGAL — STREAMLIT + LANGGRAPH + OLLAMA (Version Pro)
# Assistant agricole national | gemma4:e4b + bge-m3 | Qdrant
# ============================================================
import os
import re
import uuid
import html
import time
import base64
import logging
import hashlib
import json
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

import requests
import streamlit as st
import streamlit.components.v1 as components
from langchain_core.embeddings import Embeddings

# La dépendance Groq est facultative au démarrage : le reste de l'application
# reste utilisable même si la clé vocale n'est pas encore configurée.
try:
    from groq import Groq
except ImportError:
    Groq = None

log = logging.getLogger("agrichat")

# =========================== SECRETS ===========================
SECRETS_ERROR = None
SECRET_NAMES = [
    "QDRANT_URL", "QDRANT_API_KEY", "QDRANT_COLLECTION",
    "EMBED_API_KEY", "EMBED_BASE_URL", "EMBED_MODEL",
    "LLM_API_KEY", "LLM_BASE_URL", "LLM_MODEL", "RAG_TOP_K", "GROQ_API_KEY",
    "OPENAI_API_KEY", "STT_PROVIDER", "OPENAI_STT_MODEL",
]
for _n in SECRET_NAMES:
    try:
        if _n in st.secrets:
            os.environ[_n] = str(st.secrets[_n]).strip().strip('"').strip("'")
    except Exception as exc:
        SECRETS_ERROR = f"{type(exc).__name__}: {exc}"

st.set_page_config(page_title="AgriChat Sénégal AI", page_icon="🌱",
                   layout="wide", initial_sidebar_state="collapsed")

# =========================== CONFIG ===========================
EMBED_API_KEY = os.getenv("EMBED_API_KEY", "").strip()
EMBED_BASE_URL = os.getenv("EMBED_BASE_URL", "https://api.siliconflow.com/v1").rstrip("/")
EMBED_MODEL = os.getenv("EMBED_MODEL", "BAAI/bge-m3")
LLM_API_KEY = os.getenv("LLM_API_KEY", "").strip()
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1").rstrip("/")
MODEL_CHAT = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
QDRANT_URL = os.getenv("QDRANT_URL", "").strip()
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY", "").strip()
COLLECTION = os.getenv("QDRANT_COLLECTION", "Agrichat")
try:
    RAG_TOP_K = int(os.getenv("RAG_TOP_K", "3"))
except ValueError:
    RAG_TOP_K = 3

EMBED_TIMEOUT = 20      # secondes
LLM_TIMEOUT = 30        # secondes
LLM_MAX_TOKENS = 700
HISTORY_MESSAGES = 6    # derniers messages envoyés au modèle

# =========================== CONFIGURATION VOCALE ===========================
# Par défaut, la transcription utilise l'API audio OpenAI : elle est indépendante
# des permissions Whisper de l'organisation Groq.
STT_PROVIDER = os.getenv("STT_PROVIDER", "openai").strip().lower()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_STT_MODEL = os.getenv("OPENAI_STT_MODEL", "gpt-transcribe").strip()
STT_MAX_BYTES = 25 * 1024 * 1024  # limite API : 25 Mo

# Groq reste disponible uniquement si STT_PROVIDER=groq et si un modèle est autorisé.
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
if not GROQ_API_KEY and "api.groq.com" in LLM_BASE_URL.lower():
    GROQ_API_KEY = LLM_API_KEY
STT_MODEL = os.getenv("GROQ_STT_MODEL", "whisper-large-v3").strip()
STT_FALLBACK_MODELS = [m.strip() for m in os.getenv(
    "GROQ_STT_FALLBACK_MODELS", ""
).split(",") if m.strip()]
STT_MODELS = list(dict.fromkeys([STT_MODEL, *STT_FALLBACK_MODELS]))

groq_client = None
if Groq is not None and GROQ_API_KEY:
    try:
        groq_client = Groq(api_key=GROQ_API_KEY, timeout=60, max_retries=2)
    except Exception as exc:
        log.warning("Initialisation Groq impossible : %s: %s", type(exc).__name__, exc)


def _audio_metadata(audio_file):
    audio_bytes = audio_file.getvalue()
    if not audio_bytes:
        return b"", "audio/wav", "wav"
    if len(audio_bytes) > STT_MAX_BYTES:
        raise ValueError("L'enregistrement dépasse 25 Mo. Faites un enregistrement plus court.")
    mime_type = (getattr(audio_file, "type", None) or "audio/wav").lower()
    mime_to_ext = {
        "audio/wav": "wav", "audio/x-wav": "wav", "audio/webm": "webm",
        "audio/ogg": "ogg", "audio/mpeg": "mp3", "audio/mp3": "mp3",
        "audio/mp4": "m4a", "audio/x-m4a": "m4a", "audio/flac": "flac",
    }
    extension = mime_to_ext.get(mime_type, "wav")
    return audio_bytes, mime_type, extension


def transcribe_audio(audio_file) -> str:
    """Transcrit l'audio Streamlit via OpenAI gpt-transcribe (défaut).

    Le fournisseur OpenAI est distinct de Groq : les permissions de modèles
    Whisper de Groq ne s'appliquent donc pas. Pour utiliser Groq volontairement,
    définir STT_PROVIDER=groq et disposer d'un modèle autorisé.
    """
    if audio_file is None:
        return ""
    audio_bytes, mime_type, extension = _audio_metadata(audio_file)
    if not audio_bytes:
        return ""

    prompt = (
        "Contexte agricole au Sénégal. Termes possibles : arachide, mil, maïs, riz, "
        "niébé, horticulture, irrigation, semences, engrais, ravageurs, pluviométrie, "
        "élevage. Transcrire fidèlement les paroles dans la langue effectivement parlée, "
        "sans les traduire."
    )

    if STT_PROVIDER == "openai":
        if not OPENAI_API_KEY:
            raise RuntimeError(
                "La transcription vocale utilise OpenAI mais OPENAI_API_KEY est absente. "
                "Ajoutez cette clé dans .streamlit/secrets.toml ou dans les variables d'environnement."
            )
        response = requests.post(
            "https://api.openai.com/v1/audio/transcriptions",
            headers={"Authorization": f"Bearer {OPENAI_API_KEY}"},
            files={"file": (f"agrichat_question.{extension}", audio_bytes, mime_type)},
            data={
                "model": OPENAI_STT_MODEL,
                "response_format": "json",
                "prompt": prompt,
            },
            timeout=(20, 120),
        )
        if not response.ok:
            try:
                detail = response.json().get("error", {}).get("message", response.text)
            except Exception:
                detail = response.text
            raise RuntimeError(f"Erreur API de transcription OpenAI ({response.status_code}) : {detail}")
        payload = response.json()
        return (payload.get("text") or "").strip()

    if STT_PROVIDER == "groq":
        if groq_client is None:
            raise RuntimeError("STT_PROVIDER=groq mais GROQ_API_KEY ou le module groq est absent.")
        permission_errors = []
        for model_name in STT_MODELS:
            try:
                result = groq_client.audio.transcriptions.create(
                    file=(f"agrichat_question.{extension}", audio_bytes, mime_type),
                    model=model_name,
                    response_format="json",
                    temperature=0.0,
                    prompt=prompt,
                )
                return (getattr(result, "text", "") or "").strip()
            except Exception as exc:
                message = str(exc).lower()
                if (getattr(exc, "status_code", None) == 403
                        or "model_permission_blocked_org" in message
                        or "blocked at the organization level" in message):
                    permission_errors.append(model_name)
                    continue
                raise
        raise RuntimeError(
            "Groq bloque tous les modèles STT configurés pour cette organisation : "
            + ", ".join(permission_errors)
            + ". Passez à STT_PROVIDER=openai avec OPENAI_API_KEY, ou demandez à l'administrateur Groq d'autoriser un modèle."
        )

    raise ValueError("STT_PROVIDER invalide. Valeurs possibles : openai ou groq.")


def render_speech_player(answer: str, language: str) -> None:
    """Ajoute un lecteur vocal navigateur, sans moteur TTS externe."""
    if not answer or not answer.strip():
        return

    language_codes = {
        "Français": "fr-FR",
        "Wolof": "wo-SN",
        "English": "en-US",
    }
    voice_code = language_codes.get(language, "fr-FR")
    text_json = json.dumps(answer, ensure_ascii=False).replace("</", "<\\/")
    lang_json = json.dumps(voice_code)

    player_html = """
    <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;
                font-family:Arial,sans-serif;padding:6px 0">
      <button id="agriSpeak" style="background:#087b37;color:#fff;border:0;
        border-radius:22px;padding:11px 18px;font-weight:700;cursor:pointer">
        🔊 Écouter la réponse
      </button>
      <button id="agriStop" style="background:#eef2f1;color:#17452b;border:1px solid #cfe0d4;
        border-radius:22px;padding:10px 15px;font-weight:600;cursor:pointer">
        ⏹ Arrêter
      </button>
      <span id="agriVoiceStatus" style="font-size:12px;color:#52665a"></span>
    </div>
    <script>
    (() => {
      const text = __TEXT__;
      const lang = __LANG__;
      const speak = document.getElementById("agriSpeak");
      const stop = document.getElementById("agriStop");
      const status = document.getElementById("agriVoiceStatus");
      if (!speak || !stop || !status) return;

      speak.addEventListener("click", () => {
        if (!("speechSynthesis" in window) ||
            typeof SpeechSynthesisUtterance === "undefined") {
          status.textContent = "La synthèse vocale n'est pas prise en charge par ce navigateur.";
          return;
        }
        window.speechSynthesis.cancel();
        const utterance = new SpeechSynthesisUtterance(text);
        utterance.lang = lang;
        utterance.rate = 0.95;
        utterance.pitch = 1.0;

        const prefix = lang.toLowerCase().split("-")[0];
        const voices = window.speechSynthesis.getVoices();
        const matchingVoice = voices.find(v =>
          (v.lang || "").toLowerCase().startsWith(prefix)
        );
        if (matchingVoice) {
          utterance.voice = matchingVoice;
          status.textContent = "Voix : " + matchingVoice.name;
        } else if (prefix === "wo") {
          status.textContent = "Voix wolof non installée : résultat non garanti.";
        } else {
          status.textContent = "Voix demandée non trouvée ; voix par défaut du navigateur.";
        }

        utterance.onstart = () => { status.textContent = "Lecture en cours…"; };
        utterance.onend = () => { status.textContent = "Lecture terminée."; };
        utterance.onerror = (event) => {
          status.textContent = "Erreur de lecture : " + (event.error || "inconnue");
        };
        window.speechSynthesis.speak(utterance);
      });

      stop.addEventListener("click", () => {
        if ("speechSynthesis" in window) window.speechSynthesis.cancel();
        status.textContent = "Lecture arrêtée.";
      });
    })();
    </script>
    """
    player_html = player_html.replace("__TEXT__", text_json).replace("__LANG__", lang_json)
    components.html(player_html, height=68, scrolling=False)



APP_DIR = Path(__file__).resolve().parent
ASSETS = APP_DIR / "assets"
CARDS_DIR = ASSETS / "service_cards"
DAKAR = ZoneInfo("Africa/Dakar")


@st.cache_data(show_spinner=False)
def b64_uri(path_str: str, mime: str) -> str:
    """Lit et encode une image UNE seule fois (mise en cache)."""
    p = Path(path_str)
    if p.exists():
        return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode("ascii")
    return ""


def first_existing(*names):
    for n in names:
        p = APP_DIR / n
        if p.exists():
            return p
    return None


_profile = first_existing("profile_dieng.webp", "profile_dieng.jpg", "profile_dieng.png")
PROFILE_URI = b64_uri(str(_profile), "image/webp") if _profile else ""
ROBOT_URI = b64_uri(str(ASSETS / "robot.png"), "image/png")
HEADER_RIGHT_URI = b64_uri(str(ASSETS / "header_right.jpg"), "image/jpeg")
FOOT_URI = b64_uri(str(ASSETS / "sidebar_foot.jpg"), "image/jpeg")
MAIS_URI = b64_uri(str(ASSETS / "mais.webp"), "image/webp")
CREST_URI = b64_uri(str(ASSETS / "crest.png"), "image/png")

CARD_FILES = ["conseils_cultures", "elevage", "maladies_cultures",
              "meteo_agricole", "programmes_subventions"]


@st.cache_data(show_spinner=False)
def find_card_image(i):
    """Cherche l'image par nom (toute extension), sinon par ordre alphabétique."""
    exts = (".webp", ".png", ".jpg", ".jpeg", ".avif")
    if not CARDS_DIR.exists():
        return None
    for ext in exts:
        for p in CARDS_DIR.iterdir():
            if p.name.lower() == f"{CARD_FILES[i]}{ext}":
                return str(p)
    files = sorted(p for p in CARDS_DIR.iterdir() if p.suffix.lower() in exts)
    return str(files[i]) if i < len(files) else None


LANGS = {
    "Français": {
        "placeholder": "Écrivez votre question ici... (ex. : culture, élevage, maladie, subvention...)",
        "welcome": "Bonjour ! Je suis <b>AgriChat Sénégal AI</b> 🌿<br>Votre assistant agricole intelligent.<br>Comment puis-je vous aider aujourd’hui ?",
        "explore": "Explorez les services AgriChat :",
        "today": "Aujourd’hui",
        "cards": [
            ("Conseils cultures", "Donne-moi des conseils pour bien cultiver au Sénégal."),
            ("Élevage & santé animale", "Quels sont les conseils pour l'élevage et la santé animale au Sénégal ?"),
            ("Maladies des cultures", "Quelles sont les maladies fréquentes des cultures au Sénégal et comment les prévenir ?"),
            ("Météo & Alerte", "Comment la météo influence-t-elle le calendrier agricole au Sénégal ?"),
            ("Programmes & Subventions", "Quels sont les programmes et subventions agricoles disponibles au Sénégal ?"),
        ],
        "instruction": "Réponds en français clair, simple et professionnel. Structure la réponse en points courts commençant par « - » avec le titre en gras (**Titre** : explication).",
    },
    "Wolof": {
        "placeholder": "Bindal sa laaj fii... (mbay, bey, mala, garab, ndimbal)",
        "welcome": "Asalaam maalekum ! Man <b>AgriChat Sénégal AI</b> laa 🌿<br>Maa ngi fi ngir dimbali leen ci mbay mi.<br>Lan nga bëgg xam tey ?",
        "explore": "Xoolal liggéeyu AgriChat yi :",
        "today": "Tey",
        "cards": [
            ("Ndimbal ci mbay", "Jox ma ndigal yu ma mën a jëfandikoo ngir mbay ci Senegaal."),
            ("Mala & wér-gu-yaram", "Ndax ana ndigal yi ci mala ak wér-gu-yaramu mala ?"),
            ("Jàngoro yi", "Ana jàngoro yi gën a am ci mbay ak naka lañu leen mën a bañ ?"),
            ("Jamono & Artu", "Naka la jamono ji tax mbay ci Senegaal ?"),
            ("Ndimbal & Programmes", "Ana programmes ak ndimbal yu mbay yi am ci Senegaal ?"),
        ],
        "instruction": "Tontu ci wolof bu leer te yomb, ak liste yu gàtt yu tàmbali ak « - ». Si tu ne peux pas garantir une réponse fiable en wolof, précise-le et réponds en français.",
    },
    "English": {
        "placeholder": "Type your question here... (e.g. crop, livestock, disease, grant...)",
        "welcome": "Hello! I’m <b>AgriChat Sénégal AI</b> 🌿<br>Your intelligent agricultural assistant.<br>How can I help you today?",
        "explore": "Explore AgriChat services:",
        "today": "Today",
        "cards": [
            ("Crop advice", "Give me advice to grow crops well in Senegal."),
            ("Livestock & animal health", "What is your advice on livestock and animal health in Senegal?"),
            ("Crop diseases", "What are the common crop diseases in Senegal and how can I prevent them?"),
            ("Weather & Alerts", "How does the weather affect the farming calendar in Senegal?"),
            ("Programmes & Grants", "Which agricultural programmes and grants are available in Senegal?"),
        ],
        "instruction": "Answer in clear, simple and professional English. Structure the answer as short points starting with '- ' and a bold title (**Title**: explanation).",
    },
}

PAGES = [
    ("Discussion (Chatbot)", "💬"),
    ("Conseils agricoles", "🌱"),
    ("Élevage & Santé animale", "🐄"),
    ("Maladies des cultures", "🍃"),
    ("Météo & Alerte", "⛅"),
    ("Calendrier agricole", "🗓️"),
    ("Prix des marchés", "📊"),
    ("Subventions & Programmes", "🤲"),
    ("Documents & Guides", "📖"),
    ("À propos d'AgriChat", "ⓘ"),
]

PAGE_FORMS = {
    "Conseils agricoles": ("🌱 Conseils agricoles", "Cultures, sols, semences, fertilisation, irrigation, ravageurs.",
                           "Ex. : Comment préparer le sol pour l'arachide ?", ""),
    "Élevage & Santé animale": ("🐄 Élevage & Santé animale", "Bovins, ovins, caprins, volaille, alimentation et prévention.",
                                "Décrivez votre question sur l'élevage", "Élevage : "),
    "Maladies des cultures": ("🍃 Maladies des cultures", "Décrivez les symptômes, la culture et votre commune.",
                              "Ex. : feuilles de maïs avec taches jaunes à Kaolack", "Maladies des cultures : "),
    "Calendrier agricole": ("🗓️ Calendrier agricole", "Culture, région et période concernées.",
                            "Ex. : Calendrier du mil à Diourbel", "Calendrier agricole : "),
    "Prix des marchés": ("📊 Prix des marchés", "Aucune source de prix en temps réel n'est connectée : les réponses sont indicatives.",
                         "Produit et marché concernés", "Prix des marchés : "),
    "Subventions & Programmes": ("🤲 Subventions & Programmes", "Programmes, aides et subventions agricoles disponibles.",
                                 "Ex. : Quelles aides pour acheter des semences ?", "Subventions et programmes agricoles : "),
    "Documents & Guides": ("📖 Documents & Guides", "Interrogez les documents agricoles indexés dans la base Qdrant.",
                           "Que souhaitez-vous retrouver dans les guides ?", ""),
}

SYSTEM_PROMPT = """
Tu es AgriChat Sénégal AI, un assistant intelligent spécialisé dans l'agriculture et le développement rural au Sénégal.

Missions : accompagner les agriculteurs sénégalais ; informer sur les cultures, sols, semences, fertilisation ;
expliquer les maladies des plantes et leur prévention ; conseiller sur l'irrigation et les pratiques durables ;
aider à retrouver les informations agricoles disponibles.

Règles :
1. Les extraits de la base documentaire te sont fournis dans le message de l'utilisateur : appuie-toi dessus en priorité.
2. Ne prétends pas qu'une information figure dans les documents si elle n'apparaît pas dans les extraits.
3. Ne fabrique jamais de statistiques, de prix ou de références.
4. Distingue clairement les informations retrouvées des connaissances générales.
5. Réponds dans la langue de l'utilisateur : français, wolof ou anglais.
6. Utilise un langage simple, pédagogique et professionnel.
7. Pour les situations phytosanitaires ou vétérinaires complexes, recommande de consulter un spécialiste.
8. Format : une phrase d'introduction, puis des points courts « - **Titre** : explication ».
"""

GREETING = re.compile(
    r"^\s*(bonjour|bonsoir|salut|hello|hi|coucou|asalaam|salaam|nanga def|merci|thanks?|thank you|"
    r"comment (vous )?(allez|ça va|ca va)|ça va|ca va)\b.{0,30}$", re.I)

# =========================== STYLE ===========================
STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');
html,body,[class*="css"]{font-family:Inter,sans-serif}
#MainMenu,footer,[data-testid="stToolbar"],[data-testid="stDecoration"]{visibility:hidden;height:0}
header[data-testid="stHeader"]{background:transparent;height:0}
.stApp{background:linear-gradient(135deg,#e9f6ec 0%,#f6fcf7 50%,#e3f1e6 100%)}
.block-container{max-width:1500px!important;padding:.6rem .9rem 1.5rem!important}

/* ---------- Bandeau institutionnel ---------- */
.gov-banner{position:relative;display:flex;align-items:center;gap:16px;height:92px;padding:6px 22px;
 border-radius:18px 18px 0 0;overflow:hidden;color:#fff;
 background:linear-gradient(90deg,#03371f 0%,#054a28 45%,#0a5e2f 100%)}
.gov-banner .right-img{position:absolute;right:0;top:0;height:100%;width:52%;
 background-size:cover;background-position:left center;
 -webkit-mask-image:linear-gradient(90deg,transparent 0,#000 30%);mask-image:linear-gradient(90deg,transparent 0,#000 30%)}
.gov-banner>*:not(.right-img){position:relative;z-index:2}
.gov-crest{width:64px;height:64px;object-fit:contain;border-radius:50%;background:#fff;padding:2px}
.gov-crest-fb{width:64px;height:64px;border-radius:50%;background:#fff;display:grid;place-items:center;font-size:30px}
.gov-rep b{display:block;font-size:20px;font-weight:800;letter-spacing:.2px;line-height:1.1}
.gov-rep span{font-size:15px;opacity:.95}
.gov-sep{width:1px;height:58px;background:#ffffff80}
.gov-min{font-size:17px;font-weight:700;line-height:1.2;max-width:320px}
.gov-leaf{font-size:40px}

/* ---------- Colonne gauche ---------- */
.st-key-left_sidebar{background:linear-gradient(180deg,#0a6a34 0%,#04462a 45%,#033a22 100%)!important;
 border-radius:0 0 0 18px!important;padding:20px 12px 0!important;color:#fff!important;overflow:hidden;
 min-height:880px}
.st-key-left_sidebar [data-testid="stVerticalBlock"]{gap:.3rem!important}
.brand{display:flex;align-items:center;gap:11px;margin:0 4px}
.brand-icon{width:64px;height:64px;flex:0 0 64px;border:3px solid #e6d84a;border-radius:50%;display:grid;
 place-items:center;font-size:34px;background:#0a5a2e}
.brand-name{font-size:26px;font-weight:800;font-style:italic;line-height:1;letter-spacing:-1px;color:#fff}
.brand-ver{display:inline-block;margin-top:4px;font-size:12px;font-weight:700;font-style:normal;
 background:#0d8a3c;border:1px solid #7fe36a;color:#fff;border-radius:9px;padding:0 9px}
.brand-desc{font-size:15px;line-height:1.35;margin:14px 6px 14px;color:#f2faf1}
.st-key-left_sidebar [data-testid="stButton"]{margin:0!important}
.st-key-left_sidebar [data-testid="stButton"]>button{width:100%!important;min-height:44px!important;
 justify-content:flex-start!important;text-align:left!important;padding:6px 12px!important;
 background:transparent!important;border:1px solid transparent!important;border-radius:14px!important;
 color:#fff!important;font-size:15px!important;font-weight:500!important;box-shadow:none!important}
.st-key-left_sidebar [data-testid="stButton"]>button:hover{background:#ffffff16!important}
.st-key-left_sidebar [data-testid="stButton"]>button[kind="primary"]{
 background:linear-gradient(180deg,#9be32e,#3cc02a)!important;border:2px solid #d3f56a!important;
 color:#0a3d1a!important;font-weight:800!important;box-shadow:0 4px 12px #00000030!important}
.side-sep{height:1px;background:#ffffff40;margin:8px 10px}
.st-key-lang_switch{margin-top:6px}
.st-key-lang_switch [data-testid="stHorizontalBlock"]{gap:4px!important}
.st-key-lang_switch button{min-height:34px!important;padding:2px 2px!important;font-size:12px!important;
 border-radius:18px!important;justify-content:center!important;text-align:center!important;
 border:1px solid #ffffff55!important;white-space:nowrap!important}
.side-foot{margin:10px -12px 0;height:230px;background-size:cover;background-position:center bottom}

/* ---------- Panneau principal ---------- */
.main-hero{display:flex;align-items:center;gap:6px;min-height:200px;padding:6px 26px 6px 4px;
 background:linear-gradient(180deg,#e9f8ea,#f3fbf3);border-bottom:1px solid #cfe8d2;position:relative;overflow:hidden}
.hero-robot{height:200px;width:290px;flex:0 0 290px;object-fit:cover;object-position:center;
 -webkit-mask-image:linear-gradient(90deg,#000 80%,transparent);mask-image:linear-gradient(90deg,#000 80%,transparent)}
.hero-robot-fb{font-size:110px;width:290px;text-align:center}
.hero-text{flex:1;min-width:0;text-align:center}
.hero-title{font-size:clamp(34px,4.4vw,62px);font-weight:900;font-style:italic;color:#064a1f;
 letter-spacing:-2px;line-height:1.05;margin:0}
.hero-title i{color:#2aa84a;font-style:normal;font-size:.55em;vertical-align:top}
.hero-pill{display:inline-flex;align-items:center;gap:10px;background:linear-gradient(90deg,#0b7a30,#1c9a3e);
 color:#fff;border-radius:30px;padding:4px 30px 4px 12px;font-size:clamp(16px,1.8vw,26px);font-weight:800;margin:4px 0 8px}
.hero-pill span{background:#fff;border-radius:10px;padding:2px 6px;font-size:.8em}
.hero-desc{font-size:clamp(12px,1.25vw,17px);font-weight:500;color:#12351f;line-height:1.35}
.hero-badge{position:absolute;right:22px;top:20px;display:flex;align-items:center;gap:9px;background:#fff;
 border-radius:14px;padding:7px 12px;box-shadow:0 4px 14px #0a43261f;font-size:13px;font-weight:700;color:#10301c;line-height:1.15}
.hero-badge .flag{display:flex;width:50px;height:36px;border-radius:5px;overflow:hidden}
.hero-badge .flag i{flex:1}.hero-badge .ok{background:#16a34a;color:#fff;border-radius:50%;width:22px;height:22px;display:grid;place-items:center;font-size:13px}

.st-key-chat_shell{background:#fff!important;border:1px solid #dcebdf!important;border-radius:22px!important;
 padding:14px 16px 10px!important;margin-top:-6px;box-shadow:0 10px 28px #0a452514!important}
.st-key-chat_messages{background:#fff!important;border:0!important;padding:4px 6px!important}
.st-key-chat_messages [data-testid="stVerticalBlock"]{gap:.35rem!important}

.row-bot{display:flex;gap:14px;align-items:flex-start;margin:4px 0 8px}
.av-bot{width:68px;height:68px;flex:0 0 68px;border-radius:50%;background:#f1f6f4;overflow:hidden;
 box-shadow:0 3px 10px #0a43261f;display:grid;place-items:center;font-size:34px}
.bot-main{min-width:0;flex:1}
.bot-head{display:flex;justify-content:space-between;align-items:center;font-size:16px;font-weight:700;color:#14281c;margin-bottom:6px}
.bot-head .vf{display:inline-grid;place-items:center;background:#16a34a;color:#fff;border-radius:50%;width:19px;height:19px;font-size:12px;margin-left:8px}
.bot-head .when{font-size:14px;font-weight:500;color:#5e6b63}
.b-bot{display:inline-block;max-width:100%;background:#eef2f1;border:1px solid #e1e8e5;border-radius:6px 20px 20px 20px;
 padding:10px 24px 10px 26px;font-size:16px;line-height:1.4;color:#18261e;overflow-wrap:anywhere}
.b-bot ul{list-style:none;margin:6px 0 0;padding:0}
.b-bot li{display:flex;gap:9px;align-items:flex-start;font-size:15px;line-height:1.35;margin:3px 0}
.b-bot li:before{content:"✓";flex:0 0 22px;height:22px;border-radius:50%;background:#16a34a;color:#fff;font-size:13px;font-weight:900;display:grid;place-items:center;margin-top:0}
.ans-wrap{display:flex;gap:14px;align-items:center}
.ans-img{width:320px;max-width:34%;border-radius:14px;object-fit:cover;align-self:center}

.row-user{display:flex;justify-content:flex-end;align-items:flex-start;gap:10px;margin:8px 0 0}
.b-user{background:#d9f5d7;border:1px solid #c3ecc2;border-radius:20px 20px 6px 20px;padding:12px 26px;font-size:16px;color:#16331d;max-width:78%;overflow-wrap:anywhere}
.av-user{width:56px;height:56px;border-radius:50%;border:3px solid #fff;box-shadow:0 3px 10px #0a43262c;flex:0 0 56px;
 background-size:cover;background-position:center}
.av-user-fb{width:56px;height:56px;border-radius:50%;background:#087b3c;color:#fff;display:grid;place-items:center;font-weight:900;flex:0 0 56px}
.u-time{text-align:right;font-size:13px;color:#5e7a68;margin:2px 66px 6px 0}
.u-time b{color:#1aa04c}

.typing-bubble{display:inline-flex;gap:6px;background:#eef2f1;border-radius:6px 18px 18px 18px;padding:14px 18px}
.typing-bubble i{width:8px;height:8px;border-radius:50%;background:#159b43;animation:bounce 1.05s infinite}
.typing-bubble i:nth-child(2){animation-delay:.16s}.typing-bubble i:nth-child(3){animation-delay:.32s}
@keyframes bounce{0%,60%,100%{transform:translateY(0);opacity:.35}30%{transform:translateY(-6px);opacity:1}}

/* cartes de services */
.cards-title{font-weight:800;color:#064a27;font-size:14px;margin:10px 0 4px 4px}
.st-key-chat_messages [data-testid="stHorizontalBlock"]{gap:10px!important}
.st-key-chat_messages [data-testid="stVerticalBlockBorderWrapper"]{
 background:linear-gradient(180deg,#f4fff4,#d6f1d4)!important;border:2px solid #fff!important;
 border-radius:16px!important;box-shadow:0 4px 14px #0a45262a!important;padding:6px 6px 0!important}
.st-key-chat_messages [data-testid="stImage"] img{height:122px!important;width:100%!important;object-fit:cover!important;border-radius:10px!important}
.st-key-chat_messages [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlock"]{gap:.2rem!important}
.st-key-chat_messages [data-testid="stVerticalBlockBorderWrapper"] button{min-height:44px!important;
 background:transparent!important;border:0!important;box-shadow:none!important;color:#0b2d17!important;
 font-size:15px!important;font-weight:800!important;line-height:1.1!important;white-space:normal!important}
.st-key-chat_messages [data-testid="stVerticalBlockBorderWrapper"] button:hover{color:#087b3c!important}

/* actions sous la réponse */
.st-key-actions [data-testid="stHorizontalBlock"]{gap:10px!important;align-items:center}
.st-key-actions button,.st-key-actions [data-testid="stDownloadButton"] button{
 min-height:38px!important;border-radius:22px!important;background:#fff!important;border:1px solid #cfe7d4!important;
 color:#0b7a36!important;font-size:14px!important;font-weight:600!important;padding:2px 16px!important;
 box-shadow:0 2px 6px #0a45260f!important;white-space:nowrap!important}
.st-key-actions button:hover{background:#effaf0!important}

/* barre de saisie */
.st-key-chat_shell [data-testid="stForm"]{border:0!important;padding:0!important;margin-top:4px}
.st-key-chat_shell [data-testid="stForm"] [data-testid="stHorizontalBlock"]{align-items:center;gap:.4rem}
.st-key-chat_shell div[data-testid="stTextInput"] input{min-height:52px!important;border-radius:28px!important;
 border:1px solid #d6e5da!important;background:#fff!important;padding-left:20px!important;font-size:15px!important}
.st-key-chat_shell [data-testid="stFormSubmitButton"] button{min-height:50px!important;border-radius:28px!important;
 background:linear-gradient(145deg,#1aa84a,#087a37)!important;color:#fff!important;border:0!important;
 font-size:22px!important;font-weight:900!important;box-shadow:0 5px 14px #087b3740!important}
.ico{font-size:22px;color:#445a4c;text-align:center;opacity:.8;padding-top:6px}
.disclaimer{text-align:center;color:#607a64;font-size:11px;margin-top:10px}

@media(max-width:900px){
 .gov-banner{height:auto;min-height:70px;padding:8px 10px;gap:8px;border-radius:12px 12px 0 0}
 .gov-rep b{font-size:12px}.gov-rep span{font-size:10px}.gov-min{font-size:11px}.gov-crest,.gov-crest-fb{width:40px;height:40px}.gov-leaf{display:none}
 .main-hero{flex-direction:column;padding:10px}.hero-robot{width:100%;height:140px;flex-basis:auto}.hero-badge{position:static;margin-top:8px}
 .st-key-left_sidebar{min-height:0!important;border-radius:14px!important}
 .st-key-chat_messages [data-testid="stHorizontalBlock"]{flex-wrap:wrap}
 .st-key-chat_messages [data-testid="column"]{min-width:30%!important;flex:1 1 30%!important}
 .b-bot,.b-user{font-size:13px}.ans-wrap{flex-direction:column}.ans-img{max-width:100%;width:100%}
}
</style>
"""
st.markdown(STYLE, unsafe_allow_html=True)


VOICE_UI_STYLE = """
<style>
/* Zone de composition plus proche d'une application de messagerie */
.st-key-chat_shell [data-testid="stForm"] {
  background: #f7fbf8 !important;
  border: 1px solid #dcebe0 !important;
  border-radius: 22px !important;
  padding: 10px 12px !important;
  margin-top: 12px !important;
}
.st-key-chat_shell [data-testid="stForm"] input {
  background: #fff !important;
  border: 1px solid #dce9df !important;
  border-radius: 18px !important;
  min-height: 52px !important;
}
.st-key-chat_shell [data-testid="stFormSubmitButton"] button {
  min-width: 54px !important;
  min-height: 52px !important;
  border-radius: 17px !important;
  font-size: 22px !important;
}
/* Carte microphone */
.st-key-voice_panel {
  margin-top: 14px !important;
  padding: 16px 18px !important;
  border: 1px solid #cfe6d5 !important;
  border-radius: 20px !important;
  background: linear-gradient(135deg,#f4fff6 0%,#e8f6ec 100%) !important;
  box-shadow: 0 8px 22px rgba(13,83,39,.08) !important;
}
.st-key-voice_panel [data-testid="stAudioInput"] {
  background: #fff !important;
  border: 1px solid #cfe3d4 !important;
  border-radius: 16px !important;
  padding: 12px 14px !important;
}
.st-key-voice_panel [data-testid="stAudioInput"] button {
  border-radius: 999px !important;
}
.st-key-voice_panel [data-testid="stAudioInput"] label {
  color: #174a2a !important;
  font-weight: 700 !important;
}
.st-key-voice_reply_panel {
  margin: 12px 0 !important;
  padding: 14px 16px !important;
  border: 1px solid #d8e9dc !important;
  border-radius: 18px !important;
  background: #fbfefb !important;
}
.st-key-voice_reply_panel [data-testid="stSelectbox"] > label {
  color: #285638 !important;
  font-weight: 650 !important;
}
.voice-section-title {
  color: #0b5128; font-weight: 800; font-size: 16px;
  display:flex; align-items:center; gap:9px; margin-bottom:3px;
}
.voice-section-subtitle { color:#5b7462; font-size:12px; margin-bottom:10px; }
.voice-pill {
  display:inline-flex; align-items:center; gap:6px; padding:5px 10px;
  border-radius:999px; background:#d9f4df; color:#12632e;
  font-size:11px; font-weight:800; letter-spacing:.2px;
}
@media(max-width:700px) {
  .st-key-voice_panel,.st-key-voice_reply_panel {padding:12px !important}
  .st-key-chat_shell [data-testid="stForm"] {padding:7px !important}
}
</style>
"""
st.markdown(VOICE_UI_STYLE, unsafe_allow_html=True)


# Images utilisées dans les messages : déclarées UNE fois en CSS (au lieu de répéter le base64 à chaque message)
_img_css = ""
if ROBOT_URI:
    _img_css += f".av-bot-img{{background:url({ROBOT_URI}) center 28%/cover no-repeat}}"
if PROFILE_URI:
    _img_css += f".av-user-img{{background-image:url({PROFILE_URI})}}"
if _img_css:
    st.markdown(f"<style>{_img_css}</style>", unsafe_allow_html=True)

# =========================== BACKEND ===========================

@st.cache_resource(show_spinner=False)
def _http_session():
    s = requests.Session()
    s.headers.update({"Content-Type": "application/json"})
    return s


class BgeM3Embeddings(Embeddings):
    """BGE-M3 via API compatible OpenAI (ou Cloudflare Workers AI)."""

    def _embed(self, inputs):
        if isinstance(inputs, str):
            inputs = [inputs]
        native = EMBED_BASE_URL.endswith("/ai/run")
        if native:
            url, payload = f"{EMBED_BASE_URL}/{EMBED_MODEL}", {"text": inputs}
        else:
            url, payload = f"{EMBED_BASE_URL}/embeddings", {"model": EMBED_MODEL, "input": inputs}
        r = _http_session().post(url, headers={"Authorization": f"Bearer {EMBED_API_KEY}"},
                                 json=payload, timeout=EMBED_TIMEOUT)
        if r.status_code in (401, 403):
            raise RuntimeError(f"EMBED_API_KEY refusée ({r.status_code}). {r.text[:200]}")
        if r.status_code == 402:
            raise RuntimeError("Crédits insuffisants chez le fournisseur d'embeddings (402).")
        if r.status_code == 404:
            raise RuntimeError(f"Endpoint ou modèle introuvable (404) : {url}")
        if r.status_code == 429:
            raise RuntimeError("Limite de requêtes atteinte chez le fournisseur d'embeddings (429).")
        r.raise_for_status()
        body = r.json()
        if native:
            vectors = (body.get("result") or {}).get("data")
            if not isinstance(vectors, list) or not vectors:
                raise RuntimeError(f"Réponse Cloudflare invalide : {str(body)[:300]}")
            return vectors
        data = body.get("data")
        if not isinstance(data, list) or not data:
            raise RuntimeError(f"Réponse d'embedding invalide : {str(body)[:300]}")
        return [i["embedding"] for i in sorted(data, key=lambda i: i.get("index", 0))]

    def embed_query(self, text: str):
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Le texte à vectoriser est vide.")
        return self._embed(text)[0]

    def embed_documents(self, texts):
        return self._embed(list(texts)) if texts else []


@st.cache_resource(show_spinner="Connexion à Qdrant et au modèle de chat...")
def initialize_agent():
    """Crée les clients UNE seule fois. Aucun appel de test coûteux au démarrage."""
    state = {"llm": None, "vectorstore": None, "config_ok": False, "llm_ok": False,
             "bge_ok": False, "qdrant_ok": False, "agent_ok": False, "points": 0, "errors": []}

    if not EMBED_API_KEY:
        state["errors"].append("EMBED_API_KEY est absent des Secrets Streamlit."); return state
    if not LLM_API_KEY:
        state["errors"].append("LLM_API_KEY est absent des Secrets Streamlit."); return state
    if not QDRANT_URL or not QDRANT_API_KEY:
        state["errors"].append("QDRANT_URL ou QDRANT_API_KEY est absent des Secrets Streamlit."); return state
    state["config_ok"] = True

    try:
        from qdrant_client import QdrantClient
        from langchain_qdrant import QdrantVectorStore
        from langchain_openai import ChatOpenAI
    except Exception as exc:
        state["errors"].append(f"Import des bibliothèques : {type(exc).__name__}: {exc}"); return state

    embeddings = BgeM3Embeddings()
    state["bge_ok"] = True

    try:
        client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY, timeout=30, check_compatibility=False)
        names = [c.name for c in client.get_collections().collections]
        if COLLECTION not in names:
            raise RuntimeError(f"Collection '{COLLECTION}' introuvable. Disponibles : {names}")
        state["points"] = client.get_collection(COLLECTION).points_count or 0
        # On réutilise le MÊME client (pas de second client, pas de warning de compatibilité)
        state["vectorstore"] = QdrantVectorStore(client=client, collection_name=COLLECTION, embedding=embeddings)
        state["qdrant_ok"] = True
    except Exception as exc:
        state["errors"].append(f"Qdrant : {type(exc).__name__}: {exc}"); return state

    try:
        # Les modèles « gpt-oss » raisonnent avant de répondre : on limite cet effort et on
        # laisse plus de tokens (la réflexion compte dans max_tokens, sinon la réponse est coupée).
        is_reasoning = "gpt-oss" in MODEL_CHAT.lower()
        extra = {"model_kwargs": {"reasoning_effort": "low"}} if is_reasoning else {}
        state["llm"] = ChatOpenAI(model=MODEL_CHAT, base_url=LLM_BASE_URL, api_key=LLM_API_KEY,
                                  temperature=0.2, timeout=LLM_TIMEOUT, max_retries=1,
                                  max_tokens=1500 if is_reasoning else LLM_MAX_TOKENS, **extra)
        state["llm_ok"] = True
        state["agent_ok"] = True
    except Exception as exc:
        state["errors"].append(f"LLM : {type(exc).__name__}: {exc}")
    return state


def run_connection_tests():
    """Tests manuels (bouton du diagnostic) : embedding + LLM."""
    out = []
    try:
        t = time.time()
        v = BgeM3Embeddings().embed_query("Agriculture au Sénégal")
        out.append(("BGE-M3", True, f"{len(v)} dimensions en {time.time()-t:.1f}s"))
    except Exception as exc:
        out.append(("BGE-M3", False, f"{type(exc).__name__}: {exc}"))
    try:
        t = time.time()
        r = services["llm"].invoke("Réponds uniquement : OK")
        out.append(("LLM", True, f"« {(r.content or '').strip()[:40]} » en {time.time()-t:.1f}s"))
    except Exception as exc:
        out.append(("LLM", False, f"{type(exc).__name__}: {exc}"))
    return out


# =========================== SESSION ===========================
defaults = {"language": "Français", "messages": [], "thread_id": str(uuid.uuid4()),
            "active_page": "Discussion (Chatbot)", "pending_prompt": None,
            "processed_user_count": 0, "feedback": {}, "last_audio_hash": None}
for k, v in defaults.items():
    st.session_state.setdefault(k, v)

services = initialize_agent()
ONLINE = all(services[k] for k in ("config_ok", "llm_ok", "bge_ok", "qdrant_ok", "agent_ok"))
lang = LANGS[st.session_state.language]


def now_hm():
    return datetime.now(DAKAR).strftime("%H:%M")


def format_answer(text: str) -> str:
    """Texte du LLM -> HTML sûr : intro + liste à coches vertes."""
    intro, items = [], []
    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        safe = html.escape(s)
        safe = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", safe)
        if re.match(r"^(-|\*|•|\d+[.)])\s+", s):
            items.append(re.sub(r"^(-|\*|•|\d+[.)])\s+", "", safe))
        else:
            (items if items else intro).append(safe)
    out = "<br>".join(intro)
    if items:
        out += "<ul>" + "".join(f"<li><span>{i}</span></li>" for i in items) + "</ul>"
    return out


@st.cache_data(show_spinner=False, max_entries=100)
def answer_to_pdf_bytes(question: str, answer: str):
    try:
        from fpdf import FPDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 16)
        pdf.cell(0, 10, "AgriChat Senegal AI", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 11)

        def clean(t):
            return t.replace("**", "").encode("latin-1", "replace").decode("latin-1")
        pdf.multi_cell(0, 7, clean("Question : " + question))
        pdf.ln(3)
        pdf.multi_cell(0, 7, clean(answer))
        return bytes(pdf.output()), "pdf", "application/pdf"
    except Exception:
        return (f"Question : {question}\n\n{answer}").encode("utf-8"), "txt", "text/plain"


@st.cache_data(ttl=3600, show_spinner=False, max_entries=300)
def retrieve_context(question: str, k: int) -> str:
    """Recherche Qdrant (avec cache : une même question n'est cherchée qu'une fois par heure)."""
    docs = initialize_agent()["vectorstore"].similarity_search(question, k=k)
    if not docs:
        return "Aucun document pertinent trouvé dans la base documentaire agricole."
    return "\n\n".join(
        f"DOCUMENT {i}\nSource : {d.metadata.get('source', 'Source non précisée')}\n"
        f"Contenu : {d.page_content[:1500]}"
        for i, d in enumerate(docs, start=1))


def ask_agent(question: str) -> str:
    if not ONLINE:
        return ("Je ne suis pas encore connecté à mon moteur IA. Ouvrez le « Diagnostic des connexions » "
                "en bas de page pour voir l'erreur exacte.")
    try:
        t0 = time.time()
        if GREETING.match(question) and len(question) < 60:
            contexte = "(Message de salutation : aucune recherche documentaire nécessaire.)"
        else:
            try:
                contexte = retrieve_context(question.strip(), RAG_TOP_K)
            except Exception as exc:
                log.warning(f"Recherche documentaire en échec : {type(exc).__name__}: {exc}")
                contexte = "Recherche documentaire indisponible pour le moment."
        t1 = time.time()

        historique = [(m["role"], m["content"][:1200])
                      for m in st.session_state.messages[-(HISTORY_MESSAGES + 1):-1]]
        user_msg = (f"[LANGUE DE RÉPONSE : {st.session_state.language}. {lang['instruction']}]\n\n"
                    f"EXTRAITS DE LA BASE DOCUMENTAIRE :\n{contexte}\n\nQUESTION : {question}")
        messages = [("system", SYSTEM_PROMPT)] + historique + [("user", user_msg)]

        rep = services["llm"].invoke(messages)
        t2 = time.time()
        log.warning(f"⏱ Recherche: {t1-t0:.1f}s | LLM: {t2-t1:.1f}s | total: {t2-t0:.1f}s")

        c = rep.content
        if isinstance(c, list):
            c = "\n".join(p.get("text", "") for p in c if isinstance(p, dict) and p.get("type") == "text")
        return (c or "").strip() or "Je n'ai pas réussi à produire une réponse. Réessayez."
    except Exception as exc:
        return f"Une erreur est survenue pendant la génération : {type(exc).__name__}: {exc}"


# =========================== BANDEAU INSTITUTIONNEL ===========================
crest = (f'<img class="gov-crest" src="{CREST_URI}" alt="Armoiries">' if CREST_URI
         else '<div class="gov-crest-fb">🇸🇳</div>')
right_img = (f'<div class="right-img" style="background-image:url({HEADER_RIGHT_URI})"></div>'
             if HEADER_RIGHT_URI else "")
st.markdown(f"""
<div class="gov-banner">
  {right_img}
  {crest}
  <div class="gov-rep"><b>RÉPUBLIQUE DU SÉNÉGAL</b><span>Un Peuple – Un But – Une Foi</span></div>
  <div class="gov-sep"></div>
  <div class="gov-min">Ministère de l’Agriculture, de la Souveraineté Alimentaire et de l’Élevage</div>
  <div class="gov-leaf">🍃</div>
</div>
""", unsafe_allow_html=True)

st.session_state.setdefault("menu_open", False)

st.markdown("""
<style>
/* ===== Bouton ☰ flottant : toujours visible sur téléphone et tablette ===== */
.st-key-mobile_menu_toggle{position:fixed!important;top:12px;left:12px;z-index:999999!important;
 width:auto!important;margin:0!important}
.st-key-mobile_menu_toggle button{
 width:60px!important;min-width:60px!important;height:56px!important;min-height:56px!important;
 padding:0!important;border:3px solid #fff!important;border-radius:16px!important;
 background:linear-gradient(145deg,#2fc45f,#087a37)!important;color:#fff!important;
 box-shadow:0 6px 18px #00000055!important}
.st-key-mobile_menu_toggle button p{font-size:32px!important;line-height:1!important;margin:0!important;color:#fff!important;font-weight:900!important}
.st-key-mobile_menu_toggle button:hover,.st-key-mobile_menu_toggle button:active{
 background:linear-gradient(145deg,#3ad46b,#0a8f40)!important;color:#fff!important}

/* Ordinateur : bouton caché, menu vert toujours affiché */
@media(min-width:1025px){.st-key-mobile_menu_toggle{display:none!important}}

/* Téléphone et tablette : le menu occupe toute la largeur */
@media(max-width:1024px){
 .gov-banner{padding-left:84px!important}
 .st-key-left_sidebar{min-height:0!important;height:auto!important;border-radius:14px!important;margin-bottom:10px!important}
 [data-testid="stHorizontalBlock"]:has(.st-key-left_sidebar){flex-wrap:wrap!important}
 [data-testid="stHorizontalBlock"]:has(.st-key-left_sidebar)>[data-testid="stColumn"],
 [data-testid="stHorizontalBlock"]:has(.st-key-left_sidebar)>[data-testid="column"]{
   min-width:100%!important;flex:1 1 100%!important}
}
</style>
""", unsafe_allow_html=True)

if st.button("✕" if st.session_state.menu_open else "☰", key="mobile_menu_toggle",
             help="Ouvrir ou fermer le menu"):
    st.session_state.menu_open = not st.session_state.menu_open
    st.rerun()

# Menu caché sur téléphone/tablette tant que le bouton n'a pas été touché.
if not st.session_state.menu_open:
    st.markdown("<style>@media(max-width:1024px){.st-key-left_sidebar{display:none!important}}</style>",
                unsafe_allow_html=True)

left, main = st.columns([0.9, 3.6], gap="small")

# =========================== COLONNE GAUCHE ===========================
with left:
    with st.container(key="left_sidebar"):
        st.markdown("""
        <div class="brand"><div class="brand-icon">🌱</div>
          <div><div class="brand-name">AgriChat<br>Sénégal AI</div><span class="brand-ver">v2.1</span></div></div>
        <div class="brand-desc">Assistant intelligent pour l’agriculture, l’élevage et la souveraineté alimentaire</div>
        """, unsafe_allow_html=True)

        for label, icon in PAGES:
            if label.startswith("À propos"):
                st.markdown('<div class="side-sep"></div>', unsafe_allow_html=True)
            if st.button(f"{icon}  {label}", key=f"nav_{label}", width="stretch",
                         type="primary" if st.session_state.active_page == label else "secondary"):
                st.session_state.active_page = label
                st.session_state.menu_open = False
                st.rerun()

        with st.container(key="lang_switch"):
            cols = st.columns(3, gap="small")
            for col, (code, lab) in zip(cols, [("Français", "🇫🇷 FR"), ("Wolof", "🇸🇳 WO"), ("English", "🇬🇧 EN")]):
                with col:
                    if st.button(lab, key=f"lang_{code}", width="stretch",
                                 type="primary" if st.session_state.language == code else "secondary"):
                        st.session_state.language = code
                        st.rerun()

        st.markdown(f'<div class="side-foot" style="background-image:url({FOOT_URI})"></div>', unsafe_allow_html=True)

# =========================== PANNEAU PRINCIPAL ===========================
with main:
    robot = (f'<img class="hero-robot" src="{ROBOT_URI}" alt="Robot AgriChat">' if ROBOT_URI
             else '<div class="hero-robot-fb">🤖</div>')
    st.markdown(f"""
    <div class="main-hero">
      {robot}
      <div class="hero-text">
        <div class="hero-title">AgriChat Sénégal AI <i>🍃</i></div>
        <div class="hero-pill"><span>🤖</span> Assistant Agricole Intelligent</div>
        <div class="hero-desc">Posez vos questions sur les cultures, l’élevage, les maladies,<br>
          la météo, les programmes agricoles et les subventions de l’État.</div>
      </div>
      <div class="hero-badge">
        <div class="flag"><i style="background:#0b8a3b"></i><i style="background:#fdef42;display:grid;place-items:center;color:#0b8a3b;font-size:14px">★</i><i style="background:#e31b23"></i></div>
        <div>Sénégal<br>Digital Agriculture</div><div class="ok">✓</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    page = st.session_state.active_page

    # ------------------------- DISCUSSION -------------------------
    if page == "Discussion (Chatbot)":
        submitted, typed = False, ""
        with st.container(key="chat_shell"):
            with st.container(height=640, key="chat_messages", border=False):
                robot_av = '<div class="av-bot-img" style="width:100%;height:100%"></div>' if ROBOT_URI else "🤖"

                st.markdown(f"""
                <div class="row-bot"><div class="av-bot">{robot_av}</div>
                  <div class="bot-main">
                    <div class="bot-head"><span>AgriChat Sénégal AI <span class="vf">✓</span></span>
                      <span class="when">{lang['today']}, {now_hm()}</span></div>
                    <div class="b-bot">{lang['welcome']}</div>
                  </div></div>
                """, unsafe_allow_html=True)

                if not st.session_state.messages:
                    st.markdown(f'<div class="cards-title">{lang["explore"]}</div>', unsafe_allow_html=True)
                    qcols = st.columns(5, gap="small")
                    for i, (label, prompt_text) in enumerate(lang["cards"]):
                        with qcols[i]:
                            with st.container(border=True):
                                img = find_card_image(i)
                                if img:
                                    st.image(img, width="stretch")
                                if st.button(label, key=f"card_{st.session_state.language}_{i}", width="stretch"):
                                    st.session_state.pending_prompt = prompt_text
                                    st.rerun()

                msgs = st.session_state.messages
                for idx, m in enumerate(msgs):
                    if m["role"] == "user":
                        av = ('<div class="av-user av-user-img"></div>' if PROFILE_URI
                              else '<div class="av-user-fb">DI</div>')
                        st.markdown(f"""
                        <div class="row-user"><div class="b-user">{html.escape(m['content'])}</div>{av}</div>
                        <div class="u-time">{m.get('time','')} <b>✓✓</b></div>
                        """, unsafe_allow_html=True)
                    else:
                        img_html = (f'<img class="ans-img" src="{MAIS_URI}" alt="">'
                                    if MAIS_URI and idx == 1 and "maïs" in msgs[0]["content"].lower() else "")
                        st.markdown(f"""
                        <div class="row-bot"><div class="av-bot">{robot_av}</div>
                          <div class="bot-main"><div class="ans-wrap">
                            <div class="b-bot">{format_answer(m['content'])}</div>{img_html}
                          </div></div></div>
                        """, unsafe_allow_html=True)

                        if idx == len(msgs) - 1:
                            with st.container(key="actions"):
                                a1, a2, a3, a4, a5 = st.columns([1, 1.1, 2.2, 1.2, 1.6], gap="small")
                                fb = st.session_state.feedback.get(idx)
                                with a1:
                                    if st.button("👍 Utile" + (" ✓" if fb == "up" else ""), key=f"up_{idx}"):
                                        st.session_state.feedback[idx] = "up"; st.rerun()
                                with a2:
                                    if st.button("👎 Peu utile" + (" ✓" if fb == "down" else ""), key=f"down_{idx}"):
                                        st.session_state.feedback[idx] = "down"; st.rerun()
                                with a4:
                                    with st.popover("↗ Partager"):
                                        st.text_area("Copiez la réponse :", m["content"], height=160, key=f"share_{idx}")
                                with a5:
                                    q = msgs[idx - 1]["content"] if idx > 0 else ""
                                    data, ext, mime = answer_to_pdf_bytes(q, m["content"])
                                    st.download_button("⬇ Télécharger (PDF)" if ext == "pdf" else "⬇ Télécharger",
                                                       data, file_name=f"agrichat_reponse.{ext}", mime=mime, key=f"dl_{idx}")

                if sum(1 for m in msgs if m["role"] == "user") > st.session_state.processed_user_count:
                    st.markdown(f"""
                    <div class="row-bot"><div class="av-bot">{robot_av}</div>
                      <div class="bot-main"><div class="typing-bubble"><i></i><i></i><i></i></div></div></div>
                    """, unsafe_allow_html=True)

            with st.form("chat_composer", clear_on_submit=True, border=False):
                c1, c2, c3, c4 = st.columns([0.5, 9, 0.5, 1.2], vertical_alignment="center")
                with c1:
                    st.markdown('<div class="ico">📎</div>', unsafe_allow_html=True)
                with c2:
                    typed = st.text_input("Votre message", placeholder=lang["placeholder"],
                                          label_visibility="collapsed", key="chat_message_input")
                with c3:
                    st.markdown('<div class="ico" title="Envoyer le message"> </div>', unsafe_allow_html=True)
                with c4:
                    submitted = st.form_submit_button("➤", width="stretch")

        # -------- SORTIE VOCALE : lecture de la dernière réponse --------
        last_answer = next(
            (m["content"] for m in reversed(st.session_state.messages)
             if m.get("role") == "assistant"),
            ""
        )
        if last_answer:
            with st.container(key="voice_reply_panel", border=False):
                st.markdown(
                    '<div class="voice-section-title">🔊 Écouter la réponse de Ndiaga</div>'
                    '<div class="voice-section-subtitle">La réponse peut être lue à voix haute dans la langue sélectionnée.</div>',
                    unsafe_allow_html=True,
                )
                speech_language = st.selectbox(
                    "Langue de lecture",
                    ["Français", "Wolof", "English"],
                    index=["Français", "Wolof", "English"].index(
                        st.session_state.language
                    ) if st.session_state.language in ["Français", "Wolof", "English"] else 0,
                    key="speech_language",
                )
                if speech_language == "Wolof":
                    st.caption(
                        "La disponibilité et la prononciation d'une voix wolof dépendent "
                        "des voix installées dans le navigateur ou le système."
                    )
                render_speech_player(last_answer, speech_language)

        # -------- ENTRÉE VOCALE : carte microphone -> Whisper -> chatbot --------
        with st.container(key="voice_panel", border=False):
            st.markdown(
                '<div class="voice-section-title">🎙️ Parler à AgriChat</div>'
                '<div class="voice-section-subtitle">Appuyez sur le microphone, posez votre question, puis validez l’enregistrement. '
                'Ndiaga transcrit votre voix et transmet automatiquement la question au chatbot.</div>'
                '<span class="voice-pill">● RECONNAISSANCE VOCALE IA</span>',
                unsafe_allow_html=True,
            )
            voice_ready = (bool(OPENAI_API_KEY) if STT_PROVIDER == "openai" else bool(groq_client))
            if not voice_ready:
                if STT_PROVIDER == "openai":
                    st.warning("Ajoutez OPENAI_API_KEY dans les Secrets Streamlit pour activer la transcription vocale.")
                else:
                    st.warning("Ajoutez GROQ_API_KEY et vérifiez que l'organisation autorise un modèle de transcription.")
            else:
                audio_file = st.audio_input(
                    "Démarrer / valider l’enregistrement vocal",
                    key="agrichat_audio_input",
                )
                if audio_file is not None:
                    audio_bytes = audio_file.getvalue()
                    audio_hash = hashlib.sha256(audio_bytes).hexdigest() if audio_bytes else None
                    if audio_hash and audio_hash != st.session_state.last_audio_hash:
                        try:
                            with st.spinner("🎧 AgriChat écoute et transcrit votre question..."):
                                transcribed_text = transcribe_audio(audio_file)
                            if transcribed_text:
                                st.session_state.last_audio_hash = audio_hash
                                st.markdown("**Votre question reconnue :**")
                                st.info(transcribed_text)
                                st.session_state.pending_prompt = transcribed_text
                                st.rerun()
                            else:
                                st.warning("Aucune parole reconnue. Parlez clairement puis réessayez.")
                        except Exception as exc:
                            st.error("La transcription audio a échoué.")
                            st.caption(f"{type(exc).__name__}: {exc}")

        prompt = None
        if st.session_state.pending_prompt:
            prompt = st.session_state.pending_prompt.strip()
            st.session_state.pending_prompt = None
        elif submitted and typed and typed.strip():
            prompt = typed.strip()

        if prompt:
            st.session_state.messages.append({"role": "user", "content": prompt, "time": now_hm()})
            st.rerun()

        n_user = sum(1 for m in st.session_state.messages if m["role"] == "user")
        if n_user > st.session_state.processed_user_count:
            question = next(m["content"] for m in reversed(st.session_state.messages) if m["role"] == "user")
            answer = ask_agent(question)
            st.session_state.messages.append({"role": "assistant", "content": answer, "time": now_hm()})
            st.session_state.processed_user_count = n_user
            st.rerun()

        if st.session_state.messages and st.button("🗑️ Effacer la conversation", key="clear_chat"):
            st.session_state.messages = []
            st.session_state.feedback = {}
            st.session_state.thread_id = str(uuid.uuid4())
            st.session_state.processed_user_count = 0
            st.session_state.last_audio_hash = None
            st.rerun()

    # ------------------------- MÉTÉO -------------------------
    elif page == "Météo & Alerte":
        st.markdown("## ⛅ Météo agricole et alertes")
        REGIONS = {"Dakar": (14.7167, -17.4677), "Diourbel": (14.65, -16.23), "Fatick": (14.34, -16.41),
                   "Kaffrine": (14.1059, -15.5508), "Kaolack": (14.15, -16.07), "Kédougou": (12.56, -12.18),
                   "Kolda": (12.89, -14.95), "Louga": (15.61, -16.22), "Matam": (15.65, -13.26),
                   "Saint-Louis": (16.03, -16.50), "Sédhiou": (12.71, -15.56), "Tambacounda": (13.77, -13.67),
                   "Thiès": (14.79, -16.93), "Ziguinchor": (12.56, -16.27)}
        region = st.selectbox("Région", list(REGIONS), index=list(REGIONS).index("Thiès"))

        @st.cache_data(ttl=600, show_spinner=False)
        def get_weather(lat, lon):
            r = requests.get("https://api.open-meteo.com/v1/forecast", params={
                "latitude": lat, "longitude": lon, "timezone": "Africa/Dakar", "forecast_days": 7,
                "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
                "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max"},
                timeout=15)
            r.raise_for_status()
            return r.json()
        try:
            w = get_weather(*REGIONS[region])
            cur, d = w["current"], w["daily"]
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Température", f"{round(cur['temperature_2m'])} °C")
            m2.metric("Humidité", f"{round(cur['relative_humidity_2m'])} %")
            m3.metric("Vent", f"{round(cur['wind_speed_10m'])} km/h")
            m4.metric("Pluie", f"{cur['precipitation']:.1f} mm")
            st.dataframe({"Jour": d["time"], "Min °C": d["temperature_2m_min"], "Max °C": d["temperature_2m_max"],
                          "Pluie (mm)": d["precipitation_sum"], "Prob. pluie %": d["precipitation_probability_max"]},
                         width="stretch", hide_index=True)
            st.caption("Source : Open-Meteo • Prévisions indicatives")
        except Exception as exc:
            st.warning(f"Données météo indisponibles : {type(exc).__name__}: {exc}")
        q = st.text_input("Votre commune et votre question météo")
        if st.button("Demander à AgriChat", type="primary") and q.strip():
            st.session_state.pending_prompt = "Météo agricole : " + q.strip()
            st.session_state.active_page = "Discussion (Chatbot)"
            st.rerun()

    # ------------------------- À PROPOS -------------------------
    elif page.startswith("À propos"):
        st.markdown("## ℹ️ À propos d'AgriChat Sénégal AI")
        st.write("Assistant conversationnel agricole multilingue (français, wolof, anglais) développé avec "
                 "Streamlit, BGE-M3, Qdrant et un modèle de langage via API compatible OpenAI.")
        st.warning("Prototype de démonstration : il n'est pas présenté comme un service officiellement agréé par le "
                   "Ministère. Les recommandations doivent être vérifiées par les services techniques compétents.")

    # ------------------------- AUTRES PAGES -------------------------
    elif page in PAGE_FORMS:
        title, desc, ph, prefix = PAGE_FORMS[page]
        st.markdown(f"## {title}")
        st.write(desc)
        q = st.text_area("Votre question", placeholder=ph)
        if st.button("Demander à AgriChat", type="primary") and q.strip():
            st.session_state.pending_prompt = prefix + q.strip()
            st.session_state.active_page = "Discussion (Chatbot)"
            st.rerun()

# =========================== DIAGNOSTIC ===========================
with st.expander("🔧 Diagnostic des connexions"):
    for label, key in [("Configuration (clés)", "config_ok"), ("LLM de chat", "llm_ok"),
                       ("BGE-M3 (embeddings)", "bge_ok"), ("Qdrant", "qdrant_ok"), ("Moteur de réponse", "agent_ok")]:
        st.write(f"{label} :", "✅" if services[key] else "❌")
    for _n in SECRET_NAMES:
        st.write(f"- {_n} :", "✅ présent" if os.getenv(_n) else "❌ absent")
    if STT_PROVIDER == "openai":
        st.write("Reconnaissance vocale OpenAI :", "✅ prête" if OPENAI_API_KEY else "❌ OPENAI_API_KEY absente")
        st.write("Modèle STT :", OPENAI_STT_MODEL)
    else:
        st.write("Reconnaissance vocale Groq :", "✅ prête" if groq_client else "❌ GROQ_API_KEY absente")
        st.write("Modèle STT prioritaire :", STT_MODEL)
        st.write("Modèles de secours :", ", ".join(STT_FALLBACK_MODELS) or "Aucun")
    if SECRETS_ERROR:
        st.error(f"Lecture des Secrets impossible : {SECRETS_ERROR}")
    st.write("Modèle :", MODEL_CHAT, "| Collection :", COLLECTION, "| Vecteurs :", services["points"],
             "| Top-K :", RAG_TOP_K)
    for e in services["errors"]:
        st.error(e)
    c_a, c_b = st.columns(2)
    with c_a:
        if st.button("▶ Tester embeddings + LLM (mesure les temps)") and ONLINE:
            for name, ok, info in run_connection_tests():
                (st.success if ok else st.error)(f"{name} : {info}")
    with c_b:
        if st.button("Réinitialiser les connexions"):
            st.cache_resource.clear()
            st.cache_data.clear()
            st.rerun()

st.markdown('<div class="disclaimer">AgriChat Sénégal AI • Prototype de démonstration • '
            'Les conseils techniques doivent être vérifiés auprès des services compétents.</div>',
            unsafe_allow_html=True)

