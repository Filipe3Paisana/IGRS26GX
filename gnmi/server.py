"""Consulta dos indicadores do ConferenceControl por gNMI."""

import json
import logging
import os
import sqlite3
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path

import grpc
from pygnmi.spec.v080 import gnmi_pb2 as g, gnmi_pb2_grpc as rpc

MODELO = "conference-control-kpi"
RAIZ = ("conference-control", "kpis")
# Expor apenas os contadores do modelo YANG, sem os auxiliares de sinalização.
BASE = (
    "conferencias_comuns", "conferencias_equipa", "conferencias_falhadas",
    "pedidos_aceites_leader", "pedidos_recusados_leader",
    "pedidos_sem_resposta_leader", "registos_rejeitados", "pedidos_dominio_externo",
)
TOTAL = "conferencias_totais"


def ler(caminho):
    # Uma única consulta garante que as duas salas pertencem à mesma leitura.
    uri = caminho.resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as bd:
        linhas = dict(bd.execute("SELECT nome, valor FROM kpis"))
    dados = {nome: int(linhas[nome]) for nome in BASE}
    dados[TOTAL] = dados["conferencias_comuns"] + dados["conferencias_equipa"]
    if any(not 0 <= valor < 2**64 for valor in dados.values()):
        raise ValueError("Indicador fora do intervalo de uint64")
    return dados


def resolver(prefixo, caminho, contexto):
    partes = []
    for trecho in (prefixo, caminho):
        if trecho.origin not in ("", "openconfig", MODELO):
            contexto.abort(grpc.StatusCode.NOT_FOUND, "Origem desconhecida")
        for elem in trecho.elem:
            if elem.key:
                contexto.abort(grpc.StatusCode.INVALID_ARGUMENT, "O modelo não contém listas")
            partes.append(elem.name)
    if partes and partes[0] == MODELO + ":" + RAIZ[0]:
        partes[0] = RAIZ[0]
    nomes = tuple(partes)
    if nomes not in ((), RAIZ[:1], RAIZ) and not (
        nomes[:2] == RAIZ and len(nomes) == 3 and nomes[2] in BASE + (TOTAL,)
    ):
        contexto.abort(grpc.StatusCode.NOT_FOUND, "Caminho desconhecido")
    return nomes


class Servidor(rpc.gNMIServicer):
    def __init__(self, caminho):
        self.caminho = caminho

    def Get(self, request, context):
        if request.encoding not in (g.JSON, g.JSON_IETF):
            context.abort(grpc.StatusCode.UNIMPLEMENTED, "Usar JSON ou JSON_IETF")
        if request.type not in (g.GetRequest.ALL, g.GetRequest.STATE, g.GetRequest.OPERATIONAL):
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, "Só existem dados de estado")
        if not request.path:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, "Falta o caminho")
        if any(m.name != MODELO for m in request.use_models):
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, "Modelo desconhecido")
        pedidos = [(p, resolver(request.prefix, p, context)) for p in request.path]
        try:
            dados = ler(self.caminho)
        except sqlite3.Error:
            logging.exception("Falha na leitura dos indicadores")
            context.abort(grpc.StatusCode.UNAVAILABLE, "Base de dados indisponível")
        except (KeyError, ValueError, TypeError):
            context.abort(grpc.StatusCode.DATA_LOSS, "Indicadores em falta ou inválidos")

        ietf = request.encoding == g.JSON_IETF
        # A RFC 7951 representa os inteiros de 64 bits como texto decimal.
        if ietf:
            dados = {nome: str(valor) for nome, valor in dados.items()}
        raiz = (MODELO + ":" if ietf else "") + RAIZ[0]
        arvore = {raiz: {"kpis": dados}}
        resposta = g.GetResponse()
        instante = time.time_ns()
        for caminho, nomes in pedidos:
            valor = arvore
            for i, nome in enumerate(nomes):
                valor = valor[raiz if i == 0 else nome]
            nota = resposta.notification.add(timestamp=instante, prefix=request.prefix)
            atualizacao = nota.update.add(path=caminho)
            conteudo = json.dumps(valor).encode()
            if ietf:
                atualizacao.val.json_ietf_val = conteudo
            else:
                atualizacao.val.json_val = conteudo
        return resposta


def iniciar(caminho, endereco):
    servidor = grpc.server(ThreadPoolExecutor(max_workers=4))
    rpc.add_gNMIServicer_to_server(Servidor(caminho), servidor)
    porta = servidor.add_insecure_port(endereco)
    servidor.start()
    return servidor, porta


if __name__ == "__main__":
    caminho = Path(os.environ.get("KPI_DB_PATH", "kpis.db"))
    endereco = os.environ.get("GNMI_LISTEN", "127.0.0.1:57400")
    servidor, _ = iniciar(caminho, endereco)
    print(f"Servidor gNMI à escuta em {endereco}", flush=True)
    servidor.wait_for_termination()
