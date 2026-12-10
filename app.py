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
import os, sys, time, subprocess, requests
from getpass import getpass

print("📦 Installation des dépendances...")
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "streamlit", "langchain",
    "langchain-core", "langchain-ollama", "langchain-qdrant", "langgraph",
    "qdrant-client", "pypdf", "requests", "groq"], check=True)
print("✅ Dépendances installées.")

NOM_APP = "AgriChat Sénégal"
MODELE_CHAT = "gemma4:e4b"
MODELE_EMBED = "bge-m3"
QDRANT_COLLECTION = "Agrichat"
OLLAMA_BASE_URL = "http://127.0.0.1:11434"
os.environ["OLLAMA_BASE_URL"] = OLLAMA_BASE_URL

QDRANT_URL = os.environ.get("QDRANT_URL", "").strip()
QDRANT_API_KEY = os.environ.get("QDRANT_API_KEY", "").strip()
if not QDRANT_URL:
    QDRANT_URL = input("URL de ton cluster Qdrant : ").strip()
if not QDRANT_API_KEY:
    QDRANT_API_KEY = getpass("Clé API Qdrant (saisie masquée) : ").strip()
os.environ["QDRANT_URL"] = QDRANT_URL
os.environ["QDRANT_API_KEY"] = QDRANT_API_KEY

# Clé Groq facultative pour Whisper (entrée vocale).
# Dans Colab, ajoute GROQ_API_KEY dans Secrets (icône clé), ou saisis-la ici.
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "").strip()
if not GROQ_API_KEY:
    try:
        from google.colab import userdata
        GROQ_API_KEY = (userdata.get("GROQ_API_KEY") or "").strip()
    except Exception:
        pass
if not GROQ_API_KEY:
    GROQ_API_KEY = getpass("Clé API Groq (facultatif, Entrée pour ignorer) : ").strip()
if GROQ_API_KEY:
    os.environ["GROQ_API_KEY"] = GROQ_API_KEY
    print("✅ Clé Groq configurée pour Whisper.")
else:
    print("ℹ️ GROQ_API_KEY absente : le microphone vocal sera désactivé.")


# ---------------- OLLAMA ----------------
print("\n🦙 Vérification d'Ollama...")
try:
    requests.get(OLLAMA_BASE_URL + "/api/tags", timeout=3)
    print("✅ Ollama est déjà démarré.")
except Exception:
    print("Démarrage d'Ollama...")
    try:
        subprocess.run(["bash", "-lc", "apt-get update -qq && apt-get install -y -qq zstd pciutils lshw && curl -fsSL https://ollama.com/install.sh | sh"], check=True)
    except Exception as e:
        print("Installation Ollama :", str(e))
    OLLAMA_PROCESS = subprocess.Popen(["ollama", "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    for _ in range(30):
        try:
            requests.get(OLLAMA_BASE_URL + "/api/tags", timeout=3)
            print("✅ Serveur Ollama démarré.")
            break
        except Exception:
            time.sleep(2)
    else:
        raise RuntimeError("Impossible de démarrer Ollama.")

def modeles_ollama():
    r = requests.get(OLLAMA_BASE_URL + "/api/tags", timeout=20)
    r.raise_for_status()
    return [m.get("name", "") for m in r.json().get("models", [])]

modeles = modeles_ollama()
for modele in [MODELE_CHAT, MODELE_EMBED]:
    if not any(n == modele or n.startswith(modele + ":") for n in modeles):
        print(f"⬇️ Téléchargement de {modele}...")
        subprocess.run(["ollama", "pull", modele], check=True)
print("✅ Modèles Ollama disponibles :", modeles_ollama())

print(subprocess.run("nvidia-smi -L || echo '⚠️ AUCUN GPU : active GPU T4 (Exécution > Modifier le type)'",
                     shell=True, capture_output=True, text=True).stdout)
print("🔥 Préchargement des modèles en mémoire (1 à 3 minutes la première fois)...")
try:
    requests.post(OLLAMA_BASE_URL + "/api/generate", timeout=900,
                  json={"model": MODELE_CHAT, "prompt": "OK", "stream": False,
                        "keep_alive": "60m", "options": {"num_predict": 5}})
    requests.post(OLLAMA_BASE_URL + "/api/embed", timeout=300,
                  json={"model": MODELE_EMBED, "input": "test", "keep_alive": "60m"})
    print("✅ Modèles chargés en mémoire.")
except Exception as e:
    print("⚠️ Préchargement :", e)

# ============================================================
# APPLICATION STREAMLIT
# ============================================================
APP_CODE = '\nimport os, re, json, uuid, html, textwrap\nfrom datetime import datetime\nimport streamlit as st\nimport requests\nfrom groq import Groq\n\nst.set_page_config(page_title="AgriChat Sénégal | Ndiaga", page_icon="🌱",\n                   layout="wide", initial_sidebar_state="expanded")\n\nNOM_PROJET = "AgriChat Sénégal"\nNOM_ASSISTANT = "Ndiaga"\nINSTITUTION = "Ministère de l’Agriculture, de la Souveraineté alimentaire et de l’Élevage"\nOLLAMA_URL = os.environ.get("OLLAMA_BASE_URL", "http://127.0.0.1:11434")\nMODELE_CHAT = "gemma4:e4b"\nMODELE_EMBED = "bge-m3"\nCOLLECTION = "Agrichat"\nK = 4\nQDRANT_URL = os.environ.get("QDRANT_URL", "")\nQDRANT_API_KEY = os.environ.get("QDRANT_API_KEY", "")\n\n# ============================================================\n# VOIX — RECONNAISSANCE VOCALE WHISPER (Groq)\n# Lecture vocale : SpeechSynthesis dans le navigateur.\n# Aucun appel à Orpheus ou audio.speech.create.\n# ============================================================\ntry:\n    GROQ_API_KEY = (\n        os.environ.get("GROQ_API_KEY", "").strip()\n        or str(st.secrets.get("GROQ_API_KEY", "")).strip()\n    )\nexcept Exception:\n    GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "").strip()\n\ngroq_client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None\nMODELE_STT_VOIX = "whisper-large-v3-turbo"\n\ndef transcrire_audio(fichier_audio):\n    """Transcrit un enregistrement Streamlit avec Whisper."""\n    if groq_client is None:\n        raise RuntimeError("GROQ_API_KEY absente. Configure-la dans les secrets.")\n    if fichier_audio is None:\n        return ""\n    audio_bytes = fichier_audio.getvalue()\n    if not audio_bytes:\n        return ""\n\n    mime_type = getattr(fichier_audio, "type", None) or "audio/wav"\n    extension = "wav"\n    if "webm" in mime_type:\n        extension = "webm"\n    elif "mp4" in mime_type or "m4a" in mime_type:\n        extension = "m4a"\n    elif "mpeg" in mime_type or "mp3" in mime_type:\n        extension = "mp3"\n\n    resultat = groq_client.audio.transcriptions.create(\n        file=(f"question.{extension}", audio_bytes, mime_type),\n        model=MODELE_STT_VOIX,\n        response_format="text",\n        prompt=(\n            "Contexte agricole sénégalais : arachide, mil, maïs, riz, niébé, "\n            "semences, irrigation, engrais, sols, ravageurs et pluviométrie. "\n            "Transcrire fidèlement la langue réellement parlée."\n        )\n    )\n    if isinstance(resultat, str):\n        return resultat.strip()\n    return (getattr(resultat, "text", "") or "").strip()\n\n\n# ============================================================\n# ROBOT SVG (yeux qui clignotent + stéthoscope)\n# ============================================================\nROBOT_SVG = """\n<svg viewBox="0 0 240 300" xmlns="http://www.w3.org/2000/svg" class="robot-svg">\n <defs>\n  <linearGradient id="gh" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f0fdf4"/><stop offset="1" stop-color="#86efac"/></linearGradient>\n  <linearGradient id="gb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#dcfce7"/><stop offset="1" stop-color="#4ade80"/></linearGradient>\n  <linearGradient id="gv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#166534"/><stop offset="1" stop-color="#052e16"/></linearGradient>\n  <filter id="eyeGlow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="4" result="blur"/><feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter>\n </defs>\n <ellipse cx="120" cy="290" rx="70" ry="8" fill="#123b25" opacity=".15"/>\n <g class="float">\n  <line x1="120" y1="18" x2="120" y2="40" stroke="#15803d" stroke-width="5" stroke-linecap="round"/>\n  <circle cx="120" cy="14" r="8" fill="#22c55e" class="pulse"/>\n  <!-- casque -->\n  <rect x="34" y="78" width="16" height="44" rx="8" fill="#15803d"/>\n  <rect x="190" y="78" width="16" height="44" rx="8" fill="#15803d"/>\n  <path d="M42 80 Q120 -5 198 80" fill="none" stroke="#15803d" stroke-width="6"/>\n  <!-- tête -->\n  <rect x="46" y="40" width="148" height="110" rx="48" fill="url(#gh)" stroke="#86c99a" stroke-width="2"/>\n  <rect x="62" y="58" width="116" height="74" rx="34" fill="url(#gv)"/>\n  <!-- yeux -->\n  <ellipse class="eye" cx="96" cy="92" rx="14" ry="16" fill="#d9f99d" filter="url(#eyeGlow)"/>\n  <ellipse class="eye" cx="144" cy="92" rx="14" ry="16" fill="#d9f99d" filter="url(#eyeGlow)"/>\n  <circle cx="100" cy="86" r="4" fill="#fff"/><circle cx="148" cy="86" r="4" fill="#fff"/>\n  <path d="M104 116 Q120 128 136 116" fill="none" stroke="#bef264" stroke-width="4" stroke-linecap="round"/>\n  <circle cx="72" cy="112" r="6" fill="#f9a8d4" opacity=".55"/><circle cx="168" cy="112" r="6" fill="#f9a8d4" opacity=".55"/>\n  <!-- corps (blouse) -->\n  <path d="M64 168 Q120 150 176 168 L186 270 Q120 285 54 270 Z" fill="url(#gb)" stroke="#86c99a" stroke-width="2"/>\n  <path d="M104 160 L120 200 L136 160" fill="#15803d"/>\n  <rect x="140" y="222" width="26" height="22" rx="4" fill="#fff" stroke="#86c99a"/>\n  <path d="M146 233 h14 M153 226 v14" stroke="#ef4444" stroke-width="3" stroke-linecap="round"/>\n  <!-- décoration végétale -->\n  <path d="M84 160 C70 210 92 240 112 232 C130 226 134 206 124 192" fill="none" stroke="#334155" stroke-width="5" stroke-linecap="round"/>\n  <path d="M156 160 C170 200 150 228 130 224" fill="none" stroke="#334155" stroke-width="5" stroke-linecap="round"/>\n  <circle cx="118" cy="236" r="13" fill="#94a3b8" stroke="#334155" stroke-width="4"/>\n  <circle cx="118" cy="236" r="5" fill="#e2e8f0"/>\n  <!-- bras -->\n  <rect x="30" y="178" width="28" height="70" rx="14" fill="url(#gb)" stroke="#86c99a" stroke-width="2"/>\n  <g class="wave"><rect x="182" y="170" width="28" height="64" rx="14" fill="url(#gb)" stroke="#86c99a" stroke-width="2"/>\n  <circle cx="196" cy="168" r="13" fill="#e8f1fb" stroke="#86c99a" stroke-width="2"/></g>\n </g>\n</svg>\n"""\n\nMINI_SVG = """\n<svg viewBox="0 0 60 60" xmlns="http://www.w3.org/2000/svg">\n <circle cx="30" cy="30" r="30" fill="#dbeafe"/>\n <rect x="10" y="12" width="40" height="34" rx="14" fill="#fff" stroke="#15803d" stroke-width="2"/>\n <rect x="15" y="18" width="30" height="21" rx="9" fill="#123b25"/>\n <ellipse class="eye" cx="24" cy="28" rx="3.5" ry="4.5" fill="#bef264"/>\n <ellipse class="eye" cx="36" cy="28" rx="3.5" ry="4.5" fill="#bef264"/>\n <path d="M26 34 Q30 37 34 34" stroke="#bef264" stroke-width="1.8" fill="none" stroke-linecap="round"/>\n <path d="M14 50 Q30 42 46 50" stroke="#475569" stroke-width="2.5" fill="none"/>\n</svg>\n"""\n\nLEAF_SVG = """\n<svg viewBox="0 0 48 48" width="46" height="46" xmlns="http://www.w3.org/2000/svg">\n <circle cx="24" cy="24" r="22" fill="#dcfce7"/>\n <path d="M10 31C10 16 22 8 38 9C38 25 29 38 15 36" fill="#15803d"/>\n <path d="M13 36C20 27 26 21 35 14" stroke="#fff" stroke-width="2.5" fill="none" stroke-linecap="round"/>\n</svg>\n"""\n\nCSS = """\n<style>\n@import url(\'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap\');\nhtml, body, [class*="css"] { font-family: \'Inter\', sans-serif; }\n#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] { display:none !important; }\nheader[data-testid="stHeader"] { background: transparent; }\n.stApp { background: linear-gradient(160deg,#edf8ee 0%,#f7fcf5 45%,#e8f5e9 100%); color:#123b25; }\n.block-container { padding-top: 1.2rem; padding-bottom: 5rem; max-width: 1180px; }\n[data-testid="stSidebar"] { background: linear-gradient(180deg,#064e2b,#07532f 60%,#06351f); }\n[data-testid="stSidebar"] * { color:#fff !important; }\n[data-testid="stSidebar"] .stButton>button { background:transparent; border:0; text-align:left; justify-content:flex-start;\n   box-shadow:none; border-radius:10px; padding:.65rem .9rem; font-weight:600; }\n[data-testid="stSidebar"] .stButton>button:hover { background:rgba(255,255,255,.14); }\n[data-testid="stSidebar"] .stButton>button[kind="primary"] { background:#15803d; }\n\n.brand { display:flex; align-items:center; gap:12px; }\n.brand b { font-size:26px; font-weight:800; letter-spacing:-.5px; }\n.brand b span { color:#bef264; }\n.brand small { display:block; font-size:12px; opacity:.85; font-weight:500; }\n\n.hero { background: linear-gradient(120deg,#064e2b,#15803d 60%,#65a30d); color:#fff; border-radius:22px;\n   padding:22px 26px; display:flex; align-items:center; justify-content:space-between; gap:16px;\n   box-shadow:0 14px 34px rgba(11,42,107,.25); margin-bottom:16px; flex-wrap:wrap; }\n.hero .brand b { color:#fff; font-size:32px; } .hero .brand b span{color:#d9f99d;}\n.hero-identity { display:flex; align-items:center; gap:18px; min-width:0; }\n.hero-robot { width:150px; height:176px; flex:0 0 150px; display:flex; align-items:center; justify-content:center; }\n.hero-robot .robot-svg { width:100%; height:100%; max-width:none; filter:drop-shadow(0 9px 12px rgba(0,0,0,.22)); }\n.hero-title { min-width:0; }\n.hero-title strong { display:block; color:#fff; font-size:clamp(23px,3vw,35px); font-weight:900; letter-spacing:.4px; line-height:1.15; }\n.hero-title small { display:block; color:#dcfce7; font-size:14px; font-weight:600; margin-top:9px; }\n.hero-robot .eye { animation: blink 3.1s infinite; }\n@media (max-width:900px) { .hero-identity { gap:10px; } .hero-robot { width:118px; height:140px; flex-basis:118px; } .hero-title strong { font-size:23px; } .hero-title small { font-size:12px; } }\n.badge-on { background:#dcfce7; color:#166534; padding:7px 14px; border-radius:99px; font-weight:700; font-size:13px; }\n.badge-off { background:#fee2e2; color:#991b1b; padding:7px 14px; border-radius:99px; font-weight:700; font-size:13px; }\n.dot-on{display:inline-block;width:9px;height:9px;border-radius:50%;background:#22c55e;margin-right:6px;animation:pulse 1.6s infinite}\n\n.chips { display:grid; grid-template-columns:repeat(5,1fr); gap:12px; margin-bottom:18px; }\n.chip { background:#fff; border:1px solid #dbe7f5; border-radius:16px; padding:14px 8px; text-align:center;\n   font-weight:600; font-size:13px; color:#064e2b; box-shadow:0 6px 16px rgba(11,42,107,.07); transition:.2s; }\n.chip:hover { transform:translateY(-3px); box-shadow:0 12px 24px rgba(11,42,107,.14); }\n.chip i { font-style:normal; display:block; font-size:26px; margin-bottom:4px; }\n\n.stage { display:grid; grid-template-columns: 300px 1fr; gap:26px; align-items:center;\n   background:rgba(255,255,255,.65); border:1px solid #d6e5f7; border-radius:24px; padding:22px;\n   box-shadow:0 10px 30px rgba(11,42,107,.08); margin-bottom:14px; }\n.robot-svg { width:100%; max-width:280px; margin:auto; display:block; }\n.eye { animation: blink 4s infinite; transform-box: fill-box; transform-origin:center; }\n.float { animation: float 3.5s ease-in-out infinite; }\n.wave { animation: wave 2.2s ease-in-out infinite; transform-box: fill-box; transform-origin:50% 85%; }\n.pulse { animation: pulse 1.4s infinite; }\n@keyframes blink { 0%,90%,100%{transform:scaleY(1)} 94%{transform:scaleY(.08)} }\n@keyframes float { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-8px)} }\n@keyframes wave { 0%,100%{transform:rotate(0)} 50%{transform:rotate(-14deg)} }\n@keyframes pulse { 0%,100%{opacity:1} 50%{opacity:.35} }\n\n.bubble-bot { background:#e3efff; border:1px solid #c9ddf7; padding:16px 18px; border-radius:6px 20px 20px 20px;\n   color:#064e2b; font-size:16px; line-height:1.5; margin-bottom:12px; animation:pop .5s ease; }\n.ask { font-weight:700; color:#064e2b; margin:14px 0 8px; }\n@keyframes pop { from{opacity:0;transform:translateY(8px) scale(.97)} to{opacity:1;transform:none} }\n\n/* boutons d\'action (cartes) */\n.main .stButton>button { background:#fff; color:#064e2b; border:1px solid #c9ddf7; border-radius:14px; font-weight:600;\n   padding:.8rem 1rem; width:100%; justify-content:flex-start; box-shadow:0 4px 12px rgba(11,42,107,.07); transition:.2s; }\n.main .stButton>button:hover { border-color:#15803d; color:#15803d; transform:translateY(-2px); box-shadow:0 10px 20px rgba(29,78,216,.18); }\n.main .stButton>button[kind="primary"] { background:linear-gradient(120deg,#15803d,#65a30d); color:#fff; border:0; justify-content:center; }\n\n.trust { display:grid; grid-template-columns:repeat(3,1fr); gap:10px; background:linear-gradient(120deg,#064e2b,#15803d);\n   color:#fff; border-radius:18px; padding:16px 20px; margin-top:16px; font-weight:600; }\n.trust div { text-align:center; }\n\n/* chat */\n.chat-head { display:flex; align-items:center; gap:12px; background:#fff; border:1px solid #d6e5f7; border-radius:18px;\n   padding:12px 16px; margin-bottom:12px; box-shadow:0 6px 18px rgba(11,42,107,.07); }\n.av { width:44px; height:44px; flex:none; } .av svg{width:100%;height:100%}\n.row { display:flex; gap:10px; margin:10px 0; align-items:flex-end; animation:pop .35s ease; }\n.row.user { justify-content:flex-end; }\n.msg { max-width:78%; padding:12px 16px; line-height:1.5; font-size:15px; box-shadow:0 2px 8px rgba(11,42,107,.08); word-wrap:break-word; }\n.msg.bot { background:#fff; border:1px solid #dbe7f5; border-radius:18px 18px 18px 4px; color:#123b25; }\n.msg.user { background:#dcfce7; border-radius:18px 18px 4px 18px; color:#123b25; }\n.msg time { display:block; font-size:10px; color:#6b7f99; text-align:right; margin-top:4px; }\n.typing { display:inline-flex; gap:5px; padding:6px 2px; }\n.typing span { width:9px; height:9px; border-radius:50%; background:#8aa4c8; animation:bounce 1.2s infinite; }\n.typing span:nth-child(2){animation-delay:.18s} .typing span:nth-child(3){animation-delay:.36s}\n@keyframes bounce { 0%,60%,100%{transform:translateY(0);opacity:.5} 30%{transform:translateY(-7px);opacity:1} }\n\n.card { background:#fff; border:1px solid #dbe7f5; border-radius:16px; padding:18px; box-shadow:0 6px 16px rgba(11,42,107,.06); }\n.footer { text-align:center; color:#64748b; font-size:12px; padding:22px 0 6px; }\n\n/* barre mobile / hamburger : cachée sur ordinateur */\n.st-key-topbar, .st-key-mobilenav { display:none; }\n\n/* ----- TABLETTE ET TÉLÉPHONE ----- */\n@media (max-width: 900px) {\n  [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="stSidebarCollapseButton"] { display:none !important; }\n  .st-key-topbar { display:block; background:linear-gradient(120deg,#064e2b,#15803d); border-radius:16px; padding:8px 10px; margin-bottom:12px; }\n  .st-key-topbar [data-testid="stHorizontalBlock"] { flex-direction:row !important; flex-wrap:nowrap !important; align-items:center; gap:8px; }\n  .st-key-topbar [data-testid="stColumn"] { min-width:0 !important; }\n  .st-key-topbar .stButton>button { background:rgba(255,255,255,.15) !important; color:#fff !important; border:0 !important;\n     font-size:24px; width:48px; justify-content:center; padding:.2rem; box-shadow:none; }\n  .st-key-topbar .brand { color:#fff; } .st-key-topbar .brand b{font-size:22px} .st-key-topbar .brand b span{color:#d9f99d}\n  .st-key-mobilenav { display:block; background:#064e2b; border-radius:16px; padding:8px; margin-bottom:12px; }\n  .st-key-mobilenav .stButton>button { background:transparent; color:#fff; border:0; box-shadow:none; }\n  .st-key-mobilenav .stButton>button:hover { background:rgba(255,255,255,.15); color:#fff; }\n  .hero { display:none; }\n  .chips { grid-template-columns:repeat(3,1fr); }\n  .stage { grid-template-columns:1fr; text-align:center; padding:16px; }\n  .robot-svg { max-width:190px; }\n  .bubble-bot { text-align:left; }\n  .msg { max-width:88%; }\n  .block-container { padding-left:.8rem; padding-right:.8rem; }\n}\n@media (max-width: 560px) {\n  .chips { grid-template-columns:repeat(2,1fr); }\n  .trust { grid-template-columns:1fr; }\n}\n</style>\n"""\nst.markdown(CSS, unsafe_allow_html=True)\n\nimport streamlit.components.v1 as components\ncomponents.html("<script>try{const d=window.parent.document;d.documentElement.setAttribute(\'translate\',\'no\');d.documentElement.classList.add(\'notranslate\');d.documentElement.lang=\'fr\';if(!d.querySelector(\'meta[name=google]\')){const m=d.createElement(\'meta\');m.name=\'google\';m.content=\'notranslate\';d.head.appendChild(m);}}catch(e){}</script>", height=0)\n\ndef afficher_html(contenu):\n    contenu = textwrap.dedent(contenu).strip()\n    st.markdown(contenu, unsafe_allow_html=True)\n\ndef fmt(texte):\n    t = html.escape(texte)\n    t = re.sub(r"\\*\\*(.+?)\\*\\*", r"<b>\\1</b>", t)\n    return t.replace("\\n", "<br>")\n\n# ============================================================\n# SERVICES (mis en cache : initialisés une seule fois)\n# ============================================================\ndef verifier_ollama():\n    try:\n        r = requests.get(OLLAMA_URL + "/api/tags", timeout=5)\n        r.raise_for_status()\n        noms = [m.get("name", "") for m in r.json().get("models", [])]\n        ok = lambda m: any(n == m or n.startswith(m + ":") for n in noms)\n        return True, ok(MODELE_CHAT), ok(MODELE_EMBED), noms\n    except Exception as e:\n        return False, False, False, str(e)\n\n@st.cache_resource(show_spinner="Démarrage du moteur IA...")\ndef initialiser_services():\n    S = dict(AGENT=None, VECTORSTORE=None, OLLAMA_OK=False, GEMMA_OK=False, BGE_OK=False, QDRANT_OK=False,\n             AGENT_OK=False, POINTS=0, OLLAMA_ERREUR=None, QDRANT_ERREUR=None, AGENT_ERREUR=None)\n    LLM = None\n    try:\n        o, g, b, modeles = verifier_ollama()\n        S.update(OLLAMA_OK=o, GEMMA_OK=g, BGE_OK=b)\n        if not o: raise RuntimeError("Serveur Ollama indisponible.")\n        if not g: raise RuntimeError(f"Modèle {MODELE_CHAT} absent. Modèles : {modeles}")\n        if not b: raise RuntimeError(f"Modèle {MODELE_EMBED} absent. Modèles : {modeles}")\n    except Exception as e:\n        S["OLLAMA_ERREUR"] = str(e)\n\n    try:\n        from qdrant_client import QdrantClient\n        from langchain_ollama import OllamaEmbeddings\n        from langchain_qdrant import QdrantVectorStore\n        if not QDRANT_URL or not QDRANT_API_KEY:\n            raise RuntimeError("URL ou clé API Qdrant manquante.")\n        client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY, timeout=30, check_compatibility=False)\n        cols = [c.name for c in client.get_collections().collections]\n        if COLLECTION not in cols:\n            raise RuntimeError(f"La collection {COLLECTION} n\'existe pas. Collections : {cols}")\n        S["POINTS"] = client.get_collection(COLLECTION).points_count or 0\n        emb = OllamaEmbeddings(model=MODELE_EMBED, base_url=OLLAMA_URL)\n        S["VECTORSTORE"] = QdrantVectorStore.from_existing_collection(\n            embedding=emb, collection_name=COLLECTION, url=QDRANT_URL, api_key=QDRANT_API_KEY)\n        S["QDRANT_OK"] = True\n    except Exception as e:\n        S["QDRANT_ERREUR"] = str(e)\n\n    try:\n        if not (S["OLLAMA_OK"] and S["GEMMA_OK"]): raise RuntimeError("Gemma ne peut pas être testé.")\n        from langchain_ollama import ChatOllama\n        LLM = ChatOllama(model=MODELE_CHAT, base_url=OLLAMA_URL, temperature=0, keep_alive="60m")\n    except Exception as e:\n        S["OLLAMA_ERREUR"] = str(e); LLM = None\n\n    try:\n        if not S["QDRANT_OK"]: raise RuntimeError("Qdrant n\'est pas disponible.")\n        if LLM is None: raise RuntimeError("Le modèle Gemma n\'est pas disponible.")\n        from langchain.tools import tool\n        from langchain.agents import create_agent\n        from langgraph.checkpoint.memory import InMemorySaver\n        VS = S["VECTORSTORE"]\n\n        @tool\n        def chercher_documents(question: str) -> str:\n            """Recherche dans la base documentaire agricole les informations utiles sur les cultures, semences, sols, ravageurs, météo, marchés et accompagnement agricole au Sénégal."""\n            docs = VS.similarity_search(question, k=K)\n            if not docs: return "Aucun document pertinent trouvé."\n            return "\\n\\n".join(f"DOCUMENT {i}\\n{d.page_content}" for i, d in enumerate(docs, 1))\n\n        @tool\n        def date_heure_actuelles() -> str:\n            """Donne la date et l\'heure actuelles."""\n            from zoneinfo import ZoneInfo\n            return datetime.now(ZoneInfo("Africa/Dakar")).strftime("%d/%m/%Y à %H:%M au Sénégal")\n\n        @tool\n        def transmettre_conseiller(nom: str, telephone: str, motif: str) -> str:\n            """Enregistre localement une demande de rappel par un conseiller agricole. Aucun SMS ou appel automatique n’est envoyé."""\n            enregistrer_demande(nom, telephone, motif)\n            return "Votre demande a été enregistrée localement. Un responsable devra consulter le registre des demandes."\n\n        system_prompt = f"""\nTu es Ndiaga, l’assistant intelligent d’AgriChat Sénégal, destiné à faciliter l’accès des producteurs aux informations agricoles au Sénégal.\n\nTES MISSIONS :\n- Accueillir et accompagner les producteurs avec politesse.\n- Répondre aux questions sur les cultures, semences, sols, fertilisation, ravageurs, irrigation et pratiques agricoles.\n- Orienter vers les informations disponibles sur la météo, les prix des marchés et les aides agricoles.\n- Aider à formuler une demande de rappel par un conseiller agricole.\n\nRÈGLES IMPORTANTES :\n1. Pour toute information technique agricole, utilise chercher_documents.\n2. Ne fabrique jamais une dose, un prix, une date, une subvention ou une recommandation absente des documents.\n3. Si la base ne contient pas la réponse, indique clairement que l’information doit être confirmée auprès d’un service agricole ou d’un technicien.\n4. Ne recommande pas de dosage de pesticide sans informations fiables sur le produit, la culture et les consignes officielles.\n5. En cas d’intoxication ou d’exposition à un pesticide, recommande une prise en charge médicale urgente et ne donne pas de traitement improvisé.\n6. Une demande de rappel est seulement enregistrée localement : ne promets pas qu’un conseiller sera automatiquement averti.\n7. Réponds en français simple, clair et professionnel. Tu peux répondre dans la langue du producteur si tu en es capable.\n8. Ne prétends jamais que les prix ou la météo sont en temps réel si aucun service actualisé ne les fournit.\n"""\n        S["AGENT"] = create_agent(model=LLM, tools=[chercher_documents, date_heure_actuelles, transmettre_conseiller],\n                                  system_prompt=system_prompt, checkpointer=InMemorySaver())\n        S["AGENT_OK"] = True\n    except Exception as e:\n        S["AGENT_ERREUR"] = repr(e)\n    return S\n\ndef enregistrer_demande(nom, telephone, motif):\n    d = {"date": datetime.now().isoformat(), "nom": nom, "telephone": telephone, "motif": motif}\n    chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)), "demandes_conseillers_agricoles.jsonl")\n    with open(chemin, "a", encoding="utf-8") as f:\n        f.write(json.dumps(d, ensure_ascii=False) + "\\n")\n\nS = initialiser_services()\nEN_LIGNE = S["OLLAMA_OK"] and S["GEMMA_OK"] and S["BGE_OK"] and S["QDRANT_OK"] and S["AGENT_OK"]\nif not EN_LIGNE:\n    st.cache_resource.clear()\n\n# ============================================================\n# ÉTAT ET NAVIGATION\n# ============================================================\nPAGES = [("Accueil","🏠"),("Chat IA","🤖"),("Conseils agricoles","🌱"),("Météo agricole","🌦️"),("Prix des marchés","📈"),("Aides & subventions","🤝"),("Diagnostic","🔧"),("À propos","ℹ️")]\n\nfor cle, val in [("page","Accueil"),("historique",[]),("thread_id",str(uuid.uuid4())),("menu_open",False),("pending",None)]:\n    if cle not in st.session_state: st.session_state[cle] = val\n\ndef aller(page):\n    st.session_state.page = page\n    st.session_state.menu_open = False\n\nwith st.sidebar:\n    afficher_html(f\'<div class="brand" style="padding:8px 4px 14px">{LEAF_SVG}<div><b>Agri<span>Chat</span></b><small>AgriChat Sénégal</small></div></div>\')\n    for nom, ic in PAGES:\n        st.button(f"{ic}  {nom}", key=f"menu_{nom}", use_container_width=True,\n                  type="primary" if st.session_state.page == nom else "secondary", on_click=aller, args=(nom,))\n    st.divider()\n    (st.success if EN_LIGNE else st.error)("Assistant agricole disponible" if EN_LIGNE else "Assistant agricole indisponible")\n    st.caption("Ensemble pour une agriculture prospère au Sénégal 🇸🇳")\n\n# Barre mobile avec les 3 traits ☰\ndef barre_mobile():\n    with st.container(key="topbar"):\n        c1, c2 = st.columns([1, 5])\n        with c1:\n            if st.button("☰", key="burger"):\n                st.session_state.menu_open = not st.session_state.menu_open\n                st.rerun()\n        with c2:\n            afficher_html(f\'<div class="brand">{LEAF_SVG}<div><b>Agri<span>Chat</span></b></div></div>\')\n    if st.session_state.menu_open:\n        with st.container(key="mobilenav"):\n            for nom, ic in PAGES:\n                st.button(f"{ic}  {nom}", key=f"mob_{nom}", use_container_width=True, on_click=aller, args=(nom,))\n\ndef entete():\n    barre_mobile()\n    statut = (\'<span class="badge-on"><span class="dot-on"></span>En ligne</span>\' if EN_LIGNE\n              else \'<span class="badge-off">● Indisponible</span>\')\n    afficher_html(f"""\n    <div class="hero">\n      <div style="width:100%;display:flex;align-items:center;gap:10px;flex-wrap:wrap;font-size:13px;font-weight:700;color:#fff"><span style="font-size:25px">🇸🇳</span><span>RÉPUBLIQUE DU SÉNÉGAL</span><span style="opacity:.8">|</span><span>Ministère de l’Agriculture, de la Souveraineté alimentaire et de l’Élevage</span></div>\n      <div class="hero-identity">\n        <div class="hero-robot">{ROBOT_SVG}</div>\n        <div class="hero-title">\n          <strong>AGRICHAT SÉNÉGAL</strong>\n          <small>Science des données et IA générative</small>\n        </div>\n      </div>\n      <div>{statut}</div>\n    </div>""")\n\ndef poser(question):\n    st.session_state.pending = question\n    aller("Chat IA")\n\n# ============================================================\n# ACCUEIL\n# ============================================================\ndef page_accueil():\n    entete()\n    afficher_html("""\n    <div class="chips">\n      <div class="chip"><i>🌱</i>Conseils<br>agricoles</div>\n      <div class="chip"><i>🌦️</i>Météo<br>agricole</div>\n      <div class="chip"><i>📈</i>Prix des<br>marchés</div>\n      <div class="chip"><i>🤝</i>Aides &<br>subventions</div>\n      <div class="chip"><i>🌍</i>Accompagnement<br>des producteurs</div>\n    </div>""")\n    afficher_html(f"""\n    <div class="stage">\n      <div>{ROBOT_SVG}</div>\n      <div>\n        <div class="bubble-bot">Bonjour ! 👋<br>Je suis Ndiaga, votre assistant agricole.<br>\n        Posez vos questions sur les cultures, la météo, les prix du marché et les aides agricoles.</div>\n        <div class="ask">Comment puis-je vous accompagner dans vos activités agricoles ?</div>\n      </div>\n    </div>""")\n    actions = [("🌱  Conseils sur les cultures", "Quels conseils pour réussir la culture de l’arachide au Sénégal ?"),\n               ("🌦️  Météo agricole", "Quelles informations dois-je vérifier avant de planifier mes travaux agricoles ?"),\n               ("📈  Prix des marchés", "Où trouver les prix actualisés des produits agricoles ?"),\n               ("🤝  Aides et subventions", "Quelles informations faut-il vérifier pour bénéficier d’un accompagnement agricole ?"),\n               ("🐛  Maladies et ravageurs", "Mes feuilles d’arachide jaunissent. Quelles informations dois-je observer ?"),\n               ("💬  Contacter un conseiller", None)]\n    c1, c2 = st.columns(2)\n    for i, (lib, q) in enumerate(actions):\n        with (c1 if i % 2 == 0 else c2):\n            if q is None:\n                st.button(lib, key=f"act{i}", on_click=aller, args=("Conseils agricoles",))\n            else:\n                st.button(lib, key=f"act{i}", on_click=poser, args=(q,))\n    st.button("🤖  Discuter avec Ndiaga", key="open_chat", type="primary", use_container_width=True, on_click=aller, args=("Chat IA",))\n    afficher_html("""\n    <div class="trust"><div>🌱 Agriculture durable</div><div>⚡ Informations accessibles</div><div>🤝 Au service des producteurs</div></div>""")\n\n# ============================================================\n# ASSISTANT IA (style WhatsApp)\n# ============================================================\ndef extraire_reponse(resultat):\n    for m in reversed(resultat.get("messages", [])):\n        if getattr(m, "type", "") == "ai":\n            c = getattr(m, "content", "")\n            if isinstance(c, str) and c.strip(): return c\n            if isinstance(c, list):\n                txt = [e.get("text", "") for e in c if isinstance(e, dict) and e.get("type") == "text"]\n                if txt: return "\\n".join(txt)\n    return "Je n\'ai pas réussi à produire une réponse."\n\ndef bulle(role, contenu, heure=""):\n    h = f"<time>{heure}</time>" if heure else ""\n    if role == "user":\n        return f\'<div class="row user"><div class="msg user">{fmt(contenu)}{h}</div></div>\'\n    return f\'<div class="row"><div class="av">{MINI_SVG}</div><div class="msg bot">{fmt(contenu)}{h}</div></div>\'\n\nDOTS = f\'<div class="row"><div class="av">{MINI_SVG}</div><div class="msg bot"><div class="typing"><span></span><span></span><span></span></div></div></div>\'\n\ndef page_assistant():\n    barre_mobile()\n    statut = "● En ligne" if EN_LIGNE else "● Indisponible"\n    afficher_html(f"""\n    <div class="chat-head"><div class="av">{MINI_SVG}</div>\n      <div><b style="font-size:17px">AgriChat Sénégal</b><br><small style="color:{\'#16a34a\' if EN_LIGNE else \'#dc2626\'};font-weight:600">{statut}</small></div></div>""")\n    if not EN_LIGNE:\n        st.error("L’assistant agricole n’est pas disponible. Consultez la page Diagnostic.")\n        return\n\n    if not st.session_state.historique:\n        afficher_html(bulle("bot", "Bonjour ! 👋\\nJe suis Ndiaga, votre assistant agricole AgriChat Sénégal.\\nComment puis-je vous aider ?"))\n    for el in st.session_state.historique:\n        afficher_html(bulle(el["role"], el["content"], el.get("heure", "")))\n\n    # ---------------- LECTURE VOCALE : SpeechSynthesis navigateur ----------------\n    derniere_reponse = next(\n        (el["content"] for el in reversed(st.session_state.historique)\n         if el.get("role") == "assistant"),\n        ""\n    )\n    if derniere_reponse:\n        langue_selectionnee = st.selectbox(\n            "Langue de lecture vocale",\n            ["Français", "English", "Wolof (expérimental)"],\n            key="agri_langue_lecture"\n        )\n        code_langue = {\n            "Français": "fr-FR",\n            "English": "en-US",\n            "Wolof (expérimental)": "wo-SN"\n        }[langue_selectionnee]\n        texte_json = json.dumps(str(derniere_reponse), ensure_ascii=False)\n        langue_json = json.dumps(code_langue)\n        lecteur_html = f"""\n        <div style="font-family:Arial,sans-serif;padding:5px 0">\n          <button id="agriSpeakButton"\n            style="background:#15803d;color:white;border:0;border-radius:12px;\n                   padding:11px 18px;font-weight:700;cursor:pointer">\n            🔊 Écouter la réponse de Ndiaga\n          </button>\n          <span id="agriSpeakStatus" style="margin-left:10px;font-size:12px;color:#475569"></span>\n        </div>\n        <script>\n        (() => {{\n          const text = {texte_json};\n          const lang = {langue_json};\n          const button = document.getElementById("agriSpeakButton");\n          const status = document.getElementById("agriSpeakStatus");\n          if (!button) return;\n\n          button.addEventListener("click", () => {{\n            if (!("speechSynthesis" in window)) {{\n              status.textContent = "Synthèse vocale non prise en charge.";\n              return;\n            }}\n            window.speechSynthesis.cancel();\n            const utterance = new SpeechSynthesisUtterance(text);\n            utterance.lang = lang;\n            utterance.rate = 0.95;\n            utterance.pitch = 1.0;\n\n            const prefix = lang.toLowerCase().split("-")[0];\n            const voices = window.speechSynthesis.getVoices();\n            const selectedVoice = voices.find(v =>\n              v.lang && v.lang.toLowerCase().startsWith(prefix)\n            );\n\n            if (selectedVoice) {{\n              utterance.voice = selectedVoice;\n            }} else if (prefix === "wo") {{\n              status.textContent = "Aucune voix Wolof installée sur cet appareil.";\n              return;\n            }}\n\n            utterance.onstart = () => status.textContent = "Lecture en cours…";\n            utterance.onend = () => status.textContent = "Lecture terminée.";\n            utterance.onerror = (event) =>\n              status.textContent = "Erreur de lecture : " + event.error;\n            window.speechSynthesis.speak(utterance);\n          }});\n        }})();\n        </script>\n        """\n        components.html(lecteur_html, height=65, scrolling=False)\n\n\n    if st.session_state.get("a_repondre"):\n        afficher_html(DOTS)                                # les 3 points\n\n    # ---------------- MICROPHONE : audio -> texte ----------------\n    if groq_client is not None:\n        fichier_vocal = st.audio_input(\n            "🎙️ Parler à Ndiaga (enregistrer puis envoyer)",\n            key="agri_audio_input"\n        )\n        if fichier_vocal is not None:\n            import hashlib\n            audio_hash = hashlib.sha256(fichier_vocal.getvalue()).hexdigest()\n            if audio_hash != st.session_state.get("dernier_audio_traite"):\n                try:\n                    with st.spinner("🎧 Ndiaga écoute votre question..."):\n                        texte_vocal = transcrire_audio(fichier_vocal)\n                    st.session_state.dernier_audio_traite = audio_hash\n                    if texte_vocal:\n                        st.success("Transcription reconnue :")\n                        st.write(texte_vocal)\n                        st.session_state.pending = texte_vocal\n                        st.rerun()\n                    else:\n                        st.warning("Aucune parole reconnue. Parlez plus près du microphone et réessayez.")\n                except Exception as erreur_stt:\n                    st.error("La transcription vocale a échoué.")\n                    st.caption(str(erreur_stt))\n    else:\n        st.info("Micro désactivé : ajoute GROQ_API_KEY dans les secrets.")\n\n    question = st.chat_input("Écrivez votre message à Ndiaga...")\n    if not question and st.session_state.pending:\n        question, st.session_state.pending = st.session_state.pending, None\n\n    if question and question.strip():\n        st.session_state.historique.append({"role": "user", "content": question, "heure": datetime.now().strftime("%H:%M")})\n        st.session_state.a_repondre = question\n        st.rerun()\n\n    if st.session_state.get("a_repondre"):\n        q = st.session_state.a_repondre\n        try:\n            res = S["AGENT"].invoke({"messages": [{"role": "user", "content": q}]},\n                                    config={"configurable": {"thread_id": st.session_state.thread_id}})\n            reponse = extraire_reponse(res)\n        except Exception as e:\n            reponse = "Désolé, une erreur est survenue pendant la génération de la réponse."\n            st.session_state.erreur_chat = repr(e)\n        st.session_state.historique.append({"role": "assistant", "content": reponse, "heure": datetime.now().strftime("%H:%M")})\n        st.session_state.a_repondre = None\n        st.rerun()\n\n    if st.session_state.historique:\n        if st.button("🗑️ Effacer la conversation"):\n            st.session_state.historique = []\n            st.session_state.pending = None\n            st.session_state.dernier_audio_traite = None\n            st.session_state.thread_id = str(uuid.uuid4())\n            st.rerun()\n\n# ============================================================\n# AUTRES PAGES\n# ============================================================\ndef page_conseils():\n    entete()\n    st.subheader("🌱 Conseils agricoles")\n    st.write("Posez une question sur vos cultures, les sols, les semences, l’irrigation ou les ravageurs.")\n    q = st.text_input("Votre question agricole", placeholder="Ex. : Comment préparer le sol pour l’arachide ?")\n    if st.button("Demander à Ndiaga", use_container_width=True) and q.strip():\n        poser(q)\n        st.rerun()\n    st.caption("Les conseils techniques doivent être confirmés par les documents de référence et les agents agricoles compétents.")\n\ndef page_meteo():\n    entete()\n    st.subheader("🌦️ Météo agricole")\n    st.info("Cette version ne possède pas encore de connexion à une API météo en temps réel. Ndiaga peut vous aider à identifier les informations météorologiques à vérifier.")\n    st.button("Demander conseil à Ndiaga", on_click=poser, args=("Quelles données météo dois-je consulter avant de semer ?",), use_container_width=True)\n\ndef page_prix():\n    entete()\n    st.subheader("📈 Prix des marchés")\n    st.info("Les prix ne sont pas affichés comme des données en temps réel tant qu’une source officielle actualisée n’est pas connectée.")\n    st.button("Interroger Ndiaga sur les prix", on_click=poser, args=("Où puis-je vérifier les prix actuels des produits agricoles ?",), use_container_width=True)\n\ndef page_aides():\n    entete()\n    st.subheader("🤝 Aides et subventions")\n    st.write("Retrouvez les informations documentées sur les programmes d’accompagnement agricole.")\n    st.button("Demander des informations", on_click=poser, args=("Quelles aides et quels programmes d’accompagnement agricole sont documentés ?",), use_container_width=True)\n    st.divider()\n    st.markdown("#### Demander à être rappelé par un conseiller")\n    st.info("La demande est enregistrée localement. Aucun appel ou SMS automatique n’est envoyé.")\n    with st.form("form_conseiller"):\n        nom = st.text_input("Nom et prénom")\n        tel = st.text_input("Téléphone")\n        motif = st.text_area("Votre besoin agricole")\n        ok = st.form_submit_button("Enregistrer ma demande", use_container_width=True)\n    if ok:\n        if not nom.strip() or not tel.strip() or not motif.strip():\n            st.warning("Veuillez renseigner tous les champs.")\n        else:\n            enregistrer_demande(nom, tel, motif)\n            st.success("Demande enregistrée localement. Elle devra être consultée par un responsable.")\n\ndef page_diagnostic():\n    entete()\n    st.subheader("🔧 Diagnostic technique")\n    def ligne(nom, ok, detail=""):\n        (st.success if ok else st.error)(f"{\'✅\' if ok else \'❌\'} {nom} — {\'opérationnel\' if ok else \'indisponible\'}")\n        if detail: st.caption(str(detail))\n    ligne("Serveur Ollama", S["OLLAMA_OK"], S["OLLAMA_ERREUR"])\n    ligne("Modèle Gemma", S["GEMMA_OK"], MODELE_CHAT)\n    ligne("Modèle BGE-M3", S["BGE_OK"], MODELE_EMBED)\n    ligne("Connexion Qdrant", S["QDRANT_OK"], S["QDRANT_ERREUR"])\n    ligne("Agent LangGraph", S["AGENT_OK"], S["AGENT_ERREUR"])\n    st.divider()\n    st.write("Collection :", COLLECTION)\n    st.write("Nombre de vecteurs :", S["POINTS"])\n    st.write("Modèle d\'embedding :", MODELE_EMBED)\n    q = st.text_input("Question agricole de test", value="Quels conseils pour la culture de l’arachide ?")\n    if st.button("Tester Qdrant", use_container_width=True):\n        if not S["QDRANT_OK"]:\n            st.error("Qdrant n\'est pas connecté.")\n        else:\n            try:\n                docs = S["VECTORSTORE"].similarity_search(q, k=K)\n                st.success(f"{len(docs)} document(s) retrouvé(s).")\n                for i, d in enumerate(docs, 1):\n                    with st.expander(f"Document {i}"):\n                        st.write(d.page_content[:2500]); st.json(d.metadata)\n            except Exception as e:\n                st.error("Échec de la recherche vectorielle."); st.code(repr(e))\n    if st.button("🔄 Réinitialiser les services"):\n        st.cache_resource.clear(); st.rerun()\n\ndef page_apropos():\n    entete()\n    st.subheader("ℹ️ À propos d’AgriChat Sénégal")\n    st.write("AgriChat Sénégal est un prototype d’assistant conversationnel destiné à faciliter l’accès des producteurs aux informations agricoles.")\n    st.markdown("- **Streamlit** : interface responsive\\n- **Ollama / Gemma** : génération des réponses\\n- **BGE-M3** : embeddings\\n- **Qdrant** : base vectorielle documentaire\\n- **LangChain et LangGraph** : orchestration de l’agent IA")\n    st.warning("Les informations agricoles générées doivent être vérifiées auprès des services techniques compétents. Les prix et la météo ne sont pas garantis en temps réel.")\n\nPAGES_FONCTIONS = {"Accueil": page_accueil, "Chat IA": page_assistant, "Conseils agricoles": page_conseils, "Météo agricole": page_meteo, "Prix des marchés": page_prix, "Aides & subventions": page_aides, "Diagnostic": page_diagnostic, "À propos": page_apropos}\nPAGES_FONCTIONS.get(st.session_state.page, page_accueil)()\n\nafficher_html("""<div class="footer">AgriChat Sénégal — Assistant numérique agricole<br>\nLes réponses générées doivent être vérifiées par le personnel compétent.</div>""")\n'

# ============================================================
# ÉCRITURE ET VALIDATION DE L'APPLICATION STREAMLIT
# ============================================================
from pathlib import Path
import signal
import platform
import re

APP_PATH = Path("/content/app_streamlit.py")
APP_PATH.write_text(APP_CODE, encoding="utf-8")

print("\n🔍 Vérification de la syntaxe Python...")
subprocess.run(
    [sys.executable, "-m", "py_compile", str(APP_PATH)],
    check=True
)
print("✅ Syntaxe Python correcte.")

# ============================================================
# OUTILS DE GESTION DES PROCESSUS COLAB
# ============================================================
def arreter_processus_pidfile(pidfile):
    """Arrête uniquement le processus démarré par cette cellule."""
    pid_path = Path(pidfile)
    if not pid_path.exists():
        return
    try:
        pid = int(pid_path.read_text().strip())
        os.killpg(pid, signal.SIGTERM)
        time.sleep(2)
    except (ValueError, ProcessLookupError, PermissionError, OSError):
        pass
    finally:
        try:
            pid_path.unlink()
        except FileNotFoundError:
            pass

# Arrêter les anciens processus de cette installation (sans pkill -f).
arreter_processus_pidfile("/content/agrichat_streamlit.pid")
arreter_processus_pidfile("/content/agrichat_cloudflared.pid")

# ============================================================
# DÉMARRAGE STREAMLIT ET ATTENTE RÉELLE DE L'ÉTAT HEALTH
# ============================================================
PORT_STREAMLIT = 8501
URL_STREAMLIT = f"http://127.0.0.1:{PORT_STREAMLIT}"
STREAMLIT_LOG_PATH = Path("/content/agrichat_streamlit.log")

print("\n🚀 Démarrage de Streamlit...")
streamlit_log = open(STREAMLIT_LOG_PATH, "w", encoding="utf-8")

env_streamlit = os.environ.copy()
env_streamlit["OLLAMA_BASE_URL"] = OLLAMA_BASE_URL
env_streamlit["QDRANT_URL"] = QDRANT_URL
env_streamlit["QDRANT_API_KEY"] = QDRANT_API_KEY
if GROQ_API_KEY:
    env_streamlit["GROQ_API_KEY"] = GROQ_API_KEY

STREAMLIT_PROCESS = subprocess.Popen(
    [
        sys.executable, "-m", "streamlit", "run", str(APP_PATH),
        "--server.port=8501",
        "--server.address=0.0.0.0",
        "--server.headless=true",
        "--server.enableCORS=false",
        "--server.enableXsrfProtection=false",
        "--server.enableWebsocketCompression=false",
        "--browser.gatherUsageStats=false"
    ],
    stdout=streamlit_log,
    stderr=subprocess.STDOUT,
    env=env_streamlit,
    start_new_session=True
)
Path("/content/agrichat_streamlit.pid").write_text(
    str(STREAMLIT_PROCESS.pid), encoding="utf-8"
)

streamlit_ok = False
for _ in range(90):
    if STREAMLIT_PROCESS.poll() is not None:
        break
    try:
        health = requests.get(
            f"{URL_STREAMLIT}/_stcore/health",
            timeout=3
        )
        if health.status_code == 200:
            streamlit_ok = True
            break
    except requests.RequestException:
        pass
    time.sleep(2)

if not streamlit_ok:
    print("❌ Streamlit n'a pas démarré correctement.")
    try:
        streamlit_log.flush()
        print(STREAMLIT_LOG_PATH.read_text(encoding="utf-8", errors="ignore")[-8000:])
    except Exception:
        pass
    raise RuntimeError(
        "Serveur Streamlit indisponible sur le port 8501. "
        "Corrige les logs avant de lancer Cloudflare."
    )

print("✅ Streamlit opérationnel :", URL_STREAMLIT)

# ============================================================
# INSTALLATION / VÉRIFICATION DE CLOUDFLARED
# ============================================================
print("\n📦 Vérification de Cloudflared...")
ARCH = platform.machine().lower()
if ARCH in ("x86_64", "amd64"):
    CLOUDFLARED_ASSET = "cloudflared-linux-amd64"
elif ARCH in ("aarch64", "arm64"):
    CLOUDFLARED_ASSET = "cloudflared-linux-arm64"
else:
    raise RuntimeError(f"Architecture Colab non prise en charge : {ARCH}")

CLOUDFLARED_PATH = Path("/content/cloudflared")
if not CLOUDFLARED_PATH.exists():
    url_download = (
        "https://github.com/cloudflare/cloudflared/releases/latest/download/"
        + CLOUDFLARED_ASSET
    )
    subprocess.run(
        ["wget", "-q", url_download, "-O", str(CLOUDFLARED_PATH)],
        check=True
    )
    CLOUDFLARED_PATH.chmod(0o755)

# Vérifier que le binaire peut s'exécuter.
version = subprocess.run(
    [str(CLOUDFLARED_PATH), "--version"],
    capture_output=True, text=True, check=True
)
print("✅", version.stdout.strip())

# ============================================================
# CRÉATION DU QUICK TUNNEL VERS LE BON PORT (8501)
# ============================================================
print("\n🌐 Création du tunnel Cloudflare vers Streamlit:8501...")
TUNNEL_LOG_PATH = Path("/content/agrichat_cloudflare.log")
tunnel_log = open(TUNNEL_LOG_PATH, "w", encoding="utf-8")

CLOUDFLARED_PROCESS = subprocess.Popen(
    [
        str(CLOUDFLARED_PATH),
        "tunnel",
        "--no-autoupdate",
        "--protocol", "http2",
        "--url", URL_STREAMLIT
    ],
    stdout=tunnel_log,
    stderr=subprocess.STDOUT,
    start_new_session=True
)
Path("/content/agrichat_cloudflared.pid").write_text(
    str(CLOUDFLARED_PROCESS.pid), encoding="utf-8"
)

LIEN_AGRICHAT = None
for _ in range(90):
    if CLOUDFLARED_PROCESS.poll() is not None:
        break

    try:
        tunnel_log.flush()
        tunnel_logs = TUNNEL_LOG_PATH.read_text(
            encoding="utf-8", errors="ignore"
        )
    except Exception:
        tunnel_logs = ""

    match = re.search(
        r"https://[a-z0-9-]+\.trycloudflare\.com",
        tunnel_logs,
        flags=re.IGNORECASE
    )
    if match:
        LIEN_AGRICHAT = match.group(0)
        break

    time.sleep(2)

print("\n" + "=" * 65)
print("🌱 AGRICHAT SÉNÉGAL — DIAGNOSTIC DE DÉMARRAGE")
print("=" * 65)
print("Modèle conversationnel :", MODELE_CHAT)
print("Modèle embeddings      :", MODELE_EMBED)
print("Collection Qdrant      :", QDRANT_COLLECTION)
print("Ollama                 :", OLLAMA_BASE_URL)
print("Streamlit              :", "✅ OPÉRATIONNEL" if streamlit_ok else "❌ ARRÊTÉ")

try:
    requests.get(OLLAMA_BASE_URL + "/api/tags", timeout=8).raise_for_status()
    print("Ollama API             : ✅ CONNECTÉE")
except Exception as exc:
    print("Ollama API             : ⚠️", str(exc))

if LIEN_AGRICHAT:
    print("\n✅ TUNNEL CLOUDFLARE CRÉÉ")
    print("🔗 Ouvre cette nouvelle adresse (PC ou téléphone) :")
    print(LIEN_AGRICHAT)
    print("\n⚠️ Garde cette session Colab active.")
    print("⚠️ Si le runtime Colab s'arrête, le lien Quick Tunnel ne fonctionnera plus.")
else:
    print("\n❌ Le tunnel n'a pas fourni d'adresse publique.")
    print("----- Derniers logs Cloudflare -----")
    try:
        print(TUNNEL_LOG_PATH.read_text(
            encoding="utf-8", errors="ignore"
        )[-10000:])
    except Exception:
        pass
    raise RuntimeError(
        "Cloudflare n'a pas créé le tunnel. "
        "Vérifie les logs ci-dessus et relance cette cellule."
    )

print("=" * 65)
