from types import SimpleNamespace

import pytest

from triagem import banco
from triagem.fluxo import LIMITE_CONFIANCA, Triagem
from triagem.modelo import carregar
from triagem.regras import PALAVRAS, detectar_idioma, eh_urgente
from triagem.respostas import MODELOS, montar_pedido, sugerir
from triagem.texto import mascarar, normalizar


@pytest.fixture(scope="module")
def triagem():
    return Triagem()


@pytest.mark.parametrize("texto, esperado", [
    ("fale em ana@exemplo.com.br.", "fale em [EMAIL]."),
    ("cpf 123.456.789-09", "cpf [CPF]"),
    ("cartão 4111 1111 1111 1111", "cartão [CARTAO]"),
    ("ligue (11) 98765-4321", "ligue [TELEFONE]"),
    ("cnpj 12.345.678/0001-90", "cnpj [CNPJ]"),
    ("pedido 48213 de 03/12/2026", "pedido 48213 de 03/12/2026"),
])
def test_mascarar(texto, esperado):
    assert mascarar(texto) == esperado


def test_normalizar_ignora_acento_e_maiuscula():
    assert normalizar("NÃO Chegou") == "nao chegou"


def test_idioma():
    assert detectar_idioma("Where is my order?") == "en"
    assert detectar_idioma("Onde está o meu pedido?") == "pt"


def test_urgencia():
    assert eh_urgente("Saiu fumaça do aparelho")
    assert eh_urgente("I think my account was hacked")
    assert not eh_urgente("Quero saber do processo de devolução")


def test_dados_sem_repeticao_entre_treino_e_teste():
    treino, teste = carregar("treino"), carregar("teste")
    assert not set(treino["mensagem"].map(normalizar)) & set(teste["mensagem"].map(normalizar))
    assert set(treino["categoria"]) == set(teste["categoria"]) == set(PALAVRAS) == set(MODELOS)


@pytest.mark.parametrize("mensagem, categoria", [
    ("Quero cancelar meu pedido de ontem", "cancelamento"),
    ("O estorno do cartão não caiu", "reembolso"),
    ("I forgot my password", "conta_acesso"),
])
def test_casos_claros(triagem, mensagem, categoria):
    r = triagem.processar(mensagem)
    assert r.categoria == categoria
    assert r.confianca >= LIMITE_CONFIANCA


@pytest.mark.parametrize("mensagem", carregar("fora_do_escopo")["mensagem"])
def test_fora_do_escopo_vai_para_pessoa(triagem, mensagem):
    assert triagem.processar(mensagem).destino == "revisão humana"


def test_urgente_tem_prioridade(triagem):
    assert triagem.processar("Invadiram minha conta").destino == "atendimento prioritário"


def test_risco_fisico_recebe_aviso_de_seguranca(triagem):
    r = triagem.processar("O carregador soltou fumaça quando liguei na tomada")
    assert r.resposta.startswith("Por segurança, pare de usar")


def test_mensagem_vazia(triagem):
    with pytest.raises(ValueError):
        triagem.processar("   ")


class ClienteFalso:
    """Imita a API para testar sem internet e sem custo."""

    def __init__(self, erro=None):
        self.erro, self.pedido = erro, None
        self.messages = self

    def create(self, **pedido):
        self.pedido = pedido
        if self.erro:
            raise self.erro
        return SimpleNamespace(content=[SimpleNamespace(type="text", text="Olá! Vou verificar.")])


def test_ia_recebe_texto_mascarado():
    cliente = ClienteFalso()
    resposta = sugerir("sou ana@exemplo.com", "entrega", "pt", True, cliente)
    assert resposta == ("Olá! Vou verificar.", "ia")
    assert "ana@exemplo.com" not in str(cliente.pedido)
    assert "[EMAIL]" in montar_pedido("sou ana@exemplo.com", "entrega", "pt")


def test_falha_da_ia_usa_modelo_pronto():
    texto, origem = sugerir("oi", "entrega", "en", True, ClienteFalso(ConnectionError()))
    assert (texto, origem) == (MODELOS["entrega"]["en"], "modelo pronto")


def test_banco_guarda_mascarado_e_resume(triagem):
    conexao = banco.conectar(":memory:")
    banco.salvar(conexao, triagem.processar("Boleto não abre, cpf 123.456.789-09"))
    banco.salvar(conexao, triagem.processar("'); DROP TABLE mensagens; --"))
    banco.salvar(conexao, triagem.processar("Invadiram minha conta"))
    assert sum(linha["total"] for linha in banco.relatorio(conexao)) == 3
    linhas = banco.fila(conexao)
    assert linhas[0]["urgente"] == 1
    assert "123.456" not in str(linhas)

def test_total_por_idioma(triagem):
    conexao = banco.conectar(":memory:")
    banco.salvar(conexao, triagem.processar("Onde está o meu pedido?"))
    banco.salvar(conexao, triagem.processar("Quero cancelar a minha compra"))
    banco.salvar(conexao, triagem.processar("Where is my order?"))
    totais = {linha["idioma"]: linha["total"] for linha in banco.por_idioma(conexao)}
    assert totais == {"pt": 2, "en": 1}
