AGRICHAT SENEGAL AI — CORRECTION DU CHATBOT ET DE LA VOIX

Fichiers inclus :
- app.py : application Streamlit complète.
- transcrit.py : transcription Whosper/Whisper avec correction du conflit forced_decoder_ids.
- packages.txt : installation système de FFmpeg sur Streamlit Community Cloud.

Contrôles effectués :
- Syntaxe Python de app.py : OK.
- Syntaxe Python de transcrit.py : OK.
- Le widget audio utilise une clé dynamique voice_input_<version>.
- Aucun accès direct à st.session_state['voice_input'] n'est effectué.
- Après transcription réussie, le texte est placé dans pending_prompt et envoyé au flux normal du chatbot.

À faire dans GitHub :
1. Remplacer app.py et transcrit.py par les versions de cette archive.
2. Vérifier que packages.txt est à la racine du dépôt et contient ffmpeg.
3. Conserver le requirements.txt existant du projet, en vérifiant qu'il contient les dépendances déjà utilisées par app.py et transcrit.py :
   streamlit, requests, langchain-core, langchain-qdrant, langchain-openai,
   qdrant-client, torch, transformers, peft, accelerate.
4. Vérifier les Secrets Streamlit (Qdrant, embeddings, LLM, et éventuellement WHOSPER_MODEL_ID).
5. Redémarrer l'application depuis Streamlit Cloud.

Limite importante :
La syntaxe a été vérifiée localement, mais une exécution réelle dépend des versions installées,
des Secrets, de l'accès Hugging Face et de la mémoire disponible sur Streamlit Cloud.
Whisper Large V2 est lourd sur CPU ; la transcription peut être lente ou échouer si le serveur
manque de mémoire. Il faut tester avec un court enregistrement après déploiement.
