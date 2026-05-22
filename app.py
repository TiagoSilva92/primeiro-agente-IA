import os
import json
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
import scraper

load_dotenv()

st.set_page_config(page_title="Agente Bragantino", page_icon="⚽")

st.title("⚽ Agente Red Bull Bragantino")
st.caption("Pergunte sobre jogos, ingressos, elenco ou sócio-torcedor")

if "mensagens" not in st.session_state:
    st.session_state.mensagens = []

ferramentas = [
    {"type": "function", "function": {
        "name": "buscar_proximos_jogos",
        "description": "Busca os próximos jogos do Red Bull Bragantino no site oficial.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    }},
    {"type": "function", "function": {
        "name": "buscar_jogadores",
        "description": "Busca o elenco atual do Red Bull Bragantino.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    }},
    {"type": "function", "function": {
        "name": "buscar_ingressos",
        "description": "Busca preços e disponibilidade de ingressos.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    }},
    {"type": "function", "function": {
        "name": "buscar_socio",
        "description": "Busca planos e benefícios do sócio-torcedor Massa Bruta.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    }},
]


def chamar_ferramenta(nome):
    try:
        if nome == "buscar_proximos_jogos":
            resultado = scraper.buscar_proximos_jogos()
        elif nome == "buscar_jogadores":
            resultado = scraper.buscar_jogadores()
        elif nome == "buscar_ingressos":
            resultado = scraper.buscar_ingressos()
        elif nome == "buscar_socio":
            resultado = scraper.buscar_socio()
        else:
            resultado = {"erro": "ferramenta desconhecida"}
    except Exception as e:
        resultado = {"erro": str(e)}
    return json.dumps(resultado)


def perguntar(pergunta):
    chave = os.getenv("CEREBRAS_API_KEY", "")
    if not chave:
        return "Configure a CEREBRAS_API_KEY no arquivo .env"

    cliente = OpenAI(
        api_key=chave,
        base_url="https://api.cerebras.ai/v1",
    )

    mensagens = [{"role": "system", "content": "Você é um assistente do Red Bull Bragantino. Responda em português. Use as ferramentas para buscar informações atuais."}]

    for m in st.session_state.mensagens:
        mensagens.append(m)

    mensagens.append({"role": "user", "content": pergunta})

    while True:
        resposta = cliente.chat.completions.create(
            model="qwen-3-235b-a22b-instruct-2507",
            messages=mensagens,
            tools=ferramentas,
        )

        msg = resposta.choices[0].message

        if not msg.tool_calls:
            st.session_state.mensagens = mensagens[1:]
            return msg.content or "Não consegui obter a informação, tente de novo."

        mensagens.append({"role": "assistant", "content": None, "tool_calls": msg.tool_calls})

        for chamada in msg.tool_calls:
            resultado = chamar_ferramenta(chamada.function.name)
            mensagens.append({"role": "tool", "tool_call_id": chamada.id, "content": resultado})


st.divider()

col1, col2, col3, col4 = st.columns(4)

if col1.button("Próximo jogo?"):
    st.session_state.clique_rapido = "Próximo jogo?"

if col2.button("Ingressos?"):
    st.session_state.clique_rapido = "Ingressos?"

if col3.button("Elenco?"):
    st.session_state.clique_rapido = "Elenco?"

if col4.button("Sócio?"):
    st.session_state.clique_rapido = "Sócio?"

st.divider()

if not st.session_state.mensagens:
    st.info("👋 Pergunte qualquer coisa sobre o Bragantino!")

for msg in st.session_state.mensagens:
    if msg["role"] == "user":
        with st.chat_message("user"):
            st.write(msg["content"])
    elif msg["role"] == "assistant" and msg.get("content"):
        with st.chat_message("assistant"):
            st.write(msg["content"])

pergunta = st.chat_input("Digite sua pergunta...")

if "clique_rapido" in st.session_state:
    pergunta = st.session_state.pop("clique_rapido")

if pergunta:
    st.session_state.mensagens.append({"role": "user", "content": pergunta})

    with st.spinner("Buscando..."):
        resposta = perguntar(pergunta)

    st.session_state.mensagens.append({"role": "assistant", "content": resposta})
    st.rerun()

if st.session_state.mensagens:
    if st.button("Limpar conversa"):
        st.session_state.mensagens = []
        st.rerun()
