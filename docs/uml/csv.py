#!/usr/bin/env python3
"""Gera _csv.iuml: os desenhos da Connection State View (CSV) usados nos diagramas de sequência.

Notação (a do enunciado, secção 3.2, exemplo da conferência):
  - cada caixa é o estado das ligações de média num momento do diagrama;
  - o ponto (●) é o serviço ConferenceControl 2.0 (Kamailio), por onde passa a sinalização;
  - cada linha é uma ligação de média de um participante:
      tracejada = a ser estabelecida (oferta SDP enviada, ainda sem resposta/ACK)
      cheia     = estabelecida (a média flui)
      sem linha e nome a cinzento = terminada (BYE) ou recusada;
  - à esquerda (c) quem criou a primeira ligação; à direita R = recurso (o servidor de conferências,
    SEMS, ou o outro terminal numa chamada simples); p1 e p2 = participantes que entram depois.

Uso: python3 docs/uml/csv.py   (depois gerar as imagens com o PlantUML, ver README.md)
"""
from pathlib import Path

# Cada desenho: nome -> pernas. Perna = (nome mostrado, estado); estado: "pend", "ativo" ou "fim".
#   c = perna à esquerda; r = à direita; p1 = em cima à direita; p2 = em baixo à direita
DESENHOS = {
    # 03 · chamada alice -> bob (T05)
    "csv_03_oferta": dict(c=("alice", "pend"), r=("bob", "pend")),
    "csv_03_ativa": dict(c=("alice", "ativo"), r=("bob", "ativo")),
    "csv_03_fim": dict(c=("alice", "fim"), r=("bob", "fim")),
    # 04 · CANCEL
    "csv_04_oferta": dict(c=("alice", "pend"), r=("bob", "pend")),
    "csv_04_fim": dict(c=("alice", "fim"), r=("bob", "fim")),
    # 05 · sala comum
    "csv_05_a_oferta": dict(c=("alice", "pend"), r=("SEMS", "pend")),
    "csv_05_a_ativa": dict(c=("alice", "ativo"), r=("SEMS", "ativo")),
    "csv_05_b_oferta": dict(c=("alice", "ativo"), r=("SEMS", "ativo"), p1=("bob", "pend")),
    "csv_05_b_ativa": dict(c=("alice", "ativo"), r=("SEMS", "ativo"), p1=("bob", "ativo")),
    "csv_05_b_saiu": dict(c=("alice", "ativo"), r=("SEMS", "ativo"), p1=("bob", "fim")),
    "csv_05_fim": dict(c=("alice", "fim"), r=("SEMS", "fim"), p1=("bob", "fim")),
    # 06 · PIN
    "csv_06_oferta": dict(c=("manel", "pend"), r=("SEMS", "pend")),
    "csv_06_ativa": dict(c=("manel", "ativo"), r=("SEMS", "ativo")),
    # 08 · sala de equipa: abrir e fechar
    "csv_08_oferta": dict(c=("leader", "pend"), r=("SEMS", "pend")),
    "csv_08_ativa": dict(c=("leader", "ativo"), r=("SEMS", "ativo")),
    "csv_08_fim": dict(c=("leader", "fim"), r=("SEMS", "fim")),
    # 09 · sala de equipa: pedido de acesso
    "csv_09_sala": dict(c=("leader", "ativo"), r=("SEMS", "ativo")),
    "csv_09_pedido": dict(c=("leader", "ativo"), r=("SEMS", "ativo"), p1=("alice", "pend")),
    "csv_09_aceite": dict(c=("leader", "ativo"), r=("SEMS", "ativo"), p1=("alice", "ativo")),
    "csv_09_recusado": dict(c=("leader", "ativo"), r=("SEMS", "ativo"), p1=("alice", "fim")),
}

# Geometria (unidades do viewBox)
L, R, T, B = 52, 168, 8, 64          # caixa
CX, CY = (L + R) // 2, (T + B) // 2  # ponto central
LARG, ALT = 226, 72
FIM_PERNA = {"c": (L, CY), "r": (R, CY), "p1": (R, T + 7), "p2": (R, B - 7)}
CINZA = "#9A9A9A"


def tracejado(x1, y1, x2, y2, traco=6.0, espaco=4.0):
    """Segmentos de um tracejado (o PlantUML ignora stroke-dasharray nos sprites)."""
    dx, dy = x2 - x1, y2 - y1
    comp = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / comp, dy / comp
    d, partes = 0.0, []
    while d < comp:
        e = min(d + traco, comp)
        partes.append("M%.1f %.1f L%.1f %.1f" % (x1 + ux * d, y1 + uy * d, x1 + ux * e, y1 + uy * e))
        d = e + espaco
    return " ".join(partes)


def texto(x, y, s, cor):
    return '<text x="%d" y="%d" font-size="11" fill="%s">%s</text>' % (x, y, cor, s)


def desenho(pernas):
    el = ['<path d="M%d %d L%d %d Q%d %d %d %d L%d %d Q%d %d %d %d L%d %d Q%d %d %d %d L%d %d Q%d %d %d %d Z" '
          'fill="none" stroke="#000000" stroke-width="2.5"/>'
          % (L + 10, T, R - 10, T, R, T, R, T + 10, R, B - 10, R, B, R - 10, B, L + 10, B, L, B, L, B - 10,
             L, T + 10, L, T, L + 10, T)]
    for perna, (nome, estado) in pernas.items():
        x, y = FIM_PERNA[perna]
        if estado == "ativo":
            el.append('<path d="M%d %d L%d %d" fill="none" stroke="#000000" stroke-width="2"/>' % (CX, CY, x, y))
        elif estado == "pend":
            el.append('<path d="%s" fill="none" stroke="#000000" stroke-width="2"/>' % tracejado(CX, CY, x, y))
        cor = CINZA if estado == "fim" else "#000000"
        if perna == "c":
            el.append(texto(L - 4 - 6 * len(nome), CY + 4, nome, cor))
        elif perna == "r":
            el.append(texto(R + 5, CY + 4, nome, cor))
        elif perna == "p1":
            el.append(texto(R + 5, T + 8, nome, cor))
        else:
            el.append(texto(R + 5, B, nome, cor))
    el.append('<circle cx="%d" cy="%d" r="6" fill="#000000"/>' % (CX, CY))
    return '<svg viewBox="0 0 %d %d">%s</svg>' % (LARG, ALT, "".join(el))


def main():
    destino = Path(__file__).with_name("_csv.iuml")
    linhas = ["' Desenhos da Connection State View. GERADO por csv.py: não editar à mão.",
              "' Uso num diagrama:  note right of X #FFFFFF;line:FFFFFF : <$csv_03_ativa>", ""]
    for nome, pernas in DESENHOS.items():
        linhas.append("sprite %s %s" % (nome, desenho(pernas)))
    destino.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print("escrito", destino, "(%d desenhos)" % len(DESENHOS))


if __name__ == "__main__":
    main()
