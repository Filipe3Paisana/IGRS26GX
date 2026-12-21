"""Contadores não persistentes, partilhados pelos processos do Kamailio."""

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


def init():
    """Reservar a memória uma única vez, antes de o Kamailio criar os processos."""
    global _contadores
    if _contadores is None:
        # Os processos herdam o vetor de inteiros sem sinal e o mesmo bloqueio.
        _contadores = get_context("fork").Array("Q", len(_NOMES))


def inc(nome, valor=1):
    """Acrescentar um inteiro não negativo a um contador do catálogo."""
    if nome == "conferencias_totais":
        raise ValueError("O total de conferências é calculado na leitura.")
    indice = _INDICE[nome]
    if type(valor) is not int or valor < 0:
        raise ValueError("O incremento deve ser um inteiro não negativo.")

    # O bloqueio tem de abranger a leitura, a soma e a escrita.
    with _contadores.get_lock():
        dados = _contadores.get_obj()
        novo = dados[indice] + valor
        if nome in _SALAS:
            outro = _SALAS[1] if nome == _SALAS[0] else _SALAS[0]
            limite = _MAXIMO - dados[_INDICE[outro]]
        else:
            limite = _MAXIMO
        if novo > limite:
            raise OverflowError("O incremento excede o limite de uint64.")
        dados[indice] = novo


def ler_todos():
    """Devolver uma cópia coerente dos valores de todos os processos."""
    with _contadores.get_lock():
        valores = dict(zip(_NOMES, _contadores.get_obj()))
    valores["conferencias_totais"] = sum(valores[nome] for nome in _SALAS)
    return valores
