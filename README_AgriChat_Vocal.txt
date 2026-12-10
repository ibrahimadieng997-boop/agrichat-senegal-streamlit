AGRICHAT SENEGAL AI - TRANSCRIPTION VOCALE SANS GROQ WHISPER

Cette version conserve Streamlit, le chatbot, le pipeline RAG, Qdrant, BGE-M3,
la météo, les pages et la synthèse vocale du navigateur.

CHANGEMENT PRINCIPAL
- La transcription entrante utilise désormais OpenAI Audio Transcriptions.
- Modèle par défaut : gpt-transcribe.
- Les restrictions de modèles Whisper de l'organisation Groq ne s'appliquent plus.
- Groq reste une option manuelle via STT_PROVIDER=groq, mais nécessite un modèle autorisé.
- La sortie vocale du chatbot reste assurée par Web Speech API du navigateur.

CONFIGURATION
Dans .streamlit/secrets.toml, ajoutez votre propre clé API OpenAI :

OPENAI_API_KEY = "VOTRE_CLE_API_OPENAI"
STT_PROVIDER = "openai"
OPENAI_STT_MODEL = "gpt-transcribe"

Ne partagez jamais votre clé API et ne la publiez pas sur GitHub.
La clé Groq du chatbot n'est pas une clé OpenAI et ne peut pas être réutilisée ici.

INSTALLATION
python -m pip install -r requirements_agrichat_voice.txt

LANCEMENT
streamlit run agrichat_senegal_voice_professional.py

NOTES
- La transcription OpenAI est une API payante selon la durée audio et les tarifs en vigueur.
- Les fichiers audio doivent respecter la limite de 25 Mo.
- Le français et l'anglais sont à tester avec vos propres enregistrements.
- La qualité de transcription du wolof n'est pas garantie ; vérifiez les transcriptions.
- Aucun test audio réel n'est possible sans votre clé API et un enregistrement.
- Ne pas confondre la clé OPENAI_API_KEY (transcription) avec LLM_API_KEY (chatbot).

Pour revenir à Groq, définissez STT_PROVIDER="groq" et configurez GROQ_API_KEY,
GROQ_STT_MODEL et les permissions nécessaires dans votre organisation Groq.
