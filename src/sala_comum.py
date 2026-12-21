"""Encaminhamento SIP da sala comum (sip:common@acme.operador)."""

import KSR as KSR

import config
import encaminhamento
import registo


def tratar(msg):
    metodo = KSR.pv.get("$rm")

    if metodo == "CANCEL":
        # O CANCEL segue a transação do INVITE original.
        return registo.chamada_basica(msg)

    if KSR.pv.get("$tt") is not None:
        return encaminhamento.pedido_em_dialogo(metodo)

    if metodo == "INVITE":
        # TODO: quando houver controlo de ocupação, executar no primeiro
        # 200 OK que faça passar a sala de vazia a ocupada, nunca no INVITE:
        # kpi.inc("conferencias_comuns")
        return encaminhamento.encaminhar_para_servidor_conf(config.SALA_COMUM)

    return registo.chamada_basica(msg)
