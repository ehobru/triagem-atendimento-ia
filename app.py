"""Tela de demonstração. Uso: streamlit run app.py"""
import os

import pandas as pd
import streamlit as st

from triagem import banco
from triagem.fluxo import Triagem

st.set_page_config(page_title="Triagem de atendimento", page_icon="💬")
NOMES = {"produto_defeito": "produto com defeito", "conta_acesso": "conta e acesso"}
carregar = st.cache_resource(Triagem)

st.title("Triagem de atendimento")
st.write("Escreva uma mensagem de cliente, em português ou inglês. "
         "O programa indica o assunto, a urgência e um rascunho de resposta.")

tem_chave = bool(os.getenv("ANTHROPIC_API_KEY"))
usar_ia = st.toggle("Escrever a resposta com IA generativa", disabled=not tem_chave,
                    help=None if tem_chave else "Defina ANTHROPIC_API_KEY para ativar.")
mensagem = st.text_area("Mensagem do cliente", "Fui cobrado duas vezes pela mesma compra",
                        max_chars=1000)

if st.button("Analisar", type="primary"):
    if not mensagem.strip():
        st.warning("Escreva uma mensagem para analisar.")
    else:
        r = carregar(usar_ia).processar(mensagem)
        conexao = banco.conectar()
        banco.salvar(conexao, r)
        conexao.close()
        a, b = st.columns(2)
        a.metric("Categoria", NOMES.get(r.categoria, r.categoria))
        b.metric("Confiança", f"{r.confianca:.0%}")
        aviso = st.error if r.urgente else st.warning if r.destino == "revisão humana" else st.success
        aviso(f"Destino: {r.destino}")
        st.text_area("Rascunho de resposta", r.resposta, height=120)
        st.caption(f"Origem: {r.origem}. Uma pessoa deve revisar antes de enviar.")

conexao = banco.conectar()
resumo = banco.relatorio(conexao)
conexao.close()
if resumo:
    st.subheader("Mensagens analisadas")
    st.dataframe(pd.DataFrame(resumo), hide_index=True)
