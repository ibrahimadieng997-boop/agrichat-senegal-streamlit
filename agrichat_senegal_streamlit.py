        if st.session_state.messages and st.button("🗑️ Effacer la conversation", key="clear_chat"):
            st.session_state.messages = []
            st.session_state.thread_id = str(uuid.uuid4())
            st.rerun()

    elif st.session_state.active_page == "Conseils agricoles":
        st.markdown("## 🌱 Conseils agricoles")
        st.write("Posez une question sur les cultures, les sols, les semences, la fertilisation, l'irrigation ou les ravageurs.")
        q = st.text_area("Votre question", placeholder="Ex. : Comment préparer le sol pour la culture de l'arachide ?")
        if st.button("Demander à Ndiaga", type="primary") and q.strip():
            st.session_state.pending_prompt = q.strip()
            st.session_state.active_page = "Discussion (Chatbot)"
            st.rerun()

    elif st.session_state.active_page == "Élevage":
        st.markdown("## 🐄 Élevage et santé animale")
        q = st.text_area("Décrivez votre question sur l'élevage")
        if st.button("Interroger Ndiaga", type="primary") and q.strip():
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
        if st.button("Demander à Ndiaga") and q.strip():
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
        st.write("Prototype d'assistant conversationnel agricole multilingue développé avec Streamlit, Gemma, BGE-M3, Qdrant et LangGraph.")
        st.warning("Ce prototype n'est pas présenté comme un service officiellement agréé par le Ministère. Les recommandations doivent être vérifiées par les services techniques compétents.")

with right:
    st.markdown('<div class="right-stack">', unsafe_allow_html=True)
    st.markdown('<div class="right-card">', unsafe_allow_html=True)
    st.markdown('<div class="lang-title">🌐 Langue / Language</div>', unsafe_allow_html=True)
    chosen = st.selectbox("Langue", list(LANGS.keys()), index=list(LANGS.keys()).index(st.session_state.language), label_visibility="collapsed")
    if chosen != st.session_state.language:
        st.session_state.language = chosen
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="weather">
      <div class="weather-title">📍 Thiès, Sénégal</div>
      <div class="weather-flex">
        <div><div style="font-size:26px">🌤️ <span class="temp">28°C</span></div><small>Exemple illustratif</small></div>
        <div class="weather-details">💧 Humidité : —<br>💨 Vent : —<br>🌧️ Pluie : —</div>
      </div>
    </div>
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
    <div class="footer-note">Prototype de démonstration • Données météo non connectées</div>
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# --------------------------- DIAGNOSTIC DANS SIDEBAR INFO ---------------------------
with st.expander("🔧 Diagnostic des connexions"):
    st.write("Ollama :", "✅" if services["ollama_ok"] else "❌")
    st.write("Gemma :", "✅" if services["gemma_ok"] else "❌")
    st.write("BGE-M3 :", "✅" if services["bge_ok"] else "❌")
    st.write("Qdrant :", "✅" if services["qdrant_ok"] else "❌")
    st.write("Agent LangGraph :", "✅" if services["agent_ok"] else "❌")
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
