from pathlib import Path

import streamlit as st

from correlacionar import correlacionar, ler_eventos

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="Cybersecurity · SOC N1", page_icon="🛡️", layout="wide")
st.title("SOC N1 · Triagem de autenticação")
st.write("Investigue alertas de um portal fictício. Cada alerta aponta para os IDs dos eventos que sustentam a triagem.")

eventos = ler_eventos(ROOT / "eventos.jsonl")
alertas = correlacionar(eventos)
eventos_por_id = {evento.id: evento for evento in eventos}
contas = sorted({evento.conta for evento in eventos})

m1, m2, m3 = st.columns(3)
m1.metric("Eventos sintéticos", len(eventos))
m2.metric("Contas observadas", len(contas))
m3.metric("Alertas de revisão", len(alertas))

aba_triagem, aba_tempo = st.tabs(("Triagem", "Linha do tempo"))
with aba_triagem:
    if alertas:
        numero = st.selectbox(
            "Alerta",
            range(len(alertas)),
            format_func=lambda i: f'{alertas[i]["conta"]} · {alertas[i]["host"]}',
        )
        alerta = alertas[numero]
        st.warning(f'Revisar a conta {alerta["conta"]} · origem {alerta["origem"]}')
        st.write("A regra encontrou cinco falhas na janela de dez minutos e, em seguida, um sucesso para a mesma conta, origem e host.")
        detalhes = []
        for id_evento in alerta["evidencias"]:
            evento = eventos_por_id[id_evento]
            detalhes.append({"Evento": evento.id, "Horário UTC": evento.instante.isoformat(), "Resultado": evento.resultado})
        st.dataframe(detalhes, hide_index=True, width="stretch")
        estado = st.radio("Decisão de triagem", ("Revisar contexto", "Escalar para investigação"), horizontal=True)
        nota = st.text_area("Evidência que você consultaria em seguida", max_chars=400, placeholder="Ex.: conferir MFA e dispositivo no mesmo horário.")
        ids = ", ".join(alerta["evidencias"])
        relatorio = (
            f'# Triagem de laboratório\n\nConta {alerta["conta"]} no host {alerta["host"]}.\n\n'
            f'Origem {alerta["origem"]}. Sucesso em {alerta["sucesso_utc"]}.\n\n'
            f'Eventos correlacionados: {ids}.\n\n'
            f'Decisão: {estado}.\n\nPróxima evidência: {nota or "A preencher"}.\n'
        )
        st.download_button("Baixar anotação da triagem", relatorio, file_name="triagem-soc-lab.md", mime="text/markdown")
    else:
        st.info("A amostra não gerou alertas para a regra atual.")

with aba_tempo:
    contas_selecionadas = st.multiselect("Filtrar por conta", contas, default=contas)
    linhas = [
        {"Evento": evento.id, "Horário UTC": evento.instante.isoformat(), "Conta": evento.conta,
         "Origem": evento.origem, "Resultado": evento.resultado}
        for evento in eventos if evento.conta in contas_selecionadas
    ]
    if linhas:
        st.dataframe(linhas, hide_index=True, width="stretch")
    else:
        st.info("Selecione pelo menos uma conta.")
st.caption("O exercício usa eventos sintéticos e análise local. Um alerta indica o que investigar.")
