"""Treino, uso e avaliação do classificador."""
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline, make_union
from sklearn.preprocessing import FunctionTransformer

from triagem.regras import contar_palavras
from triagem.texto import normalizar

DADOS = Path(__file__).resolve().parent.parent / "dados"


def carregar(nome: str) -> pd.DataFrame:
    return pd.read_csv(DADOS / f"{nome}.csv")


def _sinais_das_regras(mensagens):
    return [contar_palavras(m) for m in mensagens]


def criar_modelo():
    """Junta três tipos de pista sobre a mensagem:

    1. palavras inteiras, que captam o assunto;
    2. pedaços de palavras, que ajudam com variações e erros de digitação
       ('reembolso', 'reembolsado', 'reenbolso');
    3. a contagem de palavras-chave de cada categoria, que traz para o
       modelo o que já se sabe do atendimento.
    """
    vetores = make_union(
        TfidfVectorizer(preprocessor=normalizar, ngram_range=(1, 2), sublinear_tf=True),
        TfidfVectorizer(preprocessor=normalizar, analyzer="char_wb", ngram_range=(3, 5),
                        sublinear_tf=True),
        FunctionTransformer(_sinais_das_regras),
    )
    return make_pipeline(vetores, LogisticRegression(C=10, max_iter=2000))


def treinar():
    treino = carregar("treino")
    return criar_modelo().fit(treino["mensagem"], treino["categoria"])


def prever(modelo, mensagem: str) -> tuple[str, float]:
    """Devolve a categoria mais provável e a confiança, de 0 a 1."""
    probabilidades = modelo.predict_proba([mensagem])[0]
    posicao = probabilidades.argmax()
    return str(modelo.classes_[posicao]), float(probabilidades[posicao])
