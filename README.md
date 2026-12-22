# Triagem de atendimento com IA

Programa em Python que lê mensagens de clientes em **português e inglês**, identifica o assunto, separa os casos urgentes e sugere um rascunho de resposta. Quando não tem segurança, encaminha para uma pessoa.

![Tela do programa](imagens/tela.png)

O projeto une minha experiência em atendimento bilíngue ao que estou estudando em Python, SQL e IA.

> Todas as mensagens deste repositório são fictícias. Nenhum dado de cliente ou empresa foi usado.

## Resultados

| Teste | Regra de palavras-chave | Modelo |
|---|---|---|
| Validação cruzada (324 mensagens) | 55,9% | **82,7%** |
| Teste separado (60 mensagens) | 45,0% | **80,0%** |

Com os limites de confiança usados no programa:

- **50%** das mensagens do teste seguiram sem revisão, e nenhuma delas foi classificada errado (30 de 60).
- Na validação cruzada, que tem mais mensagens, foram **63%** sem revisão, com **96%** de acerto.
- As 20 mensagens fora do assunto, como "Oi, tudo bem?", foram todas para uma pessoa. O limite foi ajustado com elas, então esse número é otimista.

Para repetir a medição: `python avaliar.py`

## Como funciona

1. **Protege os dados:** e-mail, CPF, CNPJ, cartão e telefone viram etiquetas, como `[EMAIL]`.
2. **Classifica** em entrega, reembolso, produto com defeito, conta e acesso, pagamento ou cancelamento.
3. **Verifica a urgência:** fumaça, fraude ou conta invadida vão para o atendimento prioritário.
4. **Decide o destino:** com confiança baixa, a mensagem vai para revisão humana.
5. **Sugere uma resposta** com modelos prontos ou, se você quiser, com IA generativa.
6. **Registra em SQLite** e gera relatórios com SQL.

O classificador usa TF-IDF e regressão logística (scikit-learn), junto com a contagem de palavras-chave. Escolhi essa opção porque roda em qualquer computador, não tem custo e é fácil de explicar.

## Como usar

```bash
python -m venv .venv
source .venv/bin/activate        # no Windows: .venv\Scripts\activate
pip install -r requirements.txt

python main.py "Meu pedido não chegou"
python main.py --lote dados/exemplo.csv
python main.py --relatorio
streamlit run app.py             # abre a tela
python -m pytest                 # roda os testes
```

### IA generativa (opcional)

Sem configurar nada, o programa usa respostas prontas. Para usar a API da Anthropic, que é paga, defina `ANTHROPIC_API_KEY` e use `--ia`:

```bash
export ANTHROPIC_API_KEY="sua-chave"     # no Windows (PowerShell): $env:ANTHROPIC_API_KEY="sua-chave"
python main.py "Meu pedido não chegou" --ia
```

O texto é mascarado antes do envio. Se a API falhar, o programa volta para a resposta pronta. Nunca coloque a chave no código.

## Limitações

- São poucos dados, todos fictícios. Mensagens reais têm mais gírias, erros e assuntos misturados, então o acerto deve cair.
- Cada mensagem recebe só uma categoria, mesmo quando trata de dois assuntos.
- A categoria "entrega" foi a mais difícil: metade das mensagens do teste foi confundida com outra.
- A urgência usa uma lista de termos e pode deixar passar casos descritos de outra forma.
- O mascaramento não reconhece nomes nem endereços.

## Próximos passos

- [ ] Aceitar mais de uma categoria por mensagem
- [ ] Comparar com um modelo de linguagem multilíngue
- [ ] Usar as correções das pessoas para treinar de novo

## Arquivos

| Arquivo | Função |
|---|---|
| `main.py`, `app.py` | Terminal e tela |
| `avaliar.py` | Medição dos resultados |
| `triagem/fluxo.py` | Etapas da triagem |
| `triagem/modelo.py`, `triagem/regras.py` | Classificador e palavras-chave |
| `triagem/respostas.py` | Respostas prontas e IA generativa |
| `triagem/banco.py` | SQLite e consultas SQL |
| `dados/`, `testes/` | Mensagens fictícias e testes automáticos |

Desenvolvido por [Bruno Veríssimo](https://www.linkedin.com/in/bruno-verissimo) com apoio de IA (Claude) no código e na criação das mensagens fictícias.

---

**In English:** a Python tool that triages customer messages in Portuguese and English. It classifies the topic, flags urgent cases, masks personal data, drafts a reply and sends low-confidence cases to a human. Accuracy on a held-out set of 60 fictional messages: 80%, against 45% for a keyword baseline. Built with scikit-learn, SQLite, Streamlit and an optional LLM.
