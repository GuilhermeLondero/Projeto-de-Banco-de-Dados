import streamlit as st
import google.generativeai as genai

# Configuração da página sempre no topo
st.set_page_config(page_title="CineIA", page_icon="🍿")

# --- CONFIGURAÇÃO DA API ---
# Se for publicar na Web eh essencial proteger a CHAVE.
# Nunca publique com as Chaves Secretas diretamente no codigo do app.
# uma das formas de proteger a chave é utilizar st.secrets no Streamlit
# genai.configure(api_key=st.secrets["GOOGLE_API_KEY"])
genai.configure(api_key=st.secrets["AIzaSyBTOHtKMFxTLVhbcm_X_A056fQfEtEcDww"])  # Gerar no Google AI Studio

model = genai.GenerativeModel('gemini-2.5-flash')

# --- GERENCIAMENTO DE ESTADO (SESSION STATE) ---
# Necessário para manter a resposta na tela e permitir o clique no feedback
if 'resposta_ia' not in st.session_state:
    st.session_state.resposta_ia = None

# --- INTERFACE ---
st.title("🍿 CineIA: Seu Próximo Filme")
st.markdown("Descubra filmes baseados no seu estado de espírito atual.")

with st.sidebar:
    st.header("Preferências")
    genero = st.multiselect(
        "Gêneros favoritos:",
        ["Ação", "Drama", "Sci-Fi", "Comédia", "Terror", "Documentário"]
    )
    tempo = st.slider("Duração máxima (minutos):", 60, 240, 120)

    mood = st.text_area(
        "Descreva como você está se sentindo ou o que busca no filme:",
        placeholder="Ex: Quero um filme de ficção científica com reviravoltas na história."
    )

    botao_recomendar = st.button("Buscar Recomendações")

# --- LÓGICA DE PROCESSAMENTO ---
if botao_recomendar:
    if not mood:
        st.warning("Por favor, descreva o que você deseja assistir!")
    else:
        with st.spinner("Analisando catálogo cinematográfico..."):
            generos_str = ', '.join(genero) if genero else 'qualquer gênero'

            prompt = f"""
            Você é um especialista em cinema.
            Recomende 3 filmes para alguém que gosta de {generos_str} e que durem até {tempo}
            minutos.
            O usuário descreveu o clima do filme como: '{mood}'.
            Para cada filme, forneça: Título, Ano e uma frase curta do porquê combina com o pedido.
            """

            try:
                response = model.generate_content(prompt)
                # Salva a resposta no estado da sessão para não sumir ao clicar no feedback
                st.session_state.resposta_ia = response.text
            except Exception as e:
                st.error(f"Erro ao conectar com a IA: {e}")

# --- EXIBIÇÃO DA RESPOSTA E FEEDBACK ---
# Só exibe se houver uma resposta salva no estado da sessão
if st.session_state.resposta_ia:
    st.success("Aqui estão minhas sugestões:")
    st.markdown("---")
    st.write(st.session_state.resposta_ia)

    # Lógica de Feedback
    st.markdown("### Deixe seu feedback:")
    col1, col2 = st.columns(2)

    # Tratamento para não quebrar as colunas do CSV caso haja múltiplos gêneros
    generos_csv = " | ".join(genero) if genero else "Nenhum"

    with col1:
        if st.button("👍 Gostei"):
            with open("feedback.csv", "a", encoding="utf-8") as f:
                # Remove quebras de linha do mood para não bagunçar o CSV
                mood_limpo = mood.replace('\n', ' ')
                f.write(f"{mood_limpo},{generos_csv},{tempo},Gostei\n")
            st.success("Obrigado pelo seu feedback positivo!")

    with col2:
        if st.button("👎 Não gostei"):
            with open("feedback.csv", "a", encoding="utf-8") as f:
                mood_limpo = mood.replace('\n', ' ')
                f.write(f"{mood_limpo},{generos_csv},{tempo},Não gostei\n")
            st.info("Feedback registrado. Vamos melhorar!")

st.markdown("---")
st.caption("Desenvolvido na disciplina de Projeto de Banco de Dados – Sistemas de Informação – Universidade Franciscana (UFN)")