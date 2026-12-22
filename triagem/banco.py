"""Registro das mensagens em SQLite e relatórios em SQL."""
import sqlite3

TABELA = """
CREATE TABLE IF NOT EXISTS mensagens (
    id         INTEGER PRIMARY KEY,
    criada_em  TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    texto      TEXT    NOT NULL,          -- sempre com dados pessoais mascarados
    idioma     TEXT    NOT NULL CHECK (idioma IN ('pt', 'en')),
    categoria  TEXT    NOT NULL,
    confianca  REAL    NOT NULL CHECK (confianca BETWEEN 0 AND 1),
    urgente    INTEGER NOT NULL CHECK (urgente IN (0, 1)),
    destino    TEXT    NOT NULL
)"""

RELATORIO = """
SELECT categoria,
       COUNT(*)                                                       AS total,
       SUM(urgente)                                                   AS urgentes,
       ROUND(100.0 * AVG(destino = 'revisão humana'), 1)              AS pct_revisao,
       ROUND(AVG(confianca), 2)                                       AS confianca_media
FROM mensagens
GROUP BY categoria
ORDER BY total DESC, categoria"""

POR_IDIOMA = """
SELECT idioma,
       COUNT(*)     AS total,
       SUM(urgente) AS urgentes,
       ROUND(100.0 * AVG(destino = 'revisão humana'), 1) AS pct_revisao
FROM mensagens
GROUP BY idioma
ORDER BY total DESC"""

FILA = """
SELECT id, urgente, destino, categoria, texto
FROM mensagens
ORDER BY urgente DESC, destino = 'revisão humana' DESC, id
LIMIT ?"""


def conectar(caminho: str = "triagem.db") -> sqlite3.Connection:
    conexao = sqlite3.connect(caminho)
    conexao.row_factory = sqlite3.Row
    conexao.execute(TABELA)
    return conexao


def salvar(conexao: sqlite3.Connection, r) -> int:
    # Os '?' evitam injeção de SQL: o texto do cliente nunca vira comando.
    with conexao:
        cursor = conexao.execute(
            "INSERT INTO mensagens (texto, idioma, categoria, confianca, urgente, destino) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (r.texto, r.idioma, r.categoria, r.confianca, int(r.urgente), r.destino))
    return cursor.lastrowid


def relatorio(conexao: sqlite3.Connection) -> list[dict]:
    return [dict(linha) for linha in conexao.execute(RELATORIO)]


def fila(conexao: sqlite3.Connection, limite: int = 10) -> list[dict]:
    return [dict(linha) for linha in conexao.execute(FILA, (limite,))]


def por_idioma(conexao: sqlite3.Connection) -> list[dict]:
    return [dict(linha) for linha in conexao.execute(POR_IDIOMA)]
