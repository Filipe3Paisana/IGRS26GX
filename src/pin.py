"""Acesso de participantes externos às salas por SIP MESSAGE."""
import KSR

import config
import kpi

PIN_VALIDO = "0000"
VALIDACAO = "$sht(pin=>$fU@$fd)"
DIALOGO = "$sht(pin_dialogos=>$ci::$ft::$tt::$fU@$fd::$tU)"


def tratar(msg):
    if (not KSR.pv.get("$fU") or not KSR.pv.get("$fd")
            or (KSR.pv.get("$rb") or "").strip() != PIN_VALIDO):
        kpi.inc("pin_invalidos")
        KSR.sl.send_reply(403, "Forbidden")
        return 1

    if KSR.pv.seti(VALIDACAO, 1) < 0:
        KSR.sl.send_reply(500, "Server Internal Error")
        return 1
    kpi.inc("pin_validos")
    KSR.sl.send_reply(200, "OK")
    return 1


def guardar_dialogo():
    # O PIN pode expirar durante a chamada. Guardar o Contact confirmado pelo SEMS.
    if KSR.pv.geti("$rs") == 200 and KSR.pv.get("$fd") != config.DOMINIO:
        contacto = KSR.pv.get("$(ct{nameaddr.uri})")
        if contacto:
            KSR.pv.sets(DIALOGO, contacto)
    return 1


def permite(metodo):
    sala = KSR.pv.get("$tU")
    if sala not in (config.SALA_COMUM, config.SALA_EQUIPA) or KSR.pv.get("$td") != config.DOMINIO:
        return False

    if KSR.pv.get("$tt") is not None:
        if metodo not in ("ACK", "BYE", "INVITE", "INFO"):
            return False
        contacto = KSR.pv.get(DIALOGO)
        if not contacto or contacto != KSR.pv.get("$ru"):
            return False
        if metodo == "BYE":
            KSR.pv.unset(DIALOGO)
        return True

    return (metodo in ("INVITE", "CANCEL") and KSR.pv.get("$rU") == sala
            and KSR.pv.get("$rd") == config.DOMINIO and KSR.pv.get(VALIDACAO) == 1)
