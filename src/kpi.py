"""Contadores partilhados pelos processos do Kamailio, com persistência em SQLite."""

import os
import sqlite3
from contextlib import closing
from multiprocessing import get_context

# O total é calculado na leitura para evitar divergências entre contadores.
_SALAS = ("conferencias_comuns", "conferencias_equipa")
_NOMES = _SALAS + (
    "conferencias_falhadas",
    "pedidos_aceites_leader",
    "pedidos_recusados_leader",
    "pedidos_sem_resposta_leader",
    "registos_rejeitados",
    "pedidos_dominio_externo",
    # Contadores dos módulos SIP que não fazem parte do modelo YANG.
    "pin_validos",
    "pin_invalidos",
    "registos",
    "deregistos",
    "deregistos_invalidos",
    "chamadas",
    "chamadas_destino_inexistente",
    "chamadas_destino_nao_registado",
)
_INDICE = {nome: i for i, nome in enumerate(_NOMES)}
_MAXIMO = (1 << 64) - 1
_contadores = None
_caminho = None


def init():
    """Repor os contadores antes de o Kamailio criar os processos."""
    global _contadores, _caminho
    if _contadores is not None:
        return

    caminho = os.environ.get("KPI_DB_PATH", "kpis.db")
    memoria = get_context("fork").Array("Q", len(_NOMES))
    # Fechar a ligação antes da criação dos processos. O SQLite só admite
    # inteiros com sinal de 64 bits, pelo que guardamos o uint64 em decimal.
    with closing(sqlite3.connect(caminho)) as bd, bd:
        bd.execute("CREATE TABLE IF NOT EXISTS kpis "
                   "(nome TEXT PRIMARY KEY, valor TEXT NOT NULL)")
        bd.executemany("INSERT OR IGNORE INTO kpis VALUES (?, '0')",
                       [(nome,) for nome in _NOMES])
        # A ocupação começa vazia a cada arranque, mas o acumulado mantém-se.
        bd.execute("CREATE TABLE IF NOT EXISTS sala_comum ("
                   "chamada TEXT, etiqueta_a TEXT, etiqueta_b TEXT, "
                   "PRIMARY KEY (chamada, etiqueta_a, etiqueta_b))")
        bd.execute("DELETE FROM sala_comum")
        valores = dict(bd.execute("SELECT nome, valor FROM kpis"))
        for nome, indice in _INDICE.items():
            valor = int(valores[nome])
            if not 0 <= valor <= _MAXIMO:
                raise ValueError("Valor inválido na base de dados: " + nome)
            memoria[indice] = valor
        if sum(memoria[_INDICE[nome]] for nome in _SALAS) > _MAXIMO:
            raise OverflowError("O total guardado excede o limite de uint64.")
    _caminho = caminho
    _contadores = memoria


def inc(nome, valor=1):
    """Acrescentar um inteiro não negativo a um contador do catálogo."""
    if nome == "conferencias_totais":
        raise ValueError("O total de conferências é calculado na leitura.")
    indice = _INDICE[nome]
    if type(valor) is not int or valor < 0:
        raise ValueError("O incremento deve ser um inteiro não negativo.")

    # O bloqueio tem de abranger a leitura, a soma e a escrita.
    with _contadores.get_lock():
        with closing(sqlite3.connect(_caminho)) as bd, bd:
            novo = _incrementar(bd, nome, valor)
        _contadores[indice] = novo


def _incrementar(bd, nome, valor):
    """Gravar na transação em curso e devolver o valor a publicar após a confirmação."""
    indice = _INDICE[nome]
    dados = _contadores.get_obj()
    novo = dados[indice] + valor
    if nome in _SALAS:
        outro = _SALAS[1] if nome == _SALAS[0] else _SALAS[0]
        limite = _MAXIMO - dados[_INDICE[outro]]
    else:
        limite = _MAXIMO
    if novo > limite:
        raise OverflowError("O incremento excede o limite de uint64.")
    resultado = bd.execute("UPDATE kpis SET valor = ? WHERE nome = ?", (str(novo), nome))
    if resultado.rowcount != 1:
        raise sqlite3.DatabaseError("Contador em falta: " + nome)
    return novo


def dialogo_comum(chamada, origem, destino, entrada):
    """Registar um 200 OK inicial ou a saída por BYE, em qualquer sentido."""
    if not (chamada and origem and destino):
        return
    chave = (chamada, *sorted((origem, destino)))
    # Serializar a mudança de ocupação e o incremento entre processos.
    with _contadores.get_lock():
        with closing(sqlite3.connect(_caminho)) as bd, bd:
            if not entrada:
                bd.execute("DELETE FROM sala_comum WHERE chamada=? AND etiqueta_a=? "
                           "AND etiqueta_b=?", chave)
                return
            vazia = bd.execute("SELECT 1 FROM sala_comum LIMIT 1").fetchone() is None
            bd.execute("INSERT OR IGNORE INTO sala_comum VALUES (?, ?, ?)", chave)
            if not vazia:
                return
            novo = _incrementar(bd, "conferencias_comuns", 1)
        _contadores[_INDICE["conferencias_comuns"]] = novo


def ler_todos():
    """Devolver uma cópia coerente dos valores de todos os processos."""
    with _contadores.get_lock():
        valores = dict(zip(_NOMES, _contadores.get_obj()))
    valores["conferencias_totais"] = sum(valores[nome] for nome in _SALAS)
    return valores
