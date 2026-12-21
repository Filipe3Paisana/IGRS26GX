# Funções de encaminhamento partilhadas – Responsável: A
#
# Usadas por registo.py (chamadas básicas), sala_comum.py (B) e sala_equipa.py (C),
# para que todos encaminhem os pedidos da mesma maneira:
#
#   encaminhamento.encaminhar_para_servidor_conf(sala)   INVITE inicial -> SEMS
#   encaminhamento.pedido_em_dialogo(metodo)             ACK/BYE/... de um diálogo já criado
#   encaminhamento.relay()                               t_relay com resposta de erro
import KSR as KSR

import config
import kpi


def relay():
    """Encaminha com estado (módulo tm), como no lab #4. Se o encaminhamento
    falhar logo (ex.: destino impossível de resolver), responde 500."""
    if KSR.tm.t_relay() < 0:
        KSR.sl.send_reply(500, "Server Internal Error")
    return 1


def encaminhar_para_servidor_conf(sala):
    """Encaminha o INVITE inicial de uma sala para o servidor de conferências (SEMS).

    - O R-URI passa a sip:<sala>@<SERVIDOR_CONF_HOST>:<SERVIDOR_CONF_PORTA>
      (ex.: sip:common@sipnet.sems:5050). A aplicação "conference" do SEMS usa a
      parte user do R-URI como nome da sala, por isso cada sala é uma conferência.
      O To e o From não mudam: o proxy só altera o R-URI (RFC 3261, 16.5 e 16.6).
    - record_route() mantém o proxy no caminho do diálogo: o ACK e o BYE seguintes
      voltam a passar por aqui (RFC 3261, 16.6 passo 4). É isso que permite, p.ex.,
      saber quando o leader sai da sala de equipa e contar KPIs.
    - Os pedidos seguintes do diálogo (To com tag) tratam-se com pedido_em_dialogo().

    Exemplo (sala_comum.py):
        if KSR.pv.get("$tt") is not None:
            return encaminhamento.pedido_em_dialogo(KSR.pv.get("$rm"))
        return encaminhamento.encaminhar_para_servidor_conf(config.SALA_COMUM)
    """
    destino = "sip:%s@%s:%d" % (sala, config.SERVIDOR_CONF_HOST, config.SERVIDOR_CONF_PORTA)
    KSR.info("  sala %s -> servidor de conferencias %s\n" % (sala, destino))
    KSR.pv.sets("$ru", destino)
    KSR.rr.record_route()
    # Só a partir daqui uma falha diz respeito à tentativa de entrada no SEMS.
    # Num pedido aceite, substitui a função de espera pela decisão do chefe.
    KSR.tm.t_on_failure("ksr_falha_sems")
    return relay()


def falha_sems():
    """Contar falhas técnicas da transação de entrada em qualquer sala."""
    if KSR.tm.t_is_canceled() > 0:
        return 1
    # Prazo de resposta esgotado (408/504) ou serviço indisponível (503).
    # O 503 local da sala fechada nunca passa por esta função.
    if KSR.pv.geti("$T_reply_code") in (408, 503, 504):
        kpi.inc("conferencias_falhadas")
    return 1


def pedido_em_dialogo(metodo):
    """ACK, BYE, re-INVITE, ... de um diálogo já estabelecido (o To tem tag).

    Como no pedido inicial fizemos record_route(), os pedidos seguintes do diálogo
    trazem um cabeçalho Route a apontar para este proxy e o R-URI é o Contact do
    outro lado (terminal ou SEMS) (RFC 3261, 12.2.1.1 e 16.12). O loose_route()
    consome o Route e basta reencaminhar.
    """
    if KSR.rr.loose_route() > 0:
        return relay()

    if metodo == "ACK":
        # ACK de uma resposta negativa (ex.: 404) que pertence a uma transação
        # já conhecida: o tm absorve-o ou encaminha-o. Se não pertencer a nenhuma
        # (p.ex. ACK a um 404 gerado aqui pelo sl), descarta-se: um ACK nunca tem
        # resposta (RFC 3261, 17.1.1.3).
        if KSR.tm.t_check_trans() > 0:
            KSR.tm.t_relay()
        return 1

    # Sem Route (o terminal não respeitou o Record-Route): comportamento do lab #4,
    # localizar o destino pelo R-URI.
    if KSR.registrar.lookup(config.TABELA_REGISTOS) == 1:
        return relay()
    KSR.sl.send_reply(404, "Not Found")
    return 1
