"""Executar numa instância de teste com sala de equipa fechada e SEMS ativo."""
from concurrent.futures import ThreadPoolExecutor

from sip_teste import UA, aleatorio


def validar(ua, corpo, esperado, uri="sip:validar@acme.operador"):
    ua.enviar(ua.pedido("MESSAGE", uri, uri, aleatorio(), aleatorio(), aleatorio(),
                        corpo=corpo, tipo="text/plain"))
    assert ua.esperar_final().codigo == esperado


if __name__ == "__main__":
    comum = "sip:common@acme.operador"
    equipa = "sip:team@acme.operador"
    ua = UA("manel", "outro.operador", 5070)
    assert ua.invite(comum)[0].codigo == 403
    validar(ua, "1234", 403)
    validar(ua, "0000", 403, "sip:validar@outro.operador")
    assert ua.invite(equipa)[0].codigo == 403
    validar(ua, "0000\r\n", 200)
    assert ua.register(60).codigo == 403
    assert ua.invite("sip:alice@acme.operador")[0].codigo == 403
    assert ua.invite(equipa)[0].codigo == 503
    resposta, dialogo = ua.invite(comum)
    assert resposta.codigo == 200
    assert ua.bye(dialogo).codigo == 200
    outro = UA("leader", "outro.operador", 5071)
    assert outro.invite(comum)[0].codigo == 403
    validar(outro, "0000", 200)
    assert outro.invite(equipa)[0].codigo == 503

    chefe = UA("leader", "acme.operador", 5072)
    assert chefe.register(300).codigo == 200
    resposta, d = chefe.invite(equipa)
    assert resposta.codigo == 200
    with ThreadPoolExecutor(max_workers=1) as executor:
        for tecla, esperado in (("*", 603), ("#", 200)):
            pedido = executor.submit(ua.invite, equipa)
            aviso, origem = chefe.receber()
            assert aviso.metodo == "MESSAGE" and ua.aor in aviso.corpo
            chefe.responder(aviso, origem, 200, "OK", aleatorio())
            chefe.enviar(chefe.pedido("INFO", d["alvo"], equipa, d["call_id"],
                                      d["from_tag"], aleatorio(), d["to_tag"], d["extra"],
                                      "Signal=" + tecla, "application/dtmf-relay"))
            assert chefe.esperar_final().codigo == 200
            resposta, membro = pedido.result()
            assert resposta.codigo == esperado
    assert ua.bye(membro).codigo == 200
    assert chefe.bye(d).codigo == 200
    assert chefe.register(0).codigo == 200
