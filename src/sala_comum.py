"""Encaminhamento SIP da sala comum (sip:common@acme.operador)."""

import KSR as KSR

import config
import encaminhamento
import registo
import kpi
import pin


def ocupacao(entrada):
    kpi.dialogo_comum(KSR.pv.get("$ci"), KSR.pv.get("$ft"), KSR.pv.get("$tt"), entrada)


def resposta(msg):
    # Esta função só é registada para o INVITE inicial dirigido ao SEMS.
    if KSR.pv.geti("$rs") == 200:
        pin.guardar_dialogo()
        ocupacao(True)
    return 1


def tratar(msg):
    metodo = KSR.pv.get("$rm")

    if metodo == "CANCEL":
        # O CANCEL segue a transação do INVITE original.
        return registo.chamada_basica(msg)

    if KSR.pv.get("$tt") is not None:
        if metodo == "BYE":
            ocupacao(False)
        return encaminhamento.pedido_em_dialogo(metodo)

    if metodo == "INVITE":
        KSR.tm.t_on_reply("ksr_sala_comum_resposta")
        return encaminhamento.encaminhar_para_servidor_conf(config.SALA_COMUM)

    return registo.chamada_basica(msg)
