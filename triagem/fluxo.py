"""O caminho de uma mensagem, do texto do cliente ao destino."""
from dataclasses import dataclass

from triagem.modelo import prever, treinar
from triagem.regras import contar_palavras, detectar_idioma, eh_urgente
from triagem.respostas import aviso_urgente, sugerir
from triagem.texto import mascarar

# Escolhidos com python avaliar.py. Abaixo do limite, uma pessoa decide.
# Sem nenhuma palavra conhecida (ex.: "Oi, tudo bem?"), o modelo ainda é obrigado a
# escolher uma categoria, então exigimos mais confiança.
LIMITE_CONFIANCA = 0.5
LIMITE_SEM_PISTA = 0.7


def confiavel(mensagem: str, confianca: float) -> bool:
    tem_pista = sum(contar_palavras(mensagem)) > 0
    return confianca >= (LIMITE_CONFIANCA if tem_pista else LIMITE_SEM_PISTA)


@dataclass
class Resultado:
    texto: str
    idioma: str
    categoria: str
    confianca: float
    urgente: bool
    destino: str
    resposta: str
    origem: str


class Triagem:
    def __init__(self, usar_ia: bool = False, cliente=None):
        self.modelo = treinar()
        self.usar_ia = usar_ia
        self.cliente = cliente

    def processar(self, mensagem: str) -> Resultado:
        mensagem = mensagem.strip()
        if not mensagem:
            raise ValueError("A mensagem está vazia.")
        texto = mascarar(mensagem)
        idioma = detectar_idioma(texto)
        categoria, confianca = prever(self.modelo, texto)
        urgente = eh_urgente(texto)
        if urgente:
            destino = "atendimento prioritário"
        elif not confiavel(texto, confianca):
            destino = "revisão humana"
        else:
            destino = f"fila de {categoria}"
        resposta, origem = sugerir(texto, categoria, idioma, self.usar_ia, self.cliente)
        if urgente:
            resposta = aviso_urgente(categoria, idioma) + resposta
        return Resultado(texto, idioma, categoria, round(confianca, 3), urgente, destino,
                         resposta, origem)
