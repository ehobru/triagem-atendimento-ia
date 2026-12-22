"""Limpeza de texto e proteção de dados pessoais."""
import re
import unicodedata

# A ordem importa: o cartão (16 dígitos) precisa vir antes de telefone e CPF.
PADROES = [
    ("[EMAIL]", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]*\w")),
    ("[CARTAO]", re.compile(r"\b(?:\d{4}[ -]?){3}\d{4}\b")),
    ("[CNPJ]", re.compile(r"\b\d{2}\.?\d{3}\.?\d{3}/\d{4}-?\d{2}\b")),
    ("[CPF]", re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b|\b\d{9}-\d{2}\b")),
    ("[TELEFONE]", re.compile(r"(?<!\d)(?:\+?55\s?)?\(?\d{2}\)?\s?9?\d{4}[-\s]?\d{4}(?!\d)")),
]


def mascarar(texto: str) -> str:
    """Troca e-mail, cartão, CNPJ, CPF e telefone por etiquetas."""
    for etiqueta, padrao in PADROES:
        texto = padrao.sub(etiqueta, texto)
    return texto


def normalizar(texto: str) -> str:
    """Deixa em minúsculas e sem acentos, para 'não' e 'nao' valerem o mesmo."""
    sem_acento = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in sem_acento if not unicodedata.combining(c))
