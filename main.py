"""Triagem de mensagens pelo terminal.

Exemplos:
  python main.py "Meu pedido não chegou"
  python main.py "Meu pedido não chegou" --ia
  python main.py --lote dados/exemplo.csv
  python main.py --relatorio
"""
import argparse

import pandas as pd

from triagem import banco
from triagem.fluxo import Triagem


def main():
    p = argparse.ArgumentParser(description="Classifica mensagens de clientes e sugere respostas.")
    p.add_argument("mensagem", nargs="?", help="texto do cliente")
    p.add_argument("--lote", metavar="CSV", help="arquivo com a coluna 'mensagem'")
    p.add_argument("--relatorio", action="store_true", help="mostra o resumo do banco")
    p.add_argument("--ia", action="store_true", help="usa IA generativa na resposta")
    p.add_argument("--banco", default="triagem.db", help="arquivo do SQLite")
    a = p.parse_args()
    if not (a.mensagem or a.lote or a.relatorio):
        p.error("informe uma mensagem, --lote ou --relatorio")

    conexao = banco.conectar(a.banco)
    if a.mensagem:
        r = Triagem(a.ia).processar(a.mensagem)
        banco.salvar(conexao, r)
        print(f"Categoria:  {r.categoria} (confiança {r.confianca:.0%})")
        print(f"Urgente:    {'sim' if r.urgente else 'não'}")
        print(f"Destino:    {r.destino}")
        print(f"Resposta:   {r.resposta}\nOrigem:     {r.origem}")
    if a.lote:
        tabela = pd.read_csv(a.lote)
        if "mensagem" not in tabela:
            p.error("o arquivo precisa ter a coluna 'mensagem'")
        triagem = Triagem(a.ia)
        mensagens = tabela["mensagem"].dropna().astype(str)
        mensagens = mensagens[mensagens.str.strip() != ""]
        for mensagem in mensagens:
            banco.salvar(conexao, triagem.processar(mensagem))
        print(f"{len(mensagens)} mensagens processadas.")
    if a.lote or a.relatorio:
        resumo = pd.DataFrame(banco.relatorio(conexao))
        print("\nRESUMO\n" + (resumo.to_string(index=False) if len(resumo) else "Banco vazio."))
        if len(resumo):
            print("\nFILA (urgentes primeiro)\n" +
                  pd.DataFrame(banco.fila(conexao)).to_string(index=False))
            print("\nPOR IDIOMA\n" +
                    pd.DataFrame(banco.por_idioma(conexao)).to_string(index=False))
    conexao.close()


if __name__ == "__main__":
    main()
