"""Regras simples: classificação por palavra-chave, urgência e idioma.

A classificação por palavra-chave serve de comparação (se o modelo não for
melhor do que ela, não há motivo para usar o modelo) e também de pista
extra para o próprio modelo.
"""
import re

from triagem.texto import normalizar

PALAVRAS = {
    "entrega": ["entrega", "rastre", "encomenda", "pacote", "transportadora", "frete",
                "delivery", "delivered", "tracking", "shipping", "parcel", "package"],
    "reembolso": ["reembols", "estorno", "dinheiro de volta", "devolu", "refund", "money back"],
    "produto_defeito": ["defeito", "quebrad", "nao funciona", "nao liga", "trincad", "errado",
                        "broken", "cracked", "wrong size", "does not turn on"],
    "conta_acesso": ["senha", "login", "minha conta", "cadastro", "perfil",
                     "password", "log in", "my account", "profile"],
    "pagamento": ["cartao", "boleto", "pix", "cobra", "parcel", "nota fiscal",
                  "card", "charge", "invoice", "pay"],
    "cancelamento": ["cancel", "desist", "assinatura", "anular", "subscription"],
}

URGENTE = ["fumaca", "fogo", "choque", "queimou", "invadi", "nao reconheco", "nao fui eu",
           "procon", "processar", "advogado", "golpe", "fraude", "usando meu perfil",
           "smok", "on fire", "hacked", "wasn't me", "don't recognize", "lawyer", "scam", "fraud"]

PALAVRAS_EN = {"the", "my", "i", "is", "it", "to", "was", "and", "for", "can", "how", "this",
               "please", "you", "want", "not", "of", "on", "your", "still", "any"}
PALAVRAS_PT = {"o", "meu", "minha", "nao", "de", "que", "eu", "para", "e", "uma", "um", "com",
               "da", "do", "na", "no", "quero", "como", "foi", "os", "as", "ja", "por"}


def contar_palavras(mensagem: str) -> list[int]:
    """Quantas palavras-chave de cada categoria aparecem na mensagem."""
    texto = normalizar(mensagem)
    return [sum(p in texto for p in palavras) for palavras in PALAVRAS.values()]


def classificar_por_regra(mensagem: str) -> str:
    pontos = contar_palavras(mensagem)
    maior = max(pontos)
    return list(PALAVRAS)[pontos.index(maior)] if maior else "sem_categoria"


def eh_urgente(mensagem: str) -> bool:
    """Segurança, fraude e risco jurídico passam na frente da fila."""
    texto = normalizar(mensagem).replace("’", "'")
    return any(re.search(r"\b" + re.escape(termo), texto) for termo in URGENTE)


def detectar_idioma(mensagem: str) -> str:
    palavras = re.findall(r"[a-z']+", normalizar(mensagem))
    en = sum(p in PALAVRAS_EN for p in palavras)
    pt = sum(p in PALAVRAS_PT for p in palavras)
    return "en" if en > pt else "pt"
