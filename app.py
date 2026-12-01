# # ============================================================
# # AGRICHAT SENEGAL AI — Interface fidèle + véritable agent RAG
# # Streamlit | Gemma 4 E4B | BGE-M3 | Qdrant | LangGraph
# # ============================================================
# import os
# import json
# import uuid
# import html
# import base64
# from pathlib import Path
# from datetime import datetime
# from zoneinfo import ZoneInfo

# import requests
# import streamlit as st

# st.set_page_config(
#     page_title="AgriChat Sénégal AI",
#     page_icon="🌱",
#     layout="wide",
#     initial_sidebar_state="collapsed",
# )

# # --------------------------- CONFIGURATION ---------------------------
# OLLAMA_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
# MODEL_CHAT = os.getenv("OLLAMA_CHAT_MODEL", "gemma4:e4b")
# MODEL_EMBED = os.getenv("OLLAMA_EMBED_MODEL", "bge-m3")
# QDRANT_URL = os.getenv("QDRANT_URL", "").strip()
# QDRANT_API_KEY = os.getenv("QDRANT_API_KEY", "").strip()
# COLLECTION = os.getenv("QDRANT_COLLECTION", "Agrichat")
# TOP_K = int(os.getenv("RAG_TOP_K", "4"))
# APP_DIR = os.path.dirname(os.path.abspath(__file__))
# REQUESTS_FILE = os.path.join(APP_DIR, "demandes_conseillers_agricoles.jsonl")

# LANGS = {
#     "Français": {
#         "flag": "🇫🇷", "placeholder": "Écrivez votre question ici...",
#         "intro": "Posez vos questions sur les cultures, l’élevage, les intrants, les maladies et les programmes agricoles.",
#         "welcome": "Bonjour ! Je suis Ndiaga, votre assistant agricole. Comment puis-je vous aider ?",
#         "quick": ["Conseil culture", "Santé animale", "Maladies des cultures", "Calendrier agricole", "Aides & subventions"],
#         "instruction": "Réponds en français clair, simple et professionnel."
#     },
#     "Wolof": {
#         "flag": "🇸🇳", "placeholder": "Bindal sa laaj fii...",
#         "intro": "Laaj ci mbay, bey, mala, garab yi ak ndimbal yi ci wàllu agirikiltir.",
#         "welcome": "Asalaam maalekum ! Man maa ngi fi ngir dimbali leen ci mbay mi. Lan nga bëgg xam ?",
#         "quick": ["Ndimbal ci mbay", "Wér-gu-yaramu mala", "Jàngoro yi", "Jamono ji", "Ndimbal yi"],
#         "instruction": "Tontu ci wolof bu leer te yomb. Si tu ne peux pas garantir une réponse fiable en wolof, précise-le et réponds en français."
#     },
#     "English": {
#         "flag": "🇬🇧", "placeholder": "Type your question here...",
#         "intro": "Ask about crops, livestock, farm inputs, diseases and agricultural support programmes.",
#         "welcome": "Hello! I am Ndiaga, your agricultural assistant. How can I help you?",
#         "quick": ["Crop advice", "Animal health", "Crop diseases", "Crop calendar", "Grants & support"],
#         "instruction": "Answer in clear, simple and professional English."
#     },
# }

# # --------------------------- STYLE ---------------------------
# CHAT_BG_PATH = Path(__file__).resolve().parent / "fondse.webp"
# CHAT_BG_B64 = base64.b64encode(CHAT_BG_PATH.read_bytes()).decode("ascii") if CHAT_BG_PATH.exists() else ""
# STYLE = r"""
# <style>
# @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');
# :root{--g950:#03351f;--g900:#064526;--g800:#075b31;--g700:#087b3c;--g600:#0c9845;--g500:#27b84e;--pale:#e9f7e7;}
# html,body,[class*="css"]{font-family:Inter,sans-serif}
# .stApp{background:linear-gradient(135deg,#eaf5e7 0%,#f8fcf6 52%,#e2f1dc 100%);color:#14351f}
# .block-container{max-width:1700px;padding: .8rem 1rem 2rem!important}
# .hero-banner{width:100%;margin:0 0 14px;border-radius:24px;overflow:hidden;
#   border:1px solid #cfe6c8;box-shadow:0 12px 30px #124b2924;background:#e9f7e7}
# .hero-banner img{display:block;width:100%;height:auto;max-height:440px;object-fit:cover}
# .hero-fallback{min-height:190px;border-radius:22px;padding:35px;
#   background:linear-gradient(110deg,#064526,#20a64a);color:#fff}
# .hero-fallback-title{font-size:clamp(30px,4vw,58px);font-weight:900}
# .hero-fallback-sub{font-size:18px;font-weight:700;margin-top:12px}
# .chat-heading{display:flex;align-items:center;gap:12px;margin:4px 0 14px;
#   padding:12px 15px;border-radius:15px;background:#e9f7e7;border:1px solid #cfe6c8;color:#064b29}
# .chat-heading>span{font-size:26px}.chat-heading strong{display:block;font-size:17px;font-weight:900}
# .chat-heading small{display:block;font-size:11px;color:#49634e;margin-top:3px}

# #MainMenu,footer,[data-testid="stToolbar"]{visibility:hidden}
# header[data-testid="stHeader"]{background:transparent}
# .top-banner{
#  display:flex;align-items:center;gap:13px;min-height:112px;height:112px;padding:10px 18px;
#  border-radius:18px;color:#fff;position:relative;isolation:isolate;overflow:hidden;
#  background-color:#034326;background-position:center 48%;background-size:cover;
#  box-shadow:0 8px 22px #124b2938;border:1px solid #ffffff30
# }
# .top-banner:before{
#  content:"";position:absolute;inset:0;z-index:-1;
#  background:linear-gradient(90deg,rgba(0,48,27,.98) 0%,rgba(0,65,34,.94) 35%,
#  rgba(0,70,35,.72) 54%,rgba(0,35,19,.10) 100%)
# }
# .header-flag{width:58px;height:42px;object-fit:cover;flex:0 0 auto;border:1px solid #ffffff70;box-shadow:0 2px 8px #001b1066}
# .header-republic{min-width:210px}
# .header-crest{width:62px;height:76px;object-fit:contain;flex:0 0 auto;filter:drop-shadow(0 2px 4px #001b1055)}
# .header-divider{height:64px;border-left:1px solid #ffffff85;flex:0 0 1px}
# .header-ministry{min-width:250px;max-width:390px}
# .top-title{font-size:clamp(12px,1.35vw,19px);font-weight:850;line-height:1.25;text-shadow:0 2px 5px #001b10}
# .top-sub{font-size:10px;opacity:.96;text-shadow:0 2px 4px #001b10}
# .top-deco{margin-left:auto;font-size:28px;white-space:nowrap;filter:drop-shadow(0 2px 4px #00210f)}

# .layout{display:grid;grid-template-columns:270px minmax(450px,1fr) 355px;gap:14px;margin-top:14px}

# /* SIDEBAR : fond appliqué au vrai conteneur Streamlit */
# .st-key-left_sidebar{
#   background:
#     radial-gradient(ellipse at 20% 0%,#0b7540 0%,transparent 42%),
#     linear-gradient(180deg,#003d23 0%,#00502b 58%,#00351f 100%) !important;
#   color:#fff !important;
#   border-radius:20px !important;
#   padding:18px 13px 0 !important;
#   min-height:calc(100vh - 118px);
#   height:100%;
#   overflow:hidden;
#   box-shadow:0 12px 28px #063b2028;
# }
# .st-key-left_sidebar [data-testid="stVerticalBlock"]{gap: .35rem !important}
# .st-key-left_sidebar .brand{display:flex;align-items:center;gap:10px;margin:0 3px 0}
# .st-key-left_sidebar .brand-icon{height:58px;width:58px;flex:0 0 58px;border:2px solid #e5d77b;border-radius:50%;display:grid;place-items:center;font-size:31px;background:#064b2d;box-shadow:0 0 0 4px #ffffff0b}
# .st-key-left_sidebar .brand-name{font-size:23px;font-weight:900;line-height:1.05;letter-spacing:-.7px;color:#fff}
# .st-key-left_sidebar .version{font-size:10px;background:#a6e54e;color:#17451e;border-radius:9px;padding:3px 5px;white-space:nowrap}
# .st-key-left_sidebar .brand-desc{font-size:12px;line-height:1.45;margin:12px 7px 15px;text-align:center;color:#f0f8ee}
# .st-key-left_sidebar [data-testid="stButton"]{margin:0!important}
# .st-key-left_sidebar [data-testid="stButton"]>button{
#   width:100%!important;min-height:42px!important;height:auto!important;
#   padding:8px 10px!important;border:1px solid transparent!important;
#   border-radius:10px!important;background:transparent!important;
#   color:#fff!important;text-align:left!important;justify-content:flex-start!important;
#   font-size:13px!important;font-weight:650!important;box-shadow:none!important;
#   white-space:normal!important;line-height:1.25!important;
# }
# .st-key-left_sidebar [data-testid="stButton"]>button:hover{
#   background:#ffffff18!important;border-color:#ffffff30!important;
#   color:#fff!important;transform:translateX(2px)
# }
# .st-key-left_sidebar [data-testid="stButton"]>button[kind="primary"]{
#   background:linear-gradient(90deg,#43c91d,#19a63c)!important;
#   border-color:#62df36!important;box-shadow:0 4px 13px #001f1255!important;color:#fff!important
# }
# .st-key-left_sidebar .left-foot{margin-top:15px;position:relative;height:205px;min-height:205px;overflow:hidden;border-radius:13px 13px 18px 18px}
# .st-key-left_sidebar .left-foot svg{position:absolute;inset:0;width:100%;height:100%;display:block}
# .st-key-left_sidebar .left-foot-caption{position:absolute;left:8px;right:8px;bottom:9px;text-align:center;color:#fff;font-size:10px;font-weight:700;text-shadow:0 1px 4px #00351f}
# .chat-panel{background:#ffffffd9;border:1px solid #d6e8d1;border-radius:20px;padding:14px 16px;box-shadow:0 7px 22px #1b532714}
# .hero{display:flex;gap:15px;align-items:center;margin:0 0 15px}
# .robot{font-size:66px;filter:drop-shadow(0 5px 5px #86b984)}
# .hero h1{font-size:clamp(26px,2.8vw,40px);font-weight:900;color:#064b29;line-height:1.08;margin:0}
# .hero-pill{display:inline-block;background:linear-gradient(90deg,#0b8c3e,#20b54a);color:white;padding:7px 17px;border-radius:24px;font-size:13px;font-weight:800;margin:8px 0}
# .hero p{font-size:12px;line-height:1.5;margin:0;color:#273d2c}
# .st-key-chat_shell{background:rgba(255,255,255,.76);border:1px solid #d5e8cf;border-radius:22px;padding:12px 13px 12px;box-shadow:0 8px 24px #174c2014;backdrop-filter:blur(8px)}
# /* La bande de discussion reste fixe : seul son contenu défile. */
# .st-key-chat_messages{height:410px;max-height:410px;min-height:410px;overflow-y:auto!important;overflow-x:hidden!important;overscroll-behavior:contain;scrollbar-width:thin;scrollbar-color:#8bc58a transparent;background-image:linear-gradient(rgba(247,253,245,.70),rgba(247,253,245,.70)),url("data:image/webp;base64,__CHAT_BG__");background-size:cover;background-position:center;background-repeat:no-repeat;border:1px solid rgba(206,229,197,.95);border-radius:17px;padding:12px 14px;margin-bottom:10px;}
# .st-key-chat_messages [data-testid="stVerticalBlock"]{gap:.22rem!important}
# .st-key-chat_messages [data-testid="stElementContainer"],.st-key-chat_messages [data-testid="stMarkdown"]{margin:0!important;padding:0!important}
# .st-key-chat_messages p{margin:0!important}
# .chat-line{display:flex;gap:9px;margin:6px 0;align-items:flex-end;width:100%}
# .chat-line.user{justify-content:flex-end}
# .avatar{height:36px;width:36px;flex:0 0 36px;border-radius:50%;background:#e3f5dc;border:2px solid #b4d9a9;display:grid;place-items:center;font-size:21px;box-shadow:0 2px 7px #174c2020}
# .bubble{max-width:min(84%,680px);padding:10px 13px;border-radius:15px;line-height:1.45;font-size:13px;box-shadow:0 3px 10px #1e542014;white-space:pre-wrap;overflow-wrap:anywhere;backdrop-filter:blur(5px)}
# .bubble.user{background:rgba(205,244,198,.91);border:1px solid rgba(169,224,158,.95);border-radius:15px 15px 4px 15px}
# .bubble.bot{background:rgba(255,255,255,.91);border:1px solid rgba(218,235,213,.95);border-radius:5px 15px 15px 15px}
# .bot-name{font-weight:900;color:#07572c;margin-bottom:4px}
# .timestamp{font-size:10px;color:#728273;text-align:right;margin-top:4px}
# .typing-bubble{display:inline-flex;align-items:center;gap:6px;background:rgba(255,255,255,.94);border:1px solid #dce9d9;border-radius:5px 15px 15px 15px;padding:12px 15px;box-shadow:0 2px 8px #1e54200d;min-width:58px}
# .typing-bubble i{display:block;width:8px;height:8px;border-radius:50%;background:#159b43;animation:bounce 1.05s infinite}
# .typing-bubble i:nth-child(2){animation-delay:.16s}.typing-bubble i:nth-child(3){animation-delay:.32s}
# @keyframes bounce{0%,60%,100%{transform:translateY(0);opacity:.35}30%{transform:translateY(-6px);opacity:1}}
# .quick-title{font-weight:800;color:#064a27;font-size:12px;margin:9px 0 6px}
# .st-key-chat_shell [data-testid="stForm"]{margin-top:4px!important}
# .st-key-chat_shell [data-testid="stFormSubmitButton"] button{min-width:46px!important}
# .st-key-chat_shell div[data-testid="stTextInput"] input{border-radius:24px!important;background:#fff!important;border:1px solid #d5e7cf!important;min-height:43px}
# .st-key-chat_shell [data-testid="stFormSubmitButton"] button{border-radius:22px!important;background:linear-gradient(90deg,#0b8b3c,#22b34a)!important;color:#fff!important;border:0!important;min-height:43px;font-size:18px;font-weight:900}
# .st-key-chat_shell [data-testid="stForm"]{border:0!important;padding:0!important}
# .st-key-chat_shell [data-testid="stHorizontalBlock"]{align-items:center}
# .stButton>button{border-radius:18px!important;border:1px solid #b8dcb0!important;background:#f8fff5!important;color:#15582b!important;font-weight:700!important}
# .stButton>button:hover{border-color:#149441!important;transform:translateY(-1px)}
# div[data-testid="stTextInput"] input{border-radius:24px!important}
# div[data-testid="stChatInput"]{border-radius:25px!important}
# .right-stack{display:flex;flex-direction:column;gap:13px}
# .right-card{background:#ffffffdf;border:1px solid #d6e8d1;border-radius:18px;padding:14px;box-shadow:0 5px 15px #14502312}
# .lang-title{text-align:center;color:#064b28;font-weight:900;margin-bottom:8px}
# .weather{background:linear-gradient(115deg,#08723c,#064c2c);color:white;border-radius:17px;padding:14px}
# .weather-title{font-weight:800;font-size:13px}.weather-flex{display:flex;justify-content:space-between;align-items:center;margin-top:7px;gap:8px}
# .temp{font-size:33px;font-weight:900}.weather-details{font-size:11px;line-height:1.9}
# .card-title{background:linear-gradient(90deg,#087b36,#29ae40);color:white;padding:9px 11px;border-radius:11px;font-weight:900;margin-bottom:9px}
# .services{display:grid;grid-template-columns:repeat(3,1fr);gap:7px}
# .service{background:#f7fff4;border:1px solid #d3e8ce;border-radius:11px;text-align:center;padding:10px 3px;min-height:76px;font-size:10px;font-weight:800;color:#173d20}
# .service b{display:block;font-size:23px;margin-bottom:3px}
# .farmer{min-height:145px;border-radius:17px;padding:16px;color:white;background:linear-gradient(120deg,#064b2b,#328c3b);display:flex;flex-direction:column;justify-content:center}
# .farmer strong{font-size:18px;line-height:1.35;color:#ffeb5a}.farmer small{font-size:11px;line-height:1.5;margin-top:7px}
# .footer-note{text-align:center;color:#627c66;font-size:10px;margin-top:7px}
# @media(max-width:1150px){.layout{grid-template-columns:220px minmax(0,1fr)}.right-stack{grid-column:1/-1;display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}}
# @media(max-width:760px){
#  .block-container{padding:.35rem .35rem 1rem!important}
#  .top-banner{min-height:62px;padding:8px 9px;gap:7px;border-radius:12px}
#  .top-banner{min-height:78px;height:auto;padding:7px 8px;gap:6px;background-position:center}.header-flag{width:34px;height:25px}.header-republic{min-width:0}.header-crest{width:36px;height:45px}.header-divider{height:38px}.header-ministry{min-width:0;max-width:none;flex:1}.top-title{font-size:9px}.top-sub{font-size:7px}.top-deco{display:none}
#  .st-key-left_sidebar{min-height:0!important;height:auto!important;padding:12px 10px 10px!important;border-radius:14px!important}
#  .st-key-left_sidebar .brand-icon{height:43px;width:43px;flex-basis:43px;font-size:24px}
#  .st-key-left_sidebar .brand-name{font-size:19px}
#  .st-key-left_sidebar .brand-desc{font-size:10px;margin:8px 5px 9px}
#  .st-key-left_sidebar [data-testid="stButton"]>button{min-height:39px!important;font-size:12px!important;padding:7px 9px!important}
#  .st-key-left_sidebar .left-foot{height:135px;min-height:135px;margin-top:10px}
#  .chat-panel{min-height:620px;padding:12px 9px;border-radius:14px}
#  .hero-banner{border-radius:13px;margin-bottom:9px}.chat-heading{padding:9px 10px}
#  .chat-area{padding:8px;min-height:320px;max-height:none}
#  .avatar{height:31px;width:31px;flex-basis:31px;font-size:18px}
#  .bubble{font-size:12px;max-width:92%;padding:9px 10px}
#  .right-stack{display:flex;flex-direction:column}.service{font-size:9px;min-height:68px}
# }
# </style>
# """
# st.markdown(STYLE.replace("__CHAT_BG__", CHAT_BG_B64), unsafe_allow_html=True)

# # --------------------------- SERVICES / AGENT ---------------------------
# def check_ollama():
#     try:
#         resp = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
#         resp.raise_for_status()
#         names = [m.get("name", "") for m in resp.json().get("models", [])]
#         has_chat = any(n == MODEL_CHAT or n.startswith(MODEL_CHAT + ":") for n in names)
#         has_embed = any(n == MODEL_EMBED or n.startswith(MODEL_EMBED + ":") for n in names)
#         return True, has_chat, has_embed, names
#     except Exception as exc:
#         return False, False, False, str(exc)

# def save_callback_request(name, phone, reason):
#     record = {
#         "date": datetime.now(ZoneInfo("Africa/Dakar")).isoformat(),
#         "name": name, "phone": phone, "reason": reason
#     }
#     with open(REQUESTS_FILE, "a", encoding="utf-8") as f:
#         f.write(json.dumps(record, ensure_ascii=False) + "\n")

# @st.cache_resource(show_spinner="Connexion à Ollama, BGE-M3 et Qdrant...")
# def initialize_agent():
#     state = {
#         "agent": None, "vectorstore": None,
#         "ollama_ok": False, "gemma_ok": False, "bge_ok": False,
#         "qdrant_ok": False, "agent_ok": False, "points": 0,
#         "errors": []
#     }

#     ollama_ok, gemma_ok, bge_ok, models_or_error = check_ollama()
#     state.update(ollama_ok=ollama_ok, gemma_ok=gemma_ok, bge_ok=bge_ok)
#     if not ollama_ok:
#         state["errors"].append(f"Ollama inaccessible : {models_or_error}")
#     elif not gemma_ok:
#         state["errors"].append(f"Modèle {MODEL_CHAT} absent. Modèles détectés : {models_or_error}")
#     elif not bge_ok:
#         state["errors"].append(f"Modèle {MODEL_EMBED} absent. Modèles détectés : {models_or_error}")

#     if not (ollama_ok and gemma_ok and bge_ok):
#         return state

#     try:
#         from qdrant_client import QdrantClient
#         from langchain_ollama import OllamaEmbeddings
#         from langchain_qdrant import QdrantVectorStore

#         if not QDRANT_URL or not QDRANT_API_KEY:
#             raise RuntimeError("Configure QDRANT_URL et QDRANT_API_KEY dans les variables d'environnement.")
#         client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY, timeout=30, check_compatibility=False)
#         collections = [c.name for c in client.get_collections().collections]
#         if COLLECTION not in collections:
#             raise RuntimeError(f"Collection '{COLLECTION}' introuvable. Collections disponibles : {collections}")
#         info = client.get_collection(COLLECTION)
#         state["points"] = info.points_count or 0

#         embeddings = OllamaEmbeddings(model=MODEL_EMBED, base_url=OLLAMA_URL)
#         state["vectorstore"] = QdrantVectorStore.from_existing_collection(
#             embedding=embeddings, collection_name=COLLECTION,
#             url=QDRANT_URL, api_key=QDRANT_API_KEY
#         )
#         state["qdrant_ok"] = True
#     except Exception as exc:
#         state["errors"].append(f"Qdrant : {type(exc).__name__}: {exc}")
#         return state

#     try:
#         from langchain_ollama import ChatOllama
#         from langchain.tools import tool
#         from langchain.agents import create_agent
#         from langgraph.checkpoint.memory import InMemorySaver

#         llm = ChatOllama(model=MODEL_CHAT, base_url=OLLAMA_URL, temperature=0, keep_alive="30m")
#         vectorstore = state["vectorstore"]

#         @tool
#         def chercher_documents(question: str) -> str:
#             """Recherche dans la base documentaire agricole Qdrant des informations sur les cultures, sols, semences, ravageurs, maladies, élevage et programmes agricoles au Sénégal."""
#             docs = vectorstore.similarity_search(question, k=TOP_K)
#             if not docs:
#                 return "Aucun document pertinent n'a été trouvé dans la base documentaire."
#             return "\n\n".join(
#                 f"DOCUMENT {i}\n{doc.page_content}\nMétadonnées : {doc.metadata}"
#                 for i, doc in enumerate(docs, 1)
#             )

#         @tool
#         def date_heure_actuelles() -> str:
#             """Retourne la date et l'heure actuelles au Sénégal."""
#             return datetime.now(ZoneInfo("Africa/Dakar")).strftime("%d/%m/%Y à %H:%M (heure du Sénégal)")

#         @tool
#         def transmettre_conseiller(nom: str, telephone: str, motif: str) -> str:
#             """Enregistre localement une demande de rappel par un conseiller agricole. Aucun appel ou SMS automatique n'est envoyé."""
#             save_callback_request(nom, telephone, motif)
#             return "La demande a été enregistrée localement. Un responsable devra consulter le registre."

#         system_prompt = """
# Tu es Ndiaga, l'assistant intelligent d'AgriChat Sénégal, destiné à aider les producteurs au Sénégal.
# MISSIONS : répondre aux questions documentées sur les cultures, semences, sols, fertilisation,
# ravageurs, irrigation, élevage et accompagnement agricole.
# RÈGLES :
# 1. Pour toute question technique agricole, utilise obligatoirement chercher_documents.
# 2. Base tes réponses sur les documents retrouvés. Ne fabrique jamais une dose, un prix,
# une date, une subvention ou une recommandation absente des sources.
# 3. Si la base ne contient pas la réponse, dis-le clairement et recommande de consulter un agent agricole.
# 4. Ne recommande pas de dosage de pesticide sans source fiable et consignes officielles.
# 5. En cas d'intoxication ou d'exposition à un pesticide, recommande une prise en charge médicale urgente.
# 6. Une demande de rappel est enregistrée localement uniquement ; ne promets pas un appel automatique.
# 7. Réponds dans la langue explicitement demandée par l'utilisateur.
# 8. Ne prétends pas que la météo ou les prix sont en temps réel si aucun service actualisé n'est connecté.
# Présente les réponses clairement, avec des étapes pratiques et des précautions.
# """
#         state["agent"] = create_agent(
#             model=llm,
#             tools=[chercher_documents, date_heure_actuelles, transmettre_conseiller],
#             system_prompt=system_prompt,
#             checkpointer=InMemorySaver()
#         )
#         state["agent_ok"] = True
#     except Exception as exc:
#         state["errors"].append(f"Agent LangGraph : {type(exc).__name__}: {exc}")

#     return state

# # --------------------------- SESSION ---------------------------
# if "language" not in st.session_state:
#     st.session_state.language = "Français"
# if "messages" not in st.session_state:
#     st.session_state.messages = []
# if "thread_id" not in st.session_state:
#     st.session_state.thread_id = str(uuid.uuid4())
# if "active_page" not in st.session_state:
#     st.session_state.active_page = "Discussion (Chatbot)"
# if "pending_prompt" not in st.session_state:
#     st.session_state.pending_prompt = None

# services = initialize_agent()
# ONLINE = services["ollama_ok"] and services["gemma_ok"] and services["bge_ok"] and services["qdrant_ok"] and services["agent_ok"]
# lang = LANGS[st.session_state.language]

# # --------------------------- HERO VISUEL PRINCIPAL ---------------------------
# # Placez agrichat_hero_banner.png dans le même dossier que ce fichier Python.
# HERO_IMAGE = Path(__file__).resolve().parent / "agrichat_hero_banner.png"

# if HERO_IMAGE.exists():
#     hero_b64 = base64.b64encode(HERO_IMAGE.read_bytes()).decode("ascii")
#     st.markdown(
#         f"""
#         <div class="hero-banner">
#           <img src="data:image/png;base64,{hero_b64}"
#                alt="AgriChat Sénégal AI — Assistant agricole intelligent">
#         </div>
#         """,
#         unsafe_allow_html=True
#     )
# else:
#     st.markdown(
#         """
#         <div class="hero-fallback">
#           <div class="hero-fallback-title">🌱 AgriChat Sénégal AI</div>
#           <div class="hero-fallback-sub">Assistant Agricole Intelligent • Français | Wolof | English</div>
#         </div>
#         """,
#         unsafe_allow_html=True
#     )

# # --------------------------- NAVIGATION LATÉRALE ---------------------------
# left, center, right = st.columns([0.82, 2.55, 1.08], gap="small")

# PAGES = [
#     ("Discussion (Chatbot)", "⌂"), ("Conseils agricoles", "🌱"),
#     ("Élevage", "🐄"), ("Maladies des cultures", "🌿"),
#     ("Météo & Alerte", "🌤️"), ("Calendrier agricole", "▦"),
#     ("Prix des marchés", "▥"), ("Documents & Guides", "▤"),
#     ("À propos", "ⓘ")
# ]

# with left:
#     with st.container(key="left_sidebar"):
#         st.markdown("""
#         <div class="brand">
#           <div class="brand-icon">🌱</div>
#           <div><div class="brand-name">AgriChat<br>Sénégal AI <span class="version">v1.0</span></div></div>
#         </div>
#         <div class="brand-desc">
#           Assistant intelligent pour l'agriculture, l'élevage et la souveraineté alimentaire
#         </div>
#         """, unsafe_allow_html=True)

#         for label, icon in PAGES:
#             active = st.session_state.active_page == label
#             if st.button(
#                 f"{icon}   {label}",
#                 key=f"nav_{label}",
#                 use_container_width=True,
#                 type="primary" if active else "secondary"
#             ):
#                 st.session_state.active_page = label
#                 st.rerun()

#         # Illustration agricole placée après les boutons, dans le même conteneur vert.
#         st.markdown("""
#         <div class="left-foot" aria-label="Illustration agricole du Sénégal">
#           <svg viewBox="0 0 320 205" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">
#             <defs>
#               <linearGradient id="skyAgri" x1="0" y1="0" x2="0" y2="1">
#                 <stop offset="0" stop-color="#0a6338"/><stop offset=".55" stop-color="#d9a64b"/><stop offset="1" stop-color="#f7d887"/>
#               </linearGradient>
#               <linearGradient id="fieldAgri" x1="0" y1="0" x2="0" y2="1">
#                 <stop offset="0" stop-color="#6fb52d"/><stop offset="1" stop-color="#164d24"/>
#               </linearGradient>
#             </defs>
#             <rect width="320" height="205" fill="url(#skyAgri)"/>
#             <circle cx="246" cy="91" r="25" fill="#ffe49a" opacity=".8"/>
#             <path d="M0 139 Q70 111 135 140 T320 132 V205 H0Z" fill="#477e29"/>
#             <path d="M0 153 Q85 127 160 151 T320 147 V205 H0Z" fill="url(#fieldAgri)"/>
#             <g stroke="#b2d94d" stroke-width="2" opacity=".9">
#               <path d="M8 205l25-45m8 45 22-49m17 49 18-42m25 42 18-49m18 49 18-43m23 43 20-50m19 50 18-42m15 42 17-48"/>
#             </g>
#             <path d="M154 158 Q160 127 155 103 Q149 85 132 75 Q145 79 157 93 Q152 65 160 44 Q166 71 165 91 Q180 70 199 67 Q180 83 168 106 Q167 133 176 158Z" fill="#173d20"/>
#             <g fill="#174b25">
#               <ellipse cx="159" cy="49" rx="49" ry="19"/><ellipse cx="123" cy="61" rx="34" ry="14"/>
#               <ellipse cx="198" cy="59" rx="35" ry="15"/><ellipse cx="145" cy="36" rx="29" ry="13"/><ellipse cx="184" cy="37" rx="32" ry="13"/>
#             </g>
#             <path d="M0 178 Q75 166 145 183 T320 174 V205 H0Z" fill="#0b4c27"/>
#             <path d="M0 184 Q95 169 180 187 T320 181 V205 H0Z" fill="#087a38"/>
#             <path d="M0 192 Q90 178 180 195 T320 189 V205 H0Z" fill="#f3d22d"/>
#             <path d="M0 199 Q90 187 180 202 T320 197 V205 H0Z" fill="#d83b32"/>
#             <path d="M62 183l4 9 10 1-8 6 3 9-9-5-9 5 3-9-8-6 10-1Z" fill="#087a38"/>
#           </svg>
#           <div class="left-foot-caption">Le numérique au service de l’agriculture sénégalaise 🇸🇳</div>
#         </div>
#         """, unsafe_allow_html=True)

# with center:
#     if st.session_state.active_page == "Discussion (Chatbot)":
#         st.markdown(
#             '<div class="chat-heading"><span>💬</span><div><strong>Votre assistant agricole</strong>'
#             '<small>Posez votre question à Ndiaga, votre assistant intelligent.</small></div></div>',
#             unsafe_allow_html=True
#         )

#         # Un seul panneau regroupe les messages, les suggestions et la zone de saisie.
#         with st.container(key="chat_shell"):
#             with st.container(height=410, key="chat_messages"):
#                 if not st.session_state.messages:
#                     st.markdown(f"""
#                     <div class="chat-line">
#                       <div class="avatar">🤖</div>
#                       <div class="bubble bot">
#                         <div class="bot-name">AgriChat Sénégal AI</div>
#                         {html.escape(lang['welcome'])}
#                       </div>
#                     </div>
#                     """, unsafe_allow_html=True)

#                 for message in st.session_state.messages:
#                     if message["role"] == "user":
#                         st.markdown(f"""
#                         <div class="chat-line user">
#                           <div class="bubble user">
#                             {html.escape(message['content'])}
#                             <div class="timestamp">{message.get('time','')}</div>
#                           </div>
#                         </div>
#                         """, unsafe_allow_html=True)
#                     else:
#                         st.markdown(f"""
#                         <div class="chat-line">
#                           <div class="avatar">🤖</div>
#                           <div class="bubble bot">
#                             <div class="bot-name">AgriChat Sénégal AI</div>
#                             {html.escape(message['content']).replace(chr(10), '<br>')}
#                             <div class="timestamp">{message.get('time','')}</div>
#                           </div>
#                         </div>
#                         """, unsafe_allow_html=True)

#                 # L'indicateur apparaît pendant l'appel réel à l'agent.
#                 pending_count = sum(1 for m in st.session_state.messages if m["role"] == "user")
#                 processed_count = st.session_state.get("processed_user_count", 0)
#                 if pending_count > processed_count:
#                     st.markdown("""
#                     <div class="chat-line">
#                       <div class="avatar">🤖</div>
#                       <div>
#                         <div class="bot-name">Ndiaga écrit</div>
#                         <div class="typing-bubble" aria-label="Ndiaga est en train d’écrire"><i></i><i></i><i></i></div>
#                       </div>
#                     </div>
#                     """, unsafe_allow_html=True)

#             st.markdown('<div class="quick-title">Exemples de questions :</div>', unsafe_allow_html=True)
#             quick_cols = st.columns(5)
#             for i, quick_prompt in enumerate(lang["quick"]):
#                 with quick_cols[i]:
#                     if st.button(
#                         quick_prompt,
#                         key=f"quick_{st.session_state.language}_{i}",
#                         use_container_width=True
#                     ):
#                         st.session_state.pending_prompt = quick_prompt
#                         st.rerun()

#             with st.form("chat_composer", clear_on_submit=True, border=False):
#                 input_col, send_col = st.columns([8, 1])
#                 with input_col:
#                     typed_prompt = st.text_input(
#                         "Votre message",
#                         placeholder=lang["placeholder"],
#                         label_visibility="collapsed",
#                         key="chat_message_input"
#                     )
#                 with send_col:
#                     submitted = st.form_submit_button("➤", use_container_width=True)

#         # Traitement des questions saisies ou choisies parmi les suggestions.
#         prompt = None
#         if st.session_state.pending_prompt:
#             prompt = st.session_state.pending_prompt.strip()
#             st.session_state.pending_prompt = None
#         elif submitted and typed_prompt and typed_prompt.strip():
#             prompt = typed_prompt.strip()

#         if prompt:
#             st.session_state.messages.append({
#                 "role": "user",
#                 "content": prompt,
#                 "time": datetime.now(ZoneInfo("Africa/Dakar")).strftime("%H:%M")
#             })
#             st.rerun()

#         if "processed_user_count" not in st.session_state:
#             st.session_state.processed_user_count = 0

#         user_count = sum(1 for m in st.session_state.messages if m["role"] == "user")
#         if user_count > st.session_state.processed_user_count:
#             question = next(
#                 m["content"] for m in reversed(st.session_state.messages)
#                 if m["role"] == "user"
#             )

#             if not ONLINE:
#                 answer = (
#                     "Je ne suis pas encore connecté à mon moteur IA. "
#                     "Vérifiez Ollama, les modèles Gemma/BGE-M3 et la connexion Qdrant."
#                 )
#             else:
#                 try:
#                     instruction = lang["instruction"]
#                     user_message = (
#                         f"[LANGUE DE RÉPONSE : {st.session_state.language}. "
#                         f"{instruction}]\\n\\n{question}"
#                     )
#                     result = services["agent"].invoke(
#                         {"messages": [{"role": "user", "content": user_message}]},
#                         config={"configurable": {"thread_id": st.session_state.thread_id}}
#                     )
#                     answer = ""
#                     for msg in reversed(result.get("messages", [])):
#                         if getattr(msg, "type", "") == "ai":
#                             content = getattr(msg, "content", "")
#                             if isinstance(content, str) and content.strip():
#                                 answer = content
#                                 break
#                             if isinstance(content, list):
#                                 answer = "\\n".join(
#                                     part.get("text", "") for part in content
#                                     if isinstance(part, dict) and part.get("type") == "text"
#                                 )
#                                 if answer:
#                                     break
#                     if not answer:
#                         answer = "Je n'ai pas réussi à produire une réponse. Réessayez."
#                 except Exception as exc:
#                     answer = (
#                         f"Une erreur est survenue pendant la génération : "
#                         f"{type(exc).__name__}: {exc}"
#                     )

#             st.session_state.messages.append({
#                 "role": "assistant",
#                 "content": answer,
#                 "time": datetime.now(ZoneInfo("Africa/Dakar")).strftime("%H:%M")
#             })
#             st.session_state.processed_user_count = user_count
#             st.rerun()

#         if st.session_state.messages and st.button("🗑️ Effacer la conversation", key="clear_chat"):
#             st.session_state.messages = []
#             st.session_state.thread_id = str(uuid.uuid4())
#             st.session_state.processed_user_count = 0
#             st.rerun()

#     elif st.session_state.active_page == "Conseils agricoles":
#         st.markdown("## 🌱 Conseils agricoles")
#         st.write("Posez une question sur les cultures, les sols, les semences, la fertilisation, l'irrigation ou les ravageurs.")
#         q = st.text_area("Votre question", placeholder="Ex. : Comment préparer le sol pour la culture de l'arachide ?")
#         if st.button("Demander à Ndiaga", type="primary") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "Élevage":
#         st.markdown("## 🐄 Élevage et santé animale")
#         q = st.text_area("Décrivez votre question sur l'élevage")
#         if st.button("Interroger Ndiaga", type="primary") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "Maladies des cultures":
#         st.markdown("## 🍃 Maladies et ravageurs")
#         q = st.text_area("Décrivez les symptômes observés, la culture et votre commune")
#         if st.button("Demander une orientation", type="primary") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "Météo & Alerte":
#         st.markdown("## 🌤️ Météo agricole et alertes")
#         st.info("Aucune API météo temps réel n'est connectée dans cette version. Les réponses documentaires ne remplacent pas une prévision actualisée.")
#         q = st.text_input("Votre commune et votre question météo")
#         if st.button("Demander à Ndiaga") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "Calendrier agricole":
#         st.markdown("## 🗓️ Calendrier agricole")
#         q = st.text_area("Culture, région et période concernées")
#         if st.button("Consulter le calendrier") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "Prix des marchés":
#         st.markdown("## 📊 Prix des marchés")
#         st.info("Les prix ne sont pas affichés comme données en temps réel sans source de marché actualisée.")
#         q = st.text_input("Produit et marché concernés")
#         if st.button("Demander à Ndiaga") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "Documents & Guides":
#         st.markdown("## 📄 Documents et guides")
#         st.write("Interrogez les documents agricoles indexés dans la base Qdrant.")
#         q = st.text_input("Que souhaitez-vous retrouver dans les guides ?")
#         if st.button("Rechercher dans les documents") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "À propos":
#         st.markdown("## ℹ️ À propos d'AgriChat Sénégal AI")
#         st.write("Prototype d'assistant conversationnel agricole multilingue développé avec Streamlit, Gemma, BGE-M3, Qdrant et LangGraph.")
#         st.warning("Ce prototype n'est pas présenté comme un service officiellement agréé par le Ministère. Les recommandations doivent être vérifiées par les services techniques compétents.")

# with right:
#     st.markdown('<div class="right-stack">', unsafe_allow_html=True)
#     st.markdown('<div class="right-card">', unsafe_allow_html=True)
#     st.markdown('<div class="lang-title">🌐 Langue / Language</div>', unsafe_allow_html=True)
#     chosen = st.selectbox("Langue", list(LANGS.keys()), index=list(LANGS.keys()).index(st.session_state.language), label_visibility="collapsed")
#     if chosen != st.session_state.language:
#         st.session_state.language = chosen
#         st.rerun()
#     st.markdown('</div>', unsafe_allow_html=True)

#     st.markdown("""
#     <div class="weather">
#       <div class="weather-title">📍 Thiès, Sénégal</div>
#       <div class="weather-flex">
#         <div><div style="font-size:26px">🌤️ <span class="temp">28°C</span></div><small>Exemple illustratif</small></div>
#         <div class="weather-details">💧 Humidité : —<br>💨 Vent : —<br>🌧️ Pluie : —</div>
#       </div>
#     </div>
#     <div class="right-card">
#       <div class="card-title">🌿 Services clés</div>
#       <div class="services">
#         <div class="service"><b>🌱</b>Conseils<br>cultures</div>
#         <div class="service"><b>🐄</b>Élevage<br>& santé animale</div>
#         <div class="service"><b>🔎</b>Maladies<br>des cultures</div>
#         <div class="service"><b>🌤️</b>Météo<br>agricole</div>
#         <div class="service"><b>🗓️</b>Calendrier<br>agricole</div>
#         <div class="service"><b>🤝</b>Programmes<br>agricoles</div>
#       </div>
#     </div>
#     <div class="farmer">
#       <strong>Un accompagnement numérique au service des agriculteurs sénégalais 🌱</strong>
#       <small>Des informations accessibles en français, wolof et anglais.</small>
#     </div>
#     <div class="footer-note">Prototype de démonstration • Données météo non connectées</div>
#     """, unsafe_allow_html=True)
#     st.markdown('</div>', unsafe_allow_html=True)

# # --------------------------- DIAGNOSTIC DANS SIDEBAR INFO ---------------------------
# with st.expander("🔧 Diagnostic des connexions"):
#     st.write("Ollama :", "✅" if services["ollama_ok"] else "❌")
#     st.write("Gemma :", "✅" if services["gemma_ok"] else "❌")
#     st.write("BGE-M3 :", "✅" if services["bge_ok"] else "❌")
#     st.write("Qdrant :", "✅" if services["qdrant_ok"] else "❌")
#     st.write("Agent LangGraph :", "✅" if services["agent_ok"] else "❌")
#     st.write("Collection :", COLLECTION)
#     st.write("Vecteurs :", services["points"])
#     if services["errors"]:
#         for error in services["errors"]:
#             st.error(error)
#     if st.button("Réinitialiser les connexions"):
#         st.cache_resource.clear()
#         st.rerun()

# st.markdown("""
# <div style="text-align:center;color:#607a64;font-size:10px;margin-top:14px">
# AgriChat Sénégal AI • Prototype de démonstration • Les conseils techniques doivent être vérifiés auprès des services compétents.
# </div>
# """, unsafe_allow_html=True)
# ============================================================
# AGRICHAT SENEGAL AI — Interface fidèle + véritable agent RAG
# Streamlit | Gemma 4 E4B | BGE-M3 | Qdrant | LangGraph
# ============================================================
# Debut
# import os
# import json
# import uuid
# import html
# import base64
# from pathlib import Path
# from datetime import datetime
# from zoneinfo import ZoneInfo

# import requests
# import streamlit as st
# from langchain_core.embeddings import Embeddings
# # --------------------------- STREAMLIT CLOUD SECRETS ---------------------------
# for secret_name in [
#     "QDRANT_URL", "QDRANT_API_KEY", "QDRANT_COLLECTION",
#     "HF_TOKEN", "LLM_API_KEY", "LLM_BASE_URL", "LLM_MODEL", "RAG_TOP_K",
# ]:
#     if secret_name in st.secrets:
#         os.environ[secret_name] = str(st.secrets[secret_name]).strip().strip('"').strip("'")
# st.set_page_config(
#     page_title="AgriChat Sénégal AI",
#     page_icon="🌱",
#     layout="wide",
#     initial_sidebar_state="collapsed",
# )

# # --------------------------- CONFIGURATION UNIQUE ---------------------------

# # Ollama Cloud : conserver le domaine racine.
# # Les endpoints API (/api/tags) sont ajoutés dans les fonctions.
# HF_TOKEN = os.getenv("HF_TOKEN", "").strip()
# LLM_API_KEY = os.getenv("LLM_API_KEY", "").strip()
# LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1").rstrip("/")
# MODEL_CHAT = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")

# QDRANT_URL = os.getenv("QDRANT_URL", "").strip()
# QDRANT_API_KEY = os.getenv("QDRANT_API_KEY", "").strip()
# COLLECTION = os.getenv("QDRANT_COLLECTION", "Agrichat")
# RAG_TOP_K = int(os.getenv("RAG_TOP_K", "4"))
# TOP_K = RAG_TOP_K

# APP_DIR = os.path.dirname(os.path.abspath(__file__))
# REQUESTS_FILE = os.path.join(APP_DIR, "demandes_conseillers_agricoles.jsonl")

# LANGS = {
#     "Français": {
#         "flag": "🇫🇷", "placeholder": "Écrivez votre question ici...",
#         "intro": "Posez vos questions sur les cultures, l’élevage, les intrants, les maladies et les programmes agricoles.",
#         "welcome": "Bonjour ! Je suis Ndiaga, votre assistant agricole. Comment puis-je vous aider ?",
#         "quick": ["Conseil culture", "Santé animale", "Maladies des cultures", "Calendrier agricole", "Aides & subventions"],
#         "instruction": "Réponds en français clair, simple et professionnel."
#     },
#     "Wolof": {
#         "flag": "🇸🇳", "placeholder": "Bindal sa laaj fii...",
#         "intro": "Laaj ci mbay, bey, mala, garab yi ak ndimbal yi ci wàllu agirikiltir.",
#         "welcome": "Asalaam maalekum ! Man maa ngi fi ngir dimbali leen ci mbay mi. Lan nga bëgg xam ?",
#         "quick": ["Ndimbal ci mbay", "Wér-gu-yaramu mala", "Jàngoro yi", "Jamono ji", "Ndimbal yi"],
#         "instruction": "Tontu ci wolof bu leer te yomb. Si tu ne peux pas garantir une réponse fiable en wolof, précise-le et réponds en français."
#     },
#     "English": {
#         "flag": "🇬🇧", "placeholder": "Type your question here...",
#         "intro": "Ask about crops, livestock, farm inputs, diseases and agricultural support programmes.",
#         "welcome": "Hello! I am Ndiaga, your agricultural assistant. How can I help you?",
#         "quick": ["Crop advice", "Animal health", "Crop diseases", "Crop calendar", "Grants & support"],
#         "instruction": "Answer in clear, simple and professional English."
#     },
# }

# # --------------------------- STYLE ---------------------------
# CHAT_BG_PATH = Path(__file__).resolve().parent / "fondse.webp"
# CHAT_BG_B64 = base64.b64encode(CHAT_BG_PATH.read_bytes()).decode("ascii") if CHAT_BG_PATH.exists() else ""
# STYLE = r"""
# <style>
# @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');
# :root{--g950:#03351f;--g900:#064526;--g800:#075b31;--g700:#087b3c;--g600:#0c9845;--g500:#27b84e;--pale:#e9f7e7;}
# html,body,[class*="css"]{font-family:Inter,sans-serif}
# .stApp{background:linear-gradient(135deg,#eaf5e7 0%,#f8fcf6 52%,#e2f1dc 100%);color:#14351f}
# .block-container{max-width:1700px;padding: .8rem 1rem 2rem!important}
# .hero-banner{width:100%;margin:0 0 14px;border-radius:24px;overflow:hidden;
#   border:1px solid #cfe6c8;box-shadow:0 12px 30px #124b2924;background:#e9f7e7}
# .hero-banner img{display:block;width:100%;height:auto;max-height:440px;object-fit:cover}
# .hero-fallback{min-height:190px;border-radius:22px;padding:35px;
#   background:linear-gradient(110deg,#064526,#20a64a);color:#fff}
# .hero-fallback-title{font-size:clamp(30px,4vw,58px);font-weight:900}
# .hero-fallback-sub{font-size:18px;font-weight:700;margin-top:12px}
# .chat-heading{display:flex;align-items:center;gap:12px;margin:4px 0 14px;
#   padding:12px 15px;border-radius:15px;background:#e9f7e7;border:1px solid #cfe6c8;color:#064b29}
# .chat-heading>span{font-size:26px}.chat-heading strong{display:block;font-size:17px;font-weight:900}
# .chat-heading small{display:block;font-size:11px;color:#49634e;margin-top:3px}

# #MainMenu,footer,[data-testid="stToolbar"]{visibility:hidden}
# header[data-testid="stHeader"]{background:transparent}
# .top-banner{
#  display:flex;align-items:center;gap:13px;min-height:112px;height:112px;padding:10px 18px;
#  border-radius:18px;color:#fff;position:relative;isolation:isolate;overflow:hidden;
#  background-color:#034326;background-position:center 48%;background-size:cover;
#  box-shadow:0 8px 22px #124b2938;border:1px solid #ffffff30
# }
# .top-banner:before{
#  content:"";position:absolute;inset:0;z-index:-1;
#  background:linear-gradient(90deg,rgba(0,48,27,.98) 0%,rgba(0,65,34,.94) 35%,
#  rgba(0,70,35,.72) 54%,rgba(0,35,19,.10) 100%)
# }
# .header-flag{width:58px;height:42px;object-fit:cover;flex:0 0 auto;border:1px solid #ffffff70;box-shadow:0 2px 8px #001b1066}
# .header-republic{min-width:210px}
# .header-crest{width:62px;height:76px;object-fit:contain;flex:0 0 auto;filter:drop-shadow(0 2px 4px #001b1055)}
# .header-divider{height:64px;border-left:1px solid #ffffff85;flex:0 0 1px}
# .header-ministry{min-width:250px;max-width:390px}
# .top-title{font-size:clamp(12px,1.35vw,19px);font-weight:850;line-height:1.25;text-shadow:0 2px 5px #001b10}
# .top-sub{font-size:10px;opacity:.96;text-shadow:0 2px 4px #001b10}
# .top-deco{margin-left:auto;font-size:28px;white-space:nowrap;filter:drop-shadow(0 2px 4px #00210f)}

# .layout{display:grid;grid-template-columns:270px minmax(450px,1fr) 355px;gap:14px;margin-top:14px}

# /* SIDEBAR : fond appliqué au vrai conteneur Streamlit */
# .st-key-left_sidebar{
#   background:
#     radial-gradient(ellipse at 20% 0%,#0b7540 0%,transparent 42%),
#     linear-gradient(180deg,#003d23 0%,#00502b 58%,#00351f 100%) !important;
#   color:#fff !important;
#   border-radius:20px !important;
#   padding:18px 13px 0 !important;
#   min-height:calc(100vh - 118px);
#   height:100%;
#   overflow:hidden;
#   box-shadow:0 12px 28px #063b2028;
# }
# .st-key-left_sidebar [data-testid="stVerticalBlock"]{gap: .35rem !important}
# .st-key-left_sidebar .brand{display:flex;align-items:center;gap:10px;margin:0 3px 0}
# .st-key-left_sidebar .brand-icon{height:58px;width:58px;flex:0 0 58px;border:2px solid #e5d77b;border-radius:50%;display:grid;place-items:center;font-size:31px;background:#064b2d;box-shadow:0 0 0 4px #ffffff0b}
# .st-key-left_sidebar .brand-name{font-size:23px;font-weight:900;line-height:1.05;letter-spacing:-.7px;color:#fff}
# .st-key-left_sidebar .version{font-size:10px;background:#a6e54e;color:#17451e;border-radius:9px;padding:3px 5px;white-space:nowrap}
# .st-key-left_sidebar .brand-desc{font-size:12px;line-height:1.45;margin:12px 7px 15px;text-align:center;color:#f0f8ee}
# .st-key-left_sidebar [data-testid="stButton"]{margin:0!important}
# .st-key-left_sidebar [data-testid="stButton"]>button{
#   width:100%!important;min-height:42px!important;height:auto!important;
#   padding:8px 10px!important;border:1px solid transparent!important;
#   border-radius:10px!important;background:transparent!important;
#   color:#fff!important;text-align:left!important;justify-content:flex-start!important;
#   font-size:13px!important;font-weight:650!important;box-shadow:none!important;
#   white-space:normal!important;line-height:1.25!important;
# }
# .st-key-left_sidebar [data-testid="stButton"]>button:hover{
#   background:#ffffff18!important;border-color:#ffffff30!important;
#   color:#fff!important;transform:translateX(2px)
# }
# .st-key-left_sidebar [data-testid="stButton"]>button[kind="primary"]{
#   background:linear-gradient(90deg,#43c91d,#19a63c)!important;
#   border-color:#62df36!important;box-shadow:0 4px 13px #001f1255!important;color:#fff!important
# }
# .st-key-left_sidebar .left-foot{margin-top:15px;position:relative;height:205px;min-height:205px;overflow:hidden;border-radius:13px 13px 18px 18px}
# .st-key-left_sidebar .left-foot svg{position:absolute;inset:0;width:100%;height:100%;display:block}
# .st-key-left_sidebar .left-foot-caption{position:absolute;left:8px;right:8px;bottom:9px;text-align:center;color:#fff;font-size:10px;font-weight:700;text-shadow:0 1px 4px #00351f}
# .chat-panel{background:#ffffffd9;border:1px solid #d6e8d1;border-radius:20px;padding:14px 16px;box-shadow:0 7px 22px #1b532714}
# .hero{display:flex;gap:15px;align-items:center;margin:0 0 15px}
# .robot{font-size:66px;filter:drop-shadow(0 5px 5px #86b984)}
# .hero h1{font-size:clamp(26px,2.8vw,40px);font-weight:900;color:#064b29;line-height:1.08;margin:0}
# .hero-pill{display:inline-block;background:linear-gradient(90deg,#0b8c3e,#20b54a);color:white;padding:7px 17px;border-radius:24px;font-size:13px;font-weight:800;margin:8px 0}
# .hero p{font-size:12px;line-height:1.5;margin:0;color:#273d2c}
# .st-key-chat_shell{background:rgba(255,255,255,.76);border:1px solid #d5e8cf;border-radius:22px;padding:12px 13px 12px;box-shadow:0 8px 24px #174c2014;backdrop-filter:blur(8px)}
# /* La bande de discussion reste fixe : seul son contenu défile. */
# .st-key-chat_messages{height:410px;max-height:410px;min-height:410px;overflow-y:auto!important;overflow-x:hidden!important;overscroll-behavior:contain;scrollbar-width:thin;scrollbar-color:#8bc58a transparent;background-image:linear-gradient(rgba(247,253,245,.70),rgba(247,253,245,.70)),url("data:image/webp;base64,__CHAT_BG__");background-size:cover;background-position:center;background-repeat:no-repeat;border:1px solid rgba(206,229,197,.95);border-radius:17px;padding:12px 14px;margin-bottom:10px;}
# .st-key-chat_messages [data-testid="stVerticalBlock"]{gap:.22rem!important}
# .st-key-chat_messages [data-testid="stElementContainer"],.st-key-chat_messages [data-testid="stMarkdown"]{margin:0!important;padding:0!important}
# .st-key-chat_messages p{margin:0!important}
# .chat-line{display:flex;gap:9px;margin:6px 0;align-items:flex-end;width:100%}
# .chat-line.user{justify-content:flex-end}
# .avatar{height:36px;width:36px;flex:0 0 36px;border-radius:50%;background:#e3f5dc;border:2px solid #b4d9a9;display:grid;place-items:center;font-size:21px;box-shadow:0 2px 7px #174c2020}
# .bubble{max-width:min(84%,680px);padding:10px 13px;border-radius:15px;line-height:1.45;font-size:13px;box-shadow:0 3px 10px #1e542014;white-space:pre-wrap;overflow-wrap:anywhere;backdrop-filter:blur(5px)}
# .bubble.user{background:rgba(205,244,198,.91);border:1px solid rgba(169,224,158,.95);border-radius:15px 15px 4px 15px}
# .bubble.bot{background:rgba(255,255,255,.91);border:1px solid rgba(218,235,213,.95);border-radius:5px 15px 15px 15px}
# .bot-name{font-weight:900;color:#07572c;margin-bottom:4px}
# .timestamp{font-size:10px;color:#728273;text-align:right;margin-top:4px}
# .typing-bubble{display:inline-flex;align-items:center;gap:6px;background:rgba(255,255,255,.94);border:1px solid #dce9d9;border-radius:5px 15px 15px 15px;padding:12px 15px;box-shadow:0 2px 8px #1e54200d;min-width:58px}
# .typing-bubble i{display:block;width:8px;height:8px;border-radius:50%;background:#159b43;animation:bounce 1.05s infinite}
# .typing-bubble i:nth-child(2){animation-delay:.16s}.typing-bubble i:nth-child(3){animation-delay:.32s}
# @keyframes bounce{0%,60%,100%{transform:translateY(0);opacity:.35}30%{transform:translateY(-6px);opacity:1}}
# .quick-title{font-weight:800;color:#064a27;font-size:12px;margin:9px 0 6px}
# .st-key-chat_shell [data-testid="stForm"]{margin-top:4px!important}
# .st-key-chat_shell [data-testid="stFormSubmitButton"] button{min-width:46px!important}
# .st-key-chat_shell div[data-testid="stTextInput"] input{border-radius:24px!important;background:#fff!important;border:1px solid #d5e7cf!important;min-height:43px}
# .st-key-chat_shell [data-testid="stFormSubmitButton"] button{border-radius:22px!important;background:linear-gradient(90deg,#0b8b3c,#22b34a)!important;color:#fff!important;border:0!important;min-height:43px;font-size:18px;font-weight:900}
# .st-key-chat_shell [data-testid="stForm"]{border:0!important;padding:0!important}
# .st-key-chat_shell [data-testid="stHorizontalBlock"]{align-items:center}
# .stButton>button{border-radius:18px!important;border:1px solid #b8dcb0!important;background:#f8fff5!important;color:#15582b!important;font-weight:700!important}
# .stButton>button:hover{border-color:#149441!important;transform:translateY(-1px)}
# div[data-testid="stTextInput"] input{border-radius:24px!important}
# div[data-testid="stChatInput"]{border-radius:25px!important}
# .right-stack{display:flex;flex-direction:column;gap:13px}
# .right-card{background:#ffffffdf;border:1px solid #d6e8d1;border-radius:18px;padding:14px;box-shadow:0 5px 15px #14502312}
# .lang-title{text-align:center;color:#064b28;font-weight:900;margin-bottom:8px}
# .st-key-language_switch [data-testid="stHorizontalBlock"]{gap:7px!important}
# .st-key-language_switch [data-testid="stButton"]{width:100%;min-width:0}
# .st-key-language_switch [data-testid="stButton"]>button{
#   width:100%!important;min-width:0!important;min-height:39px!important;height:auto!important;
#   padding:7px 5px!important;border-radius:22px!important;
#   border:1px solid #d5ded2!important;background:#fff!important;color:#243328!important;
#   font-size:clamp(10px,1vw,13px)!important;font-weight:750!important;
#   white-space:nowrap!important;box-shadow:0 2px 5px #183c2014!important;
# }
# .st-key-language_switch [data-testid="stButton"]>button[kind="primary"]{
#   background:linear-gradient(100deg,#36c51d,#087b32)!important;
#   border:1px solid #36b52a!important;color:#fff!important;
#   box-shadow:0 3px 9px #087b3230!important;
# }
# .st-key-language_switch [data-testid="stButton"]>button:hover{
#   border-color:#159542!important;transform:translateY(-1px)
# }
# @media(max-width:760px){
#  .st-key-language_switch [data-testid="stHorizontalBlock"]{gap:5px!important}
#  .st-key-language_switch [data-testid="stButton"]>button{
#    min-height:36px!important;padding:6px 3px!important;font-size:10px!important;
#  }
# }

# .weather{background:linear-gradient(115deg,#08723c,#064c2c);color:white;border-radius:17px;padding:14px}
# .weather-title{font-weight:800;font-size:13px}.weather-flex{display:flex;justify-content:space-between;align-items:center;margin-top:7px;gap:8px}
# .temp{font-size:33px;font-weight:900}.weather-details{font-size:11px;line-height:1.9}
# .card-title{background:linear-gradient(90deg,#087b36,#29ae40);color:white;padding:9px 11px;border-radius:11px;font-weight:900;margin-bottom:9px}
# .services{display:grid;grid-template-columns:repeat(3,1fr);gap:7px}
# .service{background:#f7fff4;border:1px solid #d3e8ce;border-radius:11px;text-align:center;padding:10px 3px;min-height:76px;font-size:10px;font-weight:800;color:#173d20}
# .service b{display:block;font-size:23px;margin-bottom:3px}
# .farmer{min-height:145px;border-radius:17px;padding:16px;color:white;background:linear-gradient(120deg,#064b2b,#328c3b);display:flex;flex-direction:column;justify-content:center}
# .farmer strong{font-size:18px;line-height:1.35;color:#ffeb5a}.farmer small{font-size:11px;line-height:1.5;margin-top:7px}
# .footer-note{text-align:center;color:#627c66;font-size:10px;margin-top:7px}
# @media(max-width:1150px){.layout{grid-template-columns:220px minmax(0,1fr)}.right-stack{grid-column:1/-1;display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}}
# @media(max-width:760px){
#  .block-container{padding:.35rem .35rem 1rem!important}
#  .top-banner{min-height:62px;padding:8px 9px;gap:7px;border-radius:12px}
#  .top-banner{min-height:78px;height:auto;padding:7px 8px;gap:6px;background-position:center}.header-flag{width:34px;height:25px}.header-republic{min-width:0}.header-crest{width:36px;height:45px}.header-divider{height:38px}.header-ministry{min-width:0;max-width:none;flex:1}.top-title{font-size:9px}.top-sub{font-size:7px}.top-deco{display:none}
#  .st-key-left_sidebar{min-height:0!important;height:auto!important;padding:12px 10px 10px!important;border-radius:14px!important}
#  .st-key-left_sidebar .brand-icon{height:43px;width:43px;flex-basis:43px;font-size:24px}
#  .st-key-left_sidebar .brand-name{font-size:19px}
#  .st-key-left_sidebar .brand-desc{font-size:10px;margin:8px 5px 9px}
#  .st-key-left_sidebar [data-testid="stButton"]>button{min-height:39px!important;font-size:12px!important;padding:7px 9px!important}
#  .st-key-left_sidebar .left-foot{height:135px;min-height:135px;margin-top:10px}
#  .chat-panel{min-height:620px;padding:12px 9px;border-radius:14px}
#  .hero-banner{border-radius:13px;margin-bottom:9px}.chat-heading{padding:9px 10px}
#  .chat-area{padding:8px;min-height:320px;max-height:none}
#  .avatar{height:31px;width:31px;flex-basis:31px;font-size:18px}
#  .bubble{font-size:12px;max-width:92%;padding:9px 10px}
#  .right-stack{display:flex;flex-direction:column}.service{font-size:9px;min-height:68px}
# }
# </style>
# """
# st.markdown(STYLE.replace("__CHAT_BG__", CHAT_BG_B64), unsafe_allow_html=True)

# # --------------------------- SERVICES / AGENT ---------------------------

# # def check_ollama():
# #     try:
# #         headers = {
# #             "Authorization": f"Bearer {OLLAMA_API_KEY}"
# #         }

# #         response = requests.get(
# #             f"{OLLAMA_URL}/api/tags",
# #             headers=headers,
# #             timeout=30
# #         )

# #         response.raise_for_status()

# #         models = response.json().get("models", [])
# #         names = [m.get("name", "") for m in models]

# #         has_chat = any(
# #             n == MODEL_CHAT or n.startswith(MODEL_CHAT + ":")
# #             for n in names
# #         )

# #         # BGE-M3 est vérifié séparément.
# #         # Ollama Cloud ne doit pas bloquer Qdrant si ce modèle
# #         # n'est pas disponible dans son catalogue.
# #         has_embed = any(
# #             n == MODEL_EMBED or n.startswith(MODEL_EMBED + ":")
# #             for n in names
# #         )

# #         return True, has_chat, has_embed, names

# #     except Exception as exc:
# #         return False, False, False, str(exc)

# def save_callback_request(name, phone, reason):
#     record = {
#         "date": datetime.now(ZoneInfo("Africa/Dakar")).isoformat(),
#         "name": name, "phone": phone, "reason": reason
#     }
#     with open(REQUESTS_FILE, "a", encoding="utf-8") as f:
#         f.write(json.dumps(record, ensure_ascii=False) + "\n")
#         class BgeM3Embeddings(Embeddings):
#     """BAAI/bge-m3 via Hugging Face Inference."""
#     URL = ("https://router.huggingface.co/hf-inference/models/"
#            "BAAI/bge-m3/pipeline/feature-extraction")

#     def _embed(self, inputs):
#         if isinstance(inputs, str):
#             inputs = [inputs]
#         response = requests.post(
#             self.URL,
#             headers={"Authorization": f"Bearer {HF_TOKEN}"},
#             json={"inputs": inputs, "normalize": True},
#             timeout=180,
#         )
#         if response.status_code in (401, 403):
#             raise RuntimeError(f"HF_TOKEN refusé ({response.status_code}).")
#         if response.status_code == 404:
#             raise RuntimeError("Modèle BGE-M3 introuvable sur Hugging Face (404).")
#         response.raise_for_status()
#         vectors = response.json()
#         if not isinstance(vectors, list) or not vectors or not isinstance(vectors[0], list):
#             raise RuntimeError(f"Réponse d'embedding invalide : {str(vectors)[:300]}")
#         return vectors

#     def embed_query(self, text: str):
#         if not isinstance(text, str) or not text.strip():
#             raise ValueError("Le texte à vectoriser est vide.")
#         return self._embed(text)[0]

#     def embed_documents(self, texts):
#         return self._embed(list(texts)) if texts else []

# # class OllamaCloudEmbeddings(Embeddings):
# #     """
# #     Adaptateur LangChain pour l'endpoint officiel Ollama Cloud /api/embed.
# #     La clé API est transmise explicitement dans Authorization: Bearer.
# #     """

# #     def __init__(self, model: str, api_key: str):
# #         self.model = model
# #         self.api_key = api_key
# #         self.url = "https://ollama.com/api/embed"

# #     def _embed(self, inputs):
# #         response = requests.post(
# #             self.url,
# #             headers={
# #                 "Authorization": f"Bearer {self.api_key}",
# #                 "Content-Type": "application/json",
# #             },
# #             json={
# #                 "model": self.model,
# #                 "input": inputs,
# #             },
# #             timeout=180,
# #         )

# #         if response.status_code == 401:
# #             raise RuntimeError(
# #                 "Ollama Cloud refuse la clé API (401 Unauthorized). "
# #                 "Vérifie le Secret OLLAMA_API_KEY et son accès au modèle BGE-M3."
# #             )

# #         if response.status_code == 404:
# #             raise RuntimeError(
# #                 f"Endpoint ou modèle introuvable (404). Modèle demandé : {self.model}."
# #             )

# #         response.raise_for_status()
# #         data = response.json()
# #         vectors = data.get("embeddings")

# #         if not isinstance(vectors, list) or not vectors:
# #             raise RuntimeError(
# #                 f"Réponse d'embedding invalide : {str(data)[:500]}"
# #             )

# #         return vectors

# #     def embed_query(self, text: str):
# #         if not isinstance(text, str) or not text.strip():
# #             raise ValueError("Le texte à vectoriser est vide.")
# #         vectors = self._embed(text)
# #         return vectors[0]

# #     def embed_documents(self, texts):
# #         if not texts:
# #             return []
# #         vectors = self._embed(texts)
# #         if len(vectors) != len(texts):
# #             raise RuntimeError(
# #                 f"Ollama a retourné {len(vectors)} vecteurs pour {len(texts)} textes."
# #             )
# #         return vectors


# @st.cache_resource(show_spinner="Connexion à Ollama, BGE-M3 et Qdrant...")
# def initialize_agent():
#     """
#     Initialise AgriChat Sénégal AI :
#     Ollama Cloud + Gemma + BGE-M3 + Qdrant Cloud + LangGraph.
#     """
#     state = {
#         "agent": None,
#         "vectorstore": None,
#         "ollama_ok": False,
#         "gemma_ok": False,
#         "bge_ok": False,
#         "qdrant_ok": False,
#         "agent_ok": False,
#         "points": 0,
#         "errors": []
#     }

#     # 1. Vérifier les paramètres indispensables
#     if not OLLAMA_API_KEY:
#         state["errors"].append("OLLAMA_API_KEY est absente des Secrets Streamlit.")
#         return state

#     if not QDRANT_URL or not QDRANT_API_KEY:
#         state["errors"].append("QDRANT_URL ou QDRANT_API_KEY est absent des Secrets Streamlit.")
#         return state

#     # 2. Vérifier Ollama Cloud et les modèles
#     try:
#         ollama_ok, gemma_ok, bge_ok, models_or_error = check_ollama()
#         state.update(
#             ollama_ok=ollama_ok,
#             gemma_ok=gemma_ok,
#             bge_ok=bge_ok
#         )

#         if not ollama_ok:
#             state["errors"].append(f"Ollama Cloud inaccessible : {models_or_error}")
#             return state

#         if not gemma_ok:
#             state["errors"].append(
#                 f"Modèle {MODEL_CHAT} absent du catalogue Ollama. "
#                 f"Modèles détectés : {models_or_error}"
#             )
#             return state

#         # La disponibilité de BGE-M3 sera également vérifiée par un vrai appel
#         # d'embedding ci-dessous. Si le catalogue ne le liste pas, on tente quand même.
#     except Exception as exc:
#         state["errors"].append(f"Vérification Ollama : {type(exc).__name__}: {exc}")
#         return state

#     # 3. Imports des composants nécessaires
#     try:
#         from qdrant_client import QdrantClient
#         from langchain_qdrant import QdrantVectorStore
#         from langchain_openai import ChatOpenAI
#         from langchain.tools import tool
#         from langchain.agents import create_agent
#         from langgraph.checkpoint.memory import InMemorySaver
#     except Exception as exc:
#         state["errors"].append(f"Import des bibliothèques : {type(exc).__name__}: {exc}")
#         return state

#     # 4. Initialiser et tester BGE-M3 sur Ollama Cloud
#     try:
#         embeddings = OllamaCloudEmbeddings(
#             model=MODEL_EMBED,
#             api_key=OLLAMA_API_KEY
#         )

#         test_vector = embeddings.embed_query(
#             "Agriculture et développement rural au Sénégal"
#         )

#         if not test_vector:
#             raise RuntimeError("BGE-M3 n'a retourné aucun vecteur.")

#         state["bge_ok"] = True

#     except Exception as exc:
#         state["errors"].append(
#             f"BGE-M3 : {type(exc).__name__}: {exc}"
#         )
#         return state

#     # 5. Connexion à la collection Qdrant existante
#     try:
#         client = QdrantClient(
#             url=QDRANT_URL,
#             api_key=QDRANT_API_KEY,
#             timeout=60,
#             check_compatibility=False
#         )

#         collection_names = [
#             item.name for item in client.get_collections().collections
#         ]

#         if COLLECTION not in collection_names:
#             raise RuntimeError(
#                 f"Collection '{COLLECTION}' introuvable. "
#                 f"Collections disponibles : {collection_names}"
#             )

#         collection_info = client.get_collection(COLLECTION)
#         state["points"] = collection_info.points_count or 0

#         vectorstore = QdrantVectorStore.from_existing_collection(
#             embedding=embeddings,
#             collection_name=COLLECTION,
#             url=QDRANT_URL,
#             api_key=QDRANT_API_KEY
#         )

#         state["vectorstore"] = vectorstore
#         state["qdrant_ok"] = True

#     except Exception as exc:
#         state["errors"].append(f"Qdrant : {type(exc).__name__}: {exc}")
#         return state

#     # 6. Initialiser Gemma via l'API compatible OpenAI d'Ollama Cloud
#     try:
#         llm = ChatOpenAI(
#             model=MODEL_CHAT,
#             base_url="https://ollama.com/v1",
#             api_key=OLLAMA_API_KEY,
#             temperature=0.2,
#             timeout=120,
#             max_retries=2
#         )

#         test_response = llm.invoke(
#             "Réponds simplement : AgriChat Sénégal est opérationnel."
#         )

#         if not getattr(test_response, "content", None):
#             raise RuntimeError("Gemma n'a retourné aucune réponse.")

#         state["gemma_ok"] = True

#     except Exception as exc:
#         state["errors"].append(f"Gemma Cloud : {type(exc).__name__}: {exc}")
#         return state

#     # 7. Créer l'outil de recherche documentaire
#     try:
#         @tool
#         def rechercher_connaissances_agricoles(question: str) -> str:
#             """Recherche des informations agricoles dans la collection documentaire AgriChat Sénégal."""
#             if not question or not question.strip():
#                 return "Veuillez saisir une question agricole."

#             try:
#                 documents = vectorstore.similarity_search(
#                     question.strip(),
#                     k=RAG_TOP_K
#                 )

#                 if not documents:
#                     return "Aucun document pertinent trouvé dans la base documentaire agricole."

#                 passages = []
#                 for index, document in enumerate(documents, start=1):
#                     source = document.metadata.get("source", "Source non précisée")
#                     passages.append(
#                         f"DOCUMENT {index}\n"
#                         f"Source : {source}\n"
#                         f"Contenu : {document.page_content}"
#                     )

#                 return "\n\n".join(passages)

#             except Exception as exc:
#                 return f"Erreur de recherche documentaire : {type(exc).__name__}: {exc}"

#         # 8. Construire l'agent LangGraph
#         system_prompt = """
# Tu es AgriChat Sénégal AI, un assistant intelligent spécialisé
# dans l'agriculture et le développement rural au Sénégal.

# Tes missions :
# - Accompagner les agriculteurs sénégalais.
# - Informer sur les cultures, les sols, les semences et la fertilisation.
# - Expliquer les maladies des plantes et les méthodes de prévention.
# - Conseiller sur l'irrigation et les pratiques agricoles durables.
# - Aider les utilisateurs à retrouver les informations agricoles disponibles.

# Règles :
# 1. Utilise l'outil de recherche documentaire pour les questions liées
#    aux informations contenues dans la base agricole.
# 2. Ne prétends pas qu'une information figure dans les documents
#    si elle n'a pas été retrouvée.
# 3. Ne fabrique jamais de statistiques, de prix ou de références.
# 4. Distingue clairement les informations retrouvées des connaissances générales.
# 5. Réponds dans la langue de l'utilisateur : français, wolof ou anglais.
# 6. Utilise un langage simple, pédagogique et professionnel.
# 7. Pour les situations phytosanitaires ou vétérinaires complexes,
#    recommande de consulter un spécialiste compétent.
# """

#         agent = create_agent(
#             model=llm,
#             tools=[rechercher_connaissances_agricoles],
#             system_prompt=system_prompt,
#             checkpointer=InMemorySaver()
#         )

#         state["agent"] = agent
#         state["agent_ok"] = True

#     except Exception as exc:
#         state["errors"].append(f"Agent LangGraph : {type(exc).__name__}: {exc}")
#         return state

#     return state


# # --------------------------- SESSION ---------------------------
# if "language" not in st.session_state:
#     st.session_state.language = "Français"
# if "messages" not in st.session_state:
#     st.session_state.messages = []
# if "thread_id" not in st.session_state:
#     st.session_state.thread_id = str(uuid.uuid4())
# if "active_page" not in st.session_state:
#     st.session_state.active_page = "Discussion (Chatbot)"
# if "pending_prompt" not in st.session_state:
#     st.session_state.pending_prompt = None

# services = initialize_agent()
# ONLINE = services["ollama_ok"] and services["gemma_ok"] and services["bge_ok"] and services["qdrant_ok"] and services["agent_ok"]
# lang = LANGS[st.session_state.language]

# # --------------------------- HERO VISUEL PRINCIPAL ---------------------------
# # Placez agrichat_hero_banner.png dans le même dossier que ce fichier Python.
# HERO_IMAGE = Path(__file__).resolve().parent / "agrichat_hero_banner.png"

# if HERO_IMAGE.exists():
#     hero_b64 = base64.b64encode(HERO_IMAGE.read_bytes()).decode("ascii")
#     st.markdown(
#         f"""
#         <div class="hero-banner">
#           <img src="data:image/png;base64,{hero_b64}"
#                alt="AgriChat Sénégal AI — Assistant agricole intelligent">
#         </div>
#         """,
#         unsafe_allow_html=True
#     )
# else:
#     st.markdown(
#         """
#         <div class="hero-fallback">
#           <div class="hero-fallback-title">🌱 AgriChat Sénégal AI</div>
#           <div class="hero-fallback-sub">Assistant Agricole Intelligent • Français | Wolof | English</div>
#         </div>
#         """,
#         unsafe_allow_html=True
#     )

# # --------------------------- NAVIGATION LATÉRALE ---------------------------
# left, center, right = st.columns([0.82, 2.55, 1.08], gap="small")

# PAGES = [
#     ("Discussion (Chatbot)", "⌂"), ("Conseils agricoles", "🌱"),
#     ("Élevage", "🐄"), ("Maladies des cultures", "🌿"),
#     ("Météo & Alerte", "🌤️"), ("Calendrier agricole", "▦"),
#     ("Prix des marchés", "▥"), ("Documents & Guides", "▤"),
#     ("À propos", "ⓘ")
# ]

# with left:
#     with st.container(key="left_sidebar"):
#         st.markdown("""
#         <div class="brand">
#           <div class="brand-icon">🌱</div>
#           <div><div class="brand-name">AgriChat<br>Sénégal AI <span class="version">v1.0</span></div></div>
#         </div>
#         <div class="brand-desc">
#           Assistant intelligent pour l'agriculture, l'élevage et la souveraineté alimentaire
#         </div>
#         """, unsafe_allow_html=True)

#         for label, icon in PAGES:
#             active = st.session_state.active_page == label
#             if st.button(
#                 f"{icon}   {label}",
#                 key=f"nav_{label}",
#                 use_container_width=True,
#                 type="primary" if active else "secondary"
#             ):
#                 st.session_state.active_page = label
#                 st.rerun()

#         # Illustration agricole placée après les boutons, dans le même conteneur vert.
#         st.markdown("""
#         <div class="left-foot" aria-label="Illustration agricole du Sénégal">
#           <svg viewBox="0 0 320 205" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">
#             <defs>
#               <linearGradient id="skyAgri" x1="0" y1="0" x2="0" y2="1">
#                 <stop offset="0" stop-color="#0a6338"/><stop offset=".55" stop-color="#d9a64b"/><stop offset="1" stop-color="#f7d887"/>
#               </linearGradient>
#               <linearGradient id="fieldAgri" x1="0" y1="0" x2="0" y2="1">
#                 <stop offset="0" stop-color="#6fb52d"/><stop offset="1" stop-color="#164d24"/>
#               </linearGradient>
#             </defs>
#             <rect width="320" height="205" fill="url(#skyAgri)"/>
#             <circle cx="246" cy="91" r="25" fill="#ffe49a" opacity=".8"/>
#             <path d="M0 139 Q70 111 135 140 T320 132 V205 H0Z" fill="#477e29"/>
#             <path d="M0 153 Q85 127 160 151 T320 147 V205 H0Z" fill="url(#fieldAgri)"/>
#             <g stroke="#b2d94d" stroke-width="2" opacity=".9">
#               <path d="M8 205l25-45m8 45 22-49m17 49 18-42m25 42 18-49m18 49 18-43m23 43 20-50m19 50 18-42m15 42 17-48"/>
#             </g>
#             <path d="M154 158 Q160 127 155 103 Q149 85 132 75 Q145 79 157 93 Q152 65 160 44 Q166 71 165 91 Q180 70 199 67 Q180 83 168 106 Q167 133 176 158Z" fill="#173d20"/>
#             <g fill="#174b25">
#               <ellipse cx="159" cy="49" rx="49" ry="19"/><ellipse cx="123" cy="61" rx="34" ry="14"/>
#               <ellipse cx="198" cy="59" rx="35" ry="15"/><ellipse cx="145" cy="36" rx="29" ry="13"/><ellipse cx="184" cy="37" rx="32" ry="13"/>
#             </g>
#             <path d="M0 178 Q75 166 145 183 T320 174 V205 H0Z" fill="#0b4c27"/>
#             <path d="M0 184 Q95 169 180 187 T320 181 V205 H0Z" fill="#087a38"/>
#             <path d="M0 192 Q90 178 180 195 T320 189 V205 H0Z" fill="#f3d22d"/>
#             <path d="M0 199 Q90 187 180 202 T320 197 V205 H0Z" fill="#d83b32"/>
#             <path d="M62 183l4 9 10 1-8 6 3 9-9-5-9 5 3-9-8-6 10-1Z" fill="#087a38"/>
#           </svg>
#           <div class="left-foot-caption">Le numérique au service de l’agriculture sénégalaise 🇸🇳</div>
#         </div>
#         """, unsafe_allow_html=True)

# with center:
#     if st.session_state.active_page == "Discussion (Chatbot)":
#         st.markdown(
#             '<div class="chat-heading"><span>💬</span><div><strong>Votre assistant agricole</strong>'
#             '<small>Posez votre question à Ndiaga, votre assistant intelligent.</small></div></div>',
#             unsafe_allow_html=True
#         )

#         # Un seul panneau regroupe les messages, les suggestions et la zone de saisie.
#         with st.container(key="chat_shell"):
#             with st.container(height=410, key="chat_messages"):
#                 if not st.session_state.messages:
#                     st.markdown(f"""
#                     <div class="chat-line">
#                       <div class="avatar">🤖</div>
#                       <div class="bubble bot">
#                         <div class="bot-name">AgriChat Sénégal AI</div>
#                         {html.escape(lang['welcome'])}
#                       </div>
#                     </div>
#                     """, unsafe_allow_html=True)

#                 for message in st.session_state.messages:
#                     if message["role"] == "user":
#                         st.markdown(f"""
#                         <div class="chat-line user">
#                           <div class="bubble user">
#                             {html.escape(message['content'])}
#                             <div class="timestamp">{message.get('time','')}</div>
#                           </div>
#                         </div>
#                         """, unsafe_allow_html=True)
#                     else:
#                         st.markdown(f"""
#                         <div class="chat-line">
#                           <div class="avatar">🤖</div>
#                           <div class="bubble bot">
#                             <div class="bot-name">AgriChat Sénégal AI</div>
#                             {html.escape(message['content']).replace(chr(10), '<br>')}
#                             <div class="timestamp">{message.get('time','')}</div>
#                           </div>
#                         </div>
#                         """, unsafe_allow_html=True)

#                 # L'indicateur apparaît pendant l'appel réel à l'agent.
#                 pending_count = sum(1 for m in st.session_state.messages if m["role"] == "user")
#                 processed_count = st.session_state.get("processed_user_count", 0)
#                 if pending_count > processed_count:
#                     st.markdown("""
#                     <div class="chat-line">
#                       <div class="avatar">🤖</div>
#                       <div>
#                         <div class="bot-name">Ndiaga écrit</div>
#                         <div class="typing-bubble" aria-label="Ndiaga est en train d’écrire"><i></i><i></i><i></i></div>
#                       </div>
#                     </div>
#                     """, unsafe_allow_html=True)

#             st.markdown('<div class="quick-title">Exemples de questions :</div>', unsafe_allow_html=True)
#             quick_cols = st.columns(5)
#             for i, quick_prompt in enumerate(lang["quick"]):
#                 with quick_cols[i]:
#                     if st.button(
#                         quick_prompt,
#                         key=f"quick_{st.session_state.language}_{i}",
#                         use_container_width=True
#                     ):
#                         st.session_state.pending_prompt = quick_prompt
#                         st.rerun()

#             with st.form("chat_composer", clear_on_submit=True, border=False):
#                 input_col, send_col = st.columns([8, 1])
#                 with input_col:
#                     typed_prompt = st.text_input(
#                         "Votre message",
#                         placeholder=lang["placeholder"],
#                         label_visibility="collapsed",
#                         key="chat_message_input"
#                     )
#                 with send_col:
#                     submitted = st.form_submit_button("➤", use_container_width=True)

#         # Traitement des questions saisies ou choisies parmi les suggestions.
#         prompt = None
#         if st.session_state.pending_prompt:
#             prompt = st.session_state.pending_prompt.strip()
#             st.session_state.pending_prompt = None
#         elif submitted and typed_prompt and typed_prompt.strip():
#             prompt = typed_prompt.strip()

#         if prompt:
#             st.session_state.messages.append({
#                 "role": "user",
#                 "content": prompt,
#                 "time": datetime.now(ZoneInfo("Africa/Dakar")).strftime("%H:%M")
#             })
#             st.rerun()

#         if "processed_user_count" not in st.session_state:
#             st.session_state.processed_user_count = 0

#         user_count = sum(1 for m in st.session_state.messages if m["role"] == "user")
#         if user_count > st.session_state.processed_user_count:
#             question = next(
#                 m["content"] for m in reversed(st.session_state.messages)
#                 if m["role"] == "user"
#             )

#             if not ONLINE:
#                 answer = (
#                     "Je ne suis pas encore connecté à mon moteur IA. "
#                     "Vérifiez Ollama, les modèles Gemma/BGE-M3 et la connexion Qdrant."
#                 )
#             else:
#                 try:
#                     instruction = lang["instruction"]
#                     user_message = (
#                         f"[LANGUE DE RÉPONSE : {st.session_state.language}. "
#                         f"{instruction}]\\n\\n{question}"
#                     )
#                     result = services["agent"].invoke(
#     {"messages": [{"role": "user", "content": user_message}]},
#     config={
#         "configurable": {
#             "thread_id": st.session_state.thread_id
#         }
#     }
# )
                    
#                     answer = ""

#                     # Récupérer les messages retournés par LangGraph
#                     messages = result.get("messages", [])

#                     for msg in reversed(messages):

#                         if getattr(msg, "type", "") == "ai":

#                             content = getattr(msg, "content", "")

#                             # Réponse sous forme de texte simple
#                             if isinstance(content, str) and content.strip():
#                                 answer = content.strip()
#                                 break

#                             # Réponse sous forme de blocs de contenu
#                             elif isinstance(content, list):

#                                 text_parts = [
#                                     part.get("text", "")
#                                     for part in content
#                                     if isinstance(part, dict)
#                                     and part.get("type") == "text"
#                                 ]

#                                 answer = "\n".join(
#                                     part for part in text_parts if part.strip()
#                                 ).strip()

#                                 if answer:
#                                     break

#                     # Vérification de la réponse
#                     if not answer:
#                         answer = (
#                             "Je n'ai pas réussi à produire une réponse. "
#                             "Réessayez."
#                         )

#                 except Exception as exc:
#                     answer = (
#                         f"Une erreur est survenue pendant la génération : "
#                         f"{type(exc).__name__}: {exc}"
#                     )

#             # Enregistrement de la réponse dans l'historique
#             st.session_state.messages.append({
#                 "role": "assistant",
#                 "content": answer,
#                 "time": datetime.now(
#                     ZoneInfo("Africa/Dakar")
#                 ).strftime("%H:%M")
#             })

#             st.session_state.processed_user_count = user_count

#             st.rerun()


#         if st.session_state.messages and st.button("🗑️ Effacer la conversation", key="clear_chat"):
#             st.session_state.messages = []
#             st.session_state.thread_id = str(uuid.uuid4())
#             st.session_state.processed_user_count = 0
#             st.rerun()

#     elif st.session_state.active_page == "Conseils agricoles":
#         st.markdown("## 🌱 Conseils agricoles")
#         st.write("Posez une question sur les cultures, les sols, les semences, la fertilisation, l'irrigation ou les ravageurs.")
#         q = st.text_area("Votre question", placeholder="Ex. : Comment préparer le sol pour la culture de l'arachide ?")
#         if st.button("Demander à Ndiaga", type="primary") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "Élevage":
#         st.markdown("## 🐄 Élevage et santé animale")
#         q = st.text_area("Décrivez votre question sur l'élevage")
#         if st.button("Interroger Ndiaga", type="primary") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "Maladies des cultures":
#         st.markdown("## 🍃 Maladies et ravageurs")
#         q = st.text_area("Décrivez les symptômes observés, la culture et votre commune")
#         if st.button("Demander une orientation", type="primary") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "Météo & Alerte":
#         st.markdown("## 🌤️ Météo agricole et alertes")
#         st.info("Aucune API météo temps réel n'est connectée dans cette version. Les réponses documentaires ne remplacent pas une prévision actualisée.")
#         q = st.text_input("Votre commune et votre question météo")
#         if st.button("Demander à Ndiaga") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "Calendrier agricole":
#         st.markdown("## 🗓️ Calendrier agricole")
#         q = st.text_area("Culture, région et période concernées")
#         if st.button("Consulter le calendrier") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "Prix des marchés":
#         st.markdown("## 📊 Prix des marchés")
#         st.info("Les prix ne sont pas affichés comme données en temps réel sans source de marché actualisée.")
#         q = st.text_input("Produit et marché concernés")
#         if st.button("Demander à Ndiaga") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "Documents & Guides":
#         st.markdown("## 📄 Documents et guides")
#         st.write("Interrogez les documents agricoles indexés dans la base Qdrant.")
#         q = st.text_input("Que souhaitez-vous retrouver dans les guides ?")
#         if st.button("Rechercher dans les documents") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "À propos":
#         st.markdown("## ℹ️ À propos d'AgriChat Sénégal AI")
#         st.write("Prototype d'assistant conversationnel agricole multilingue développé avec Streamlit, Gemma, BGE-M3, Qdrant et LangGraph.")
#         st.warning("Ce prototype n'est pas présenté comme un service officiellement agréé par le Ministère. Les recommandations doivent être vérifiées par les services techniques compétents.")

# with right:
#     st.markdown('<div class="right-stack">', unsafe_allow_html=True)
#     st.markdown('<div class="right-card">', unsafe_allow_html=True)
#     st.markdown('<div class="lang-title">🌐 Langue / Language</div>', unsafe_allow_html=True)

#     # Trois boutons de langue avec drapeaux, comme sur la maquette mobile.
#     # Le bouton actif est vert ; les deux autres restent blancs.
#     language_buttons = [
#         ("Français", "🇫🇷 Français"),
#         ("Wolof", "🇸🇳 Wolof"),
#         ("English", "🇬🇧 English"),
#     ]
#     with st.container(key="language_switch"):
#         language_cols = st.columns(3, gap="small")
#         for col, (language_code, button_label) in zip(language_cols, language_buttons):
#             with col:
#                 if st.button(
#                     button_label,
#                     key=f"language_{language_code.lower()}",
#                     use_container_width=True,
#                     type="primary" if st.session_state.language == language_code else "secondary",
#                 ):
#                     if st.session_state.language != language_code:
#                         st.session_state.language = language_code
#                         st.rerun()

#     st.markdown('</div>', unsafe_allow_html=True)

#     st.markdown("""
#     <div class="weather">
#       <div class="weather-title">📍 Thiès, Sénégal</div>
#       <div class="weather-flex">
#         <div><div style="font-size:26px">🌤️ <span class="temp">28°C</span></div><small>Exemple illustratif</small></div>
#         <div class="weather-details">💧 Humidité : —<br>💨 Vent : —<br>🌧️ Pluie : —</div>
#       </div>
#     </div>
#     <div class="right-card">
#       <div class="card-title">🌿 Services clés</div>
#       <div class="services">
#         <div class="service"><b>🌱</b>Conseils<br>cultures</div>
#         <div class="service"><b>🐄</b>Élevage<br>& santé animale</div>
#         <div class="service"><b>🔎</b>Maladies<br>des cultures</div>
#         <div class="service"><b>🌤️</b>Météo<br>agricole</div>
#         <div class="service"><b>🗓️</b>Calendrier<br>agricole</div>
#         <div class="service"><b>🤝</b>Programmes<br>agricoles</div>
#       </div>
#     </div>
#     <div class="farmer">
#       <strong>Un accompagnement numérique au service des agriculteurs sénégalais 🌱</strong>
#       <small>Des informations accessibles en français, wolof et anglais.</small>
#     </div>
#     <div class="footer-note">Prototype de démonstration • Données météo non connectées</div>
#     """, unsafe_allow_html=True)
#     st.markdown('</div>', unsafe_allow_html=True)

# # --------------------------- DIAGNOSTIC DANS SIDEBAR INFO ---------------------------
# with st.expander("🔧 Diagnostic des connexions"):
#     st.write("Ollama :", "✅" if services["ollama_ok"] else "❌")
#     st.write("Gemma :", "✅" if services["gemma_ok"] else "❌")
#     st.write("BGE-M3 :", "✅" if services["bge_ok"] else "❌")
#     st.write("Qdrant :", "✅" if services["qdrant_ok"] else "❌")
#     st.write("Agent LangGraph :", "✅" if services["agent_ok"] else "❌")
#     st.write("Collection :", COLLECTION)
#     st.write("Vecteurs :", services["points"])
#     if services["errors"]:
#         for error in services["errors"]:
#             st.error(error)
#     if st.button("Réinitialiser les connexions"):
#         st.cache_resource.clear()
#         st.rerun()

# st.markdown("""
# <div style="text-align:center;color:#607a64;font-size:10px;margin-top:14px">
# AgriChat Sénégal AI • Prototype de démonstration • Les conseils techniques doivent être vérifiés auprès des services compétents.
# </div>
# """, unsafe_allow_html=True)
# fin
# debut
# import os
# import json
# import uuid
# import html
# import base64
# from pathlib import Path
# from datetime import datetime
# from zoneinfo import ZoneInfo

# import requests
# import streamlit as st
# from langchain_core.embeddings import Embeddings

# # --------------------------- STREAMLIT CLOUD SECRETS ---------------------------
# SECRETS_ERROR = None
# SECRET_NAMES = [
#     "QDRANT_URL",
#     "QDRANT_API_KEY",
#     "QDRANT_COLLECTION",
#     "EMBED_API_KEY",
#     "EMBED_BASE_URL",
#     "EMBED_MODEL",
#     "LLM_API_KEY",
#     "LLM_BASE_URL",
#     "LLM_MODEL",
#     "RAG_TOP_K",
# ]
# for secret_name in SECRET_NAMES:
#     try:
#         if secret_name in st.secrets:
#             os.environ[secret_name] = (
#                 str(st.secrets[secret_name]).strip().strip('"').strip("'")
#             )
#     except Exception as exc:
#         # Secrets absents ou TOML invalide : on garde l'erreur pour le diagnostic.
#         SECRETS_ERROR = f"{type(exc).__name__}: {exc}"


# st.set_page_config(
#     page_title="AgriChat Sénégal AI",
#     page_icon="🌱",
#     layout="wide",
#     initial_sidebar_state="collapsed",
# )

# # --------------------------- CONFIGURATION UNIQUE ---------------------------

# EMBED_API_KEY = os.getenv("EMBED_API_KEY", "").strip()
# EMBED_BASE_URL = os.getenv("EMBED_BASE_URL", "https://api.siliconflow.com/v1").rstrip("/")
# EMBED_MODEL = os.getenv("EMBED_MODEL", "BAAI/bge-m3")
# LLM_API_KEY = os.getenv("LLM_API_KEY", "").strip()
# LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1").rstrip("/")
# MODEL_CHAT = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")

# QDRANT_URL = os.getenv("QDRANT_URL", "").strip()
# QDRANT_API_KEY = os.getenv("QDRANT_API_KEY", "").strip()
# COLLECTION = os.getenv("QDRANT_COLLECTION", "Agrichat")
# RAG_TOP_K = int(os.getenv("RAG_TOP_K", "4"))
# TOP_K = RAG_TOP_K

# APP_DIR = os.path.dirname(os.path.abspath(__file__))
# REQUESTS_FILE = os.path.join(APP_DIR, "demandes_conseillers_agricoles.jsonl")

# LANGS = {
#     "Français": {
#         "flag": "🇫🇷", "placeholder": "Écrivez votre question ici...",
#         "intro": "Posez vos questions sur les cultures, l’élevage, les intrants, les maladies et les programmes agricoles.",
#         "welcome": "Bonjour ! Je suis Dieng Ibrahima, votre assistant agricole. Comment puis-je vous aider ?",
#         "quick": ["Conseil culture", "Santé animale", "Maladies des cultures", "Calendrier agricole", "Aides & subventions"],
#         "instruction": "Réponds en français clair, simple et professionnel."
#     },
#     "Wolof": {
#         "flag": "🇸🇳", "placeholder": "Bindal sa laaj fii...",
#         "intro": "Laaj ci mbay, bey, mala, garab yi ak ndimbal yi ci wàllu agirikiltir.",
#         "welcome": "Asalaam maalekum ! Man maa ngi fi ngir dimbali leen ci mbay mi. Lan nga bëgg xam ?",
#         "quick": ["Ndimbal ci mbay", "Wér-gu-yaramu mala", "Jàngoro yi", "Jamono ji", "Ndimbal yi"],
#         "instruction": "Tontu ci wolof bu leer te yomb. Si tu ne peux pas garantir une réponse fiable en wolof, précise-le et réponds en français."
#     },
#     "English": {
#         "flag": "🇬🇧", "placeholder": "Type your question here...",
#         "intro": "Ask about crops, livestock, farm inputs, diseases and agricultural support programmes.",
#         "welcome": "Hello! I am Dieng Ibrahima, your agricultural assistant. How can I help you?",
#         "quick": ["Crop advice", "Animal health", "Crop diseases", "Crop calendar", "Grants & support"],
#         "instruction": "Answer in clear, simple and professional English."
#     },
# }

# # --------------------------- STYLE ---------------------------
# CHAT_BG_PATH = Path(__file__).resolve().parent / "fondse.webp"
# CHAT_BG_B64 = base64.b64encode(CHAT_BG_PATH.read_bytes()).decode("ascii") if CHAT_BG_PATH.exists() else ""
# STYLE = r"""
# <style>
# @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');
# :root{--g950:#03351f;--g900:#064526;--g800:#075b31;--g700:#087b3c;--g600:#0c9845;--g500:#27b84e;--pale:#e9f7e7;}
# html,body,[class*="css"]{font-family:Inter,sans-serif}
# .stApp{background:linear-gradient(135deg,#eaf5e7 0%,#f8fcf6 52%,#e2f1dc 100%);color:#14351f}
# .block-container{max-width:1700px;padding: .8rem 1rem 2rem!important}
# .hero-banner{width:100%;margin:0 0 14px;border-radius:24px;overflow:hidden;
#   border:1px solid #cfe6c8;box-shadow:0 12px 30px #124b2924;background:#e9f7e7}
# .hero-banner img{display:block;width:100%;height:auto;max-height:440px;object-fit:cover}
# .hero-fallback{min-height:190px;border-radius:22px;padding:35px;
#   background:linear-gradient(110deg,#064526,#20a64a);color:#fff}
# .hero-fallback-title{font-size:clamp(30px,4vw,58px);font-weight:900}
# .hero-fallback-sub{font-size:18px;font-weight:700;margin-top:12px}
# .chat-heading{display:flex;align-items:center;gap:12px;margin:4px 0 14px;
#   padding:12px 15px;border-radius:15px;background:#e9f7e7;border:1px solid #cfe6c8;color:#064b29}
# .chat-heading>span{font-size:26px}.chat-heading strong{display:block;font-size:17px;font-weight:900}
# .chat-heading small{display:block;font-size:11px;color:#49634e;margin-top:3px}

# #MainMenu,footer,[data-testid="stToolbar"]{visibility:hidden}
# header[data-testid="stHeader"]{background:transparent}
# .top-banner{
#  display:flex;align-items:center;gap:13px;min-height:112px;height:112px;padding:10px 18px;
#  border-radius:18px;color:#fff;position:relative;isolation:isolate;overflow:hidden;
#  background-color:#034326;background-position:center 48%;background-size:cover;
#  box-shadow:0 8px 22px #124b2938;border:1px solid #ffffff30
# }
# .top-banner:before{
#  content:"";position:absolute;inset:0;z-index:-1;
#  background:linear-gradient(90deg,rgba(0,48,27,.98) 0%,rgba(0,65,34,.94) 35%,
#  rgba(0,70,35,.72) 54%,rgba(0,35,19,.10) 100%)
# }
# .header-flag{width:58px;height:42px;object-fit:cover;flex:0 0 auto;border:1px solid #ffffff70;box-shadow:0 2px 8px #001b1066}
# .header-republic{min-width:210px}
# .header-crest{width:62px;height:76px;object-fit:contain;flex:0 0 auto;filter:drop-shadow(0 2px 4px #001b1055)}
# .header-divider{height:64px;border-left:1px solid #ffffff85;flex:0 0 1px}
# .header-ministry{min-width:250px;max-width:390px}
# .top-title{font-size:clamp(12px,1.35vw,19px);font-weight:850;line-height:1.25;text-shadow:0 2px 5px #001b10}
# .top-sub{font-size:10px;opacity:.96;text-shadow:0 2px 4px #001b10}
# .top-deco{margin-left:auto;font-size:28px;white-space:nowrap;filter:drop-shadow(0 2px 4px #00210f)}

# .layout{display:grid;grid-template-columns:270px minmax(450px,1fr) 355px;gap:14px;margin-top:14px}

# /* SIDEBAR : fond appliqué au vrai conteneur Streamlit */
# .st-key-left_sidebar{
#   background:
#     radial-gradient(ellipse at 20% 0%,#0b7540 0%,transparent 42%),
#     linear-gradient(180deg,#003d23 0%,#00502b 58%,#00351f 100%) !important;
#   color:#fff !important;
#   border-radius:20px !important;
#   padding:18px 13px 0 !important;
#   min-height:calc(100vh - 118px);
#   height:100%;
#   overflow:hidden;
#   box-shadow:0 12px 28px #063b2028;
# }
# .st-key-left_sidebar [data-testid="stVerticalBlock"]{gap: .35rem !important}
# .st-key-left_sidebar .brand{display:flex;align-items:center;gap:10px;margin:0 3px 0}
# .st-key-left_sidebar .brand-icon{height:58px;width:58px;flex:0 0 58px;border:2px solid #e5d77b;border-radius:50%;display:grid;place-items:center;font-size:31px;background:#064b2d;box-shadow:0 0 0 4px #ffffff0b}
# .st-key-left_sidebar .brand-name{font-size:23px;font-weight:900;line-height:1.05;letter-spacing:-.7px;color:#fff}
# .st-key-left_sidebar .version{font-size:10px;background:#a6e54e;color:#17451e;border-radius:9px;padding:3px 5px;white-space:nowrap}
# .st-key-left_sidebar .brand-desc{font-size:12px;line-height:1.45;margin:12px 7px 15px;text-align:center;color:#f0f8ee}
# .st-key-left_sidebar [data-testid="stButton"]{margin:0!important}
# .st-key-left_sidebar [data-testid="stButton"]>button{
#   width:100%!important;min-height:42px!important;height:auto!important;
#   padding:8px 10px!important;border:1px solid transparent!important;
#   border-radius:10px!important;background:transparent!important;
#   color:#fff!important;text-align:left!important;justify-content:flex-start!important;
#   font-size:13px!important;font-weight:650!important;box-shadow:none!important;
#   white-space:normal!important;line-height:1.25!important;
# }
# .st-key-left_sidebar [data-testid="stButton"]>button:hover{
#   background:#ffffff18!important;border-color:#ffffff30!important;
#   color:#fff!important;transform:translateX(2px)
# }
# .st-key-left_sidebar [data-testid="stButton"]>button[kind="primary"]{
#   background:linear-gradient(90deg,#43c91d,#19a63c)!important;
#   border-color:#62df36!important;box-shadow:0 4px 13px #001f1255!important;color:#fff!important
# }
# .st-key-left_sidebar .left-foot{margin-top:15px;position:relative;height:205px;min-height:205px;overflow:hidden;border-radius:13px 13px 18px 18px}
# .st-key-left_sidebar .left-foot svg{position:absolute;inset:0;width:100%;height:100%;display:block}
# .st-key-left_sidebar .left-foot-caption{position:absolute;left:8px;right:8px;bottom:9px;text-align:center;color:#fff;font-size:10px;font-weight:700;text-shadow:0 1px 4px #00351f}
# .chat-panel{background:#ffffffd9;border:1px solid #d6e8d1;border-radius:20px;padding:14px 16px;box-shadow:0 7px 22px #1b532714}
# .hero{display:flex;gap:15px;align-items:center;margin:0 0 15px}
# .robot{font-size:66px;filter:drop-shadow(0 5px 5px #86b984)}
# .hero h1{font-size:clamp(26px,2.8vw,40px);font-weight:900;color:#064b29;line-height:1.08;margin:0}
# .hero-pill{display:inline-block;background:linear-gradient(90deg,#0b8c3e,#20b54a);color:white;padding:7px 17px;border-radius:24px;font-size:13px;font-weight:800;margin:8px 0}
# .hero p{font-size:12px;line-height:1.5;margin:0;color:#273d2c}
# .st-key-chat_shell{background:rgba(255,255,255,.76);border:1px solid #d5e8cf;border-radius:22px;padding:12px 13px 12px;box-shadow:0 8px 24px #174c2014;backdrop-filter:blur(8px)}
# /* La bande de discussion reste fixe : seul son contenu défile. */
# .st-key-chat_messages{height:410px;max-height:410px;min-height:410px;overflow-y:auto!important;overflow-x:hidden!important;overscroll-behavior:contain;scrollbar-width:thin;scrollbar-color:#8bc58a transparent;background-image:linear-gradient(rgba(247,253,245,.70),rgba(247,253,245,.70)),url("data:image/webp;base64,__CHAT_BG__");background-size:cover;background-position:center;background-repeat:no-repeat;border:1px solid rgba(206,229,197,.95);border-radius:17px;padding:12px 14px;margin-bottom:10px;}
# .st-key-chat_messages [data-testid="stVerticalBlock"]{gap:.22rem!important}
# .st-key-chat_messages [data-testid="stElementContainer"],.st-key-chat_messages [data-testid="stMarkdown"]{margin:0!important;padding:0!important}
# .st-key-chat_messages p{margin:0!important}
# .chat-line{display:flex;gap:9px;margin:6px 0;align-items:flex-end;width:100%}
# .chat-line.user{justify-content:flex-end}
# .avatar{height:36px;width:36px;flex:0 0 36px;border-radius:50%;background:#e3f5dc;border:2px solid #b4d9a9;display:grid;place-items:center;font-size:21px;box-shadow:0 2px 7px #174c2020}
# .bubble{max-width:min(84%,680px);padding:10px 13px;border-radius:15px;line-height:1.45;font-size:13px;box-shadow:0 3px 10px #1e542014;white-space:pre-wrap;overflow-wrap:anywhere;backdrop-filter:blur(5px)}
# .bubble.user{background:rgba(205,244,198,.91);border:1px solid rgba(169,224,158,.95);border-radius:15px 15px 4px 15px}
# .bubble.bot{background:rgba(255,255,255,.91);border:1px solid rgba(218,235,213,.95);border-radius:5px 15px 15px 15px}
# .bot-name{font-weight:900;color:#07572c;margin-bottom:4px}
# .timestamp{font-size:10px;color:#728273;text-align:right;margin-top:4px}
# .typing-bubble{display:inline-flex;align-items:center;gap:6px;background:rgba(255,255,255,.94);border:1px solid #dce9d9;border-radius:5px 15px 15px 15px;padding:12px 15px;box-shadow:0 2px 8px #1e54200d;min-width:58px}
# .typing-bubble i{display:block;width:8px;height:8px;border-radius:50%;background:#159b43;animation:bounce 1.05s infinite}
# .typing-bubble i:nth-child(2){animation-delay:.16s}.typing-bubble i:nth-child(3){animation-delay:.32s}
# @keyframes bounce{0%,60%,100%{transform:translateY(0);opacity:.35}30%{transform:translateY(-6px);opacity:1}}
# .quick-title{font-weight:800;color:#064a27;font-size:12px;margin:9px 0 6px}
# .st-key-chat_shell [data-testid="stForm"]{margin-top:4px!important}
# .st-key-chat_shell [data-testid="stFormSubmitButton"] button{min-width:46px!important}
# .st-key-chat_shell div[data-testid="stTextInput"] input{border-radius:24px!important;background:#fff!important;border:1px solid #d5e7cf!important;min-height:43px}
# .st-key-chat_shell [data-testid="stFormSubmitButton"] button{border-radius:22px!important;background:linear-gradient(90deg,#0b8b3c,#22b34a)!important;color:#fff!important;border:0!important;min-height:43px;font-size:18px;font-weight:900}
# .st-key-chat_shell [data-testid="stForm"]{border:0!important;padding:0!important}
# .st-key-chat_shell [data-testid="stHorizontalBlock"]{align-items:center}
# .stButton>button{border-radius:18px!important;border:1px solid #b8dcb0!important;background:#f8fff5!important;color:#15582b!important;font-weight:700!important}
# .stButton>button:hover{border-color:#149441!important;transform:translateY(-1px)}
# div[data-testid="stTextInput"] input{border-radius:24px!important}
# div[data-testid="stChatInput"]{border-radius:25px!important}
# .right-stack{display:flex;flex-direction:column;gap:13px}
# .right-card{background:#ffffffdf;border:1px solid #d6e8d1;border-radius:18px;padding:14px;box-shadow:0 5px 15px #14502312}
# .lang-title{text-align:center;color:#064b28;font-weight:900;margin-bottom:8px}
# .st-key-language_switch [data-testid="stHorizontalBlock"]{gap:7px!important}
# .st-key-language_switch [data-testid="stButton"]{width:100%;min-width:0}
# .st-key-language_switch [data-testid="stButton"]>button{
#   width:100%!important;min-width:0!important;min-height:39px!important;height:auto!important;
#   padding:7px 5px!important;border-radius:22px!important;
#   border:1px solid #d5ded2!important;background:#fff!important;color:#243328!important;
#   font-size:clamp(10px,1vw,13px)!important;font-weight:750!important;
#   white-space:nowrap!important;box-shadow:0 2px 5px #183c2014!important;
# }
# .st-key-language_switch [data-testid="stButton"]>button[kind="primary"]{
#   background:linear-gradient(100deg,#36c51d,#087b32)!important;
#   border:1px solid #36b52a!important;color:#fff!important;
#   box-shadow:0 3px 9px #087b3230!important;
# }
# .st-key-language_switch [data-testid="stButton"]>button:hover{
#   border-color:#159542!important;transform:translateY(-1px)
# }
# @media(max-width:760px){
#  .st-key-language_switch [data-testid="stHorizontalBlock"]{gap:5px!important}
#  .st-key-language_switch [data-testid="stButton"]>button{
#    min-height:36px!important;padding:6px 3px!important;font-size:10px!important;
#  }
# }

# .weather{background:linear-gradient(115deg,#08723c,#064c2c);color:white;border-radius:17px;padding:14px}
# .weather-title{font-weight:800;font-size:13px}.weather-flex{display:flex;justify-content:space-between;align-items:center;margin-top:7px;gap:8px}
# .temp{font-size:33px;font-weight:900}.weather-details{font-size:11px;line-height:1.9}
# .card-title{background:linear-gradient(90deg,#087b36,#29ae40);color:white;padding:9px 11px;border-radius:11px;font-weight:900;margin-bottom:9px}
# .services{display:grid;grid-template-columns:repeat(3,1fr);gap:7px}
# .service{background:#f7fff4;border:1px solid #d3e8ce;border-radius:11px;text-align:center;padding:10px 3px;min-height:76px;font-size:10px;font-weight:800;color:#173d20}
# .service b{display:block;font-size:23px;margin-bottom:3px}
# .farmer{min-height:145px;border-radius:17px;padding:16px;color:white;background:linear-gradient(120deg,#064b2b,#328c3b);display:flex;flex-direction:column;justify-content:center}
# .farmer strong{font-size:18px;line-height:1.35;color:#ffeb5a}.farmer small{font-size:11px;line-height:1.5;margin-top:7px}
# .footer-note{text-align:center;color:#627c66;font-size:10px;margin-top:7px}
# @media(max-width:1150px){.layout{grid-template-columns:220px minmax(0,1fr)}.right-stack{grid-column:1/-1;display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}}
# @media(max-width:760px){
#  .block-container{padding:.35rem .35rem 1rem!important}
#  .top-banner{min-height:62px;padding:8px 9px;gap:7px;border-radius:12px}
#  .top-banner{min-height:78px;height:auto;padding:7px 8px;gap:6px;background-position:center}.header-flag{width:34px;height:25px}.header-republic{min-width:0}.header-crest{width:36px;height:45px}.header-divider{height:38px}.header-ministry{min-width:0;max-width:none;flex:1}.top-title{font-size:9px}.top-sub{font-size:7px}.top-deco{display:none}
#  .st-key-left_sidebar{min-height:0!important;height:auto!important;padding:12px 10px 10px!important;border-radius:14px!important}
#  .st-key-left_sidebar .brand-icon{height:43px;width:43px;flex-basis:43px;font-size:24px}
#  .st-key-left_sidebar .brand-name{font-size:19px}
#  .st-key-left_sidebar .brand-desc{font-size:10px;margin:8px 5px 9px}
#  .st-key-left_sidebar [data-testid="stButton"]>button{min-height:39px!important;font-size:12px!important;padding:7px 9px!important}
#  .st-key-left_sidebar .left-foot{height:135px;min-height:135px;margin-top:10px}
#  .chat-panel{min-height:620px;padding:12px 9px;border-radius:14px}
#  .hero-banner{border-radius:13px;margin-bottom:9px}.chat-heading{padding:9px 10px}
#  .chat-area{padding:8px;min-height:320px;max-height:none}
#  .avatar{height:31px;width:31px;flex-basis:31px;font-size:18px}
#  .bubble{font-size:12px;max-width:92%;padding:9px 10px}
#  .right-stack{display:flex;flex-direction:column}.service{font-size:9px;min-height:68px}
# }
# </style>
# """
# st.markdown(STYLE.replace("__CHAT_BG__", CHAT_BG_B64), unsafe_allow_html=True)

# # --------------------------- SERVICES / AGENT ---------------------------

# def save_callback_request(name, phone, reason):
#     record = {
#         "date": datetime.now(ZoneInfo("Africa/Dakar")).isoformat(),
#         "name": name, "phone": phone, "reason": reason
#     }
#     with open(REQUESTS_FILE, "a", encoding="utf-8") as f:
#         f.write(json.dumps(record, ensure_ascii=False) + "\n")


# class BgeM3Embeddings(Embeddings):
#     """BGE-M3 (1024 dimensions) via une API d'embeddings compatible OpenAI."""

#     def _embed(self, inputs):
#         if isinstance(inputs, str):
#             inputs = [inputs]

#         # Mode Cloudflare Workers AI (endpoint natif /ai/run) ou mode compatible OpenAI.
#         native_cloudflare = EMBED_BASE_URL.endswith("/ai/run")

#         if native_cloudflare:
#             url = f"{EMBED_BASE_URL}/{EMBED_MODEL}"
#             payload = {"text": inputs}
#         else:
#             url = f"{EMBED_BASE_URL}/embeddings"
#             payload = {"model": EMBED_MODEL, "input": inputs}

#         response = requests.post(
#             url,
#             headers={
#                 "Authorization": f"Bearer {EMBED_API_KEY}",
#                 "Content-Type": "application/json",
#             },
#             json=payload,
#             timeout=180,
#         )

#         if response.status_code in (401, 403):
#             raise RuntimeError(
#                 f"EMBED_API_KEY refusée ({response.status_code}). "
#                 f"Détail : {response.text[:200]}"
#             )
#         if response.status_code == 402:
#             raise RuntimeError(
#                 "Crédits insuffisants chez le fournisseur d'embeddings (402)."
#             )
#         if response.status_code == 404:
#             raise RuntimeError(
#                 f"Endpoint ou modèle introuvable (404) : {url}"
#             )

#         response.raise_for_status()
#         body = response.json()

#         if native_cloudflare:
#             vectors = (body.get("result") or {}).get("data")
#             if not isinstance(vectors, list) or not vectors:
#                 raise RuntimeError(f"Réponse Cloudflare invalide : {str(body)[:300]}")
#             return vectors

#         data = body.get("data")
#         if not isinstance(data, list) or not data:
#             raise RuntimeError(f"Réponse d'embedding invalide : {str(body)[:300]}")
#         data = sorted(data, key=lambda item: item.get("index", 0))
#         return [item["embedding"] for item in data]

#     def embed_query(self, text: str):
#         if not isinstance(text, str) or not text.strip():
#             raise ValueError("Le texte à vectoriser est vide.")
#         return self._embed(text)[0]

#     def embed_documents(self, texts):
#         return self._embed(list(texts)) if texts else []


# @st.cache_resource(show_spinner="Connexion à BGE-M3, Qdrant et au modèle de chat...")
# def initialize_agent():
#     """
#     Initialise AgriChat Sénégal AI :
#     BGE-M3 (API embeddings) + Qdrant Cloud + LLM (Groq, API compatible OpenAI) + LangGraph.
#     """
#     state = {
#         "agent": None,
#         "vectorstore": None,
#         "ollama_ok": False,   # = configuration présente
#         "gemma_ok": False,    # = LLM de chat opérationnel
#         "bge_ok": False,
#         "qdrant_ok": False,
#         "agent_ok": False,
#         "points": 0,
#         "errors": []
#     }

#     # 1. Vérifier les paramètres indispensables
#     if not EMBED_API_KEY:
#         state["errors"].append("EMBED_API_KEY est absent des Secrets Streamlit.")
#         return state
#     if not LLM_API_KEY:
#         state["errors"].append("LLM_API_KEY est absent des Secrets Streamlit.")
#         return state
#     if not QDRANT_URL or not QDRANT_API_KEY:
#         state["errors"].append("QDRANT_URL ou QDRANT_API_KEY est absent des Secrets Streamlit.")
#         return state
#     state["ollama_ok"] = True

#     # 2. Imports des composants nécessaires
#     try:
#         from qdrant_client import QdrantClient
#         from langchain_qdrant import QdrantVectorStore
#         from langchain_openai import ChatOpenAI
#         from langchain.tools import tool
#         from langchain.agents import create_agent
#         from langgraph.checkpoint.memory import InMemorySaver
#     except Exception as exc:
#         state["errors"].append(f"Import des bibliothèques : {type(exc).__name__}: {exc}")
#         return state

#     # 3. Initialiser et tester BGE-M3
#     try:
#         embeddings = BgeM3Embeddings()

#         test_vector = embeddings.embed_query(
#             "Agriculture et développement rural au Sénégal"
#         )

#         if not test_vector:
#             raise RuntimeError("BGE-M3 n'a retourné aucun vecteur.")

#         state["bge_ok"] = True

#     except Exception as exc:
#         state["errors"].append(f"BGE-M3 : {type(exc).__name__}: {exc}")
#         return state

#     # 4. Connexion à la collection Qdrant existante
#     try:
#         client = QdrantClient(
#             url=QDRANT_URL,
#             api_key=QDRANT_API_KEY,
#             timeout=60,
#             check_compatibility=False
#         )

#         collection_names = [
#             item.name for item in client.get_collections().collections
#         ]

#         if COLLECTION not in collection_names:
#             raise RuntimeError(
#                 f"Collection '{COLLECTION}' introuvable. "
#                 f"Collections disponibles : {collection_names}"
#             )

#         collection_info = client.get_collection(COLLECTION)
#         state["points"] = collection_info.points_count or 0

#         vectorstore = QdrantVectorStore.from_existing_collection(
#             embedding=embeddings,
#             collection_name=COLLECTION,
#             url=QDRANT_URL,
#             api_key=QDRANT_API_KEY
#         )

#         state["vectorstore"] = vectorstore
#         state["qdrant_ok"] = True

#     except Exception as exc:
#         state["errors"].append(f"Qdrant : {type(exc).__name__}: {exc}")
#         return state

#     # 5. Initialiser le LLM (API compatible OpenAI : Groq par défaut)
#     try:
#         llm = ChatOpenAI(
#             model=MODEL_CHAT,
#             base_url=LLM_BASE_URL,
#             api_key=LLM_API_KEY,
#             temperature=0.2,
#             timeout=120,
#             max_retries=2
#         )

#         test_response = llm.invoke(
#             "Réponds simplement : AgriChat Sénégal est opérationnel."
#         )

#         if not getattr(test_response, "content", None):
#             raise RuntimeError("Le LLM n'a retourné aucune réponse.")

#         state["gemma_ok"] = True

#     except Exception as exc:
#         state["errors"].append(f"LLM : {type(exc).__name__}: {exc}")
#         # Aide : lister les modèles réellement accessibles avec cette clé.
#         try:
#             models_response = requests.get(
#                 f"{LLM_BASE_URL}/models",
#                 headers={"Authorization": f"Bearer {LLM_API_KEY}"},
#                 timeout=30,
#             )
#             models_response.raise_for_status()
#             ids = sorted(
#                 m.get("id", "") for m in models_response.json().get("data", [])
#             )
#             state["errors"].append(
#                 "Modèles accessibles avec votre clé (copiez-en un dans LLM_MODEL) : "
#                 + ", ".join(ids)
#             )
#         except Exception as list_exc:
#             state["errors"].append(
#                 f"Liste des modèles indisponible : {type(list_exc).__name__}: {list_exc}"
#             )
#         return state

#     # 6. Créer l'outil de recherche documentaire et l'agent
#     try:
#         @tool
#         def rechercher_connaissances_agricoles(question: str) -> str:
#             """Recherche des informations agricoles dans la collection documentaire AgriChat Sénégal."""
#             if not question or not question.strip():
#                 return "Veuillez saisir une question agricole."

#             try:
#                 documents = vectorstore.similarity_search(
#                     question.strip(),
#                     k=RAG_TOP_K
#                 )

#                 if not documents:
#                     return "Aucun document pertinent trouvé dans la base documentaire agricole."

#                 passages = []
#                 for index, document in enumerate(documents, start=1):
#                     source = document.metadata.get("source", "Source non précisée")
#                     passages.append(
#                         f"DOCUMENT {index}\n"
#                         f"Source : {source}\n"
#                         f"Contenu : {document.page_content}"
#                     )

#                 return "\n\n".join(passages)

#             except Exception as exc:
#                 return f"Erreur de recherche documentaire : {type(exc).__name__}: {exc}"

#         system_prompt = """
# Tu es AgriChat Sénégal AI, un assistant intelligent spécialisé
# dans l'agriculture et le développement rural au Sénégal.

# Tes missions :
# - Accompagner les agriculteurs sénégalais.
# - Informer sur les cultures, les sols, les semences et la fertilisation.
# - Expliquer les maladies des plantes et les méthodes de prévention.
# - Conseiller sur l'irrigation et les pratiques agricoles durables.
# - Aider les utilisateurs à retrouver les informations agricoles disponibles.

# Règles :
# 1. Utilise l'outil de recherche documentaire pour les questions liées
#    aux informations contenues dans la base agricole.
# 2. Ne prétends pas qu'une information figure dans les documents
#    si elle n'a pas été retrouvée.
# 3. Ne fabrique jamais de statistiques, de prix ou de références.
# 4. Distingue clairement les informations retrouvées des connaissances générales.
# 5. Réponds dans la langue de l'utilisateur : français, wolof ou anglais.
# 6. Utilise un langage simple, pédagogique et professionnel.
# 7. Pour les situations phytosanitaires ou vétérinaires complexes,
#    recommande de consulter un spécialiste compétent.
# """

#         agent = create_agent(
#             model=llm,
#             tools=[rechercher_connaissances_agricoles],
#             system_prompt=system_prompt,
#             checkpointer=InMemorySaver()
#         )

#         state["agent"] = agent
#         state["agent_ok"] = True

#     except Exception as exc:
#         state["errors"].append(f"Agent LangGraph : {type(exc).__name__}: {exc}")
#         return state

#     return state


# # --------------------------- SESSION ---------------------------
# if "language" not in st.session_state:
#     st.session_state.language = "Français"
# if "messages" not in st.session_state:
#     st.session_state.messages = []
# if "thread_id" not in st.session_state:
#     st.session_state.thread_id = str(uuid.uuid4())
# if "active_page" not in st.session_state:
#     st.session_state.active_page = "Discussion (Chatbot)"
# if "pending_prompt" not in st.session_state:
#     st.session_state.pending_prompt = None
# if "processed_user_count" not in st.session_state:
#     st.session_state.processed_user_count = 0

# services = initialize_agent()
# ONLINE = (
#     services["ollama_ok"] and services["gemma_ok"] and services["bge_ok"]
#     and services["qdrant_ok"] and services["agent_ok"]
# )
# lang = LANGS[st.session_state.language]

# # --------------------------- HERO VISUEL PRINCIPAL ---------------------------
# HERO_IMAGE = Path(__file__).resolve().parent / "agrichat_hero_banner.png"

# if HERO_IMAGE.exists():
#     hero_b64 = base64.b64encode(HERO_IMAGE.read_bytes()).decode("ascii")
#     st.markdown(
#         f"""
#         <div class="hero-banner">
#           <img src="data:image/png;base64,{hero_b64}"
#                alt="AgriChat Sénégal AI — Assistant agricole intelligent">
#         </div>
#         """,
#         unsafe_allow_html=True
#     )
# else:
#     st.markdown(
#         """
#         <div class="hero-fallback">
#           <div class="hero-fallback-title">🌱 AgriChat Sénégal AI</div>
#           <div class="hero-fallback-sub">Assistant Agricole Intelligent • Français | Wolof | English</div>
#         </div>
#         """,
#         unsafe_allow_html=True
#     )

# # --------------------------- NAVIGATION LATÉRALE ---------------------------
# left, center, right = st.columns([0.82, 2.55, 1.08], gap="small")

# PAGES = [
#     ("Discussion (Chatbot)", "⌂"), ("Conseils agricoles", "🌱"),
#     ("Élevage", "🐄"), ("Maladies des cultures", "🌿"),
#     ("Météo & Alerte", "🌤️"), ("Calendrier agricole", "▦"),
#     ("Prix des marchés", "▥"), ("Documents & Guides", "▤"),
#     ("À propos", "ⓘ")
# ]

# with left:
#     with st.container(key="left_sidebar"):
#         st.markdown("""
#         <div class="brand">
#           <div class="brand-icon">🌱</div>
#           <div><div class="brand-name">AgriChat<br>Sénégal AI <span class="version">v1.0</span></div></div>
#         </div>
#         <div class="brand-desc">
#           Assistant intelligent pour l'agriculture, l'élevage et la souveraineté alimentaire
#         </div>
#         """, unsafe_allow_html=True)

#         for label, icon in PAGES:
#             active = st.session_state.active_page == label
#             if st.button(
#                 f"{icon}   {label}",
#                 key=f"nav_{label}",
#                 use_container_width=True,
#                 type="primary" if active else "secondary"
#             ):
#                 st.session_state.active_page = label
#                 st.rerun()

#         st.markdown("""
#         <div class="left-foot" aria-label="Illustration agricole du Sénégal">
#           <svg viewBox="0 0 320 205" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">
#             <defs>
#               <linearGradient id="skyAgri" x1="0" y1="0" x2="0" y2="1">
#                 <stop offset="0" stop-color="#0a6338"/><stop offset=".55" stop-color="#d9a64b"/><stop offset="1" stop-color="#f7d887"/>
#               </linearGradient>
#               <linearGradient id="fieldAgri" x1="0" y1="0" x2="0" y2="1">
#                 <stop offset="0" stop-color="#6fb52d"/><stop offset="1" stop-color="#164d24"/>
#               </linearGradient>
#             </defs>
#             <rect width="320" height="205" fill="url(#skyAgri)"/>
#             <circle cx="246" cy="91" r="25" fill="#ffe49a" opacity=".8"/>
#             <path d="M0 139 Q70 111 135 140 T320 132 V205 H0Z" fill="#477e29"/>
#             <path d="M0 153 Q85 127 160 151 T320 147 V205 H0Z" fill="url(#fieldAgri)"/>
#             <g stroke="#b2d94d" stroke-width="2" opacity=".9">
#               <path d="M8 205l25-45m8 45 22-49m17 49 18-42m25 42 18-49m18 49 18-43m23 43 20-50m19 50 18-42m15 42 17-48"/>
#             </g>
#             <path d="M154 158 Q160 127 155 103 Q149 85 132 75 Q145 79 157 93 Q152 65 160 44 Q166 71 165 91 Q180 70 199 67 Q180 83 168 106 Q167 133 176 158Z" fill="#173d20"/>
#             <g fill="#174b25">
#               <ellipse cx="159" cy="49" rx="49" ry="19"/><ellipse cx="123" cy="61" rx="34" ry="14"/>
#               <ellipse cx="198" cy="59" rx="35" ry="15"/><ellipse cx="145" cy="36" rx="29" ry="13"/><ellipse cx="184" cy="37" rx="32" ry="13"/>
#             </g>
#             <path d="M0 178 Q75 166 145 183 T320 174 V205 H0Z" fill="#0b4c27"/>
#             <path d="M0 184 Q95 169 180 187 T320 181 V205 H0Z" fill="#087a38"/>
#             <path d="M0 192 Q90 178 180 195 T320 189 V205 H0Z" fill="#f3d22d"/>
#             <path d="M0 199 Q90 187 180 202 T320 197 V205 H0Z" fill="#d83b32"/>
#             <path d="M62 183l4 9 10 1-8 6 3 9-9-5-9 5 3-9-8-6 10-1Z" fill="#087a38"/>
#           </svg>
#           <div class="left-foot-caption">Le numérique au service de l’agriculture sénégalaise 🇸🇳</div>
#         </div>
#         """, unsafe_allow_html=True)

# with center:
#     if st.session_state.active_page == "Discussion (Chatbot)":
#         st.markdown(
#             '<div class="chat-heading"><span>💬</span><div><strong>Votre assistant agricole</strong>'
#             '<small>Posez votre question à Dieng Ibrahima, votre assistant intelligent.</small></div></div>',
#             unsafe_allow_html=True
#         )

#         submitted = False
#         typed_prompt = ""

#         with st.container(key="chat_shell"):
#             with st.container(height=410, key="chat_messages"):
#                 if not st.session_state.messages:
#                     st.markdown(f"""
#                     <div class="chat-line">
#                       <div class="avatar">🤖</div>
#                       <div class="bubble bot">
#                         <div class="bot-name">AgriChat Sénégal AI</div>
#                         {html.escape(lang['welcome'])}
#                       </div>
#                     </div>
#                     """, unsafe_allow_html=True)

#                 for message in st.session_state.messages:
#                     if message["role"] == "user":
#                         st.markdown(f"""
#                         <div class="chat-line user">
#                           <div class="bubble user">
#                             {html.escape(message['content'])}
#                             <div class="timestamp">{message.get('time','')}</div>
#                           </div>
#                         </div>
#                         """, unsafe_allow_html=True)
#                     else:
#                         st.markdown(f"""
#                         <div class="chat-line">
#                           <div class="avatar">🤖</div>
#                           <div class="bubble bot">
#                             <div class="bot-name">AgriChat Sénégal AI</div>
#                             {html.escape(message['content']).replace(chr(10), '<br>')}
#                             <div class="timestamp">{message.get('time','')}</div>
#                           </div>
#                         </div>
#                         """, unsafe_allow_html=True)

#                 pending_count = sum(1 for m in st.session_state.messages if m["role"] == "user")
#                 processed_count = st.session_state.get("processed_user_count", 0)
#                 if pending_count > processed_count:
#                     st.markdown("""
#                     <div class="chat-line">
#                       <div class="avatar">🤖</div>
#                       <div>
#                         <div class="bot-name">Ndiaga écrit</div>
#                         <div class="typing-bubble" aria-label="Dieng Ibrahima est en train d’écrire"><i></i><i></i><i></i></div>
#                       </div>
#                     </div>
#                     """, unsafe_allow_html=True)

#             st.markdown('<div class="quick-title">Exemples de questions :</div>', unsafe_allow_html=True)
#             quick_cols = st.columns(5)
#             for i, quick_prompt in enumerate(lang["quick"]):
#                 with quick_cols[i]:
#                     if st.button(
#                         quick_prompt,
#                         key=f"quick_{st.session_state.language}_{i}",
#                         use_container_width=True
#                     ):
#                         st.session_state.pending_prompt = quick_prompt
#                         st.rerun()

#             with st.form("chat_composer", clear_on_submit=True, border=False):
#                 input_col, send_col = st.columns([8, 1])
#                 with input_col:
#                     typed_prompt = st.text_input(
#                         "Votre message",
#                         placeholder=lang["placeholder"],
#                         label_visibility="collapsed",
#                         key="chat_message_input"
#                     )
#                 with send_col:
#                     submitted = st.form_submit_button("➤", use_container_width=True)

#         # Traitement des questions saisies ou choisies parmi les suggestions.
#         prompt = None
#         if st.session_state.pending_prompt:
#             prompt = st.session_state.pending_prompt.strip()
#             st.session_state.pending_prompt = None
#         elif submitted and typed_prompt and typed_prompt.strip():
#             prompt = typed_prompt.strip()

#         if prompt:
#             st.session_state.messages.append({
#                 "role": "user",
#                 "content": prompt,
#                 "time": datetime.now(ZoneInfo("Africa/Dakar")).strftime("%H:%M")
#             })
#             st.rerun()

#         user_count = sum(1 for m in st.session_state.messages if m["role"] == "user")
#         if user_count > st.session_state.processed_user_count:
#             question = next(
#                 m["content"] for m in reversed(st.session_state.messages)
#                 if m["role"] == "user"
#             )

#             if not ONLINE:
#                 answer = (
#                     "Je ne suis pas encore connecté à mon moteur IA. "
#                     "Ouvrez le « Diagnostic des connexions » en bas de page "
#                     "pour voir l'erreur exacte."
#                 )
#             else:
#                 try:
#                     instruction = lang["instruction"]
#                     user_message = (
#                         f"[LANGUE DE RÉPONSE : {st.session_state.language}. "
#                         f"{instruction}]\n\n{question}"
#                     )

#                     result = services["agent"].invoke(
#                         {"messages": [{"role": "user", "content": user_message}]},
#                         config={
#                             "configurable": {
#                                 "thread_id": st.session_state.thread_id
#                             }
#                         }
#                     )

#                     answer = ""
#                     result_messages = result.get("messages", [])

#                     for msg in reversed(result_messages):
#                         if getattr(msg, "type", "") == "ai":
#                             content = getattr(msg, "content", "")

#                             if isinstance(content, str) and content.strip():
#                                 answer = content.strip()
#                                 break

#                             elif isinstance(content, list):
#                                 text_parts = [
#                                     part.get("text", "")
#                                     for part in content
#                                     if isinstance(part, dict)
#                                     and part.get("type") == "text"
#                                 ]
#                                 answer = "\n".join(
#                                     part for part in text_parts if part.strip()
#                                 ).strip()
#                                 if answer:
#                                     break

#                     if not answer:
#                         answer = "Je n'ai pas réussi à produire une réponse. Réessayez."

#                 except Exception as exc:
#                     answer = (
#                         f"Une erreur est survenue pendant la génération : "
#                         f"{type(exc).__name__}: {exc}"
#                     )

#             st.session_state.messages.append({
#                 "role": "assistant",
#                 "content": answer,
#                 "time": datetime.now(ZoneInfo("Africa/Dakar")).strftime("%H:%M")
#             })
#             st.session_state.processed_user_count = user_count
#             st.rerun()

#         if st.session_state.messages and st.button("🗑️ Effacer la conversation", key="clear_chat"):
#             st.session_state.messages = []
#             st.session_state.thread_id = str(uuid.uuid4())
#             st.session_state.processed_user_count = 0
#             st.rerun()

#     elif st.session_state.active_page == "Conseils agricoles":
#         st.markdown("## 🌱 Conseils agricoles")
#         st.write("Posez une question sur les cultures, les sols, les semences, la fertilisation, l'irrigation ou les ravageurs.")
#         q = st.text_area("Votre question", placeholder="Ex. : Comment préparer le sol pour la culture de l'arachide ?")
#         if st.button("Demander à Dieng Ibrahima", type="primary") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "Élevage":
#         st.markdown("## 🐄 Élevage et santé animale")
#         q = st.text_area("Décrivez votre question sur l'élevage")
#         if st.button("Interroger Dieng Ibrahima", type="primary") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "Maladies des cultures":
#         st.markdown("## 🍃 Maladies et ravageurs")
#         q = st.text_area("Décrivez les symptômes observés, la culture et votre commune")
#         if st.button("Demander une orientation", type="primary") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "Météo & Alerte":
#         st.markdown("## 🌤️ Météo agricole et alertes")
#         st.info("Aucune API météo temps réel n'est connectée dans cette version. Les réponses documentaires ne remplacent pas une prévision actualisée.")
#         q = st.text_input("Votre commune et votre question météo")
#         if st.button("Demander à Ndiaga") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "Calendrier agricole":
#         st.markdown("## 🗓️ Calendrier agricole")
#         q = st.text_area("Culture, région et période concernées")
#         if st.button("Consulter le calendrier") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "Prix des marchés":
#         st.markdown("## 📊 Prix des marchés")
#         st.info("Les prix ne sont pas affichés comme données en temps réel sans source de marché actualisée.")
#         q = st.text_input("Produit et marché concernés")
#         if st.button("Demander à Dieng Ibrahima") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "Documents & Guides":
#         st.markdown("## 📄 Documents et guides")
#         st.write("Interrogez les documents agricoles indexés dans la base Qdrant.")
#         q = st.text_input("Que souhaitez-vous retrouver dans les guides ?")
#         if st.button("Rechercher dans les documents") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "À propos":
#         st.markdown("## ℹ️ À propos d'AgriChat Sénégal AI")
#         st.write("Prototype d'assistant conversationnel agricole multilingue développé avec Streamlit, BGE-M3, Qdrant, LangGraph et un modèle de langage via API compatible OpenAI.")
#         st.warning("Ce prototype n'est pas présenté comme un service officiellement agréé par le Ministère. Les recommandations doivent être vérifiées par les services techniques compétents.")

# with right:
#     st.markdown('<div class="right-stack">', unsafe_allow_html=True)
#     st.markdown('<div class="right-card">', unsafe_allow_html=True)
#     st.markdown('<div class="lang-title">🌐 Langue / Language</div>', unsafe_allow_html=True)

#     language_buttons = [
#         ("Français", "🇫🇷 Français"),
#         ("Wolof", "🇸🇳 Wolof"),
#         ("English", "🇬🇧 English"),
#     ]
#     with st.container(key="language_switch"):
#         language_cols = st.columns(3, gap="small")
#         for col, (language_code, button_label) in zip(language_cols, language_buttons):
#             with col:
#                 if st.button(
#                     button_label,
#                     key=f"language_{language_code.lower()}",
#                     use_container_width=True,
#                     type="primary" if st.session_state.language == language_code else "secondary",
#                 ):
#                     if st.session_state.language != language_code:
#                         st.session_state.language = language_code
#                         st.rerun()

#     st.markdown('</div>', unsafe_allow_html=True)

#     st.markdown("""
#     <div class="weather">
#       <div class="weather-title">📍 Thiès, Sénégal</div>
#       <div class="weather-flex">
#         <div><div style="font-size:26px">🌤️ <span class="temp">28°C</span></div><small>Exemple illustratif</small></div>
#         <div class="weather-details">💧 Humidité : —<br>💨 Vent : —<br>🌧️ Pluie : —</div>
#       </div>
#     </div>
#     <div class="right-card">
#       <div class="card-title">🌿 Services clés</div>
#       <div class="services">
#         <div class="service"><b>🌱</b>Conseils<br>cultures</div>
#         <div class="service"><b>🐄</b>Élevage<br>& santé animale</div>
#         <div class="service"><b>🔎</b>Maladies<br>des cultures</div>
#         <div class="service"><b>🌤️</b>Météo<br>agricole</div>
#         <div class="service"><b>🗓️</b>Calendrier<br>agricole</div>
#         <div class="service"><b>🤝</b>Programmes<br>agricoles</div>
#       </div>
#     </div>
#     <div class="farmer">
#       <strong>Un accompagnement numérique au service des agriculteurs sénégalais 🌱</strong>
#       <small>Des informations accessibles en français, wolof et anglais.</small>
#     </div>
#     <div class="footer-note">Prototype de démonstration • Données météo non connectées</div>
#     """, unsafe_allow_html=True)
#     st.markdown('</div>', unsafe_allow_html=True)

# # --------------------------- DIAGNOSTIC ---------------------------
# with st.expander("🔧 Diagnostic des connexions"):
#     st.write("Configuration (clés présentes) :", "✅" if services["ollama_ok"] else "❌")
#     st.write("LLM de chat :", "✅" if services["gemma_ok"] else "❌")
#     st.write("BGE-M3 (embeddings) :", "✅" if services["bge_ok"] else "❌")
#     st.write("Qdrant :", "✅" if services["qdrant_ok"] else "❌")
#     st.write("Agent LangGraph :", "✅" if services["agent_ok"] else "❌")
#     st.write("Secrets lus par l'application (noms seulement) :")
#     for _name in SECRET_NAMES:
#         st.write(f"- {_name} :", "✅ présent" if os.getenv(_name) else "❌ absent")
#     if SECRETS_ERROR:
#         st.error(f"Lecture des Secrets impossible : {SECRETS_ERROR}")
#     st.write("Modèle de chat :", MODEL_CHAT)
#     st.write("Collection :", COLLECTION)
#     st.write("Vecteurs :", services["points"])
#     if services["errors"]:
#         for error in services["errors"]:
#             st.error(error)
#     if st.button("Réinitialiser les connexions"):
#         st.cache_resource.clear()
#         st.rerun()

# st.markdown("""
# <div style="text-align:center;color:#607a64;font-size:10px;margin-top:14px">
# AgriChat Sénégal AI • Prototype de démonstration • Les conseils techniques doivent être vérifiés auprès des services compétents.
# </div>
# """, unsafe_allow_html=True)
# # fIN
# # debut
# Demi finale
# import os
# import json
# import uuid
# import html
# import base64
# from pathlib import Path
# from datetime import datetime
# from zoneinfo import ZoneInfo

# import requests
# import streamlit as st
# from langchain_core.embeddings import Embeddings

# # --------------------------- STREAMLIT CLOUD SECRETS ---------------------------
# SECRETS_ERROR = None
# SECRET_NAMES = [
#     "QDRANT_URL",
#     "QDRANT_API_KEY",
#     "QDRANT_COLLECTION",
#     "EMBED_API_KEY",
#     "EMBED_BASE_URL",
#     "EMBED_MODEL",
#     "LLM_API_KEY",
#     "LLM_BASE_URL",
#     "LLM_MODEL",
#     "RAG_TOP_K",
# ]
# for secret_name in SECRET_NAMES:
#     try:
#         if secret_name in st.secrets:
#             os.environ[secret_name] = (
#                 str(st.secrets[secret_name]).strip().strip('"').strip("'")
#             )
#     except Exception as exc:
#         # Secrets absents ou TOML invalide : on garde l'erreur pour le diagnostic.
#         SECRETS_ERROR = f"{type(exc).__name__}: {exc}"


# st.set_page_config(
#     page_title="AgriChat Sénégal AI",
#     page_icon="🌱",
#     layout="wide",
#     initial_sidebar_state="collapsed",
# )

# # --------------------------- CONFIGURATION UNIQUE ---------------------------

# EMBED_API_KEY = os.getenv("EMBED_API_KEY", "").strip()
# EMBED_BASE_URL = os.getenv("EMBED_BASE_URL", "https://api.siliconflow.com/v1").rstrip("/")
# EMBED_MODEL = os.getenv("EMBED_MODEL", "BAAI/bge-m3")
# LLM_API_KEY = os.getenv("LLM_API_KEY", "").strip()
# LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1").rstrip("/")
# MODEL_CHAT = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")

# QDRANT_URL = os.getenv("QDRANT_URL", "").strip()
# QDRANT_API_KEY = os.getenv("QDRANT_API_KEY", "").strip()
# COLLECTION = os.getenv("QDRANT_COLLECTION", "Agrichat")
# RAG_TOP_K = int(os.getenv("RAG_TOP_K", "4"))
# TOP_K = RAG_TOP_K

# APP_DIR = os.path.dirname(os.path.abspath(__file__))
# PROFILE_IMAGE = Path(APP_DIR) / "profile_dieng.webp"
# ROBOT_DATA_URI = "UklGRkgGAABXRUJQVlA4WAoAAAAgAAAAUwAAVAAASUNDUMgBAAAAAAHIAAAAAAQwAABtbnRyUkdCIFhZWiAH4AABAAEAAAAAAABhY3NwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAA9tYAAQAAAADTLQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAlkZXNjAAAA8AAAACRyWFlaAAABFAAAABRnWFlaAAABKAAAABRiWFlaAAABPAAAABR3dHB0AAABUAAAABRyVFJDAAABZAAAAChnVFJDAAABZAAAAChiVFJDAAABZAAAAChjcHJ0AAABjAAAADxtbHVjAAAAAAAAAAEAAAAMZW5VUwAAAAgAAAAcAHMAUgBHAEJYWVogAAAAAAAAb6IAADj1AAADkFhZWiAAAAAAAABimQAAt4UAABjaWFlaIAAAAAAAACSgAAAPhAAAts9YWVogAAAAAAAA9tYAAQAAAADTLXBhcmEAAAAAAAQAAAACZmYAAPKnAAANWQAAE9AAAApbAAAAAAAAAABtbHVjAAAAAAAAAAEAAAAMZW5VUwAAACAAAAAcAEcAbwBvAGcAbABlACAASQBuAGMALgAgADIAMAAxADZWUDggWgQAAFAWAJ0BKlQAVQA+bTaUR6QjIiEleAswgA2JYwDQdY+7c0F3qRPQA8tr2UP3Bm1P4XLL/eD9lXz5jq3szRfJz9LkQ/9A52UlNfIUfBfSNY9g4XEc+9IPkVFR+sOsgf31FJNRrNQutJp/kTjuW52Z7UBCKHtMoHc/PrjczNPScAPVFhH1Vb186+sVzJSBQXdSekNQideUHuOc63n1e4GM7KU2c3fll0n3phHUqCZKtU+AZSF28KKFHyE0fwAA/v4DQTUGgZLcdxS02yWH9OwJVcfPCTXB1U/TyJKaffWV79+xWVa7Nzjebdzv5Joekj3t7FrGjLt8PnvonxtU4vFsaZrhmA/t+bC1ynJeV11Gr/nVyFpSsj7ylXyILqQFsX+UOufUAy46COQRNpq4Ii1+BGIfJthXOEqiWgAXgv+X/8t6Y1ofwWNgKLEAj3wY/qXPHv7t09zHNlmOXjdx+HX+rOS07vmOo+fmjDODdfpN+xZvorvcfEn/lKjbC6AN/VPuKld/H+tm1R0nkLH6Xvq6DIPv9u3TvVexLQXK+5/PyhR6DeTll6GxM1D6oBIJPRRn9jnz//9UuZ4eeMkhUqvFmYMws6Pb1iAqgUo/Yw2KvbOO1mO1Qs4agKKMWlhFQhfajZU7XUOz7P+xt/zn9XbbbKPPd+Mnc8R08R3PFlL8NbTG7yfR/c8TY2Nm5+HL+p5zFR/TPlNih6Sc0lVrGjzcJt3qUn2MCcT1cG6o+1jvVeUYxLVLAlj7HCKg/t9CAOTerfSopQ+cyh/H87xEQmUf69er/p/PFrM8M3uCUcdERT/1GQwknih8eoDUsC1xkLe9FQ07yCcw6wHsRCK1YjLplsW2fX8ImRlBjnGkJ7luPH42piEi8z27Ey4bJha3Al2uSK6OT87QVTJuV9dQvLYD4y0JX5xi0Oeef2GKK8M11X9EpwpMsV9xO/byxPhrzSjT0pnOzhVzoFPcyMZtoWWGQJw6AG4UDyySR1po77Dv67cPjjqXjqZ1+l7LvmJ2LHnYgUDLd5Kc84qSrmg+ddADFeHUE63Q9sLcGpG/zqHhcUNjein6OboKEy69TPEMMfJgffeBLNkoDYMfupUwWJI36zRgYw3LLMtpXdcGrHdmeYwJh/+rtzYaLlv5ESTjXP3C5uQ3RwX1yhaE64kv8hgbw/NZVJ2cEIRqhqlAnXXcnEaJhAhHyZOy9dUvzcGz9BuXkIcU9DvzWvwRYfvXPHyb0m4/K8O8hK5RZ3mMFSjqkqxUviFGX48wtl+/NOBId2Ms/z9fjMs7f7xgS+d9WdEPAntcg5nSd+RG/5KxmXqmUGOFryoePNjEwAJUZpjK5AXfkt0dL0d+V/8wv9NcJY4o2zlrdL00mKiIAcefy7GOlvgpO3m8ntSYSobSpduekM75ZpL0XXxME4pjYUTWcQdXHoctWAFyMhZQBW3cFByib7KfrtpfuQ3qwRGoY6wWgd+7W9T38MJTIAAAAAA="
# PROFILE_DATA_URI = ""
# if PROFILE_IMAGE.exists():
#     _profile_mime = "image/webp"
#     PROFILE_DATA_URI = f"data:{_profile_mime};base64," + base64.b64encode(PROFILE_IMAGE.read_bytes()).decode("ascii")

# # Photographies réalistes d'illustration utilisées dans les cartes de services.
# SERVICE_CARD_IMAGES = [
#     Path(APP_DIR) / "assets" / "service_cards" / "conseils_cultures.webp",
#     Path(APP_DIR) / "assets" / "service_cards" / "elevage.webp",
#     Path(APP_DIR) / "assets" / "service_cards" / "maladies_cultures.webp",
#     Path(APP_DIR) / "assets" / "service_cards" / "meteo_agricole.webp",
#     Path(APP_DIR) / "assets" / "service_cards" / "programmes_subventions.webp",
# ]
# REQUESTS_FILE = os.path.join(APP_DIR, "demandes_conseillers_agricoles.jsonl")

# LANGS = {
#     "Français": {
#         "flag": "🇫🇷", "placeholder": "Écrivez votre question ici...",
#         "intro": "Posez vos questions sur les cultures, l’élevage, les intrants, les maladies et les programmes agricoles.",
#         "welcome": "Bonjour ! Je suis AgriChat Sénégal AI 🌱. Votre assistant agricole intelligent. Comment puis-je vous aider aujourd’hui ?",
#         "quick": ["Conseil culture", "Santé animale", "Maladies des cultures", "Calendrier agricole", "Aides & subventions"],
#         "instruction": "Réponds en français clair, simple et professionnel."
#     },
#     "Wolof": {
#         "flag": "🇸🇳", "placeholder": "Bindal sa laaj fii...",
#         "intro": "Laaj ci mbay, bey, mala, garab yi ak ndimbal yi ci wàllu agirikiltir.",
#         "welcome": "Asalaam maalekum ! Man AgriChat Sénégal AI laa. Maa ngi fi ngir dimbali leen ci mbay mi. Lan nga bëgg xam tey ?",
#         "quick": ["Ndimbal ci mbay", "Wér-gu-yaramu mala", "Jàngoro yi", "Jamono ji", "Ndimbal yi"],
#         "instruction": "Tontu ci wolof bu leer te yomb. Si tu ne peux pas garantir une réponse fiable en wolof, précise-le et réponds en français."
#     },
#     "English": {
#         "flag": "🇬🇧", "placeholder": "Type your question here...",
#         "intro": "Ask about crops, livestock, farm inputs, diseases and agricultural support programmes.",
#         "welcome": "Hello! I’m AgriChat Sénégal AI 🌱, your intelligent agricultural assistant. How can I help you today?",
#         "quick": ["Crop advice", "Animal health", "Crop diseases", "Crop calendar", "Grants & support"],
#         "instruction": "Answer in clear, simple and professional English."
#     },
# }

# # --------------------------- STYLE ---------------------------
# CHAT_BG_PATH = Path(__file__).resolve().parent / "fondse.webp"
# CHAT_BG_B64 = base64.b64encode(CHAT_BG_PATH.read_bytes()).decode("ascii") if CHAT_BG_PATH.exists() else ""
# STYLE = r"""
# <style>
# @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');
# :root{--g950:#03351f;--g900:#064526;--g800:#075b31;--g700:#087b3c;--g600:#0c9845;--g500:#27b84e;--pale:#e9f7e7;}
# html,body,[class*="css"]{font-family:Inter,sans-serif}
# .stApp{background:linear-gradient(135deg,#eaf5e7 0%,#f8fcf6 52%,#e2f1dc 100%);color:#14351f}
# .block-container{max-width:1700px;padding: .8rem 1rem 2rem!important}
# .hero-banner{width:100%;margin:0 0 14px;border-radius:24px;overflow:hidden;
#   border:1px solid #cfe6c8;box-shadow:0 12px 30px #124b2924;background:#e9f7e7}
# .hero-banner img{display:block;width:100%;height:auto;max-height:440px;object-fit:cover}
# .hero-fallback{min-height:190px;border-radius:22px;padding:35px;
#   background:linear-gradient(110deg,#064526,#20a64a);color:#fff}
# .hero-fallback-title{font-size:clamp(30px,4vw,58px);font-weight:900}
# .hero-fallback-sub{font-size:18px;font-weight:700;margin-top:12px}
# .chat-heading{display:flex;align-items:center;gap:12px;margin:4px 0 14px;
#   padding:12px 15px;border-radius:15px;background:#e9f7e7;border:1px solid #cfe6c8;color:#064b29}
# .chat-heading>span{font-size:26px}.chat-heading strong{display:block;font-size:17px;font-weight:900}
# .chat-heading small{display:block;font-size:11px;color:#49634e;margin-top:3px}

# #MainMenu,footer,[data-testid="stToolbar"]{visibility:hidden}
# header[data-testid="stHeader"]{background:transparent}
# .top-banner{
#  display:flex;align-items:center;gap:13px;min-height:112px;height:112px;padding:10px 18px;
#  border-radius:18px;color:#fff;position:relative;isolation:isolate;overflow:hidden;
#  background-color:#034326;background-position:center 48%;background-size:cover;
#  box-shadow:0 8px 22px #124b2938;border:1px solid #ffffff30
# }
# .top-banner:before{
#  content:"";position:absolute;inset:0;z-index:-1;
#  background:linear-gradient(90deg,rgba(0,48,27,.98) 0%,rgba(0,65,34,.94) 35%,
#  rgba(0,70,35,.72) 54%,rgba(0,35,19,.10) 100%)
# }
# .header-flag{width:58px;height:42px;object-fit:cover;flex:0 0 auto;border:1px solid #ffffff70;box-shadow:0 2px 8px #001b1066}
# .header-republic{min-width:210px}
# .header-crest{width:62px;height:76px;object-fit:contain;flex:0 0 auto;filter:drop-shadow(0 2px 4px #001b1055)}
# .header-divider{height:64px;border-left:1px solid #ffffff85;flex:0 0 1px}
# .header-ministry{min-width:250px;max-width:390px}
# .top-title{font-size:clamp(12px,1.35vw,19px);font-weight:850;line-height:1.25;text-shadow:0 2px 5px #001b10}
# .top-sub{font-size:10px;opacity:.96;text-shadow:0 2px 4px #001b10}
# .top-deco{margin-left:auto;font-size:28px;white-space:nowrap;filter:drop-shadow(0 2px 4px #00210f)}

# .layout{display:grid;grid-template-columns:270px minmax(450px,1fr) 355px;gap:14px;margin-top:14px}

# /* SIDEBAR : fond appliqué au vrai conteneur Streamlit */
# .st-key-left_sidebar{
#   background:
#     radial-gradient(ellipse at 20% 0%,#0b7540 0%,transparent 42%),
#     linear-gradient(180deg,#003d23 0%,#00502b 58%,#00351f 100%) !important;
#   color:#fff !important;
#   border-radius:20px !important;
#   padding:18px 13px 0 !important;
#   min-height:calc(100vh - 118px);
#   height:100%;
#   overflow:hidden;
#   box-shadow:0 12px 28px #063b2028;
# }
# .st-key-left_sidebar [data-testid="stVerticalBlock"]{gap: .35rem !important}
# .st-key-left_sidebar .brand{display:flex;align-items:center;gap:10px;margin:0 3px 0}
# .st-key-left_sidebar .brand-icon{height:58px;width:58px;flex:0 0 58px;border:2px solid #e5d77b;border-radius:50%;display:grid;place-items:center;font-size:31px;background:#064b2d;box-shadow:0 0 0 4px #ffffff0b}
# .st-key-left_sidebar .brand-name{font-size:23px;font-weight:900;line-height:1.05;letter-spacing:-.7px;color:#fff}
# .st-key-left_sidebar .version{font-size:10px;background:#a6e54e;color:#17451e;border-radius:9px;padding:3px 5px;white-space:nowrap}
# .st-key-left_sidebar .brand-desc{font-size:12px;line-height:1.45;margin:12px 7px 15px;text-align:center;color:#f0f8ee}
# .st-key-left_sidebar [data-testid="stButton"]{margin:0!important}
# .st-key-left_sidebar [data-testid="stButton"]>button{
#   width:100%!important;min-height:42px!important;height:auto!important;
#   padding:8px 10px!important;border:1px solid transparent!important;
#   border-radius:10px!important;background:transparent!important;
#   color:#fff!important;text-align:left!important;justify-content:flex-start!important;
#   font-size:13px!important;font-weight:650!important;box-shadow:none!important;
#   white-space:normal!important;line-height:1.25!important;
# }
# .st-key-left_sidebar [data-testid="stButton"]>button:hover{
#   background:#ffffff18!important;border-color:#ffffff30!important;
#   color:#fff!important;transform:translateX(2px)
# }
# .st-key-left_sidebar [data-testid="stButton"]>button[kind="primary"]{
#   background:linear-gradient(90deg,#43c91d,#19a63c)!important;
#   border-color:#62df36!important;box-shadow:0 4px 13px #001f1255!important;color:#fff!important
# }
# .st-key-left_sidebar .left-foot{margin-top:15px;position:relative;height:205px;min-height:205px;overflow:hidden;border-radius:13px 13px 18px 18px}
# .st-key-left_sidebar .left-foot svg{position:absolute;inset:0;width:100%;height:100%;display:block}
# .st-key-left_sidebar .left-foot-caption{position:absolute;left:8px;right:8px;bottom:9px;text-align:center;color:#fff;font-size:10px;font-weight:700;text-shadow:0 1px 4px #00351f}
# .chat-panel{background:#ffffffd9;border:1px solid #d6e8d1;border-radius:20px;padding:14px 16px;box-shadow:0 7px 22px #1b532714}
# .hero{display:flex;gap:15px;align-items:center;margin:0 0 15px}
# .robot{font-size:66px;filter:drop-shadow(0 5px 5px #86b984)}
# .hero h1{font-size:clamp(26px,2.8vw,40px);font-weight:900;color:#064b29;line-height:1.08;margin:0}
# .hero-pill{display:inline-block;background:linear-gradient(90deg,#0b8c3e,#20b54a);color:white;padding:7px 17px;border-radius:24px;font-size:13px;font-weight:800;margin:8px 0}
# .hero p{font-size:12px;line-height:1.5;margin:0;color:#273d2c}
# .st-key-chat_shell{background:rgba(255,255,255,.76);border:1px solid #d5e8cf;border-radius:22px;padding:12px 13px 12px;box-shadow:0 8px 24px #174c2014;backdrop-filter:blur(8px)}
# /* La bande de discussion reste fixe : seul son contenu défile. */
# .st-key-chat_messages{height:520px;max-height:520px;min-height:520px;overflow-y:auto!important;overflow-x:hidden!important;overscroll-behavior:contain;scrollbar-width:thin;scrollbar-color:#8bc58a transparent;background:#f8fcf9!important;background-image:none!important;border:1px solid #dcebe0;border-radius:18px;padding:18px 20px;margin-bottom:12px;}
# .st-key-chat_messages [data-testid="stVerticalBlock"]{gap:.22rem!important}
# .st-key-chat_messages [data-testid="stElementContainer"],.st-key-chat_messages [data-testid="stMarkdown"]{margin:0!important;padding:0!important}
# .st-key-chat_messages p{margin:0!important}
# .chat-line{display:flex;gap:9px;margin:6px 0;align-items:flex-end;width:100%}
# .chat-line.user{justify-content:flex-end}
# .avatar{height:36px;width:36px;flex:0 0 36px;border-radius:50%;background:#e3f5dc;border:2px solid #b4d9a9;display:grid;place-items:center;font-size:21px;box-shadow:0 2px 7px #174c2020}
# .bubble{max-width:min(84%,680px);padding:10px 13px;border-radius:15px;line-height:1.45;font-size:13px;box-shadow:0 3px 10px #1e542014;white-space:pre-wrap;overflow-wrap:anywhere;backdrop-filter:blur(5px)}
# .bubble.user{background:rgba(205,244,198,.91);border:1px solid rgba(169,224,158,.95);border-radius:15px 15px 4px 15px}
# .bubble.bot{background:rgba(255,255,255,.91);border:1px solid rgba(218,235,213,.95);border-radius:5px 15px 15px 15px}
# .bot-name{font-weight:900;color:#07572c;margin-bottom:4px}
# .timestamp{font-size:10px;color:#728273;text-align:right;margin-top:4px}
# .typing-bubble{display:inline-flex;align-items:center;gap:6px;background:rgba(255,255,255,.94);border:1px solid #dce9d9;border-radius:5px 15px 15px 15px;padding:12px 15px;box-shadow:0 2px 8px #1e54200d;min-width:58px}
# .typing-bubble i{display:block;width:8px;height:8px;border-radius:50%;background:#159b43;animation:bounce 1.05s infinite}
# .typing-bubble i:nth-child(2){animation-delay:.16s}.typing-bubble i:nth-child(3){animation-delay:.32s}
# @keyframes bounce{0%,60%,100%{transform:translateY(0);opacity:.35}30%{transform:translateY(-6px);opacity:1}}
# .quick-title{font-weight:800;color:#064a27;font-size:12px;margin:9px 0 6px}
# .st-key-chat_shell [data-testid="stForm"]{margin-top:4px!important}
# .st-key-chat_shell [data-testid="stFormSubmitButton"] button{min-width:46px!important}
# .st-key-chat_shell div[data-testid="stTextInput"] input{border-radius:24px!important;background:#fff!important;border:1px solid #d5e7cf!important;min-height:43px}
# .st-key-chat_shell [data-testid="stFormSubmitButton"] button{border-radius:22px!important;background:linear-gradient(90deg,#0b8b3c,#22b34a)!important;color:#fff!important;border:0!important;min-height:43px;font-size:18px;font-weight:900}
# .st-key-chat_shell [data-testid="stForm"]{border:0!important;padding:0!important}
# .st-key-chat_shell [data-testid="stHorizontalBlock"]{align-items:center}
# .stButton>button{border-radius:18px!important;border:1px solid #b8dcb0!important;background:#f8fff5!important;color:#15582b!important;font-weight:700!important}
# .stButton>button:hover{border-color:#149441!important;transform:translateY(-1px)}
# div[data-testid="stTextInput"] input{border-radius:24px!important}
# div[data-testid="stChatInput"]{border-radius:25px!important}
# .right-stack{display:flex;flex-direction:column;gap:13px}
# .right-card{background:#ffffffdf;border:1px solid #d6e8d1;border-radius:18px;padding:14px;box-shadow:0 5px 15px #14502312}
# .lang-title{text-align:center;color:#064b28;font-weight:900;margin-bottom:8px}
# .st-key-language_switch [data-testid="stHorizontalBlock"]{gap:7px!important}
# .st-key-language_switch [data-testid="stButton"]{width:100%;min-width:0}
# .st-key-language_switch [data-testid="stButton"]>button{
#   width:100%!important;min-width:0!important;min-height:39px!important;height:auto!important;
#   padding:7px 5px!important;border-radius:22px!important;
#   border:1px solid #d5ded2!important;background:#fff!important;color:#243328!important;
#   font-size:clamp(10px,1vw,13px)!important;font-weight:750!important;
#   white-space:nowrap!important;box-shadow:0 2px 5px #183c2014!important;
# }
# .st-key-language_switch [data-testid="stButton"]>button[kind="primary"]{
#   background:linear-gradient(100deg,#36c51d,#087b32)!important;
#   border:1px solid #36b52a!important;color:#fff!important;
#   box-shadow:0 3px 9px #087b3230!important;
# }
# .st-key-language_switch [data-testid="stButton"]>button:hover{
#   border-color:#159542!important;transform:translateY(-1px)
# }
# @media(max-width:760px){
#  .st-key-language_switch [data-testid="stHorizontalBlock"]{gap:5px!important}
#  .st-key-language_switch [data-testid="stButton"]>button{
#    min-height:36px!important;padding:6px 3px!important;font-size:10px!important;
#  }
# }

# .weather{background:linear-gradient(115deg,#08723c,#064c2c);color:white;border-radius:17px;padding:14px}
# .weather-title{font-weight:800;font-size:13px}.weather-flex{display:flex;justify-content:space-between;align-items:center;margin-top:7px;gap:8px}
# .temp{font-size:33px;font-weight:900}.weather-details{font-size:11px;line-height:1.9}
# .card-title{background:linear-gradient(90deg,#087b36,#29ae40);color:white;padding:9px 11px;border-radius:11px;font-weight:900;margin-bottom:9px}
# .services{display:grid;grid-template-columns:repeat(3,1fr);gap:7px}
# .service{background:#f7fff4;border:1px solid #d3e8ce;border-radius:11px;text-align:center;padding:10px 3px;min-height:76px;font-size:10px;font-weight:800;color:#173d20}
# .service b{display:block;font-size:23px;margin-bottom:3px}
# .farmer{min-height:145px;border-radius:17px;padding:16px;color:white;background:linear-gradient(120deg,#064b2b,#328c3b);display:flex;flex-direction:column;justify-content:center}
# .farmer strong{font-size:18px;line-height:1.35;color:#ffeb5a}.farmer small{font-size:11px;line-height:1.5;margin-top:7px}
# .footer-note{text-align:center;color:#627c66;font-size:10px;margin-top:7px}
# @media(max-width:1150px){.layout{grid-template-columns:220px minmax(0,1fr)}.right-stack{grid-column:1/-1;display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}}
# @media(max-width:760px){
#  .block-container{padding:.35rem .35rem 1rem!important}
#  .top-banner{min-height:62px;padding:8px 9px;gap:7px;border-radius:12px}
#  .top-banner{min-height:78px;height:auto;padding:7px 8px;gap:6px;background-position:center}.header-flag{width:34px;height:25px}.header-republic{min-width:0}.header-crest{width:36px;height:45px}.header-divider{height:38px}.header-ministry{min-width:0;max-width:none;flex:1}.top-title{font-size:9px}.top-sub{font-size:7px}.top-deco{display:none}
#  .st-key-left_sidebar{min-height:0!important;height:auto!important;padding:12px 10px 10px!important;border-radius:14px!important}
#  .st-key-left_sidebar .brand-icon{height:43px;width:43px;flex-basis:43px;font-size:24px}
#  .st-key-left_sidebar .brand-name{font-size:19px}
#  .st-key-left_sidebar .brand-desc{font-size:10px;margin:8px 5px 9px}
#  .st-key-left_sidebar [data-testid="stButton"]>button{min-height:39px!important;font-size:12px!important;padding:7px 9px!important}
#  .st-key-left_sidebar .left-foot{height:135px;min-height:135px;margin-top:10px}
#  .chat-panel{min-height:620px;padding:12px 9px;border-radius:14px}
#  .hero-banner{border-radius:13px;margin-bottom:9px}.chat-heading{padding:9px 10px}
#  .chat-area{padding:8px;min-height:320px;max-height:none}
#  .avatar{height:31px;width:31px;flex-basis:31px;font-size:18px}
#  .bubble{font-size:12px;max-width:92%;padding:9px 10px}
#  .right-stack{display:flex;flex-direction:column}.service{font-size:9px;min-height:68px}
# }

# /* ===== AgriChat UI refresh — interface institutionnelle ===== */
# :root{
#  --agri-forest:#063d27;--agri-deep:#032f20;--agri-green:#07843e;
#  --agri-lime:#39c52a;--agri-mint:#eaf8ef;--agri-line:#d6e9dc;
#  --agri-ink:#173b2b;--agri-muted:#6b8275;
# }
# .stApp{background:radial-gradient(circle at 50% 0%,#f8fff9 0,#edf7ef 48%,#e6f1e8 100%)!important}
# .block-container{max-width:1780px!important;padding:1rem 1.15rem 2rem!important}
# .hero-banner{border-radius:22px!important;box-shadow:0 14px 34px #063d2722!important}
# .hero-banner img{max-height:390px!important;object-fit:cover!important}
# .profile-topbar{
#  display:flex;align-items:center;justify-content:flex-end;gap:11px;
#  margin:0 2px 11px;color:var(--agri-ink);font-size:12px;font-weight:700;
# }
# .profile-status{display:inline-flex;align-items:center;gap:7px;padding:8px 13px;
#  background:#fff;border:1px solid var(--agri-line);border-radius:999px;
#  box-shadow:0 3px 12px #123d2410}
# .profile-status i{width:8px;height:8px;background:#22b34b;border-radius:50%;display:inline-block}
# .profile-top-avatar{width:43px;height:43px;border-radius:50%;object-fit:cover;
#  border:3px solid #fff;box-shadow:0 3px 12px #0a43262c}
# .profile-top-fallback{width:43px;height:43px;border-radius:50%;display:grid;place-items:center;
#  background:#087b3c;color:#fff;font-weight:900;border:3px solid white}
# .layout{grid-template-columns:270px minmax(500px,1fr) 350px!important;gap:16px!important}
# .st-key-left_sidebar{
#  background:linear-gradient(180deg,#06472d 0%,#033c27 55%,#022f20 100%)!important;
#  border:1px solid #ffffff1c!important;border-radius:22px!important;
#  box-shadow:0 14px 30px #063d2724!important;padding:20px 14px 12px!important;
# }
# .st-key-left_sidebar .brand-icon{background:linear-gradient(145deg,#0c7040,#032f20)!important;
#  border-color:#d9e98d!important;box-shadow:0 0 0 5px #ffffff10!important}
# .st-key-left_sidebar .brand-name{letter-spacing:-.8px!important}
# .st-key-left_sidebar [data-testid="stButton"]>button{min-height:46px!important;
#  border-radius:12px!important;font-size:13px!important;transition:all .18s ease!important}
# .st-key-left_sidebar [data-testid="stButton"]>button[kind="primary"]{
#  background:linear-gradient(100deg,#4bd52b,#14a44a)!important;
#  border-color:#78e35c!important;box-shadow:0 5px 15px #001e1240!important}
# .chat-heading{background:linear-gradient(110deg,#f1fbf2,#e4f5e8)!important;
#  border:1px solid #d4e9d8!important;border-radius:17px!important;padding:15px 18px!important;
#  box-shadow:0 4px 14px #16482a0c!important}
# .chat-heading strong{font-size:18px!important}
# .st-key-chat_shell{padding:16px!important;border-radius:24px!important;
#  background:rgba(255,255,255,.88)!important;border:1px solid #d8e9dd!important;
#  box-shadow:0 12px 34px #0a452515!important}
# .st-key-chat_messages{height:520px!important;max-height:520px!important;min-height:520px!important;
#  border-radius:20px!important;padding:20px!important;background:#f9fcfa!important;background-image:none!important;
#  border:1px solid #dfece3!important;box-shadow:inset 0 1px 0 #fff!important}
# .chat-line{gap:12px!important;margin:13px 0!important;align-items:flex-start!important}
# .avatar{width:42px!important;height:42px!important;flex:0 0 42px!important;
#  border:2px solid #c9e7ce!important;background:#effaf0!important}
# .avatar-photo{width:42px;height:42px;flex:0 0 42px;object-fit:cover;object-position:center 25%;
#  border-radius:50%;border:2px solid #fff;box-shadow:0 3px 10px #16482a24}
# .bubble{font-size:14px!important;line-height:1.58!important;padding:15px 18px!important;
#  max-width:min(86%,760px)!important;border-radius:18px!important;box-shadow:0 5px 16px #17482a0d!important}
# .bubble.user{background:linear-gradient(135deg,#dff8df,#c9f0d0)!important;
#  border:1px solid #b9e5c0!important;border-radius:17px 17px 5px 17px!important}
# .bubble.bot{background:#fff!important;border:1px solid #e2ece5!important;
#  border-radius:7px 18px 18px 18px!important;color:#233b2c!important}
# .bot-name{font-size:12px!important;letter-spacing:.1px!important}
# .quick-title{font-size:13px!important;margin:14px 0 9px!important;color:#07532e!important;font-weight:850!important}
# /* Cartes de suggestions dans le fil de discussion */
# .st-key-chat_messages [data-testid="stHorizontalBlock"]{gap:9px!important;align-items:stretch!important}
# .st-key-chat_messages [data-testid="stImage"] img{
#  height:86px!important;width:100%!important;object-fit:cover!important;
#  border-radius:11px!important;display:block!important;
# }
# .st-key-chat_messages [data-testid="stButton"]>button{
#  min-height:46px!important;height:auto!important;padding:8px 6px!important;
#  white-space:normal!important;line-height:1.25!important;text-align:center!important;
#  border-radius:12px!important;background:linear-gradient(180deg,#ffffff,#f1faf2)!important;
#  border:1px solid #d8eadc!important;color:#145b32!important;font-size:11px!important;
#  font-weight:850!important;box-shadow:0 3px 9px #16482a0b!important;
# }
# .st-key-chat_messages [data-testid="stButton"]>button:hover{
#  border-color:#42b765!important;background:#effaf0!important;transform:translateY(-2px)!important;
# }
# .st-key-chat_shell [data-testid="stForm"]{margin-top:9px!important}
# .st-key-chat_shell div[data-testid="stTextInput"] input{
#  min-height:50px!important;border-radius:28px!important;padding-left:18px!important;
#  border:1px solid #d4e5d8!important;box-shadow:inset 0 1px 3px #174c2008!important}
# .st-key-chat_shell [data-testid="stFormSubmitButton"] button{
#  min-height:50px!important;min-width:54px!important;border-radius:50%!important;
#  background:linear-gradient(145deg,#20b34e,#087a37)!important;
#  box-shadow:0 5px 14px #087b3730!important}
# .right-stack{gap:14px!important}
# .right-card{border-radius:20px!important;border:1px solid #dbece0!important;
#  box-shadow:0 8px 22px #10432610!important;padding:15px!important}
# .weather{border-radius:20px!important;background:linear-gradient(120deg,#087b43,#03462d)!important;
#  box-shadow:0 8px 20px #0c48221c!important;padding:18px!important}
# .card-title{border-radius:13px!important;background:linear-gradient(100deg,#087d3b,#24b34d)!important;
#  padding:11px 13px!important}
# .service{border-radius:14px!important;min-height:88px!important;padding:12px 5px!important;
#  background:linear-gradient(180deg,#fbfff9,#eff9ee)!important;transition:transform .18s ease,box-shadow .18s ease}
# .service:hover{transform:translateY(-2px);box-shadow:0 6px 14px #174c2015}
# .farmer{border-radius:20px!important;box-shadow:0 8px 20px #10432614!important}
# .footer-note{font-size:10px!important;color:#72877a!important}
# .st-key-language_switch [data-testid="stButton"]>button{min-height:43px!important}
# @media(max-width:1150px){
#  .layout{grid-template-columns:225px minmax(0,1fr)!important}
#  .right-stack{grid-column:1/-1!important;display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important}
# }
# @media(max-width:760px){
#  .block-container{padding:.35rem .35rem 1rem!important}
#  .profile-topbar{margin-bottom:7px}
#  .profile-status{font-size:10px;padding:6px 9px}
#  .profile-top-avatar,.profile-top-fallback{width:36px;height:36px}
#  .layout{grid-template-columns:minmax(0,1fr)!important;gap:10px!important}
#  .st-key-left_sidebar{min-height:0!important;padding:12px 10px!important}
#  .st-key-chat_messages{height:500px!important;min-height:500px!important;max-height:500px!important;padding:12px!important}
#  .st-key-chat_messages [data-testid="stHorizontalBlock"]{flex-wrap:wrap!important;gap:6px!important}
#  .st-key-chat_messages [data-testid="stHorizontalBlock"] [data-testid="column"]{min-width:30%!important;flex:1 1 30%!important}
#  .st-key-chat_messages [data-testid="stImage"] img{height:76px!important}
#  .st-key-chat_messages [data-testid="stButton"]>button{min-height:48px!important;font-size:10px!important;padding:7px 4px!important}
#  .st-key-chat_shell{padding:9px!important}
#  .bubble{font-size:12px!important;max-width:88%!important;padding:10px 11px!important}
#  .avatar-photo,.avatar{width:33px!important;height:33px!important;flex-basis:33px!important}
#  .right-stack{display:flex!important;flex-direction:column!important}
#  .service{min-height:72px!important}
# }
# @media(min-width:761px) and (max-width:1150px){
#  .st-key-chat_messages{height:500px!important;min-height:500px!important;max-height:500px!important}
# }


# /* ===== Accueil chatbot : présentation compacte inspirée de la référence ===== */
# .welcome-row{
#   display:flex!important;align-items:flex-start!important;gap:13px!important;
#   width:100%!important;margin:2px 0 17px!important;
# }
# .welcome-avatar{
#   width:78px!important;height:78px!important;flex:0 0 78px!important;
#   display:flex!important;align-items:center!important;justify-content:center!important;
#   border-radius:50%!important;background:transparent!important;
#   border:0!important;box-shadow:none!important;overflow:visible!important;
# }
# .welcome-avatar img{
#   display:block!important;width:78px!important;height:78px!important;
#   max-width:none!important;object-fit:contain!important;border-radius:50%!important;
#   filter:drop-shadow(0 4px 7px #0c71301c)!important;
# }
# .welcome-content{min-width:0!important;flex:1 1 auto!important}
# .welcome-title{
#   display:flex!important;align-items:center!important;gap:8px!important;
#   color:#17251c!important;font-size:15px!important;font-weight:850!important;
#   line-height:1.25!important;margin:0 0 7px 1px!important;
# }
# .welcome-verified{
#   width:17px!important;height:17px!important;flex:0 0 17px!important;
#   display:inline-flex!important;align-items:center!important;justify-content:center!important;
#   border-radius:50%!important;background:#16a34a!important;color:#fff!important;
#   font-size:11px!important;font-weight:900!important;
# }
# .welcome-bubble{
#   display:block!important;width:fit-content!important;max-width:100%!important;
#   padding:10px 15px!important;border-radius:5px 17px 17px 17px!important;
#   background:linear-gradient(120deg,#f0f4f3,#e8eeee)!important;
#   border:1px solid #dce7e3!important;color:#17251e!important;
#   font-size:14px!important;line-height:1.42!important;font-weight:500!important;
#   box-shadow:0 4px 12px #163e2710!important;overflow-wrap:anywhere!important;
# }
# @media(max-width:760px){
#   .welcome-row{gap:9px!important;margin:1px 0 14px!important}
#   .welcome-avatar{width:64px!important;height:64px!important;flex-basis:64px!important}.welcome-avatar img{width:64px!important;height:64px!important}
#   .welcome-title{font-size:13px!important;margin-bottom:6px!important}
#   .welcome-bubble{font-size:12px!important;padding:9px 11px!important;line-height:1.4!important}
# }


# /* ===== Météo nationale en temps réel : carte compacte ===== */
# .weather-live-card{
#   background:linear-gradient(125deg,#087b43 0%,#03462d 100%)!important;
#   color:#fff!important;border-radius:20px!important;padding:15px!important;
#   box-shadow:0 8px 22px #03462d24!important;border:1px solid #ffffff24!important;
# }
# .weather-live-head{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:9px}
# .weather-live-title{font-size:14px;font-weight:900;line-height:1.25}
# .weather-live-status{font-size:9px;color:#d9f7df;background:#ffffff18;border:1px solid #ffffff30;border-radius:20px;padding:4px 7px;white-space:nowrap}
# .weather-live-main{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:7px 0 10px}
# .weather-live-temp{font-size:37px;font-weight:900;line-height:1}
# .weather-live-desc{font-size:11px;color:#e7f6e9;margin-top:5px}
# .weather-live-icon{font-size:35px;line-height:1}
# .weather-live-stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}
# .weather-live-stat{background:#ffffff16;border:1px solid #ffffff20;border-radius:10px;padding:7px 5px;text-align:center;min-width:0}
# .weather-live-stat b{display:block;font-size:12px;font-weight:850}
# .weather-live-stat span{display:block;font-size:9px;color:#d9f2df;margin-top:2px}
# .weather-live-updated{font-size:9px;color:#cce8d3;margin-top:9px}
# .weather-forecast-row{display:flex;align-items:center;justify-content:space-between;gap:5px;padding:7px 1px;border-bottom:1px solid #ffffff25;font-size:10px;color:#fff}
# .weather-forecast-row:last-child{border-bottom:0}
# .weather-forecast-day{width:62px;font-weight:750}
# .weather-forecast-icon{width:24px;text-align:center;font-size:16px}
# .weather-forecast-rain{flex:1;text-align:center;color:#d8f2e1}
# .weather-forecast-temp{width:80px;text-align:right;font-weight:800}
# .weather-hourly-line{font-size:10px;line-height:1.8;color:#e8f6ec;padding:2px 0}
# div[data-testid="stSelectbox"] label{font-size:10px!important;color:#e9f7ed!important;font-weight:750!important}
# .weather-live-card + div{margin-top:0!important}
# @media(max-width:760px){
#  .weather-live-card{padding:13px!important;border-radius:16px!important}
#  .weather-live-temp{font-size:33px}
#  .weather-live-stat{padding:6px 3px}
# }

# </style>
# """
# st.markdown(STYLE.replace("__CHAT_BG__", CHAT_BG_B64), unsafe_allow_html=True)

# # --------------------------- MENU HAMBURGER RESPONSIVE ---------------------------
# st.markdown(r"""
# <style>
# /* Le bouton hamburger est réservé aux écrans tactiles et aux petites fenêtres. */
# .st-key-mobile_menu_toggle{display:none!important;margin:0 0 10px 0!important;width:max-content!important}
# .st-key-mobile_menu_toggle [data-testid="stButton"]{width:auto!important}
# .st-key-mobile_menu_toggle button{
#   width:48px!important;min-width:48px!important;height:44px!important;min-height:44px!important;
#   padding:0!important;border:0!important;border-radius:12px!important;
#   background:linear-gradient(145deg,#159447,#05652f)!important;color:#fff!important;
#   font-size:25px!important;font-weight:800!important;line-height:1!important;
#   box-shadow:0 5px 14px #064b2938!important;
# }
# .st-key-mobile_menu_toggle button:hover{
#   background:linear-gradient(145deg,#20ad52,#08753a)!important;
#   transform:translateY(-1px)!important;
# }
# .st-key-mobile_menu_toggle button:focus{outline:3px solid #a7e6b8!important;outline-offset:2px!important}
# @media(max-width:900px){
#   .st-key-mobile_menu_toggle{display:block!important}
#   .st-key-left_sidebar{width:100%!important;max-width:100%!important;margin-bottom:10px!important}
# }
# </style>
# """, unsafe_allow_html=True)

# # --------------------------- SERVICES / AGENT ---------------------------

# def save_callback_request(name, phone, reason):
#     record = {
#         "date": datetime.now(ZoneInfo("Africa/Dakar")).isoformat(),
#         "name": name, "phone": phone, "reason": reason
#     }
#     with open(REQUESTS_FILE, "a", encoding="utf-8") as f:
#         f.write(json.dumps(record, ensure_ascii=False) + "\n")


# class BgeM3Embeddings(Embeddings):
#     """BGE-M3 (1024 dimensions) via une API d'embeddings compatible OpenAI."""

#     def _embed(self, inputs):
#         if isinstance(inputs, str):
#             inputs = [inputs]

#         # Mode Cloudflare Workers AI (endpoint natif /ai/run) ou mode compatible OpenAI.
#         native_cloudflare = EMBED_BASE_URL.endswith("/ai/run")

#         if native_cloudflare:
#             url = f"{EMBED_BASE_URL}/{EMBED_MODEL}"
#             payload = {"text": inputs}
#         else:
#             url = f"{EMBED_BASE_URL}/embeddings"
#             payload = {"model": EMBED_MODEL, "input": inputs}

#         response = requests.post(
#             url,
#             headers={
#                 "Authorization": f"Bearer {EMBED_API_KEY}",
#                 "Content-Type": "application/json",
#             },
#             json=payload,
#             timeout=180,
#         )

#         if response.status_code in (401, 403):
#             raise RuntimeError(
#                 f"EMBED_API_KEY refusée ({response.status_code}). "
#                 f"Détail : {response.text[:200]}"
#             )
#         if response.status_code == 402:
#             raise RuntimeError(
#                 "Crédits insuffisants chez le fournisseur d'embeddings (402)."
#             )
#         if response.status_code == 404:
#             raise RuntimeError(
#                 f"Endpoint ou modèle introuvable (404) : {url}"
#             )

#         response.raise_for_status()
#         body = response.json()

#         if native_cloudflare:
#             vectors = (body.get("result") or {}).get("data")
#             if not isinstance(vectors, list) or not vectors:
#                 raise RuntimeError(f"Réponse Cloudflare invalide : {str(body)[:300]}")
#             return vectors

#         data = body.get("data")
#         if not isinstance(data, list) or not data:
#             raise RuntimeError(f"Réponse d'embedding invalide : {str(body)[:300]}")
#         data = sorted(data, key=lambda item: item.get("index", 0))
#         return [item["embedding"] for item in data]

#     def embed_query(self, text: str):
#         if not isinstance(text, str) or not text.strip():
#             raise ValueError("Le texte à vectoriser est vide.")
#         return self._embed(text)[0]

#     def embed_documents(self, texts):
#         return self._embed(list(texts)) if texts else []


# @st.cache_resource(show_spinner="Connexion à BGE-M3, Qdrant et au modèle de chat...")
# def initialize_agent():
#     """
#     Initialise AgriChat Sénégal AI :
#     BGE-M3 (API embeddings) + Qdrant Cloud + LLM (Groq, API compatible OpenAI) + LangGraph.
#     """
#     state = {
#         "agent": None,
#         "vectorstore": None,
#         "ollama_ok": False,   # = configuration présente
#         "gemma_ok": False,    # = LLM de chat opérationnel
#         "bge_ok": False,
#         "qdrant_ok": False,
#         "agent_ok": False,
#         "points": 0,
#         "errors": []
#     }

#     # 1. Vérifier les paramètres indispensables
#     if not EMBED_API_KEY:
#         state["errors"].append("EMBED_API_KEY est absent des Secrets Streamlit.")
#         return state
#     if not LLM_API_KEY:
#         state["errors"].append("LLM_API_KEY est absent des Secrets Streamlit.")
#         return state
#     if not QDRANT_URL or not QDRANT_API_KEY:
#         state["errors"].append("QDRANT_URL ou QDRANT_API_KEY est absent des Secrets Streamlit.")
#         return state
#     state["ollama_ok"] = True

#     # 2. Imports des composants nécessaires
#     try:
#         from qdrant_client import QdrantClient
#         from langchain_qdrant import QdrantVectorStore
#         from langchain_openai import ChatOpenAI
#         from langchain.tools import tool
#         from langchain.agents import create_agent
#         from langgraph.checkpoint.memory import InMemorySaver
#     except Exception as exc:
#         state["errors"].append(f"Import des bibliothèques : {type(exc).__name__}: {exc}")
#         return state

#     # 3. Initialiser et tester BGE-M3
#     try:
#         embeddings = BgeM3Embeddings()

#         test_vector = embeddings.embed_query(
#             "Agriculture et développement rural au Sénégal"
#         )

#         if not test_vector:
#             raise RuntimeError("BGE-M3 n'a retourné aucun vecteur.")

#         state["bge_ok"] = True

#     except Exception as exc:
#         state["errors"].append(f"BGE-M3 : {type(exc).__name__}: {exc}")
#         return state

#     # 4. Connexion à la collection Qdrant existante
#     try:
#         client = QdrantClient(
#             url=QDRANT_URL,
#             api_key=QDRANT_API_KEY,
#             timeout=60,
#             check_compatibility=False
#         )

#         collection_names = [
#             item.name for item in client.get_collections().collections
#         ]

#         if COLLECTION not in collection_names:
#             raise RuntimeError(
#                 f"Collection '{COLLECTION}' introuvable. "
#                 f"Collections disponibles : {collection_names}"
#             )

#         collection_info = client.get_collection(COLLECTION)
#         state["points"] = collection_info.points_count or 0

#         vectorstore = QdrantVectorStore.from_existing_collection(
#             embedding=embeddings,
#             collection_name=COLLECTION,
#             url=QDRANT_URL,
#             api_key=QDRANT_API_KEY
#         )

#         state["vectorstore"] = vectorstore
#         state["qdrant_ok"] = True

#     except Exception as exc:
#         state["errors"].append(f"Qdrant : {type(exc).__name__}: {exc}")
#         return state

#     # 5. Initialiser le LLM (API compatible OpenAI : Groq par défaut)
#     try:
#         llm = ChatOpenAI(
#             model=MODEL_CHAT,
#             base_url=LLM_BASE_URL,
#             api_key=LLM_API_KEY,
#             temperature=0.2,
#             timeout=120,
#             max_retries=2
#         )

#         test_response = llm.invoke(
#             "Réponds simplement : AgriChat Sénégal est opérationnel."
#         )

#         if not getattr(test_response, "content", None):
#             raise RuntimeError("Le LLM n'a retourné aucune réponse.")

#         state["gemma_ok"] = True

#     except Exception as exc:
#         state["errors"].append(f"LLM : {type(exc).__name__}: {exc}")
#         # Aide : lister les modèles réellement accessibles avec cette clé.
#         try:
#             models_response = requests.get(
#                 f"{LLM_BASE_URL}/models",
#                 headers={"Authorization": f"Bearer {LLM_API_KEY}"},
#                 timeout=30,
#             )
#             models_response.raise_for_status()
#             ids = sorted(
#                 m.get("id", "") for m in models_response.json().get("data", [])
#             )
#             state["errors"].append(
#                 "Modèles accessibles avec votre clé (copiez-en un dans LLM_MODEL) : "
#                 + ", ".join(ids)
#             )
#         except Exception as list_exc:
#             state["errors"].append(
#                 f"Liste des modèles indisponible : {type(list_exc).__name__}: {list_exc}"
#             )
#         return state

#     # 6. Créer l'outil de recherche documentaire et l'agent
#     try:
#         @tool
#         def rechercher_connaissances_agricoles(question: str) -> str:
#             """Recherche des informations agricoles dans la collection documentaire AgriChat Sénégal."""
#             if not question or not question.strip():
#                 return "Veuillez saisir une question agricole."

#             try:
#                 documents = vectorstore.similarity_search(
#                     question.strip(),
#                     k=RAG_TOP_K
#                 )

#                 if not documents:
#                     return "Aucun document pertinent trouvé dans la base documentaire agricole."

#                 passages = []
#                 for index, document in enumerate(documents, start=1):
#                     source = document.metadata.get("source", "Source non précisée")
#                     passages.append(
#                         f"DOCUMENT {index}\n"
#                         f"Source : {source}\n"
#                         f"Contenu : {document.page_content}"
#                     )

#                 return "\n\n".join(passages)

#             except Exception as exc:
#                 return f"Erreur de recherche documentaire : {type(exc).__name__}: {exc}"

#         system_prompt = """
# Tu es AgriChat Sénégal AI, un assistant intelligent spécialisé
# dans l'agriculture et le développement rural au Sénégal.

# Tes missions :
# - Accompagner les agriculteurs sénégalais.
# - Informer sur les cultures, les sols, les semences et la fertilisation.
# - Expliquer les maladies des plantes et les méthodes de prévention.
# - Conseiller sur l'irrigation et les pratiques agricoles durables.
# - Aider les utilisateurs à retrouver les informations agricoles disponibles.

# Règles :
# 1. Utilise l'outil de recherche documentaire pour les questions liées
#    aux informations contenues dans la base agricole.
# 2. Ne prétends pas qu'une information figure dans les documents
#    si elle n'a pas été retrouvée.
# 3. Ne fabrique jamais de statistiques, de prix ou de références.
# 4. Distingue clairement les informations retrouvées des connaissances générales.
# 5. Réponds dans la langue de l'utilisateur : français, wolof ou anglais.
# 6. Utilise un langage simple, pédagogique et professionnel.
# 7. Pour les situations phytosanitaires ou vétérinaires complexes,
#    recommande de consulter un spécialiste compétent.
# """

#         agent = create_agent(
#             model=llm,
#             tools=[rechercher_connaissances_agricoles],
#             system_prompt=system_prompt,
#             checkpointer=InMemorySaver()
#         )

#         state["agent"] = agent
#         state["agent_ok"] = True

#     except Exception as exc:
#         state["errors"].append(f"Agent LangGraph : {type(exc).__name__}: {exc}")
#         return state

#     return state


# # --------------------------- SESSION ---------------------------
# if "language" not in st.session_state:
#     st.session_state.language = "Français"
# if "messages" not in st.session_state:
#     st.session_state.messages = []
# if "thread_id" not in st.session_state:
#     st.session_state.thread_id = str(uuid.uuid4())
# if "active_page" not in st.session_state:
#     st.session_state.active_page = "Discussion (Chatbot)"
# if "pending_prompt" not in st.session_state:
#     st.session_state.pending_prompt = None
# if "processed_user_count" not in st.session_state:
#     st.session_state.processed_user_count = 0
# if "mobile_menu_open" not in st.session_state:
#     st.session_state.mobile_menu_open = False

# services = initialize_agent()
# ONLINE = (
#     services["ollama_ok"] and services["gemma_ok"] and services["bge_ok"]
#     and services["qdrant_ok"] and services["agent_ok"]
# )
# lang = LANGS[st.session_state.language]

# # --------------------------- HERO VISUEL PRINCIPAL ---------------------------
# HERO_IMAGE = Path(__file__).resolve().parent / "agrichat_hero_banner.png"

# if HERO_IMAGE.exists():
#     hero_b64 = base64.b64encode(HERO_IMAGE.read_bytes()).decode("ascii")
#     st.markdown(
#         f"""
#         <div class="hero-banner">
#           <img src="data:image/png;base64,{hero_b64}"
#                alt="AgriChat Sénégal AI — Assistant agricole intelligent">
#         </div>
#         """,
#         unsafe_allow_html=True
#     )
# else:
#     st.markdown(
#         """
#         <div class="hero-fallback">
#           <div class="hero-fallback-title">🌱 AgriChat Sénégal AI</div>
#           <div class="hero-fallback-sub">Assistant Agricole Intelligent • Français | Wolof | English</div>
#         </div>
#         """,
#         unsafe_allow_html=True
#     )

# # --------------------------- IDENTITÉ DU COMPTE ---------------------------
# if PROFILE_DATA_URI:
#     _profile_markup = f'<img class="profile-top-avatar" src="{PROFILE_DATA_URI}" alt="Photo de Dieng Ibrahima">'
# else:
#     _profile_markup = '<div class="profile-top-fallback">DI</div>'

# st.markdown(
#     f"""
#     <div class="profile-topbar">
#       <span class="profile-status"><i></i> Assistant agricole disponible</span>
#       <span class="profile-status">🇸🇳 Sénégal Digital Agriculture</span>
#       {_profile_markup}
#     </div>
#     """,
#     unsafe_allow_html=True
# )

# # --------------------------- NAVIGATION LATÉRALE ---------------------------
# # Sur ordinateur, le menu reste toujours visible. Sur mobile/tablette, il est
# # fermé par défaut et s'ouvre/ se ferme avec le bouton hamburger.
# if st.button("✕" if st.session_state.mobile_menu_open else "☰", key="mobile_menu_toggle", help="Ouvrir ou fermer le menu de navigation"):
#     st.session_state.mobile_menu_open = not st.session_state.mobile_menu_open
#     st.rerun()

# if not st.session_state.mobile_menu_open:
#     st.markdown("""<style>@media(max-width:900px){.st-key-left_sidebar{display:none!important;}}</style>""", unsafe_allow_html=True)

# left, center, right = st.columns([0.82, 2.55, 1.08], gap="small")

# PAGES = [
#     ("Discussion (Chatbot)", "⌂"), ("Conseils agricoles", "🌱"),
#     ("Élevage", "🐄"), ("Maladies des cultures", "🌿"),
#     ("Météo & Alerte", "🌤️"), ("Calendrier agricole", "▦"),
#     ("Prix des marchés", "▥"), ("Documents & Guides", "▤"),
#     ("À propos", "ⓘ")
# ]

# with left:
#     with st.container(key="left_sidebar"):
#         st.markdown("""
#         <div class="brand">
#           <div class="brand-icon">🌱</div>
#           <div><div class="brand-name">AgriChat<br>Sénégal AI <span class="version">v2.0</span></div></div>
#         </div>
#         <div class="brand-desc">
#           Assistant intelligent pour l'agriculture, l'élevage et la souveraineté alimentaire
#         </div>
#         """, unsafe_allow_html=True)

#         for label, icon in PAGES:
#             active = st.session_state.active_page == label
#             if st.button(
#                 f"{icon}   {label}",
#                 key=f"nav_{label}",
#                 use_container_width=True,
#                 type="primary" if active else "secondary"
#             ):
#                 st.session_state.active_page = label
#                 st.session_state.mobile_menu_open = False
#                 st.rerun()

#         st.markdown("""
#         <div class="left-foot" aria-label="Illustration agricole du Sénégal">
#           <svg viewBox="0 0 320 205" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">
#             <defs>
#               <linearGradient id="skyAgri" x1="0" y1="0" x2="0" y2="1">
#                 <stop offset="0" stop-color="#0a6338"/><stop offset=".55" stop-color="#d9a64b"/><stop offset="1" stop-color="#f7d887"/>
#               </linearGradient>
#               <linearGradient id="fieldAgri" x1="0" y1="0" x2="0" y2="1">
#                 <stop offset="0" stop-color="#6fb52d"/><stop offset="1" stop-color="#164d24"/>
#               </linearGradient>
#             </defs>
#             <rect width="320" height="205" fill="url(#skyAgri)"/>
#             <circle cx="246" cy="91" r="25" fill="#ffe49a" opacity=".8"/>
#             <path d="M0 139 Q70 111 135 140 T320 132 V205 H0Z" fill="#477e29"/>
#             <path d="M0 153 Q85 127 160 151 T320 147 V205 H0Z" fill="url(#fieldAgri)"/>
#             <g stroke="#b2d94d" stroke-width="2" opacity=".9">
#               <path d="M8 205l25-45m8 45 22-49m17 49 18-42m25 42 18-49m18 49 18-43m23 43 20-50m19 50 18-42m15 42 17-48"/>
#             </g>
#             <path d="M154 158 Q160 127 155 103 Q149 85 132 75 Q145 79 157 93 Q152 65 160 44 Q166 71 165 91 Q180 70 199 67 Q180 83 168 106 Q167 133 176 158Z" fill="#173d20"/>
#             <g fill="#174b25">
#               <ellipse cx="159" cy="49" rx="49" ry="19"/><ellipse cx="123" cy="61" rx="34" ry="14"/>
#               <ellipse cx="198" cy="59" rx="35" ry="15"/><ellipse cx="145" cy="36" rx="29" ry="13"/><ellipse cx="184" cy="37" rx="32" ry="13"/>
#             </g>
#             <path d="M0 178 Q75 166 145 183 T320 174 V205 H0Z" fill="#0b4c27"/>
#             <path d="M0 184 Q95 169 180 187 T320 181 V205 H0Z" fill="#087a38"/>
#             <path d="M0 192 Q90 178 180 195 T320 189 V205 H0Z" fill="#f3d22d"/>
#             <path d="M0 199 Q90 187 180 202 T320 197 V205 H0Z" fill="#d83b32"/>
#             <path d="M62 183l4 9 10 1-8 6 3 9-9-5-9 5 3-9-8-6 10-1Z" fill="#087a38"/>
#           </svg>
#           <div class="left-foot-caption">Le numérique au service de l’agriculture sénégalaise 🇸🇳</div>
#         </div>
#         """, unsafe_allow_html=True)

# with center:
#     if st.session_state.active_page == "Discussion (Chatbot)":
#         submitted = False
#         typed_prompt = ""

#         with st.container(key="chat_shell"):
#             with st.container(height=520, key="chat_messages"):
#                 if not st.session_state.messages:
#                     st.markdown(f"""
#                     <div class="welcome-row">
#                       <div class="welcome-avatar" aria-label="Assistant robot"><img src="data:image/webp;base64,{ROBOT_DATA_URI}" alt="Robot AgriChat Sénégal AI"></div>
#                       <div class="welcome-content">
#                         <div class="welcome-title">
#                           AgriChat Sénégal AI
#                           <span class="welcome-verified" aria-label="Assistant actif">✓</span>
#                         </div>
#                         <div class="welcome-bubble">{html.escape(lang['welcome'])}</div>
#                       </div>
#                     </div>
#                     """, unsafe_allow_html=True)

#                     st.markdown('<div class="quick-title">Explorez les services AgriChat :</div>', unsafe_allow_html=True)
#                     quick_cols = st.columns(5, gap="small")
#                     for i, quick_prompt in enumerate(lang["quick"]):
#                         with quick_cols[i]:
#                             with st.container(border=True):
#                                 card_image = SERVICE_CARD_IMAGES[i]
#                                 if card_image.exists():
#                                     st.image(str(card_image), use_container_width=True)
#                                 else:
#                                     st.markdown("<div class='service-image-fallback'>🌱</div>", unsafe_allow_html=True)
#                                 if st.button(
#                                     quick_prompt,
#                                     key=f"quick_{st.session_state.language}_{i}",
#                                     use_container_width=True
#                                 ):
#                                     st.session_state.pending_prompt = quick_prompt
#                                     st.rerun()

#                 for message in st.session_state.messages:
#                     if message["role"] == "user":
#                         st.markdown(f"""
#                         <div class="chat-line user">
#                           <div class="bubble user">
#                             {html.escape(message['content'])}
#                             <div class="timestamp">{message.get('time','')}</div>
#                           </div>
#                           {f'<img class="avatar-photo" src="{PROFILE_DATA_URI}" alt="Dieng Ibrahima">' if PROFILE_DATA_URI else '<div class="profile-top-fallback">DI</div>'}
#                         </div>
#                         """, unsafe_allow_html=True)
#                     else:
#                         st.markdown(f"""
#                         <div class="chat-line">
#                           <div class="avatar">🤖</div>
#                           <div class="bubble bot">
#                             <div class="bot-name">AgriChat Sénégal AI</div>
#                             {html.escape(message['content']).replace(chr(10), '<br>')}
#                             <div class="timestamp">{message.get('time','')}</div>
#                           </div>
#                         </div>
#                         """, unsafe_allow_html=True)

#                 pending_count = sum(1 for m in st.session_state.messages if m["role"] == "user")
#                 processed_count = st.session_state.get("processed_user_count", 0)
#                 if pending_count > processed_count:
#                     st.markdown("""
#                     <div class="chat-line">
#                       <div class="avatar">🤖</div>
#                       <div>
#                         <div class="bot-name">Ndiaga écrit</div>
#                         <div class="typing-bubble" aria-label="Dieng Ibrahima est en train d’écrire"><i></i><i></i><i></i></div>
#                       </div>
#                     </div>
#                     """, unsafe_allow_html=True)

#             with st.form("chat_composer", clear_on_submit=True, border=False):
#                 input_col, send_col = st.columns([8, 1])
#                 with input_col:
#                     typed_prompt = st.text_input(
#                         "Votre message",
#                         placeholder=lang["placeholder"],
#                         label_visibility="collapsed",
#                         key="chat_message_input"
#                     )
#                 with send_col:
#                     submitted = st.form_submit_button("➤", use_container_width=True)

#         # Traitement des questions saisies ou choisies parmi les suggestions.
#         prompt = None
#         if st.session_state.pending_prompt:
#             prompt = st.session_state.pending_prompt.strip()
#             st.session_state.pending_prompt = None
#         elif submitted and typed_prompt and typed_prompt.strip():
#             prompt = typed_prompt.strip()

#         if prompt:
#             st.session_state.messages.append({
#                 "role": "user",
#                 "content": prompt,
#                 "time": datetime.now(ZoneInfo("Africa/Dakar")).strftime("%H:%M")
#             })
#             st.rerun()

#         user_count = sum(1 for m in st.session_state.messages if m["role"] == "user")
#         if user_count > st.session_state.processed_user_count:
#             question = next(
#                 m["content"] for m in reversed(st.session_state.messages)
#                 if m["role"] == "user"
#             )

#             if not ONLINE:
#                 answer = (
#                     "Je ne suis pas encore connecté à mon moteur IA. "
#                     "Ouvrez le « Diagnostic des connexions » en bas de page "
#                     "pour voir l'erreur exacte."
#                 )
#             else:
#                 try:
#                     instruction = lang["instruction"]
#                     user_message = (
#                         f"[LANGUE DE RÉPONSE : {st.session_state.language}. "
#                         f"{instruction}]\n\n{question}"
#                     )

#                     result = services["agent"].invoke(
#                         {"messages": [{"role": "user", "content": user_message}]},
#                         config={
#                             "configurable": {
#                                 "thread_id": st.session_state.thread_id
#                             }
#                         }
#                     )

#                     answer = ""
#                     result_messages = result.get("messages", [])

#                     for msg in reversed(result_messages):
#                         if getattr(msg, "type", "") == "ai":
#                             content = getattr(msg, "content", "")

#                             if isinstance(content, str) and content.strip():
#                                 answer = content.strip()
#                                 break

#                             elif isinstance(content, list):
#                                 text_parts = [
#                                     part.get("text", "")
#                                     for part in content
#                                     if isinstance(part, dict)
#                                     and part.get("type") == "text"
#                                 ]
#                                 answer = "\n".join(
#                                     part for part in text_parts if part.strip()
#                                 ).strip()
#                                 if answer:
#                                     break

#                     if not answer:
#                         answer = "Je n'ai pas réussi à produire une réponse. Réessayez."

#                 except Exception as exc:
#                     answer = (
#                         f"Une erreur est survenue pendant la génération : "
#                         f"{type(exc).__name__}: {exc}"
#                     )

#             st.session_state.messages.append({
#                 "role": "assistant",
#                 "content": answer,
#                 "time": datetime.now(ZoneInfo("Africa/Dakar")).strftime("%H:%M")
#             })
#             st.session_state.processed_user_count = user_count
#             st.rerun()

#         if st.session_state.messages and st.button("🗑️ Effacer la conversation", key="clear_chat"):
#             st.session_state.messages = []
#             st.session_state.thread_id = str(uuid.uuid4())
#             st.session_state.processed_user_count = 0
#             st.rerun()

#     elif st.session_state.active_page == "Conseils agricoles":
#         st.markdown("## 🌱 Conseils agricoles")
#         st.write("Posez une question sur les cultures, les sols, les semences, la fertilisation, l'irrigation ou les ravageurs.")
#         q = st.text_area("Votre question", placeholder="Ex. : Comment préparer le sol pour la culture de l'arachide ?")
#         if st.button("Demander à Dieng Ibrahima", type="primary") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "Élevage":
#         st.markdown("## 🐄 Élevage et santé animale")
#         q = st.text_area("Décrivez votre question sur l'élevage")
#         if st.button("Interroger Dieng Ibrahima", type="primary") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "Maladies des cultures":
#         st.markdown("## 🍃 Maladies et ravageurs")
#         q = st.text_area("Décrivez les symptômes observés, la culture et votre commune")
#         if st.button("Demander une orientation", type="primary") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "Météo & Alerte":
#         st.markdown("## 🌤️ Météo agricole et alertes")
#         st.info("Aucune API météo temps réel n'est connectée dans cette version. Les réponses documentaires ne remplacent pas une prévision actualisée.")
#         q = st.text_input("Votre commune et votre question météo")
#         if st.button("Demander à Ndiaga") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "Calendrier agricole":
#         st.markdown("## 🗓️ Calendrier agricole")
#         q = st.text_area("Culture, région et période concernées")
#         if st.button("Consulter le calendrier") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "Prix des marchés":
#         st.markdown("## 📊 Prix des marchés")
#         st.info("Les prix ne sont pas affichés comme données en temps réel sans source de marché actualisée.")
#         q = st.text_input("Produit et marché concernés")
#         if st.button("Demander à Dieng Ibrahima") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "Documents & Guides":
#         st.markdown("## 📄 Documents et guides")
#         st.write("Interrogez les documents agricoles indexés dans la base Qdrant.")
#         q = st.text_input("Que souhaitez-vous retrouver dans les guides ?")
#         if st.button("Rechercher dans les documents") and q.strip():
#             st.session_state.pending_prompt = q.strip()
#             st.session_state.active_page = "Discussion (Chatbot)"
#             st.rerun()

#     elif st.session_state.active_page == "À propos":
#         st.markdown("## ℹ️ À propos d'AgriChat Sénégal AI")
#         st.write("Prototype d'assistant conversationnel agricole multilingue développé avec Streamlit, BGE-M3, Qdrant, LangGraph et un modèle de langage via API compatible OpenAI.")
#         st.warning("Ce prototype n'est pas présenté comme un service officiellement agréé par le Ministère. Les recommandations doivent être vérifiées par les services techniques compétents.")



# # --------------------------- MÉTÉO EN DIRECT : 14 RÉGIONS DU SÉNÉGAL ---------------------------
# SENEGAL_REGIONS = {
#     "Dakar": {"lat": 14.7167, "lon": -17.4677},
#     "Diourbel": {"lat": 14.65, "lon": -16.23},
#     "Fatick": {"lat": 14.34, "lon": -16.41},
#     "Kaffrine": {"lat": 14.1059, "lon": -15.5508},
#     "Kaolack": {"lat": 14.15, "lon": -16.07},
#     "Kédougou": {"lat": 12.56, "lon": -12.18},
#     "Kolda": {"lat": 12.89, "lon": -14.95},
#     "Louga": {"lat": 15.61, "lon": -16.22},
#     "Matam": {"lat": 15.65, "lon": -13.26},
#     "Saint-Louis": {"lat": 16.03, "lon": -16.50},
#     "Sédhiou": {"lat": 12.71, "lon": -15.56},
#     "Tambacounda": {"lat": 13.77, "lon": -13.67},
#     "Thiès": {"lat": 14.79, "lon": -16.93},
#     "Ziguinchor": {"lat": 12.56, "lon": -16.27},
# }

# WEATHER_CODES = {
#     0: ("☀️", "Ciel dégagé"),
#     1: ("🌤️", "Principalement dégagé"),
#     2: ("⛅", "Partiellement nuageux"),
#     3: ("☁️", "Couvert"),
#     45: ("🌫️", "Brouillard"),
#     48: ("🌫️", "Brouillard givrant"),
#     51: ("🌦️", "Bruine légère"),
#     53: ("🌦️", "Bruine modérée"),
#     55: ("🌧️", "Bruine dense"),
#     56: ("🌧️", "Bruine verglaçante légère"),
#     57: ("🌧️", "Bruine verglaçante dense"),
#     61: ("🌦️", "Pluie faible"),
#     63: ("🌧️", "Pluie modérée"),
#     65: ("🌧️", "Pluie forte"),
#     66: ("🌧️", "Pluie verglaçante faible"),
#     67: ("🌧️", "Pluie verglaçante forte"),
#     71: ("🌨️", "Neige faible"),
#     73: ("🌨️", "Neige modérée"),
#     75: ("❄️", "Neige forte"),
#     77: ("🌨️", "Grains de neige"),
#     80: ("🌦️", "Averses faibles"),
#     81: ("🌧️", "Averses modérées"),
#     82: ("⛈️", "Averses violentes"),
#     85: ("🌨️", "Averses de neige faibles"),
#     86: ("❄️", "Averses de neige fortes"),
#     95: ("⛈️", "Orage"),
#     96: ("⛈️", "Orage et grêle faible"),
#     99: ("⛈️", "Orage et grêle forte"),
# }

# def weather_description(code):
#     try:
#         return WEATHER_CODES.get(int(code), ("🌡️", "Conditions variables"))
#     except (TypeError, ValueError):
#         return ("🌡️", "Conditions variables")


# @st.cache_data(ttl=600, show_spinner=False)
# def fetch_senegal_weather():
#     """Récupère en un seul appel les conditions et prévisions des 14 capitales régionales.
#     Le cache de 10 minutes évite de solliciter inutilement le fournisseur météo.
#     """
#     names = list(SENEGAL_REGIONS.keys())
#     latitudes = ",".join(str(SENEGAL_REGIONS[name]["lat"]) for name in names)
#     longitudes = ",".join(str(SENEGAL_REGIONS[name]["lon"]) for name in names)

#     params = {
#         "latitude": latitudes,
#         "longitude": longitudes,
#         "current": (
#             "temperature_2m,relative_humidity_2m,apparent_temperature,"
#             "precipitation,weather_code,wind_speed_10m"
#         ),
#         "hourly": "temperature_2m,precipitation_probability,precipitation,weather_code",
#         "daily": (
#             "weather_code,temperature_2m_max,temperature_2m_min,"
#             "precipitation_sum,precipitation_probability_max,wind_speed_10m_max"
#         ),
#         "forecast_days": 7,
#         "timezone": "Africa/Dakar",
#         "wind_speed_unit": "kmh",
#     }
#     response = requests.get(
#         "https://api.open-meteo.com/v1/forecast",
#         params=params,
#         timeout=25,
#         headers={"User-Agent": "AgriChat-Senegal-AI/2.0"},
#     )
#     response.raise_for_status()
#     payload = response.json()

#     # Open-Meteo renvoie une liste JSON lorsque plusieurs coordonnées sont demandées.
#     if isinstance(payload, dict):
#         payload = [payload]

#     result = {}
#     for index, name in enumerate(names):
#         if index < len(payload):
#             result[name] = payload[index]
#     return result


# def render_weather_card():
#     """Fragment autonome : rafraîchit l'affichage sans relancer tout l'agent IA."""
#     import html as _html
#     from datetime import datetime as _datetime
#     from zoneinfo import ZoneInfo as _ZoneInfo

#     st.markdown(
#         '<div class="weather-live-head">'
#         '<div class="weather-live-title">🌦️ Météo nationale du Sénégal</div>'
#         '<div class="weather-live-status">● EN DIRECT</div></div>',
#         unsafe_allow_html=True,
#     )

#     region_names = list(SENEGAL_REGIONS.keys())
#     selected_region = st.selectbox(
#         "Choisir une région",
#         region_names,
#         index=region_names.index("Thiès"),
#         key="weather_selected_region",
#         label_visibility="visible",
#     )

#     try:
#         all_weather = fetch_senegal_weather()
#         weather = all_weather.get(selected_region)

#         if not weather or not weather.get("current"):
#             raise RuntimeError("Aucune donnée météo reçue pour cette région.")

#         current = weather["current"]
#         icon, description = weather_description(current.get("weather_code"))
#         temp = current.get("temperature_2m")
#         feels = current.get("apparent_temperature")
#         humidity = current.get("relative_humidity_2m")
#         wind = current.get("wind_speed_10m")
#         rain = current.get("precipitation")

#         temp_text = f"{round(temp)}°C" if temp is not None else "—"
#         feels_text = f"{round(feels)}°C" if feels is not None else "—"
#         humidity_text = f"{round(humidity)}%" if humidity is not None else "—"
#         wind_text = f"{round(wind)} km/h" if wind is not None else "—"
#         rain_text = f"{rain:.1f} mm" if isinstance(rain, (int, float)) else "—"

#         st.markdown(
#             f"""
#             <div class="weather-live-card"><div class="weather-live-main">
#               <div>
#                 <div class="weather-live-temp">{temp_text}</div>
#                 <div class="weather-live-desc">{icon} {_html.escape(description)}</div>
#                 <div class="weather-live-desc">Ressenti : {feels_text}</div>
#               </div>
#               <div class="weather-live-icon">{icon}</div>
#             </div>
#             <div class="weather-live-stats">
#               <div class="weather-live-stat"><b>{humidity_text}</b><span>Humidité</span></div>
#               <div class="weather-live-stat"><b>{wind_text}</b><span>Vent</span></div>
#               <div class="weather-live-stat"><b>{rain_text}</b><span>Pluie</span></div>
#             </div></div>
#             """,
#             unsafe_allow_html=True,
#         )

#         now_label = _datetime.now(_ZoneInfo("Africa/Dakar")).strftime("%d/%m/%Y à %H:%M:%S")
#         st.markdown(
#             f'<div class="weather-live-updated">📍 {_html.escape(selected_region)}, Sénégal'
#             f' · Actualisation écran : {now_label}</div>',
#             unsafe_allow_html=True,
#         )

#         hourly = weather.get("hourly", {})
#         hourly_times = hourly.get("time", [])
#         hourly_temps = hourly.get("temperature_2m", [])
#         hourly_probs = hourly.get("precipitation_probability", [])
#         hourly_codes = hourly.get("weather_code", [])
#         current_time = str(current.get("time", ""))[:13]
#         next_indices = [
#             i for i, t in enumerate(hourly_times)
#             if str(t)[:13] >= current_time
#         ][:6]

#         with st.expander("🕒 Prévisions des prochaines heures"):
#             if next_indices:
#                 lines = []
#                 for i in next_indices:
#                     hour = str(hourly_times[i])[-5:]
#                     t = hourly_temps[i] if i < len(hourly_temps) else None
#                     p = hourly_probs[i] if i < len(hourly_probs) else None
#                     h_icon, _ = weather_description(
#                         hourly_codes[i] if i < len(hourly_codes) else None
#                     )
#                     t_label = f"{round(t)}°C" if t is not None else "—"
#                     p_label = f"{round(p)}% pluie" if p is not None else "—"
#                     lines.append(f"{hour} · {h_icon} · {t_label} · {p_label}")
#                 st.markdown(
#                     '<div class="weather-hourly-line">' + "<br>".join(lines) + "</div>",
#                     unsafe_allow_html=True,
#                 )
#             else:
#                 st.caption("Prévisions horaires momentanément indisponibles.")

#         daily = weather.get("daily", {})
#         days = daily.get("time", [])
#         with st.expander("📅 Prévisions sur 7 jours", expanded=False):
#             if days:
#                 for i, day in enumerate(days):
#                     day_icon, day_desc = weather_description(
#                         daily.get("weather_code", [None] * len(days))[i]
#                     )
#                     tmin = daily.get("temperature_2m_min", [None] * len(days))[i]
#                     tmax = daily.get("temperature_2m_max", [None] * len(days))[i]
#                     rain_prob = daily.get("precipitation_probability_max", [None] * len(days))[i]
#                     rain_sum = daily.get("precipitation_sum", [None] * len(days))[i]
#                     day_label = "Aujourd'hui" if i == 0 else _datetime.fromisoformat(day).strftime("%a %d/%m")
#                     min_label = f"{round(tmin)}°" if tmin is not None else "—"
#                     max_label = f"{round(tmax)}°" if tmax is not None else "—"
#                     prob_label = f"{round(rain_prob)}%" if rain_prob is not None else "—"
#                     rain_mm = f"{rain_sum:.1f} mm" if isinstance(rain_sum, (int, float)) else "—"
#                     st.markdown(
#                         f'<div class="weather-forecast-row">'
#                         f'<span class="weather-forecast-day">{day_label}</span>'
#                         f'<span class="weather-forecast-icon">{day_icon}</span>'
#                         f'<span class="weather-forecast-rain">{prob_label} · {rain_mm}</span>'
#                         f'<span class="weather-forecast-temp">{min_label} / {max_label}</span>'
#                         f'</div>',
#                         unsafe_allow_html=True,
#                     )
#                     st.caption(day_desc)
#             else:
#                 st.caption("Prévisions à 7 jours momentanément indisponibles.")

#         # Vue nationale : températures courantes pour les 14 régions, chargées par le même appel.
#         with st.expander("🇸🇳 Voir les 14 régions"):
#             cols = st.columns(2)
#             for i, region_name in enumerate(region_names):
#                 region_data = all_weather.get(region_name, {})
#                 region_current = region_data.get("current", {})
#                 region_temp = region_current.get("temperature_2m")
#                 region_code = region_current.get("weather_code")
#                 region_icon, _ = weather_description(region_code)
#                 label_temp = f"{round(region_temp)}°C" if region_temp is not None else "—"
#                 with cols[i % 2]:
#                     st.markdown(
#                         f'<div style="font-size:10px;padding:4px 0;color:#eaf8ed">'
#                         f'{region_icon} <b>{_html.escape(region_name)}</b> · {label_temp}</div>',
#                         unsafe_allow_html=True,
#                     )

#     except Exception as exc:
#         st.warning(
#             "Les données météo sont momentanément indisponibles. "
#             "Vérifiez la connexion Internet puis réessayez."
#         )
#         st.caption(f"Détail technique : {type(exc).__name__}: {exc}")


# # Utilise un fragment Streamlit pour rafraîchir la carte toutes les 3 secondes
# # sans réexécuter les connexions Qdrant, BGE-M3 et l'agent conversationnel.
# if hasattr(st, "fragment"):
#     weather_card_fragment = st.fragment(run_every="3s")(render_weather_card)
# else:
#     weather_card_fragment = render_weather_card


# with right:
#     st.markdown('<div class="right-stack">', unsafe_allow_html=True)
#     st.markdown('<div class="right-card">', unsafe_allow_html=True)
#     st.markdown('<div class="lang-title">🌐 Langue / Language</div>', unsafe_allow_html=True)

#     language_buttons = [
#         ("Français", "🇫🇷 Français"),
#         ("Wolof", "🇸🇳 Wolof"),
#         ("English", "🇬🇧 English"),
#     ]
#     with st.container(key="language_switch"):
#         language_cols = st.columns(3, gap="small")
#         for col, (language_code, button_label) in zip(language_cols, language_buttons):
#             with col:
#                 if st.button(
#                     button_label,
#                     key=f"language_{language_code.lower()}",
#                     use_container_width=True,
#                     type="primary" if st.session_state.language == language_code else "secondary",
#                 ):
#                     if st.session_state.language != language_code:
#                         st.session_state.language = language_code
#                         st.rerun()

#     st.markdown('</div>', unsafe_allow_html=True)

#     weather_card_fragment()

#     st.markdown("""
#     <div class="right-card">
#       <div class="card-title">🌿 Services clés</div>
#       <div class="services">
#         <div class="service"><b>🌱</b>Conseils<br>cultures</div>
#         <div class="service"><b>🐄</b>Élevage<br>& santé animale</div>
#         <div class="service"><b>🔎</b>Maladies<br>des cultures</div>
#         <div class="service"><b>🌤️</b>Météo<br>agricole</div>
#         <div class="service"><b>🗓️</b>Calendrier<br>agricole</div>
#         <div class="service"><b>🤝</b>Programmes<br>agricoles</div>
#       </div>
#     </div>
#     <div class="farmer">
#       <strong>Un accompagnement numérique au service des agriculteurs sénégalais 🌱</strong>
#       <small>Des informations accessibles en français, wolof et anglais.</small>
#     </div>
#     <div class="footer-note">Météo Open-Meteo • Prévisions indicatives</div>
#     """, unsafe_allow_html=True)
#     st.markdown('</div>', unsafe_allow_html=True)

# # --------------------------- DIAGNOSTIC ---------------------------
# with st.expander("🔧 Diagnostic des connexions"):
#     st.write("Configuration (clés présentes) :", "✅" if services["ollama_ok"] else "❌")
#     st.write("LLM de chat :", "✅" if services["gemma_ok"] else "❌")
#     st.write("BGE-M3 (embeddings) :", "✅" if services["bge_ok"] else "❌")
#     st.write("Qdrant :", "✅" if services["qdrant_ok"] else "❌")
#     st.write("Agent LangGraph :", "✅" if services["agent_ok"] else "❌")
#     st.write("Secrets lus par l'application (noms seulement) :")
#     for _name in SECRET_NAMES:
#         st.write(f"- {_name} :", "✅ présent" if os.getenv(_name) else "❌ absent")
#     if SECRETS_ERROR:
#         st.error(f"Lecture des Secrets impossible : {SECRETS_ERROR}")
#     st.write("Modèle de chat :", MODEL_CHAT)
#     st.write("Collection :", COLLECTION)
#     st.write("Vecteurs :", services["points"])
#     if services["errors"]:
#         for error in services["errors"]:
#             st.error(error)
#     if st.button("Réinitialiser les connexions"):
#         st.cache_resource.clear()
#         st.rerun()

# st.markdown("""
# <div style="text-align:center;color:#607a64;font-size:10px;margin-top:14px">
# AgriChat Sénégal AI • Prototype de démonstration • Les conseils techniques doivent être vérifiés auprès des services compétents.
# </div>
# """, unsafe_allow_html=True)
#FIn demi finale 
import os
import json
import uuid
import html
import base64
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

import requests
import streamlit as st
from langchain_core.embeddings import Embeddings

# --------------------------- STREAMLIT CLOUD SECRETS ---------------------------
SECRETS_ERROR = None
SECRET_NAMES = [
    "QDRANT_URL",
    "QDRANT_API_KEY",
    "QDRANT_COLLECTION",
    "EMBED_API_KEY",
    "EMBED_BASE_URL",
    "EMBED_MODEL",
    "LLM_API_KEY",
    "LLM_BASE_URL",
    "LLM_MODEL",
    "RAG_TOP_K",
]
for secret_name in SECRET_NAMES:
    try:
        if secret_name in st.secrets:
            os.environ[secret_name] = (
                str(st.secrets[secret_name]).strip().strip('"').strip("'")
            )
    except Exception as exc:
        # Secrets absents ou TOML invalide : on garde l'erreur pour le diagnostic.
        SECRETS_ERROR = f"{type(exc).__name__}: {exc}"


st.set_page_config(
    page_title="AgriChat Sénégal AI",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# --------------------------- CONFIGURATION UNIQUE ---------------------------

EMBED_API_KEY = os.getenv("EMBED_API_KEY", "").strip()
EMBED_BASE_URL = os.getenv("EMBED_BASE_URL", "https://api.siliconflow.com/v1").rstrip("/")
EMBED_MODEL = os.getenv("EMBED_MODEL", "BAAI/bge-m3")
LLM_API_KEY = os.getenv("LLM_API_KEY", "").strip()
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1").rstrip("/")
MODEL_CHAT = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")

QDRANT_URL = os.getenv("QDRANT_URL", "").strip()
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY", "").strip()
COLLECTION = os.getenv("QDRANT_COLLECTION", "Agrichat")
RAG_TOP_K = int(os.getenv("RAG_TOP_K", "4"))
TOP_K = RAG_TOP_K

APP_DIR = os.path.dirname(os.path.abspath(__file__))
PROFILE_IMAGE = Path(APP_DIR) / "profile_dieng.webp"
ROBOT_DATA_URI = "UklGRkgGAABXRUJQVlA4WAoAAAAgAAAAUwAAVAAASUNDUMgBAAAAAAHIAAAAAAQwAABtbnRyUkdCIFhZWiAH4AABAAEAAAAAAABhY3NwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAA9tYAAQAAAADTLQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAlkZXNjAAAA8AAAACRyWFlaAAABFAAAABRnWFlaAAABKAAAABRiWFlaAAABPAAAABR3dHB0AAABUAAAABRyVFJDAAABZAAAAChnVFJDAAABZAAAAChiVFJDAAABZAAAAChjcHJ0AAABjAAAADxtbHVjAAAAAAAAAAEAAAAMZW5VUwAAAAgAAAAcAHMAUgBHAEJYWVogAAAAAAAAb6IAADj1AAADkFhZWiAAAAAAAABimQAAt4UAABjaWFlaIAAAAAAAACSgAAAPhAAAts9YWVogAAAAAAAA9tYAAQAAAADTLXBhcmEAAAAAAAQAAAACZmYAAPKnAAANWQAAE9AAAApbAAAAAAAAAABtbHVjAAAAAAAAAAEAAAAMZW5VUwAAACAAAAAcAEcAbwBvAGcAbABlACAASQBuAGMALgAgADIAMAAxADZWUDggWgQAAFAWAJ0BKlQAVQA+bTaUR6QjIiEleAswgA2JYwDQdY+7c0F3qRPQA8tr2UP3Bm1P4XLL/eD9lXz5jq3szRfJz9LkQ/9A52UlNfIUfBfSNY9g4XEc+9IPkVFR+sOsgf31FJNRrNQutJp/kTjuW52Z7UBCKHtMoHc/PrjczNPScAPVFhH1Vb186+sVzJSBQXdSekNQideUHuOc63n1e4GM7KU2c3fll0n3phHUqCZKtU+AZSF28KKFHyE0fwAA/v4DQTUGgZLcdxS02yWH9OwJVcfPCTXB1U/TyJKaffWV79+xWVa7Nzjebdzv5Joekj3t7FrGjLt8PnvonxtU4vFsaZrhmA/t+bC1ynJeV11Gr/nVyFpSsj7ylXyILqQFsX+UOufUAy46COQRNpq4Ii1+BGIfJthXOEqiWgAXgv+X/8t6Y1ofwWNgKLEAj3wY/qXPHv7t09zHNlmOXjdx+HX+rOS07vmOo+fmjDODdfpN+xZvorvcfEn/lKjbC6AN/VPuKld/H+tm1R0nkLH6Xvq6DIPv9u3TvVexLQXK+5/PyhR6DeTll6GxM1D6oBIJPRRn9jnz//9UuZ4eeMkhUqvFmYMws6Pb1iAqgUo/Yw2KvbOO1mO1Qs4agKKMWlhFQhfajZU7XUOz7P+xt/zn9XbbbKPPd+Mnc8R08R3PFlL8NbTG7yfR/c8TY2Nm5+HL+p5zFR/TPlNih6Sc0lVrGjzcJt3qUn2MCcT1cG6o+1jvVeUYxLVLAlj7HCKg/t9CAOTerfSopQ+cyh/H87xEQmUf69er/p/PFrM8M3uCUcdERT/1GQwknih8eoDUsC1xkLe9FQ07yCcw6wHsRCK1YjLplsW2fX8ImRlBjnGkJ7luPH42piEi8z27Ey4bJha3Al2uSK6OT87QVTJuV9dQvLYD4y0JX5xi0Oeef2GKK8M11X9EpwpMsV9xO/byxPhrzSjT0pnOzhVzoFPcyMZtoWWGQJw6AG4UDyySR1po77Dv67cPjjqXjqZ1+l7LvmJ2LHnYgUDLd5Kc84qSrmg+ddADFeHUE63Q9sLcGpG/zqHhcUNjein6OboKEy69TPEMMfJgffeBLNkoDYMfupUwWJI36zRgYw3LLMtpXdcGrHdmeYwJh/+rtzYaLlv5ESTjXP3C5uQ3RwX1yhaE64kv8hgbw/NZVJ2cEIRqhqlAnXXcnEaJhAhHyZOy9dUvzcGz9BuXkIcU9DvzWvwRYfvXPHyb0m4/K8O8hK5RZ3mMFSjqkqxUviFGX48wtl+/NOBId2Ms/z9fjMs7f7xgS+d9WdEPAntcg5nSd+RG/5KxmXqmUGOFryoePNjEwAJUZpjK5AXfkt0dL0d+V/8wv9NcJY4o2zlrdL00mKiIAcefy7GOlvgpO3m8ntSYSobSpduekM75ZpL0XXxME4pjYUTWcQdXHoctWAFyMhZQBW3cFByib7KfrtpfuQ3qwRGoY6wWgd+7W9T38MJTIAAAAAA="
PROFILE_DATA_URI = ""
if PROFILE_IMAGE.exists():
    _profile_mime = "image/webp"
    PROFILE_DATA_URI = f"data:{_profile_mime};base64," + base64.b64encode(PROFILE_IMAGE.read_bytes()).decode("ascii")

# Photographies réalistes d'illustration utilisées dans les cartes de services.
SERVICE_CARD_IMAGES = [
    Path(APP_DIR) / "assets" / "service_cards" / "conseils_cultures.webp",
    Path(APP_DIR) / "assets" / "service_cards" / "elevage.webp",
    Path(APP_DIR) / "assets" / "service_cards" / "maladies_cultures.webp",
    Path(APP_DIR) / "assets" / "service_cards" / "meteo_agricole.webp",
    Path(APP_DIR) / "assets" / "service_cards" / "programmes_subventions.webp",
]
REQUESTS_FILE = os.path.join(APP_DIR, "demandes_conseillers_agricoles.jsonl")

LANGS = {
    "Français": {
        "flag": "🇫🇷", "placeholder": "Écrivez votre question ici...",
        "intro": "Posez vos questions sur les cultures, l’élevage, les intrants, les maladies et les programmes agricoles.",
        "welcome": "Bonjour ! Je suis AgriChat Sénégal AI 🌱. Votre assistant agricole intelligent. Comment puis-je vous aider aujourd’hui ?",
        "quick": ["Conseil culture", "Santé animale", "Maladies des cultures", "Calendrier agricole", "Aides & subventions"],
        "instruction": "Réponds en français clair, simple et professionnel."
    },
    "Wolof": {
        "flag": "🇸🇳", "placeholder": "Bindal sa laaj fii...",
        "intro": "Laaj ci mbay, bey, mala, garab yi ak ndimbal yi ci wàllu agirikiltir.",
        "welcome": "Asalaam maalekum ! Man AgriChat Sénégal AI laa. Maa ngi fi ngir dimbali leen ci mbay mi. Lan nga bëgg xam tey ?",
        "quick": ["Ndimbal ci mbay", "Wér-gu-yaramu mala", "Jàngoro yi", "Jamono ji", "Ndimbal yi"],
        "instruction": "Tontu ci wolof bu leer te yomb. Si tu ne peux pas garantir une réponse fiable en wolof, précise-le et réponds en français."
    },
    "English": {
        "flag": "🇬🇧", "placeholder": "Type your question here...",
        "intro": "Ask about crops, livestock, farm inputs, diseases and agricultural support programmes.",
        "welcome": "Hello! I’m AgriChat Sénégal AI 🌱, your intelligent agricultural assistant. How can I help you today?",
        "quick": ["Crop advice", "Animal health", "Crop diseases", "Crop calendar", "Grants & support"],
        "instruction": "Answer in clear, simple and professional English."
    },
}

# --------------------------- STYLE ---------------------------
CHAT_BG_PATH = Path(__file__).resolve().parent / "fondse.webp"
CHAT_BG_B64 = base64.b64encode(CHAT_BG_PATH.read_bytes()).decode("ascii") if CHAT_BG_PATH.exists() else ""
STYLE = r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');
:root{--g950:#03351f;--g900:#064526;--g800:#075b31;--g700:#087b3c;--g600:#0c9845;--g500:#27b84e;--pale:#e9f7e7;}
html,body,[class*="css"]{font-family:Inter,sans-serif}
.stApp{background:linear-gradient(135deg,#eaf5e7 0%,#f8fcf6 52%,#e2f1dc 100%);color:#14351f}
.block-container{max-width:1700px;padding: .8rem 1rem 2rem!important}
.hero-banner{width:100%;margin:0 0 14px;border-radius:24px;overflow:hidden;
  border:1px solid #cfe6c8;box-shadow:0 12px 30px #124b2924;background:#e9f7e7}
.hero-banner img{display:block;width:100%;height:auto;max-height:440px;object-fit:cover}
.hero-fallback{min-height:190px;border-radius:22px;padding:35px;
  background:linear-gradient(110deg,#064526,#20a64a);color:#fff}
.hero-fallback-title{font-size:clamp(30px,4vw,58px);font-weight:900}
.hero-fallback-sub{font-size:18px;font-weight:700;margin-top:12px}
.chat-heading{display:flex;align-items:center;gap:12px;margin:4px 0 14px;
  padding:12px 15px;border-radius:15px;background:#e9f7e7;border:1px solid #cfe6c8;color:#064b29}
.chat-heading>span{font-size:26px}.chat-heading strong{display:block;font-size:17px;font-weight:900}
.chat-heading small{display:block;font-size:11px;color:#49634e;margin-top:3px}

#MainMenu,footer,[data-testid="stToolbar"]{visibility:hidden}
header[data-testid="stHeader"]{background:transparent}
.top-banner{
 display:flex;align-items:center;gap:13px;min-height:112px;height:112px;padding:10px 18px;
 border-radius:18px;color:#fff;position:relative;isolation:isolate;overflow:hidden;
 background-color:#034326;background-position:center 48%;background-size:cover;
 box-shadow:0 8px 22px #124b2938;border:1px solid #ffffff30
}
.top-banner:before{
 content:"";position:absolute;inset:0;z-index:-1;
 background:linear-gradient(90deg,rgba(0,48,27,.98) 0%,rgba(0,65,34,.94) 35%,
 rgba(0,70,35,.72) 54%,rgba(0,35,19,.10) 100%)
}
.header-flag{width:58px;height:42px;object-fit:cover;flex:0 0 auto;border:1px solid #ffffff70;box-shadow:0 2px 8px #001b1066}
.header-republic{min-width:210px}
.header-crest{width:62px;height:76px;object-fit:contain;flex:0 0 auto;filter:drop-shadow(0 2px 4px #001b1055)}
.header-divider{height:64px;border-left:1px solid #ffffff85;flex:0 0 1px}
.header-ministry{min-width:250px;max-width:390px}
.top-title{font-size:clamp(12px,1.35vw,19px);font-weight:850;line-height:1.25;text-shadow:0 2px 5px #001b10}
.top-sub{font-size:10px;opacity:.96;text-shadow:0 2px 4px #001b10}
.top-deco{margin-left:auto;font-size:28px;white-space:nowrap;filter:drop-shadow(0 2px 4px #00210f)}

.layout{display:grid;grid-template-columns:270px minmax(450px,1fr) 355px;gap:14px;margin-top:14px}

/* SIDEBAR : fond appliqué au vrai conteneur Streamlit */
.st-key-left_sidebar{
  background:
    radial-gradient(ellipse at 20% 0%,#0b7540 0%,transparent 42%),
    linear-gradient(180deg,#003d23 0%,#00502b 58%,#00351f 100%) !important;
  color:#fff !important;
  border-radius:20px !important;
  padding:18px 13px 0 !important;
  min-height:calc(100vh - 118px);
  height:100%;
  overflow:hidden;
  box-shadow:0 12px 28px #063b2028;
}
.st-key-left_sidebar [data-testid="stVerticalBlock"]{gap: .35rem !important}
.st-key-left_sidebar .brand{display:flex;align-items:center;gap:10px;margin:0 3px 0}
.st-key-left_sidebar .brand-icon{height:58px;width:58px;flex:0 0 58px;border:2px solid #e5d77b;border-radius:50%;display:grid;place-items:center;font-size:31px;background:#064b2d;box-shadow:0 0 0 4px #ffffff0b}
.st-key-left_sidebar .brand-name{font-size:23px;font-weight:900;line-height:1.05;letter-spacing:-.7px;color:#fff}
.st-key-left_sidebar .version{font-size:10px;background:#a6e54e;color:#17451e;border-radius:9px;padding:3px 5px;white-space:nowrap}
.st-key-left_sidebar .brand-desc{font-size:12px;line-height:1.45;margin:12px 7px 15px;text-align:center;color:#f0f8ee}
.st-key-left_sidebar [data-testid="stButton"]{margin:0!important}
.st-key-left_sidebar [data-testid="stButton"]>button{
  width:100%!important;min-height:42px!important;height:auto!important;
  padding:8px 10px!important;border:1px solid transparent!important;
  border-radius:10px!important;background:transparent!important;
  color:#fff!important;text-align:left!important;justify-content:flex-start!important;
  font-size:13px!important;font-weight:650!important;box-shadow:none!important;
  white-space:normal!important;line-height:1.25!important;
}
.st-key-left_sidebar [data-testid="stButton"]>button:hover{
  background:#ffffff18!important;border-color:#ffffff30!important;
  color:#fff!important;transform:translateX(2px)
}
.st-key-left_sidebar [data-testid="stButton"]>button[kind="primary"]{
  background:linear-gradient(90deg,#43c91d,#19a63c)!important;
  border-color:#62df36!important;box-shadow:0 4px 13px #001f1255!important;color:#fff!important
}
.st-key-left_sidebar .left-foot{margin-top:15px;position:relative;height:205px;min-height:205px;overflow:hidden;border-radius:13px 13px 18px 18px}
.st-key-left_sidebar .left-foot svg{position:absolute;inset:0;width:100%;height:100%;display:block}
.st-key-left_sidebar .left-foot-caption{position:absolute;left:8px;right:8px;bottom:9px;text-align:center;color:#fff;font-size:10px;font-weight:700;text-shadow:0 1px 4px #00351f}
.chat-panel{background:#ffffffd9;border:1px solid #d6e8d1;border-radius:20px;padding:14px 16px;box-shadow:0 7px 22px #1b532714}
.hero{display:flex;gap:15px;align-items:center;margin:0 0 15px}
.robot{font-size:66px;filter:drop-shadow(0 5px 5px #86b984)}
.hero h1{font-size:clamp(26px,2.8vw,40px);font-weight:900;color:#064b29;line-height:1.08;margin:0}
.hero-pill{display:inline-block;background:linear-gradient(90deg,#0b8c3e,#20b54a);color:white;padding:7px 17px;border-radius:24px;font-size:13px;font-weight:800;margin:8px 0}
.hero p{font-size:12px;line-height:1.5;margin:0;color:#273d2c}
.st-key-chat_shell{background:rgba(255,255,255,.76);border:1px solid #d5e8cf;border-radius:22px;padding:12px 13px 12px;box-shadow:0 8px 24px #174c2014;backdrop-filter:blur(8px)}
/* La bande de discussion reste fixe : seul son contenu défile. */
.st-key-chat_messages{height:520px;max-height:520px;min-height:520px;overflow-y:auto!important;overflow-x:hidden!important;overscroll-behavior:contain;scrollbar-width:thin;scrollbar-color:#8bc58a transparent;background:#f8fcf9!important;background-image:none!important;border:1px solid #dcebe0;border-radius:18px;padding:18px 20px;margin-bottom:12px;}
.st-key-chat_messages [data-testid="stVerticalBlock"]{gap:.22rem!important}
.st-key-chat_messages [data-testid="stElementContainer"],.st-key-chat_messages [data-testid="stMarkdown"]{margin:0!important;padding:0!important}
.st-key-chat_messages p{margin:0!important}
.chat-line{display:flex;gap:9px;margin:6px 0;align-items:flex-end;width:100%}
.chat-line.user{justify-content:flex-end}
.avatar{height:36px;width:36px;flex:0 0 36px;border-radius:50%;background:#e3f5dc;border:2px solid #b4d9a9;display:grid;place-items:center;font-size:21px;box-shadow:0 2px 7px #174c2020}
.bubble{max-width:min(84%,680px);padding:10px 13px;border-radius:15px;line-height:1.45;font-size:13px;box-shadow:0 3px 10px #1e542014;white-space:pre-wrap;overflow-wrap:anywhere;backdrop-filter:blur(5px)}
.bubble.user{background:rgba(205,244,198,.91);border:1px solid rgba(169,224,158,.95);border-radius:15px 15px 4px 15px}
.bubble.bot{background:rgba(255,255,255,.91);border:1px solid rgba(218,235,213,.95);border-radius:5px 15px 15px 15px}
.bot-name{font-weight:900;color:#07572c;margin-bottom:4px}
.timestamp{font-size:10px;color:#728273;text-align:right;margin-top:4px}
.typing-bubble{display:inline-flex;align-items:center;gap:6px;background:rgba(255,255,255,.94);border:1px solid #dce9d9;border-radius:5px 15px 15px 15px;padding:12px 15px;box-shadow:0 2px 8px #1e54200d;min-width:58px}
.typing-bubble i{display:block;width:8px;height:8px;border-radius:50%;background:#159b43;animation:bounce 1.05s infinite}
.typing-bubble i:nth-child(2){animation-delay:.16s}.typing-bubble i:nth-child(3){animation-delay:.32s}
@keyframes bounce{0%,60%,100%{transform:translateY(0);opacity:.35}30%{transform:translateY(-6px);opacity:1}}
.quick-title{font-weight:800;color:#064a27;font-size:12px;margin:9px 0 6px}
.st-key-chat_shell [data-testid="stForm"]{margin-top:4px!important}
.st-key-chat_shell [data-testid="stFormSubmitButton"] button{min-width:46px!important}
.st-key-chat_shell div[data-testid="stTextInput"] input{border-radius:24px!important;background:#fff!important;border:1px solid #d5e7cf!important;min-height:43px}
.st-key-chat_shell [data-testid="stFormSubmitButton"] button{border-radius:22px!important;background:linear-gradient(90deg,#0b8b3c,#22b34a)!important;color:#fff!important;border:0!important;min-height:43px;font-size:18px;font-weight:900}
.st-key-chat_shell [data-testid="stForm"]{border:0!important;padding:0!important}
.st-key-chat_shell [data-testid="stHorizontalBlock"]{align-items:center}
.stButton>button{border-radius:18px!important;border:1px solid #b8dcb0!important;background:#f8fff5!important;color:#15582b!important;font-weight:700!important}
.stButton>button:hover{border-color:#149441!important;transform:translateY(-1px)}
div[data-testid="stTextInput"] input{border-radius:24px!important}
div[data-testid="stChatInput"]{border-radius:25px!important}
.right-stack{display:flex;flex-direction:column;gap:13px}
.right-card{background:#ffffffdf;border:1px solid #d6e8d1;border-radius:18px;padding:14px;box-shadow:0 5px 15px #14502312}
.lang-title{text-align:center;color:#064b28;font-weight:900;margin-bottom:8px}
.st-key-language_switch [data-testid="stHorizontalBlock"]{gap:7px!important}
.st-key-language_switch [data-testid="stButton"]{width:100%;min-width:0}
.st-key-language_switch [data-testid="stButton"]>button{
  width:100%!important;min-width:0!important;min-height:39px!important;height:auto!important;
  padding:7px 5px!important;border-radius:22px!important;
  border:1px solid #d5ded2!important;background:#fff!important;color:#243328!important;
  font-size:clamp(10px,1vw,13px)!important;font-weight:750!important;
  white-space:nowrap!important;box-shadow:0 2px 5px #183c2014!important;
}
.st-key-language_switch [data-testid="stButton"]>button[kind="primary"]{
  background:linear-gradient(100deg,#36c51d,#087b32)!important;
  border:1px solid #36b52a!important;color:#fff!important;
  box-shadow:0 3px 9px #087b3230!important;
}
.st-key-language_switch [data-testid="stButton"]>button:hover{
  border-color:#159542!important;transform:translateY(-1px)
}
@media(max-width:760px){
 .st-key-language_switch [data-testid="stHorizontalBlock"]{gap:5px!important}
 .st-key-language_switch [data-testid="stButton"]>button{
   min-height:36px!important;padding:6px 3px!important;font-size:10px!important;
 }
}

.weather{background:linear-gradient(115deg,#08723c,#064c2c);color:white;border-radius:17px;padding:14px}
.weather-title{font-weight:800;font-size:13px}.weather-flex{display:flex;justify-content:space-between;align-items:center;margin-top:7px;gap:8px}
.temp{font-size:33px;font-weight:900}.weather-details{font-size:11px;line-height:1.9}
.card-title{background:linear-gradient(90deg,#087b36,#29ae40);color:white;padding:9px 11px;border-radius:11px;font-weight:900;margin-bottom:9px}
.services{display:grid;grid-template-columns:repeat(3,1fr);gap:7px}
.service{background:#f7fff4;border:1px solid #d3e8ce;border-radius:11px;text-align:center;padding:10px 3px;min-height:76px;font-size:10px;font-weight:800;color:#173d20}
.service b{display:block;font-size:23px;margin-bottom:3px}
.farmer{min-height:145px;border-radius:17px;padding:16px;color:white;background:linear-gradient(120deg,#064b2b,#328c3b);display:flex;flex-direction:column;justify-content:center}
.farmer strong{font-size:18px;line-height:1.35;color:#ffeb5a}.farmer small{font-size:11px;line-height:1.5;margin-top:7px}
.footer-note{text-align:center;color:#627c66;font-size:10px;margin-top:7px}
@media(max-width:1150px){.layout{grid-template-columns:220px minmax(0,1fr)}.right-stack{grid-column:1/-1;display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:760px){
 .block-container{padding:.35rem .35rem 1rem!important}
 .top-banner{min-height:62px;padding:8px 9px;gap:7px;border-radius:12px}
 .top-banner{min-height:78px;height:auto;padding:7px 8px;gap:6px;background-position:center}.header-flag{width:34px;height:25px}.header-republic{min-width:0}.header-crest{width:36px;height:45px}.header-divider{height:38px}.header-ministry{min-width:0;max-width:none;flex:1}.top-title{font-size:9px}.top-sub{font-size:7px}.top-deco{display:none}
 .st-key-left_sidebar{min-height:0!important;height:auto!important;padding:12px 10px 10px!important;border-radius:14px!important}
 .st-key-left_sidebar .brand-icon{height:43px;width:43px;flex-basis:43px;font-size:24px}
 .st-key-left_sidebar .brand-name{font-size:19px}
 .st-key-left_sidebar .brand-desc{font-size:10px;margin:8px 5px 9px}
 .st-key-left_sidebar [data-testid="stButton"]>button{min-height:39px!important;font-size:12px!important;padding:7px 9px!important}
 .st-key-left_sidebar .left-foot{height:135px;min-height:135px;margin-top:10px}
 .chat-panel{min-height:620px;padding:12px 9px;border-radius:14px}
 .hero-banner{border-radius:13px;margin-bottom:9px}.chat-heading{padding:9px 10px}
 .chat-area{padding:8px;min-height:320px;max-height:none}
 .avatar{height:31px;width:31px;flex-basis:31px;font-size:18px}
 .bubble{font-size:12px;max-width:92%;padding:9px 10px}
 .right-stack{display:flex;flex-direction:column}.service{font-size:9px;min-height:68px}
}

/* ===== AgriChat UI refresh — interface institutionnelle ===== */
:root{
 --agri-forest:#063d27;--agri-deep:#032f20;--agri-green:#07843e;
 --agri-lime:#39c52a;--agri-mint:#eaf8ef;--agri-line:#d6e9dc;
 --agri-ink:#173b2b;--agri-muted:#6b8275;
}
.stApp{background:radial-gradient(circle at 50% 0%,#f8fff9 0,#edf7ef 48%,#e6f1e8 100%)!important}
.block-container{max-width:1780px!important;padding:1rem 1.15rem 2rem!important}
.hero-banner{border-radius:22px!important;box-shadow:0 14px 34px #063d2722!important}
.hero-banner img{max-height:390px!important;object-fit:cover!important}
.profile-topbar{
 display:flex;align-items:center;justify-content:flex-end;gap:11px;
 margin:0 2px 11px;color:var(--agri-ink);font-size:12px;font-weight:700;
}
.profile-status{display:inline-flex;align-items:center;gap:7px;padding:8px 13px;
 background:#fff;border:1px solid var(--agri-line);border-radius:999px;
 box-shadow:0 3px 12px #123d2410}
.profile-status i{width:8px;height:8px;background:#22b34b;border-radius:50%;display:inline-block}
.profile-top-avatar{width:43px;height:43px;border-radius:50%;object-fit:cover;
 border:3px solid #fff;box-shadow:0 3px 12px #0a43262c}
.profile-top-fallback{width:43px;height:43px;border-radius:50%;display:grid;place-items:center;
 background:#087b3c;color:#fff;font-weight:900;border:3px solid white}
.layout{grid-template-columns:270px minmax(500px,1fr) 350px!important;gap:16px!important}
.st-key-left_sidebar{
 background:linear-gradient(180deg,#06472d 0%,#033c27 55%,#022f20 100%)!important;
 border:1px solid #ffffff1c!important;border-radius:22px!important;
 box-shadow:0 14px 30px #063d2724!important;padding:20px 14px 12px!important;
}
.st-key-left_sidebar .brand-icon{background:linear-gradient(145deg,#0c7040,#032f20)!important;
 border-color:#d9e98d!important;box-shadow:0 0 0 5px #ffffff10!important}
.st-key-left_sidebar .brand-name{letter-spacing:-.8px!important}
.st-key-left_sidebar [data-testid="stButton"]>button{min-height:46px!important;
 border-radius:12px!important;font-size:13px!important;transition:all .18s ease!important}
.st-key-left_sidebar [data-testid="stButton"]>button[kind="primary"]{
 background:linear-gradient(100deg,#4bd52b,#14a44a)!important;
 border-color:#78e35c!important;box-shadow:0 5px 15px #001e1240!important}
.chat-heading{background:linear-gradient(110deg,#f1fbf2,#e4f5e8)!important;
 border:1px solid #d4e9d8!important;border-radius:17px!important;padding:15px 18px!important;
 box-shadow:0 4px 14px #16482a0c!important}
.chat-heading strong{font-size:18px!important}
.st-key-chat_shell{padding:16px!important;border-radius:24px!important;
 background:rgba(255,255,255,.88)!important;border:1px solid #d8e9dd!important;
 box-shadow:0 12px 34px #0a452515!important}
.st-key-chat_messages{height:520px!important;max-height:520px!important;min-height:520px!important;
 border-radius:20px!important;padding:20px!important;background:#f9fcfa!important;background-image:none!important;
 border:1px solid #dfece3!important;box-shadow:inset 0 1px 0 #fff!important}
.chat-line{gap:12px!important;margin:13px 0!important;align-items:flex-start!important}
.avatar{width:42px!important;height:42px!important;flex:0 0 42px!important;
 border:2px solid #c9e7ce!important;background:#effaf0!important}
.avatar-photo{width:42px;height:42px;flex:0 0 42px;object-fit:cover;object-position:center 25%;
 border-radius:50%;border:2px solid #fff;box-shadow:0 3px 10px #16482a24}
.bubble{font-size:14px!important;line-height:1.58!important;padding:15px 18px!important;
 max-width:min(86%,760px)!important;border-radius:18px!important;box-shadow:0 5px 16px #17482a0d!important}
.bubble.user{background:linear-gradient(135deg,#dff8df,#c9f0d0)!important;
 border:1px solid #b9e5c0!important;border-radius:17px 17px 5px 17px!important}
.bubble.bot{background:#fff!important;border:1px solid #e2ece5!important;
 border-radius:7px 18px 18px 18px!important;color:#233b2c!important}
.bot-name{font-size:12px!important;letter-spacing:.1px!important}
.quick-title{font-size:13px!important;margin:14px 0 9px!important;color:#07532e!important;font-weight:850!important}
/* Cartes de suggestions dans le fil de discussion */
.st-key-chat_messages [data-testid="stHorizontalBlock"]{gap:9px!important;align-items:stretch!important}
.st-key-chat_messages [data-testid="stImage"] img{
 height:86px!important;width:100%!important;object-fit:cover!important;
 border-radius:11px!important;display:block!important;
}
.st-key-chat_messages [data-testid="stButton"]>button{
 min-height:46px!important;height:auto!important;padding:8px 6px!important;
 white-space:normal!important;line-height:1.25!important;text-align:center!important;
 border-radius:12px!important;background:linear-gradient(180deg,#ffffff,#f1faf2)!important;
 border:1px solid #d8eadc!important;color:#145b32!important;font-size:11px!important;
 font-weight:850!important;box-shadow:0 3px 9px #16482a0b!important;
}
.st-key-chat_messages [data-testid="stButton"]>button:hover{
 border-color:#42b765!important;background:#effaf0!important;transform:translateY(-2px)!important;
}
.st-key-chat_shell [data-testid="stForm"]{margin-top:9px!important}
.st-key-chat_shell div[data-testid="stTextInput"] input{
 min-height:50px!important;border-radius:28px!important;padding-left:18px!important;
 border:1px solid #d4e5d8!important;box-shadow:inset 0 1px 3px #174c2008!important}
.st-key-chat_shell [data-testid="stFormSubmitButton"] button{
 min-height:50px!important;min-width:54px!important;border-radius:50%!important;
 background:linear-gradient(145deg,#20b34e,#087a37)!important;
 box-shadow:0 5px 14px #087b3730!important}
.right-stack{gap:14px!important}
.right-card{border-radius:20px!important;border:1px solid #dbece0!important;
 box-shadow:0 8px 22px #10432610!important;padding:15px!important}
.weather{border-radius:20px!important;background:linear-gradient(120deg,#087b43,#03462d)!important;
 box-shadow:0 8px 20px #0c48221c!important;padding:18px!important}
.card-title{border-radius:13px!important;background:linear-gradient(100deg,#087d3b,#24b34d)!important;
 padding:11px 13px!important}
.service{border-radius:14px!important;min-height:88px!important;padding:12px 5px!important;
 background:linear-gradient(180deg,#fbfff9,#eff9ee)!important;transition:transform .18s ease,box-shadow .18s ease}
.service:hover{transform:translateY(-2px);box-shadow:0 6px 14px #174c2015}
.farmer{border-radius:20px!important;box-shadow:0 8px 20px #10432614!important}
.footer-note{font-size:10px!important;color:#72877a!important}
.st-key-language_switch [data-testid="stButton"]>button{min-height:43px!important}
@media(max-width:1150px){
 .layout{grid-template-columns:225px minmax(0,1fr)!important}
 .right-stack{grid-column:1/-1!important;display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important}
}
@media(max-width:760px){
 .block-container{padding:.35rem .35rem 1rem!important}
 .profile-topbar{margin-bottom:7px}
 .profile-status{font-size:10px;padding:6px 9px}
 .profile-top-avatar,.profile-top-fallback{width:36px;height:36px}
 .layout{grid-template-columns:minmax(0,1fr)!important;gap:10px!important}
 .st-key-left_sidebar{min-height:0!important;padding:12px 10px!important}
 .st-key-chat_messages{height:500px!important;min-height:500px!important;max-height:500px!important;padding:12px!important}
 .st-key-chat_messages [data-testid="stHorizontalBlock"]{flex-wrap:wrap!important;gap:6px!important}
 .st-key-chat_messages [data-testid="stHorizontalBlock"] [data-testid="column"]{min-width:30%!important;flex:1 1 30%!important}
 .st-key-chat_messages [data-testid="stImage"] img{height:76px!important}
 .st-key-chat_messages [data-testid="stButton"]>button{min-height:48px!important;font-size:10px!important;padding:7px 4px!important}
 .st-key-chat_shell{padding:9px!important}
 .bubble{font-size:12px!important;max-width:88%!important;padding:10px 11px!important}
 .avatar-photo,.avatar{width:33px!important;height:33px!important;flex-basis:33px!important}
 .right-stack{display:flex!important;flex-direction:column!important}
 .service{min-height:72px!important}
}
@media(min-width:761px) and (max-width:1150px){
 .st-key-chat_messages{height:500px!important;min-height:500px!important;max-height:500px!important}
}


/* ===== Accueil chatbot : présentation compacte inspirée de la référence ===== */
.welcome-row{
  display:flex!important;align-items:flex-start!important;gap:13px!important;
  width:100%!important;margin:2px 0 17px!important;
}
.welcome-avatar{
  width:78px!important;height:78px!important;flex:0 0 78px!important;
  display:flex!important;align-items:center!important;justify-content:center!important;
  border-radius:50%!important;background:transparent!important;
  border:0!important;box-shadow:none!important;overflow:visible!important;
}
.welcome-avatar img{
  display:block!important;width:78px!important;height:78px!important;
  max-width:none!important;object-fit:contain!important;border-radius:50%!important;
  filter:drop-shadow(0 4px 7px #0c71301c)!important;
}
.welcome-content{min-width:0!important;flex:1 1 auto!important}
.welcome-title{
  display:flex!important;align-items:center!important;gap:8px!important;
  color:#17251c!important;font-size:15px!important;font-weight:850!important;
  line-height:1.25!important;margin:0 0 7px 1px!important;
}
.welcome-verified{
  width:17px!important;height:17px!important;flex:0 0 17px!important;
  display:inline-flex!important;align-items:center!important;justify-content:center!important;
  border-radius:50%!important;background:#16a34a!important;color:#fff!important;
  font-size:11px!important;font-weight:900!important;
}
.welcome-bubble{
  display:block!important;width:fit-content!important;max-width:100%!important;
  padding:10px 15px!important;border-radius:5px 17px 17px 17px!important;
  background:linear-gradient(120deg,#f0f4f3,#e8eeee)!important;
  border:1px solid #dce7e3!important;color:#17251e!important;
  font-size:14px!important;line-height:1.42!important;font-weight:500!important;
  box-shadow:0 4px 12px #163e2710!important;overflow-wrap:anywhere!important;
}
@media(max-width:760px){
  .welcome-row{gap:9px!important;margin:1px 0 14px!important}
  .welcome-avatar{width:64px!important;height:64px!important;flex-basis:64px!important}.welcome-avatar img{width:64px!important;height:64px!important}
  .welcome-title{font-size:13px!important;margin-bottom:6px!important}
  .welcome-bubble{font-size:12px!important;padding:9px 11px!important;line-height:1.4!important}
}


/* ===== Météo nationale en temps réel : carte compacte ===== */
.weather-live-card{
  background:linear-gradient(125deg,#087b43 0%,#03462d 100%)!important;
  color:#fff!important;border-radius:20px!important;padding:15px!important;
  box-shadow:0 8px 22px #03462d24!important;border:1px solid #ffffff24!important;
}
.weather-live-head{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:9px}
.weather-live-title{font-size:14px;font-weight:900;line-height:1.25}
.weather-live-status{font-size:9px;color:#d9f7df;background:#ffffff18;border:1px solid #ffffff30;border-radius:20px;padding:4px 7px;white-space:nowrap}
.weather-live-main{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:7px 0 10px}
.weather-live-temp{font-size:37px;font-weight:900;line-height:1}
.weather-live-desc{font-size:11px;color:#e7f6e9;margin-top:5px}
.weather-live-icon{font-size:35px;line-height:1}
.weather-live-stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}
.weather-live-stat{background:#ffffff16;border:1px solid #ffffff20;border-radius:10px;padding:7px 5px;text-align:center;min-width:0}
.weather-live-stat b{display:block;font-size:12px;font-weight:850}
.weather-live-stat span{display:block;font-size:9px;color:#d9f2df;margin-top:2px}
.weather-live-updated{font-size:9px;color:#cce8d3;margin-top:9px}
.weather-forecast-row{display:flex;align-items:center;justify-content:space-between;gap:5px;padding:7px 1px;border-bottom:1px solid #ffffff25;font-size:10px;color:#fff}
.weather-forecast-row:last-child{border-bottom:0}
.weather-forecast-day{width:62px;font-weight:750}
.weather-forecast-icon{width:24px;text-align:center;font-size:16px}
.weather-forecast-rain{flex:1;text-align:center;color:#d8f2e1}
.weather-forecast-temp{width:80px;text-align:right;font-weight:800}
.weather-hourly-line{font-size:10px;line-height:1.8;color:#e8f6ec;padding:2px 0}
div[data-testid="stSelectbox"] label{font-size:10px!important;color:#e9f7ed!important;font-weight:750!important}
.weather-live-card + div{margin-top:0!important}
@media(max-width:760px){
 .weather-live-card{padding:13px!important;border-radius:16px!important}
 .weather-live-temp{font-size:33px}
 .weather-live-stat{padding:6px 3px}
}


/* ===== Refonte institutionnelle AgriChat : hiérarchie, équilibre et lisibilité ===== */
:root{
 --ministry-green:#06472d;--ministry-green-2:#087b43;--ministry-lime:#39bd48;
 --ministry-ink:#183a2b;--ministry-muted:#64786b;--ministry-border:#d9e9de;
}
.stApp{
 background:
   radial-gradient(ellipse at 15% 0%,rgba(209,239,216,.70),transparent 34%),
   linear-gradient(145deg,#f4faf5 0%,#edf6ef 55%,#e7f2e9 100%)!important;
}
.block-container{
 max-width:1840px!important;padding:1rem 1.2rem 2rem!important;
}
div[data-testid="stHorizontalBlock"]{align-items:stretch!important}
div[data-testid="stColumn"]{min-width:0!important}
.profile-topbar{
 display:flex!important;align-items:center!important;justify-content:flex-end!important;
 gap:9px!important;margin:0 0 13px!important;padding:8px 12px!important;
 border:1px solid #d7e8dc!important;border-radius:14px!important;
 background:#ffffffc9!important;box-shadow:0 4px 14px #174c2010!important;
}
.profile-status{
 display:inline-flex!important;align-items:center!important;gap:6px!important;
 padding:6px 10px!important;border-radius:30px!important;background:#edf8ef!important;
 color:#145632!important;border:1px solid #d8ecdc!important;
 font-size:10px!important;font-weight:750!important;white-space:nowrap!important;
}
.profile-status i{width:7px!important;height:7px!important;border-radius:50%!important;background:#20b45a!important;display:inline-block!important}
.profile-top-avatar,.profile-top-fallback{width:38px!important;height:38px!important;flex:0 0 38px!important;border-radius:50%!important;object-fit:cover!important;border:2px solid #cde8d3!important}
.hero-banner{margin-bottom:12px!important;border-radius:18px!important;box-shadow:0 10px 28px #073d251b!important}
.hero-banner img{max-height:300px!important;object-fit:cover!important}
.hero-fallback{min-height:140px!important;padding:24px!important;border-radius:18px!important}
.st-key-left_sidebar{
 min-height:calc(100vh - 150px)!important;height:100%!important;
 border:1px solid #ffffff22!important;border-radius:20px!important;
 box-shadow:0 12px 28px #063b2022!important;
}
.st-key-left_sidebar .brand-desc{font-size:11px!important;line-height:1.55!important}
.st-key-left_sidebar [data-testid="stButton"]>button{
 min-height:43px!important;border-radius:11px!important;font-size:12px!important;
 letter-spacing:.05px!important;
}
.st-key-chat_shell{
 background:rgba(255,255,255,.94)!important;border:1px solid #d8e9dd!important;
 border-radius:20px!important;padding:13px!important;
 box-shadow:0 10px 28px #154b2510!important;
}
.st-key-chat_messages{
 height:430px!important;min-height:430px!important;max-height:430px!important;
 background:linear-gradient(180deg,#fbfefb,#f5faf6)!important;
 border:1px solid #e0ece3!important;border-radius:16px!important;
 padding:18px!important;
}
.st-key-chat_shell [data-testid="stTextInput"] input{
 min-height:48px!important;font-size:14px!important;padding:0 17px!important;
 border:1px solid #d4e5d9!important;box-shadow:0 2px 7px #123e1e08!important;
}
.st-key-chat_shell [data-testid="stFormSubmitButton"] button{
 min-height:48px!important;min-width:52px!important;border-radius:15px!important;
 background:linear-gradient(135deg,#0b9848,#08743a)!important;
 box-shadow:0 5px 12px #087b3c30!important;
}
.st-key-language_switch [data-testid="stButton"]>button{font-size:11px!important}
.right-stack{gap:12px!important}
.right-card{
 border:1px solid #dcebe0!important;border-radius:18px!important;
 box-shadow:0 7px 20px #124b2010!important;padding:14px!important;
}
.card-title{font-size:14px!important;padding:11px 13px!important}
.service{
 border-radius:13px!important;min-height:84px!important;
 border-color:#dceade!important;background:linear-gradient(160deg,#fbfefb,#f0f8f1)!important;
 font-size:10px!important;line-height:1.4!important;
}
.farmer{
 border-radius:18px!important;min-height:150px!important;
 box-shadow:0 8px 22px #064b2b20!important;
}
.footer-note{font-size:10px!important;line-height:1.5!important}
.st-key-mobile_menu_toggle{display:none!important}
.st-key-mobile_menu_toggle button{
 background:linear-gradient(135deg,#0b9848,#08743a)!important;color:white!important;
 border:0!important;border-radius:12px!important;min-width:48px!important;
 min-height:44px!important;box-shadow:0 5px 14px #087b3c35!important;
 font-size:22px!important;
}
@media(min-width:901px){
 .st-key-left_sidebar{display:block!important}
}
@media(max-width:1150px) and (min-width:761px){
 .block-container{padding:.8rem!important}
 .st-key-left_sidebar{padding:14px 10px!important}
 .st-key-left_sidebar .brand-name{font-size:19px!important}
 .st-key-chat_messages{height:400px!important;min-height:400px!important;max-height:400px!important}
 .service{min-height:75px!important}
}
@media(max-width:900px){
 .block-container{padding:.5rem .65rem 1.4rem!important}
 .st-key-mobile_menu_toggle{display:block!important;position:relative!important;z-index:20!important}
 .st-key-left_sidebar{min-height:0!important;height:auto!important;margin-bottom:12px!important}
 .st-key-chat_messages{height:390px!important;min-height:390px!important;max-height:390px!important}
 .profile-topbar{justify-content:center!important;flex-wrap:wrap!important}
 .profile-status{font-size:9px!important}
 .hero-banner img{max-height:190px!important}
}
@media(max-width:600px){
 .block-container{padding:.35rem .4rem 1rem!important}
 .profile-topbar{gap:5px!important;padding:6px!important}
 .profile-status{padding:5px 7px!important;font-size:8px!important}
 .st-key-chat_shell{padding:8px!important;border-radius:15px!important}
 .st-key-chat_messages{height:360px!important;min-height:360px!important;max-height:360px!important;padding:11px!important}
 .welcome-avatar{width:58px!important;height:58px!important;flex-basis:58px!important}
 .welcome-avatar img{width:58px!important;height:58px!important}
 .bubble{font-size:12px!important;max-width:94%!important}
 .services{grid-template-columns:repeat(3,minmax(0,1fr))!important}
 .service{min-height:68px!important;padding:7px 2px!important;font-size:9px!important}
 .service b{font-size:20px!important}
 .farmer strong{font-size:16px!important}
}


.executive-overview{
 margin-top:14px;padding:19px;border-radius:19px;color:#fff;
 background:linear-gradient(118deg,#063e29 0%,#087b43 65%,#159b4d 100%);
 box-shadow:0 10px 25px #064b2b20;border:1px solid #ffffff30;
}
.executive-overview-head{display:flex;justify-content:space-between;align-items:center;gap:12px}
.executive-eyebrow{font-size:9px;font-weight:850;letter-spacing:1.3px;color:#b9edc6;margin-bottom:7px}
.executive-title{font-size:clamp(17px,1.6vw,24px);font-weight:900;line-height:1.2}
.executive-subtitle{font-size:11px;line-height:1.5;color:#e1f4e6;margin-top:6px;max-width:590px}
.executive-mark{font-size:34px;flex:0 0 auto;background:#ffffff17;border:1px solid #ffffff30;border-radius:15px;padding:8px}
.executive-metrics{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:16px}
.executive-metric{background:#ffffff15;border:1px solid #ffffff27;border-radius:12px;padding:10px;min-width:0}
.executive-metric span,.executive-metric small{display:block;color:#d8f1df;font-size:9px;line-height:1.4}
.executive-metric b{display:block;font-size:17px;line-height:1.35;margin:3px 0}
.workspace-section-title{display:flex;justify-content:space-between;align-items:center;gap:8px;margin:17px 2px 9px;color:#164c2d;font-size:12px;font-weight:900}
.workspace-section-title small{font-size:9px;color:#718778;font-weight:700}
.workspace-tiles{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}
.workspace-tile{display:grid;grid-template-columns:35px minmax(0,1fr);column-gap:9px;align-items:center;padding:11px;border-radius:13px;border:1px solid #dcebe0;background:linear-gradient(145deg,#fff,#f5faf6);box-shadow:0 3px 10px #164b2208}
.workspace-tile>span{grid-row:span 2;display:grid;place-items:center;width:35px;height:35px;border-radius:11px;background:#e9f7ec;font-size:20px}
.workspace-tile b{font-size:11px;color:#17482c}
.workspace-tile small{font-size:9px;line-height:1.4;color:#6a7e70}
.workspace-note{font-size:9px;line-height:1.5;color:#6d8072;margin:10px 2px 0}
@media(max-width:600px){
 .executive-overview{padding:13px;border-radius:15px}
 .executive-title{font-size:17px}
 .executive-metrics{gap:5px}
 .executive-metric{padding:7px 5px}
 .executive-metric b{font-size:14px}
 .executive-metric span,.executive-metric small{font-size:8px}
 .workspace-tiles{gap:7px}
 .workspace-tile{padding:8px;grid-template-columns:29px minmax(0,1fr);column-gap:7px}
 .workspace-tile>span{width:29px;height:29px;font-size:17px}
 .workspace-tile b{font-size:10px}
 .workspace-tile small{font-size:8px}
}

</style>
"""
st.markdown(STYLE.replace("__CHAT_BG__", CHAT_BG_B64), unsafe_allow_html=True)

# --------------------------- MENU HAMBURGER RESPONSIVE ---------------------------
st.markdown(r"""
<style>
/* Le bouton hamburger est réservé aux écrans tactiles et aux petites fenêtres. */
.st-key-mobile_menu_toggle{display:none!important;margin:0 0 10px 0!important;width:max-content!important}
.st-key-mobile_menu_toggle [data-testid="stButton"]{width:auto!important}
.st-key-mobile_menu_toggle button{
  width:48px!important;min-width:48px!important;height:44px!important;min-height:44px!important;
  padding:0!important;border:0!important;border-radius:12px!important;
  background:linear-gradient(145deg,#159447,#05652f)!important;color:#fff!important;
  font-size:25px!important;font-weight:800!important;line-height:1!important;
  box-shadow:0 5px 14px #064b2938!important;
}
.st-key-mobile_menu_toggle button:hover{
  background:linear-gradient(145deg,#20ad52,#08753a)!important;
  transform:translateY(-1px)!important;
}
.st-key-mobile_menu_toggle button:focus{outline:3px solid #a7e6b8!important;outline-offset:2px!important}
@media(max-width:900px){
  .st-key-mobile_menu_toggle{display:block!important}
  .st-key-left_sidebar{width:100%!important;max-width:100%!important;margin-bottom:10px!important}
}
</style>
""", unsafe_allow_html=True)

# --------------------------- SERVICES / AGENT ---------------------------

def save_callback_request(name, phone, reason):
    record = {
        "date": datetime.now(ZoneInfo("Africa/Dakar")).isoformat(),
        "name": name, "phone": phone, "reason": reason
    }
    with open(REQUESTS_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


class BgeM3Embeddings(Embeddings):
    """BGE-M3 (1024 dimensions) via une API d'embeddings compatible OpenAI."""

    def _embed(self, inputs):
        if isinstance(inputs, str):
            inputs = [inputs]

        # Mode Cloudflare Workers AI (endpoint natif /ai/run) ou mode compatible OpenAI.
        native_cloudflare = EMBED_BASE_URL.endswith("/ai/run")

        if native_cloudflare:
            url = f"{EMBED_BASE_URL}/{EMBED_MODEL}"
            payload = {"text": inputs}
        else:
            url = f"{EMBED_BASE_URL}/embeddings"
            payload = {"model": EMBED_MODEL, "input": inputs}

        response = requests.post(
            url,
            headers={
                "Authorization": f"Bearer {EMBED_API_KEY}",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=180,
        )

        if response.status_code in (401, 403):
            raise RuntimeError(
                f"EMBED_API_KEY refusée ({response.status_code}). "
                f"Détail : {response.text[:200]}"
            )
        if response.status_code == 402:
            raise RuntimeError(
                "Crédits insuffisants chez le fournisseur d'embeddings (402)."
            )
        if response.status_code == 404:
            raise RuntimeError(
                f"Endpoint ou modèle introuvable (404) : {url}"
            )

        response.raise_for_status()
        body = response.json()

        if native_cloudflare:
            vectors = (body.get("result") or {}).get("data")
            if not isinstance(vectors, list) or not vectors:
                raise RuntimeError(f"Réponse Cloudflare invalide : {str(body)[:300]}")
            return vectors

        data = body.get("data")
        if not isinstance(data, list) or not data:
            raise RuntimeError(f"Réponse d'embedding invalide : {str(body)[:300]}")
        data = sorted(data, key=lambda item: item.get("index", 0))
        return [item["embedding"] for item in data]

    def embed_query(self, text: str):
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Le texte à vectoriser est vide.")
        return self._embed(text)[0]

    def embed_documents(self, texts):
        return self._embed(list(texts)) if texts else []


@st.cache_resource(show_spinner="Connexion à BGE-M3, Qdrant et au modèle de chat...")
def initialize_agent():
    """
    Initialise AgriChat Sénégal AI :
    BGE-M3 (API embeddings) + Qdrant Cloud + LLM (Groq, API compatible OpenAI) + LangGraph.
    """
    state = {
        "agent": None,
        "vectorstore": None,
        "ollama_ok": False,   # = configuration présente
        "gemma_ok": False,    # = LLM de chat opérationnel
        "bge_ok": False,
        "qdrant_ok": False,
        "agent_ok": False,
        "points": 0,
        "errors": []
    }

    # 1. Vérifier les paramètres indispensables
    if not EMBED_API_KEY:
        state["errors"].append("EMBED_API_KEY est absent des Secrets Streamlit.")
        return state
    if not LLM_API_KEY:
        state["errors"].append("LLM_API_KEY est absent des Secrets Streamlit.")
        return state
    if not QDRANT_URL or not QDRANT_API_KEY:
        state["errors"].append("QDRANT_URL ou QDRANT_API_KEY est absent des Secrets Streamlit.")
        return state
    state["ollama_ok"] = True

    # 2. Imports des composants nécessaires
    try:
        from qdrant_client import QdrantClient
        from langchain_qdrant import QdrantVectorStore
        from langchain_openai import ChatOpenAI
        from langchain.tools import tool
        from langchain.agents import create_agent
        from langgraph.checkpoint.memory import InMemorySaver
    except Exception as exc:
        state["errors"].append(f"Import des bibliothèques : {type(exc).__name__}: {exc}")
        return state

    # 3. Initialiser et tester BGE-M3
    try:
        embeddings = BgeM3Embeddings()

        test_vector = embeddings.embed_query(
            "Agriculture et développement rural au Sénégal"
        )

        if not test_vector:
            raise RuntimeError("BGE-M3 n'a retourné aucun vecteur.")

        state["bge_ok"] = True

    except Exception as exc:
        state["errors"].append(f"BGE-M3 : {type(exc).__name__}: {exc}")
        return state

    # 4. Connexion à la collection Qdrant existante
    try:
        client = QdrantClient(
            url=QDRANT_URL,
            api_key=QDRANT_API_KEY,
            timeout=60,
            check_compatibility=False
        )

        collection_names = [
            item.name for item in client.get_collections().collections
        ]

        if COLLECTION not in collection_names:
            raise RuntimeError(
                f"Collection '{COLLECTION}' introuvable. "
                f"Collections disponibles : {collection_names}"
            )

        collection_info = client.get_collection(COLLECTION)
        state["points"] = collection_info.points_count or 0

        vectorstore = QdrantVectorStore.from_existing_collection(
            embedding=embeddings,
            collection_name=COLLECTION,
            url=QDRANT_URL,
            api_key=QDRANT_API_KEY
        )

        state["vectorstore"] = vectorstore
        state["qdrant_ok"] = True

    except Exception as exc:
        state["errors"].append(f"Qdrant : {type(exc).__name__}: {exc}")
        return state

    # 5. Initialiser le LLM (API compatible OpenAI : Groq par défaut)
    try:
        llm = ChatOpenAI(
            model=MODEL_CHAT,
            base_url=LLM_BASE_URL,
            api_key=LLM_API_KEY,
            temperature=0.2,
            timeout=120,
            max_retries=2
        )

        test_response = llm.invoke(
            "Réponds simplement : AgriChat Sénégal est opérationnel."
        )

        if not getattr(test_response, "content", None):
            raise RuntimeError("Le LLM n'a retourné aucune réponse.")

        state["gemma_ok"] = True

    except Exception as exc:
        state["errors"].append(f"LLM : {type(exc).__name__}: {exc}")
        # Aide : lister les modèles réellement accessibles avec cette clé.
        try:
            models_response = requests.get(
                f"{LLM_BASE_URL}/models",
                headers={"Authorization": f"Bearer {LLM_API_KEY}"},
                timeout=30,
            )
            models_response.raise_for_status()
            ids = sorted(
                m.get("id", "") for m in models_response.json().get("data", [])
            )
            state["errors"].append(
                "Modèles accessibles avec votre clé (copiez-en un dans LLM_MODEL) : "
                + ", ".join(ids)
            )
        except Exception as list_exc:
            state["errors"].append(
                f"Liste des modèles indisponible : {type(list_exc).__name__}: {list_exc}"
            )
        return state

    # 6. Créer l'outil de recherche documentaire et l'agent
    try:
        @tool
        def rechercher_connaissances_agricoles(question: str) -> str:
            """Recherche des informations agricoles dans la collection documentaire AgriChat Sénégal."""
            if not question or not question.strip():
                return "Veuillez saisir une question agricole."

            try:
                documents = vectorstore.similarity_search(
                    question.strip(),
                    k=RAG_TOP_K
                )

                if not documents:
                    return "Aucun document pertinent trouvé dans la base documentaire agricole."

                passages = []
                for index, document in enumerate(documents, start=1):
                    source = document.metadata.get("source", "Source non précisée")
                    passages.append(
                        f"DOCUMENT {index}\n"
                        f"Source : {source}\n"
                        f"Contenu : {document.page_content}"
                    )

                return "\n\n".join(passages)

            except Exception as exc:
                return f"Erreur de recherche documentaire : {type(exc).__name__}: {exc}"

        system_prompt = """
Tu es AgriChat Sénégal AI, un assistant intelligent spécialisé
dans l'agriculture et le développement rural au Sénégal.

Tes missions :
- Accompagner les agriculteurs sénégalais.
- Informer sur les cultures, les sols, les semences et la fertilisation.
- Expliquer les maladies des plantes et les méthodes de prévention.
- Conseiller sur l'irrigation et les pratiques agricoles durables.
- Aider les utilisateurs à retrouver les informations agricoles disponibles.

Règles :
1. Utilise l'outil de recherche documentaire pour les questions liées
   aux informations contenues dans la base agricole.
2. Ne prétends pas qu'une information figure dans les documents
   si elle n'a pas été retrouvée.
3. Ne fabrique jamais de statistiques, de prix ou de références.
4. Distingue clairement les informations retrouvées des connaissances générales.
5. Réponds dans la langue de l'utilisateur : français, wolof ou anglais.
6. Utilise un langage simple, pédagogique et professionnel.
7. Pour les situations phytosanitaires ou vétérinaires complexes,
   recommande de consulter un spécialiste compétent.
"""

        agent = create_agent(
            model=llm,
            tools=[rechercher_connaissances_agricoles],
            system_prompt=system_prompt,
            checkpointer=InMemorySaver()
        )

        state["agent"] = agent
        state["agent_ok"] = True

    except Exception as exc:
        state["errors"].append(f"Agent LangGraph : {type(exc).__name__}: {exc}")
        return state

    return state


# --------------------------- SESSION ---------------------------
if "language" not in st.session_state:
    st.session_state.language = "Français"
if "messages" not in st.session_state:
    st.session_state.messages = []
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())
if "active_page" not in st.session_state:
    st.session_state.active_page = "Discussion (Chatbot)"
if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None
if "processed_user_count" not in st.session_state:
    st.session_state.processed_user_count = 0
if "mobile_menu_open" not in st.session_state:
    st.session_state.mobile_menu_open = False

services = initialize_agent()
ONLINE = (
    services["ollama_ok"] and services["gemma_ok"] and services["bge_ok"]
    and services["qdrant_ok"] and services["agent_ok"]
)
lang = LANGS[st.session_state.language]

# --------------------------- HERO VISUEL PRINCIPAL ---------------------------
HERO_IMAGE = Path(__file__).resolve().parent / "agrichat_hero_banner.png"

if HERO_IMAGE.exists():
    hero_b64 = base64.b64encode(HERO_IMAGE.read_bytes()).decode("ascii")
    st.markdown(
        f"""
        <div class="hero-banner">
          <img src="data:image/png;base64,{hero_b64}"
               alt="AgriChat Sénégal AI — Assistant agricole intelligent">
        </div>
        """,
        unsafe_allow_html=True
    )
else:
    st.markdown(
        """
        <div class="hero-fallback">
          <div class="hero-fallback-title">🌱 AgriChat Sénégal AI</div>
          <div class="hero-fallback-sub">Assistant Agricole Intelligent • Français | Wolof | English</div>
        </div>
        """,
        unsafe_allow_html=True
    )

# --------------------------- IDENTITÉ DU COMPTE ---------------------------
if PROFILE_DATA_URI:
    _profile_markup = f'<img class="profile-top-avatar" src="{PROFILE_DATA_URI}" alt="Photo de Dieng Ibrahima">'
else:
    _profile_markup = '<div class="profile-top-fallback">DI</div>'

st.markdown(
    f"""
    <div class="profile-topbar">
      <span class="profile-status"><i></i> Assistant agricole disponible</span>
      <span class="profile-status">🇸🇳 Sénégal Digital Agriculture</span>
      {_profile_markup}
    </div>
    """,
    unsafe_allow_html=True
)

# --------------------------- NAVIGATION LATÉRALE ---------------------------
# Sur ordinateur, le menu reste toujours visible. Sur mobile/tablette, il est
# fermé par défaut et s'ouvre/ se ferme avec le bouton hamburger.
if st.button("✕" if st.session_state.mobile_menu_open else "☰", key="mobile_menu_toggle", help="Ouvrir ou fermer le menu de navigation"):
    st.session_state.mobile_menu_open = not st.session_state.mobile_menu_open
    st.rerun()

if not st.session_state.mobile_menu_open:
    st.markdown("""<style>@media(max-width:900px){.st-key-left_sidebar{display:none!important;}}</style>""", unsafe_allow_html=True)

left, center, right = st.columns([0.82, 2.55, 1.08], gap="small")

PAGES = [
    ("Discussion (Chatbot)", "⌂"), ("Conseils agricoles", "🌱"),
    ("Élevage", "🐄"), ("Maladies des cultures", "🌿"),
    ("Météo & Alerte", "🌤️"), ("Calendrier agricole", "▦"),
    ("Prix des marchés", "▥"), ("Documents & Guides", "▤"),
    ("À propos", "ⓘ")
]

with left:
    with st.container(key="left_sidebar"):
        st.markdown("""
        <div class="brand">
          <div class="brand-icon">🌱</div>
          <div><div class="brand-name">AgriChat<br>Sénégal AI <span class="version">v2.0</span></div></div>
        </div>
        <div class="brand-desc">
          Assistant intelligent pour l'agriculture, l'élevage et la souveraineté alimentaire
        </div>
        """, unsafe_allow_html=True)

        for label, icon in PAGES:
            active = st.session_state.active_page == label
            if st.button(
                f"{icon}   {label}",
                key=f"nav_{label}",
                use_container_width=True,
                type="primary" if active else "secondary"
            ):
                st.session_state.active_page = label
                st.session_state.mobile_menu_open = False
                st.rerun()

        st.markdown("""
        <div class="left-foot" aria-label="Illustration agricole du Sénégal">
          <svg viewBox="0 0 320 205" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">
            <defs>
              <linearGradient id="skyAgri" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0" stop-color="#0a6338"/><stop offset=".55" stop-color="#d9a64b"/><stop offset="1" stop-color="#f7d887"/>
              </linearGradient>
              <linearGradient id="fieldAgri" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0" stop-color="#6fb52d"/><stop offset="1" stop-color="#164d24"/>
              </linearGradient>
            </defs>
            <rect width="320" height="205" fill="url(#skyAgri)"/>
            <circle cx="246" cy="91" r="25" fill="#ffe49a" opacity=".8"/>
            <path d="M0 139 Q70 111 135 140 T320 132 V205 H0Z" fill="#477e29"/>
            <path d="M0 153 Q85 127 160 151 T320 147 V205 H0Z" fill="url(#fieldAgri)"/>
            <g stroke="#b2d94d" stroke-width="2" opacity=".9">
              <path d="M8 205l25-45m8 45 22-49m17 49 18-42m25 42 18-49m18 49 18-43m23 43 20-50m19 50 18-42m15 42 17-48"/>
            </g>
            <path d="M154 158 Q160 127 155 103 Q149 85 132 75 Q145 79 157 93 Q152 65 160 44 Q166 71 165 91 Q180 70 199 67 Q180 83 168 106 Q167 133 176 158Z" fill="#173d20"/>
            <g fill="#174b25">
              <ellipse cx="159" cy="49" rx="49" ry="19"/><ellipse cx="123" cy="61" rx="34" ry="14"/>
              <ellipse cx="198" cy="59" rx="35" ry="15"/><ellipse cx="145" cy="36" rx="29" ry="13"/><ellipse cx="184" cy="37" rx="32" ry="13"/>
            </g>
            <path d="M0 178 Q75 166 145 183 T320 174 V205 H0Z" fill="#0b4c27"/>
            <path d="M0 184 Q95 169 180 187 T320 181 V205 H0Z" fill="#087a38"/>
            <path d="M0 192 Q90 178 180 195 T320 189 V205 H0Z" fill="#f3d22d"/>
            <path d="M0 199 Q90 187 180 202 T320 197 V205 H0Z" fill="#d83b32"/>
            <path d="M62 183l4 9 10 1-8 6 3 9-9-5-9 5 3-9-8-6 10-1Z" fill="#087a38"/>
          </svg>
          <div class="left-foot-caption">Le numérique au service de l’agriculture sénégalaise 🇸🇳</div>
        </div>
        """, unsafe_allow_html=True)

with center:
    if st.session_state.active_page == "Discussion (Chatbot)":
        submitted = False
        typed_prompt = ""

        with st.container(key="chat_shell"):
            with st.container(height=520, key="chat_messages"):
                if not st.session_state.messages:
                    st.markdown(f"""
                    <div class="welcome-row">
                      <div class="welcome-avatar" aria-label="Assistant robot"><img src="data:image/webp;base64,{ROBOT_DATA_URI}" alt="Robot AgriChat Sénégal AI"></div>
                      <div class="welcome-content">
                        <div class="welcome-title">
                          AgriChat Sénégal AI
                          <span class="welcome-verified" aria-label="Assistant actif">✓</span>
                        </div>
                        <div class="welcome-bubble">{html.escape(lang['welcome'])}</div>
                      </div>
                    </div>
                    """, unsafe_allow_html=True)

                    st.markdown('<div class="quick-title">Explorez les services AgriChat :</div>', unsafe_allow_html=True)
                    quick_cols = st.columns(5, gap="small")
                    for i, quick_prompt in enumerate(lang["quick"]):
                        with quick_cols[i]:
                            with st.container(border=True):
                                card_image = SERVICE_CARD_IMAGES[i]
                                if card_image.exists():
                                    st.image(str(card_image), use_container_width=True)
                                else:
                                    st.markdown("<div class='service-image-fallback'>🌱</div>", unsafe_allow_html=True)
                                if st.button(
                                    quick_prompt,
                                    key=f"quick_{st.session_state.language}_{i}",
                                    use_container_width=True
                                ):
                                    st.session_state.pending_prompt = quick_prompt
                                    st.rerun()

                for message in st.session_state.messages:
                    if message["role"] == "user":
                        st.markdown(f"""
                        <div class="chat-line user">
                          <div class="bubble user">
                            {html.escape(message['content'])}
                            <div class="timestamp">{message.get('time','')}</div>
                          </div>
                          {f'<img class="avatar-photo" src="{PROFILE_DATA_URI}" alt="Dieng Ibrahima">' if PROFILE_DATA_URI else '<div class="profile-top-fallback">DI</div>'}
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                        <div class="chat-line">
                          <div class="avatar">🤖</div>
                          <div class="bubble bot">
                            <div class="bot-name">AgriChat Sénégal AI</div>
                            {html.escape(message['content']).replace(chr(10), '<br>')}
                            <div class="timestamp">{message.get('time','')}</div>
                          </div>
                        </div>
                        """, unsafe_allow_html=True)

                pending_count = sum(1 for m in st.session_state.messages if m["role"] == "user")
                processed_count = st.session_state.get("processed_user_count", 0)
                if pending_count > processed_count:
                    st.markdown("""
                    <div class="chat-line">
                      <div class="avatar">🤖</div>
                      <div>
                        <div class="bot-name">Ndiaga écrit</div>
                        <div class="typing-bubble" aria-label="Dieng Ibrahima est en train d’écrire"><i></i><i></i><i></i></div>
                      </div>
                    </div>
                    """, unsafe_allow_html=True)

            with st.form("chat_composer", clear_on_submit=True, border=False):
                input_col, send_col = st.columns([8, 1])
                with input_col:
                    typed_prompt = st.text_input(
                        "Votre message",
                        placeholder=lang["placeholder"],
                        label_visibility="collapsed",
                        key="chat_message_input"
                    )
                with send_col:
                    submitted = st.form_submit_button("➤", use_container_width=True)


        # Tableau de bord d'accueil : rend la zone centrale utile et équilibrée.
        if not st.session_state.messages:
            st.markdown("""
            <section class="executive-overview">
              <div class="executive-overview-head">
                <div>
                  <div class="executive-eyebrow">ESPACE DE PILOTAGE AGRICOLE</div>
                  <div class="executive-title">L’agriculture sénégalaise, mieux informée.</div>
                  <div class="executive-subtitle">Un point d’accès intelligent aux informations, aux conseils et aux ressources agricoles.</div>
                </div>
                <div class="executive-mark">🇸🇳</div>
              </div>
              <div class="executive-metrics">
                <div class="executive-metric"><span>Couverture météo</span><b>14 régions</b><small>Prévisions régionales</small></div>
                <div class="executive-metric"><span>Accès linguistique</span><b>3 langues</b><small>Français · Wolof · English</small></div>
                <div class="executive-metric"><span>Horizon météo</span><b>7 jours</b><small>Prévisions quotidiennes</small></div>
              </div>
            </section>
            <div class="workspace-section-title">
              <span>Explorez les domaines d’accompagnement</span>
              <small>Accès rapide</small>
            </div>
            <div class="workspace-tiles">
              <div class="workspace-tile"><span>🌱</span><b>Production végétale</b><small>Itinéraires techniques, sols, semences et fertilisation</small></div>
              <div class="workspace-tile"><span>🐄</span><b>Élevage</b><small>Conduite d’élevage et santé animale</small></div>
              <div class="workspace-tile"><span>🛡️</span><b>Protection des cultures</b><small>Prévention des maladies et ravageurs</small></div>
              <div class="workspace-tile"><span>📚</span><b>Ressources agricoles</b><small>Recherche dans les guides et documents disponibles</small></div>
            </div>
            <div class="workspace-note">ℹ️ Les réponses constituent une aide à l’orientation. Les décisions techniques et phytosanitaires doivent être validées par les services compétents.</div>
            """, unsafe_allow_html=True)

        # Traitement des questions saisies ou choisies parmi les suggestions.
        prompt = None
        if st.session_state.pending_prompt:
            prompt = st.session_state.pending_prompt.strip()
            st.session_state.pending_prompt = None
        elif submitted and typed_prompt and typed_prompt.strip():
            prompt = typed_prompt.strip()

        if prompt:
            st.session_state.messages.append({
                "role": "user",
                "content": prompt,
                "time": datetime.now(ZoneInfo("Africa/Dakar")).strftime("%H:%M")
            })
            st.rerun()

        user_count = sum(1 for m in st.session_state.messages if m["role"] == "user")
        if user_count > st.session_state.processed_user_count:
            question = next(
                m["content"] for m in reversed(st.session_state.messages)
                if m["role"] == "user"
            )

            if not ONLINE:
                answer = (
                    "Je ne suis pas encore connecté à mon moteur IA. "
                    "Ouvrez le « Diagnostic des connexions » en bas de page "
                    "pour voir l'erreur exacte."
                )
            else:
                try:
                    instruction = lang["instruction"]
                    user_message = (
                        f"[LANGUE DE RÉPONSE : {st.session_state.language}. "
                        f"{instruction}]\n\n{question}"
                    )

                    result = services["agent"].invoke(
                        {"messages": [{"role": "user", "content": user_message}]},
                        config={
                            "configurable": {
                                "thread_id": st.session_state.thread_id
                            }
                        }
                    )

                    answer = ""
                    result_messages = result.get("messages", [])

                    for msg in reversed(result_messages):
                        if getattr(msg, "type", "") == "ai":
                            content = getattr(msg, "content", "")

                            if isinstance(content, str) and content.strip():
                                answer = content.strip()
                                break

                            elif isinstance(content, list):
                                text_parts = [
                                    part.get("text", "")
                                    for part in content
                                    if isinstance(part, dict)
                                    and part.get("type") == "text"
                                ]
                                answer = "\n".join(
                                    part for part in text_parts if part.strip()
                                ).strip()
                                if answer:
                                    break

                    if not answer:
                        answer = "Je n'ai pas réussi à produire une réponse. Réessayez."

                except Exception as exc:
                    answer = (
                        f"Une erreur est survenue pendant la génération : "
                        f"{type(exc).__name__}: {exc}"
                    )

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "time": datetime.now(ZoneInfo("Africa/Dakar")).strftime("%H:%M")
            })
            st.session_state.processed_user_count = user_count
            st.rerun()

        if st.session_state.messages and st.button("🗑️ Effacer la conversation", key="clear_chat"):
            st.session_state.messages = []
            st.session_state.thread_id = str(uuid.uuid4())
            st.session_state.processed_user_count = 0
            st.rerun()

    elif st.session_state.active_page == "Conseils agricoles":
        st.markdown("## 🌱 Conseils agricoles")
        st.write("Posez une question sur les cultures, les sols, les semences, la fertilisation, l'irrigation ou les ravageurs.")
        q = st.text_area("Votre question", placeholder="Ex. : Comment préparer le sol pour la culture de l'arachide ?")
        if st.button("Demander à Dieng Ibrahima", type="primary") and q.strip():
            st.session_state.pending_prompt = q.strip()
            st.session_state.active_page = "Discussion (Chatbot)"
            st.rerun()

    elif st.session_state.active_page == "Élevage":
        st.markdown("## 🐄 Élevage et santé animale")
        q = st.text_area("Décrivez votre question sur l'élevage")
        if st.button("Interroger Dieng Ibrahima", type="primary") and q.strip():
            st.session_state.pending_prompt = q.strip()
            st.session_state.active_page = "Discussion (Chatbot)"
            st.rerun()

    elif st.session_state.active_page == "Maladies des cultures":
        st.markdown("## 🍃 Maladies et ravageurs")
        q = st.text_area("Décrivez les symptômes observés, la culture et votre commune")
        if st.button("Demander une orientation", type="primary") and q.strip():
            st.session_state.pending_prompt = q.strip()
            st.session_state.active_page = "Discussion (Chatbot)"
            st.rerun()

    elif st.session_state.active_page == "Météo & Alerte":
        st.markdown("## 🌤️ Météo agricole et alertes")
        st.info("Aucune API météo temps réel n'est connectée dans cette version. Les réponses documentaires ne remplacent pas une prévision actualisée.")
        q = st.text_input("Votre commune et votre question météo")
        if st.button("Demander à Ndiaga") and q.strip():
            st.session_state.pending_prompt = q.strip()
            st.session_state.active_page = "Discussion (Chatbot)"
            st.rerun()

    elif st.session_state.active_page == "Calendrier agricole":
        st.markdown("## 🗓️ Calendrier agricole")
        q = st.text_area("Culture, région et période concernées")
        if st.button("Consulter le calendrier") and q.strip():
            st.session_state.pending_prompt = q.strip()
            st.session_state.active_page = "Discussion (Chatbot)"
            st.rerun()

    elif st.session_state.active_page == "Prix des marchés":
        st.markdown("## 📊 Prix des marchés")
        st.info("Les prix ne sont pas affichés comme données en temps réel sans source de marché actualisée.")
        q = st.text_input("Produit et marché concernés")
        if st.button("Demander à Dieng Ibrahima") and q.strip():
            st.session_state.pending_prompt = q.strip()
            st.session_state.active_page = "Discussion (Chatbot)"
            st.rerun()

    elif st.session_state.active_page == "Documents & Guides":
        st.markdown("## 📄 Documents et guides")
        st.write("Interrogez les documents agricoles indexés dans la base Qdrant.")
        q = st.text_input("Que souhaitez-vous retrouver dans les guides ?")
        if st.button("Rechercher dans les documents") and q.strip():
            st.session_state.pending_prompt = q.strip()
            st.session_state.active_page = "Discussion (Chatbot)"
            st.rerun()

    elif st.session_state.active_page == "À propos":
        st.markdown("## ℹ️ À propos d'AgriChat Sénégal AI")
        st.write("Prototype d'assistant conversationnel agricole multilingue développé avec Streamlit, BGE-M3, Qdrant, LangGraph et un modèle de langage via API compatible OpenAI.")
        st.warning("Ce prototype n'est pas présenté comme un service officiellement agréé par le Ministère. Les recommandations doivent être vérifiées par les services techniques compétents.")



# --------------------------- MÉTÉO EN DIRECT : 14 RÉGIONS DU SÉNÉGAL ---------------------------
SENEGAL_REGIONS = {
    "Dakar": {"lat": 14.7167, "lon": -17.4677},
    "Diourbel": {"lat": 14.65, "lon": -16.23},
    "Fatick": {"lat": 14.34, "lon": -16.41},
    "Kaffrine": {"lat": 14.1059, "lon": -15.5508},
    "Kaolack": {"lat": 14.15, "lon": -16.07},
    "Kédougou": {"lat": 12.56, "lon": -12.18},
    "Kolda": {"lat": 12.89, "lon": -14.95},
    "Louga": {"lat": 15.61, "lon": -16.22},
    "Matam": {"lat": 15.65, "lon": -13.26},
    "Saint-Louis": {"lat": 16.03, "lon": -16.50},
    "Sédhiou": {"lat": 12.71, "lon": -15.56},
    "Tambacounda": {"lat": 13.77, "lon": -13.67},
    "Thiès": {"lat": 14.79, "lon": -16.93},
    "Ziguinchor": {"lat": 12.56, "lon": -16.27},
}

WEATHER_CODES = {
    0: ("☀️", "Ciel dégagé"),
    1: ("🌤️", "Principalement dégagé"),
    2: ("⛅", "Partiellement nuageux"),
    3: ("☁️", "Couvert"),
    45: ("🌫️", "Brouillard"),
    48: ("🌫️", "Brouillard givrant"),
    51: ("🌦️", "Bruine légère"),
    53: ("🌦️", "Bruine modérée"),
    55: ("🌧️", "Bruine dense"),
    56: ("🌧️", "Bruine verglaçante légère"),
    57: ("🌧️", "Bruine verglaçante dense"),
    61: ("🌦️", "Pluie faible"),
    63: ("🌧️", "Pluie modérée"),
    65: ("🌧️", "Pluie forte"),
    66: ("🌧️", "Pluie verglaçante faible"),
    67: ("🌧️", "Pluie verglaçante forte"),
    71: ("🌨️", "Neige faible"),
    73: ("🌨️", "Neige modérée"),
    75: ("❄️", "Neige forte"),
    77: ("🌨️", "Grains de neige"),
    80: ("🌦️", "Averses faibles"),
    81: ("🌧️", "Averses modérées"),
    82: ("⛈️", "Averses violentes"),
    85: ("🌨️", "Averses de neige faibles"),
    86: ("❄️", "Averses de neige fortes"),
    95: ("⛈️", "Orage"),
    96: ("⛈️", "Orage et grêle faible"),
    99: ("⛈️", "Orage et grêle forte"),
}

def weather_description(code):
    try:
        return WEATHER_CODES.get(int(code), ("🌡️", "Conditions variables"))
    except (TypeError, ValueError):
        return ("🌡️", "Conditions variables")


@st.cache_data(ttl=600, show_spinner=False)
def fetch_senegal_weather():
    """Récupère en un seul appel les conditions et prévisions des 14 capitales régionales.
    Le cache de 10 minutes évite de solliciter inutilement le fournisseur météo.
    """
    names = list(SENEGAL_REGIONS.keys())
    latitudes = ",".join(str(SENEGAL_REGIONS[name]["lat"]) for name in names)
    longitudes = ",".join(str(SENEGAL_REGIONS[name]["lon"]) for name in names)

    params = {
        "latitude": latitudes,
        "longitude": longitudes,
        "current": (
            "temperature_2m,relative_humidity_2m,apparent_temperature,"
            "precipitation,weather_code,wind_speed_10m"
        ),
        "hourly": "temperature_2m,precipitation_probability,precipitation,weather_code",
        "daily": (
            "weather_code,temperature_2m_max,temperature_2m_min,"
            "precipitation_sum,precipitation_probability_max,wind_speed_10m_max"
        ),
        "forecast_days": 7,
        "timezone": "Africa/Dakar",
        "wind_speed_unit": "kmh",
    }
    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params=params,
        timeout=25,
        headers={"User-Agent": "AgriChat-Senegal-AI/2.0"},
    )
    response.raise_for_status()
    payload = response.json()

    # Open-Meteo renvoie une liste JSON lorsque plusieurs coordonnées sont demandées.
    if isinstance(payload, dict):
        payload = [payload]

    result = {}
    for index, name in enumerate(names):
        if index < len(payload):
            result[name] = payload[index]
    return result


def render_weather_card():
    """Fragment autonome : rafraîchit l'affichage sans relancer tout l'agent IA."""
    import html as _html
    from datetime import datetime as _datetime
    from zoneinfo import ZoneInfo as _ZoneInfo

    st.markdown(
        '<div class="weather-live-head">'
        '<div class="weather-live-title">🌦️ Météo nationale du Sénégal</div>'
        '<div class="weather-live-status">● EN DIRECT</div></div>',
        unsafe_allow_html=True,
    )

    region_names = list(SENEGAL_REGIONS.keys())
    selected_region = st.selectbox(
        "Choisir une région",
        region_names,
        index=region_names.index("Thiès"),
        key="weather_selected_region",
        label_visibility="visible",
    )

    try:
        all_weather = fetch_senegal_weather()
        weather = all_weather.get(selected_region)

        if not weather or not weather.get("current"):
            raise RuntimeError("Aucune donnée météo reçue pour cette région.")

        current = weather["current"]
        icon, description = weather_description(current.get("weather_code"))
        temp = current.get("temperature_2m")
        feels = current.get("apparent_temperature")
        humidity = current.get("relative_humidity_2m")
        wind = current.get("wind_speed_10m")
        rain = current.get("precipitation")

        temp_text = f"{round(temp)}°C" if temp is not None else "—"
        feels_text = f"{round(feels)}°C" if feels is not None else "—"
        humidity_text = f"{round(humidity)}%" if humidity is not None else "—"
        wind_text = f"{round(wind)} km/h" if wind is not None else "—"
        rain_text = f"{rain:.1f} mm" if isinstance(rain, (int, float)) else "—"

        st.markdown(
            f"""
            <div class="weather-live-card"><div class="weather-live-main">
              <div>
                <div class="weather-live-temp">{temp_text}</div>
                <div class="weather-live-desc">{icon} {_html.escape(description)}</div>
                <div class="weather-live-desc">Ressenti : {feels_text}</div>
              </div>
              <div class="weather-live-icon">{icon}</div>
            </div>
            <div class="weather-live-stats">
              <div class="weather-live-stat"><b>{humidity_text}</b><span>Humidité</span></div>
              <div class="weather-live-stat"><b>{wind_text}</b><span>Vent</span></div>
              <div class="weather-live-stat"><b>{rain_text}</b><span>Pluie</span></div>
            </div></div>
            """,
            unsafe_allow_html=True,
        )

        now_label = _datetime.now(_ZoneInfo("Africa/Dakar")).strftime("%d/%m/%Y à %H:%M:%S")
        st.markdown(
            f'<div class="weather-live-updated">📍 {_html.escape(selected_region)}, Sénégal'
            f' · Actualisation écran : {now_label}</div>',
            unsafe_allow_html=True,
        )

        hourly = weather.get("hourly", {})
        hourly_times = hourly.get("time", [])
        hourly_temps = hourly.get("temperature_2m", [])
        hourly_probs = hourly.get("precipitation_probability", [])
        hourly_codes = hourly.get("weather_code", [])
        current_time = str(current.get("time", ""))[:13]
        next_indices = [
            i for i, t in enumerate(hourly_times)
            if str(t)[:13] >= current_time
        ][:6]

        with st.expander("🕒 Prévisions des prochaines heures"):
            if next_indices:
                lines = []
                for i in next_indices:
                    hour = str(hourly_times[i])[-5:]
                    t = hourly_temps[i] if i < len(hourly_temps) else None
                    p = hourly_probs[i] if i < len(hourly_probs) else None
                    h_icon, _ = weather_description(
                        hourly_codes[i] if i < len(hourly_codes) else None
                    )
                    t_label = f"{round(t)}°C" if t is not None else "—"
                    p_label = f"{round(p)}% pluie" if p is not None else "—"
                    lines.append(f"{hour} · {h_icon} · {t_label} · {p_label}")
                st.markdown(
                    '<div class="weather-hourly-line">' + "<br>".join(lines) + "</div>",
                    unsafe_allow_html=True,
                )
            else:
                st.caption("Prévisions horaires momentanément indisponibles.")

        daily = weather.get("daily", {})
        days = daily.get("time", [])
        with st.expander("📅 Prévisions sur 7 jours", expanded=False):
            if days:
                for i, day in enumerate(days):
                    day_icon, day_desc = weather_description(
                        daily.get("weather_code", [None] * len(days))[i]
                    )
                    tmin = daily.get("temperature_2m_min", [None] * len(days))[i]
                    tmax = daily.get("temperature_2m_max", [None] * len(days))[i]
                    rain_prob = daily.get("precipitation_probability_max", [None] * len(days))[i]
                    rain_sum = daily.get("precipitation_sum", [None] * len(days))[i]
                    day_label = "Aujourd'hui" if i == 0 else _datetime.fromisoformat(day).strftime("%a %d/%m")
                    min_label = f"{round(tmin)}°" if tmin is not None else "—"
                    max_label = f"{round(tmax)}°" if tmax is not None else "—"
                    prob_label = f"{round(rain_prob)}%" if rain_prob is not None else "—"
                    rain_mm = f"{rain_sum:.1f} mm" if isinstance(rain_sum, (int, float)) else "—"
                    st.markdown(
                        f'<div class="weather-forecast-row">'
                        f'<span class="weather-forecast-day">{day_label}</span>'
                        f'<span class="weather-forecast-icon">{day_icon}</span>'
                        f'<span class="weather-forecast-rain">{prob_label} · {rain_mm}</span>'
                        f'<span class="weather-forecast-temp">{min_label} / {max_label}</span>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
                    st.caption(day_desc)
            else:
                st.caption("Prévisions à 7 jours momentanément indisponibles.")

        # Vue nationale : températures courantes pour les 14 régions, chargées par le même appel.
        with st.expander("🇸🇳 Voir les 14 régions"):
            cols = st.columns(2)
            for i, region_name in enumerate(region_names):
                region_data = all_weather.get(region_name, {})
                region_current = region_data.get("current", {})
                region_temp = region_current.get("temperature_2m")
                region_code = region_current.get("weather_code")
                region_icon, _ = weather_description(region_code)
                label_temp = f"{round(region_temp)}°C" if region_temp is not None else "—"
                with cols[i % 2]:
                    st.markdown(
                        f'<div style="font-size:10px;padding:4px 0;color:#eaf8ed">'
                        f'{region_icon} <b>{_html.escape(region_name)}</b> · {label_temp}</div>',
                        unsafe_allow_html=True,
                    )

    except Exception as exc:
        st.warning(
            "Les données météo sont momentanément indisponibles. "
            "Vérifiez la connexion Internet puis réessayez."
        )
        st.caption(f"Détail technique : {type(exc).__name__}: {exc}")


# Utilise un fragment Streamlit pour rafraîchir la carte toutes les 3 secondes
# sans réexécuter les connexions Qdrant, BGE-M3 et l'agent conversationnel.
if hasattr(st, "fragment"):
    weather_card_fragment = st.fragment(run_every="3s")(render_weather_card)
else:
    weather_card_fragment = render_weather_card


with right:
    st.markdown('<div class="right-stack">', unsafe_allow_html=True)
    st.markdown('<div class="right-card">', unsafe_allow_html=True)
    st.markdown('<div class="lang-title">🌐 Langue / Language</div>', unsafe_allow_html=True)

    language_buttons = [
        ("Français", "🇫🇷 Français"),
        ("Wolof", "🇸🇳 Wolof"),
        ("English", "🇬🇧 English"),
    ]
    with st.container(key="language_switch"):
        language_cols = st.columns(3, gap="small")
        for col, (language_code, button_label) in zip(language_cols, language_buttons):
            with col:
                if st.button(
                    button_label,
                    key=f"language_{language_code.lower()}",
                    use_container_width=True,
                    type="primary" if st.session_state.language == language_code else "secondary",
                ):
                    if st.session_state.language != language_code:
                        st.session_state.language = language_code
                        st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)

    weather_card_fragment()

    st.markdown("""
    <div class="right-card">
      <div class="card-title">🌿 Services clés</div>
      <div class="services">
        <div class="service"><b>🌱</b>Conseils<br>cultures</div>
        <div class="service"><b>🐄</b>Élevage<br>& santé animale</div>
        <div class="service"><b>🔎</b>Maladies<br>des cultures</div>
        <div class="service"><b>🌤️</b>Météo<br>agricole</div>
        <div class="service"><b>🗓️</b>Calendrier<br>agricole</div>
        <div class="service"><b>🤝</b>Programmes<br>agricoles</div>
      </div>
    </div>
    <div class="farmer">
      <strong>Un accompagnement numérique au service des agriculteurs sénégalais 🌱</strong>
      <small>Des informations accessibles en français, wolof et anglais.</small>
    </div>
    <div class="footer-note">Météo Open-Meteo • Prévisions indicatives</div>
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# --------------------------- DIAGNOSTIC ---------------------------
with st.expander("🔧 Diagnostic des connexions"):
    st.write("Configuration (clés présentes) :", "✅" if services["ollama_ok"] else "❌")
    st.write("LLM de chat :", "✅" if services["gemma_ok"] else "❌")
    st.write("BGE-M3 (embeddings) :", "✅" if services["bge_ok"] else "❌")
    st.write("Qdrant :", "✅" if services["qdrant_ok"] else "❌")
    st.write("Agent LangGraph :", "✅" if services["agent_ok"] else "❌")
    st.write("Secrets lus par l'application (noms seulement) :")
    for _name in SECRET_NAMES:
        st.write(f"- {_name} :", "✅ présent" if os.getenv(_name) else "❌ absent")
    if SECRETS_ERROR:
        st.error(f"Lecture des Secrets impossible : {SECRETS_ERROR}")
    st.write("Modèle de chat :", MODEL_CHAT)
    st.write("Collection :", COLLECTION)
    st.write("Vecteurs :", services["points"])
    if services["errors"]:
        for error in services["errors"]:
            st.error(error)
    if st.button("Réinitialiser les connexions"):
        st.cache_resource.clear()
        st.rerun()

st.markdown("""
<div style="text-align:center;color:#607a64;font-size:10px;margin-top:14px">
AgriChat Sénégal AI • Prototype de démonstration • Les conseils techniques doivent être vérifiés auprès des services compétents.
</div>
""", unsafe_allow_html=True)

