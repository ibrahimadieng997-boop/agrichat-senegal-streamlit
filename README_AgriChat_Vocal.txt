AGRICHAT SENEGAL AI — VERSION VOCALE CORRIGEE

Fichiers :
- agrichat_senegal_voice_professional.py : application Streamlit complete.
- requirements_agrichat_voice.txt : dependances Python.

Installation dans le terminal VS Code :
  python -m pip install -r requirements_agrichat_voice.txt

Lancement :
  streamlit run agrichat_senegal_voice_professional.py

Secrets Streamlit (.streamlit/secrets.toml) :
  GROQ_API_KEY = "VOTRE_CLE_GROQ"
  QDRANT_URL = "VOTRE_URL_QDRANT"
  QDRANT_API_KEY = "VOTRE_CLE_QDRANT"
  EMBED_API_KEY = "VOTRE_CLE_EMBEDDINGS"
  LLM_API_KEY = "VOTRE_CLE_LLM"

La transcription essaie d'abord whisper-large-v3 (multilingue). Le modele
whisper-large-v3-turbo n'est plus impose. Si l'organisation Groq bloque aussi
whisper-large-v3, l'administrateur doit l'autoriser dans :
https://console.groq.com/settings/limits

Pour utiliser un autre modele autorise, ajouter dans les secrets :
  GROQ_STT_MODEL = "nom-du-modele-autorise"

Pour definir des modeles de secours supplementaires, separer les noms par des
virgules dans GROQ_STT_FALLBACK_MODELS. N'ajoutez que des modeles autorises
par votre organisation Groq.

Conserver le dossier assets/ et le fichier .streamlit/secrets.toml de votre
projet existant a cote du script. Les composants Streamlit, le pipeline RAG,
Qdrant, BGE-M3, le LLM et la sortie vocale du navigateur sont conserves.
Aucun Chainlit ni Orpheus n'est utilise.
