#!/usr/bin/env python3
"""Gera o diagrama GRL do ConferenceControl 2.0 (grl.svg e, no macOS, grl.png).

Notação GRL (Goal-oriented Requirement Language, como no exemplo do enunciado):
  ator      limite tracejado com o nome          objetivo  retângulo de cantos redondos
  softgoal  "nuvem" (lados côncavos)              tarefa    hexágono
  recurso   retângulo
  decomposição  linha com barra no elemento-pai (And: todos; Or: alternativas)
  contribuição  seta com o tipo (Help +, Some+ +, Hurt −)
  dependência   linha com um "D" virado para o elemento de que se depende

O conteúdo (elementos e ligações) está todo nas tabelas abaixo; a justificação está em README.md.
Uso: python3 docs/grl/grl.py
"""
import math
import shutil
import subprocess
from pathlib import Path

DY = 60                        # espaço para o título
LARG, ALT = 2600, 1730
FONTE = "Helvetica, Arial, sans-serif"
VERDE, VERMELHO, AZUL = "#1B7F2A", "#C0392B", "#2E4BD6"

# ---------------------------------------------------------------------------
# Atores: nome, x1, y1, x2, y2
# ---------------------------------------------------------------------------
ATORES = [
    ("Empresa assinante (PME)", 30, 60, 700, 470),
    ("Colaborador (utilizador acme.operador)", 740, 60, 1640, 570),
    ("Chefe de equipa (sip:leader@acme.operador)", 1680, 60, 2570, 570),
    ("Operador ACME", 30, 650, 2570, 1340),
]

# ---------------------------------------------------------------------------
# Elementos: id -> (tipo, cx, cy, largura, texto)
# ---------------------------------------------------------------------------
E = {
    # Empresa assinante
    "E_prod": ("softgoal", 140, 150, 170, "Produtividade\nda empresa"),
    "E_coes": ("softgoal", 345, 150, 150, "Coesão social"),
    "E_seg": ("softgoal", 575, 150, 190, "Serviço seguro\n(obrigatório)"),
    "E_disp": ("goal", 330, 280, 230, "Disponibilizar o serviço\naos colaboradores"),
    "E_ass": ("task", 330, 400, 220, "Assinar o\nConferenceControl 2.0"),
    # Colaborador
    "C_prod": ("softgoal", 1000, 150, 170, "Produtividade"),
    "C_conc": ("softgoal", 1380, 150, 230, "Compatibilizar vida\nprofissional e pessoal"),
    "C_usar": ("goal", 1190, 280, 240, "Utilizar\nConferenceControl 2.0"),
    "C_ass": ("resource", 900, 245, 190, "Assinatura válida\nno acme.operador"),
    "C_term": ("resource", 900, 318, 190, "Terminal com\nligação"),
    "C_reg": ("task", 840, 410, 160, "Registar\no terminal"),
    "C_cham": ("task", 1030, 410, 170, "Fazer chamadas\nde voz"),
    "C_comum": ("task", 1220, 410, 170, "Entrar na\nsala comum"),
    "C_pedir": ("task", 1430, 410, 200, "Pedir acesso à\nsala de equipa"),
    # Chefe de equipa
    "L_gest": ("softgoal", 2125, 150, 210, "Gestão eficiente\nde equipas"),
    "L_ctrl": ("goal", 2125, 280, 230, "Controlar a\nsala de equipa"),
    "L_aor": ("resource", 2420, 280, 220, "AoR especial\nsip:leader@acme.operador"),
    "L_abrir": ("task", 1830, 410, 190, "Abrir a sala\n(entra primeiro)"),
    "L_dec": ("task", 2125, 410, 220, "Aceitar (#) ou\nrejeitar (*) pedidos"),
    "L_fechar": ("task", 2440, 410, 190, "Fechar a sala\n(sai por último)"),
    # Operador ACME
    "O_seg": ("softgoal", 330, 730, 190, "Serviço seguro\n(obrigatório)"),
    "O_port": ("softgoal", 1000, 730, 220, "Portfólio de serviços\nenriquecido"),
    "O_traf": ("softgoal", 1290, 730, 190, "Tráfego de voz\n+10%"),
    "O_lucro": ("softgoal", 1700, 730, 180, "Lucros do\noperador"),
    "O_ctrl": ("goal", 330, 860, 230, "Controlar o acesso\nao serviço"),
    "O_oferecer": ("goal", 1380, 860, 250, "Oferecer\nConferenceControl 2.0"),
    "O_sems": ("resource", 1660, 860, 230, "Servidores de\nconferências (SEMS)"),
    "O_mon": ("goal", 2330, 860, 250, "Monitorizar o desempenho\ndo serviço (KPIs)"),
    "O_dom": ("task", 200, 990, 230, "Verificar o domínio\nacme.operador (403)"),
    "O_pin": ("task", 470, 990, 230, "Validar o PIN por\nSIP MESSAGE (200 / 403)"),
    "O_basicos": ("goal", 935, 990, 180, "Serviços básicos"),
    "O_comum": ("goal", 1340, 990, 190, "Sala comum\nsip:common"),
    "O_equipa": ("goal", 1860, 990, 190, "Sala de equipa\nsip:team"),
    "O_kpi": ("task", 2230, 990, 220, "Contar KPIs (persistente\ne não persistente)"),
    "O_gnmi": ("task", 2460, 990, 190, "Consultar KPIs\npor gNMI"),
    "O_reg": ("task", 740, 1130, 180, "Registar e deregistar\nutilizadores (200/404)"),
    "O_rej": ("task", 935, 1130, 180, "Rejeitar registos de\noutros domínios (403)"),
    "O_cham": ("task", 1130, 1130, 180, "Estabelecer e terminar\nsessões de voz"),
    "O_encam": ("task", 1340, 1130, 180, "Encaminhar INVITE\ne BYE para o SEMS"),
    "O_eq1": ("task", 1560, 1130, 180, "O leader abre\ne fecha a sala"),
    "O_eq2": ("task", 1755, 1130, 180, "Sala fechada:\n503"),
    "O_eq3": ("task", 1950, 1130, 180, "Avisar o leader\n(SIP MESSAGE)"),
    "O_eq4": ("task", 2145, 1130, 180, "Decisão por DTMF\n(# aceita, * 603)"),
    "O_yang": ("resource", 2460, 1130, 190, "Modelo YANG\ndos KPIs"),
    "O_db": ("resource", 935, 1280, 200, "Base de dados\nde registos"),
}
H = 54   # altura dos elementos

# Decomposições: pai -> (tipo, [filhos])
DECOMP = [
    ("E_disp", "And", ["E_ass"]),
    ("C_usar", "And", ["C_reg", "C_cham", "C_comum", "C_pedir", "C_ass", "C_term"]),
    ("L_ctrl", "And", ["L_abrir", "L_dec", "L_fechar", "L_aor"]),
    ("O_ctrl", "Or", ["O_dom", "O_pin"]),
    ("O_oferecer", "And", ["O_basicos", "O_comum", "O_equipa", "O_sems"]),
    ("O_basicos", "And", ["O_reg", "O_rej", "O_cham"]),
    ("O_comum", "And", ["O_encam"]),
    ("O_equipa", "And", ["O_eq1", "O_eq2", "O_eq3", "O_eq4"]),
    ("O_mon", "And", ["O_kpi", "O_gnmi"]),
]
# Contribuições: origem, destino, tipo
CONTRIB = [
    ("E_disp", "E_prod", "Help"), ("E_disp", "E_coes", "Hurt"),
    ("C_usar", "C_prod", "Help"), ("C_usar", "C_conc", "Help"),
    ("L_ctrl", "L_gest", "Help"),
    ("O_ctrl", "O_seg", "Some+"),
    ("O_oferecer", "O_port", "Help"), ("O_oferecer", "O_traf", "Help"),
    ("O_traf", "O_lucro", "Help"), ("O_sems", "O_lucro", "Hurt"),
]
# Dependências: quem depende (depender) -> de quem/de quê (dependee), pontos de controlo opcionais (curva)
DEPEND = [
    ("E_seg", "O_seg", None),
    ("C_ass", "E_ass", None),
    ("C_pedir", "L_dec", [(1700, 560), (1950, 560)]),
    ("C_usar", "O_oferecer", [(1760, 290), (1560, 700)]),
    ("L_abrir", "O_equipa", None),
    ("O_reg", "O_db", None),
    ("O_cham", "O_db", None),
    ("O_gnmi", "O_yang", None),
]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def caixa(i):
    tipo, cx, cy, w, _ = E[i]
    return cx - w / 2, cy - H / 2 + DY, cx + w / 2, cy + H / 2 + DY


def centro(i):
    _, cx, cy, _, _ = E[i]
    return cx, cy + DY


def borda(i, dx, dy):
    """Ponto onde a semirreta do centro de i com direção (dx, dy) sai da caixa de i."""
    x1, y1, x2, y2 = caixa(i)
    cx, cy = centro(i)
    t = min(((x2 - cx) / abs(dx)) if dx else 1e9, ((y2 - cy) / abs(dy)) if dy else 1e9)
    return cx + dx * t, cy + dy * t


def ligar(a, b):
    (ax, ay), (bx, by) = centro(a), centro(b)
    dx, dy = bx - ax, by - ay
    return borda(a, dx, dy), borda(b, -dx, -dy)


def texto(cx, cy, s, tam=11.5, peso="normal", cor="#000000", ancora="middle"):
    linhas = s.split("\n")
    y0 = cy - (len(linhas) - 1) * tam * 0.6 + tam * 0.35
    return "".join('<text x="%.1f" y="%.1f" font-family="%s" font-size="%s" font-weight="%s" fill="%s" '
                   'text-anchor="%s">%s</text>' % (cx, y0 + k * tam * 1.2, FONTE, tam, peso, cor, ancora, esc(l))
                   for k, l in enumerate(linhas))


def rotulo(x, y, s, cor, tam=11.5):
    """Texto de uma linha com fundo branco, a começar em x (linha de base y)."""
    w = len(s) * tam * 0.6 + 6
    return ('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#FFFFFF"/>' % (x - 3, y - tam, w, tam + 4)
            + texto(x, y - tam * 0.35, s, tam, "bold", cor, "start"))


def forma(tipo, x1, y1, x2, y2):
    w, h = x2 - x1, y2 - y1
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    est = 'fill="#FFFFFF" stroke="#000000" stroke-width="2"'
    if tipo == "goal":
        return '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" %s/>' % (x1, y1, w, h, h / 2, est)
    if tipo == "softgoal":
        r = h / 2
        return ('<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f A%.1f %.1f 0 0 1 %.1f %.1f Q%.1f %.1f %.1f %.1f '
                'A%.1f %.1f 0 0 1 %.1f %.1f Z" %s/>'
                % (x1 + r, y1, cx, y1 + 9, x2 - r, y1, r, r, x2 - r, y2, cx, y2 - 9, x1 + r, y2, r, r, x1 + r, y1, est))
    if tipo == "task":
        k = 14
        pts = [(x1 + k, y1), (x2 - k, y1), (x2, cy), (x2 - k, y2), (x1 + k, y2), (x1, cy)]
        return '<polygon points="%s" %s/>' % (" ".join("%.1f,%.1f" % p for p in pts), est)
    return '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" %s/>' % (x1, y1, w, h, est)


def ator(nome, x1, y1, x2, y2):
    y1, y2 = y1 + DY, y2 + DY
    s = ('<rect x="%d" y="%d" width="%d" height="%d" rx="70" fill="#FBFBFB" stroke="#555555" '
         'stroke-width="2" stroke-dasharray="3,4"/>' % (x1, y1, x2 - x1, y2 - y1))
    # boneco
    hx, hy = x1 + 40, y1 + 14
    s += ('<circle cx="%d" cy="%d" r="5" fill="none" stroke="#000" stroke-width="1.5"/>'
          '<path d="M%d %d L%d %d M%d %d L%d %d M%d %d L%d %d L%d %d" fill="none" stroke="#000" stroke-width="1.5"/>'
          % (hx, hy, hx, hy + 5, hx, hy + 15, hx - 7, hy + 9, hx + 7, hy + 9, hx - 6, hy + 23, hx, hy + 15, hx + 6, hy + 23))
    s += texto(x1 + 54, y1 + 22, nome, 13, "bold", ancora="start")
    return s


def seta(x, y, ux, uy, cor):
    """Ponta de seta cheia em (x, y), a apontar na direção (ux, uy)."""
    px, py = -uy, ux
    a = (x - ux * 12 + px * 5, y - uy * 12 + py * 5)
    b = (x - ux * 12 - px * 5, y - uy * 12 - py * 5)
    return '<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="%s"/>' % (x, y, a[0], a[1], b[0], b[1], cor)


def letra_d(mx, my, ux, uy):
    """Símbolo D da dependência: lado plano para quem depende, curva para o elemento de que se depende."""
    px, py = -uy, ux
    c = (mx - ux * 5, my - uy * 5)
    pts = [(c[0] + 9 * (math.cos(t) * px + math.sin(t) * ux), c[1] + 9 * (math.cos(t) * py + math.sin(t) * uy))
           for t in [k * math.pi / 12 for k in range(13)]]
    return '<polygon points="%s" fill="#FFFFFF" stroke="#000000" stroke-width="1.8"/>' % " ".join("%.1f,%.1f" % p for p in pts)


def bezier(p, t):
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = p
    m = 1 - t
    x = m ** 3 * x0 + 3 * m * m * t * x1 + 3 * m * t * t * x2 + t ** 3 * x3
    y = m ** 3 * y0 + 3 * m * m * t * y1 + 3 * m * t * t * y2 + t ** 3 * y3
    dx = 3 * m * m * (x1 - x0) + 6 * m * t * (x2 - x1) + 3 * t * t * (x3 - x2)
    dy = 3 * m * m * (y1 - y0) + 6 * m * t * (y2 - y1) + 3 * t * t * (y3 - y2)
    n = math.hypot(dx, dy)
    return x, y, dx / n, dy / n


def svg():
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">' % (LARG, ALT, LARG, ALT),
           '<rect x="0" y="0" width="%d" height="%d" fill="#FFFFFF"/>' % (LARG, ALT),
           texto(LARG / 2, 30, "GRL · ConferenceControl 2.0 (Grupo 10): atores, objetivos, tarefas, recursos e relações", 18, "bold")]
    for a in ATORES:
        out.append(ator(*a))
    lig, rotulos = [], []
    # decomposições
    for pai, tipo, filhos in DECOMP:
        for f in filhos:
            (fx, fy), (px, py) = ligar(f, pai)
            ux, uy = (px - fx), (py - fy)
            n = math.hypot(ux, uy); ux, uy = ux / n, uy / n
            bx, by = px - ux * 4, py - uy * 4
            lig.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="1.6"/>' % (fx, fy, px, py))
            lig.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="3"/>'
                       % (bx - uy * 8, by + ux * 8, bx + uy * 8, by - ux * 8))
        x1, y1, x2, y2 = caixa(pai)
        cx, _ = centro(pai)
        rotulos.append(rotulo(cx + 8, y2 + 22, tipo, "#333333", 11))
    # contribuições
    for a, b, tipo in CONTRIB:
        (ax, ay), (bx, by) = ligar(a, b)
        n = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / n, (by - ay) / n
        cor = VERMELHO if tipo == "Hurt" else VERDE
        sinal = "−" if tipo == "Hurt" else "+"
        lig.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.8"/>' % (ax, ay, bx - ux * 10, by - uy * 10, cor))
        lig.append(seta(bx, by, ux, uy, cor))
        mx, my = (ax + bx) / 2, (ay + by) / 2
        rotulos.append(rotulo(mx + 8, my + 6, "%s %s" % (sinal, tipo), cor))
    # dependências
    for a, b, ctrl in DEPEND:
        if ctrl:
            (ax, ay) = borda(a, ctrl[0][0] - centro(a)[0], ctrl[0][1] + DY - centro(a)[1])
            (bx, by) = borda(b, ctrl[1][0] - centro(b)[0], ctrl[1][1] + DY - centro(b)[1])
            p = [(ax, ay), (ctrl[0][0], ctrl[0][1] + DY), (ctrl[1][0], ctrl[1][1] + DY), (bx, by)]
            lig.append('<path d="M%.1f %.1f C%.1f %.1f %.1f %.1f %.1f %.1f" fill="none" stroke="#000" stroke-width="1.6"/>'
                       % (p[0] + p[1] + p[2] + p[3]))
            mx, my, ux, uy = bezier(p, 0.5)
        else:
            (ax, ay), (bx, by) = ligar(a, b)
            lig.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="1.6"/>' % (ax, ay, bx, by))
            n = math.hypot(bx - ax, by - ay)
            mx, my, ux, uy = (ax + bx) / 2, (ay + by) / 2, (bx - ax) / n, (by - ay) / n
        lig.append(letra_d(mx, my, ux, uy))
    out += lig
    for i, (tipo, cx, cy, w, txt) in E.items():
        out.append(forma(tipo, *caixa(i)))
        out.append(texto(cx, cy + DY, txt))
    out += rotulos
    out.append(legenda())
    out.append("</svg>")
    return "\n".join(out)


def legenda():
    y = 1430
    s = ['<rect x="30" y="%d" width="2540" height="265" fill="#FFFFFF" stroke="#999999"/>' % (y - 30),
         texto(50, y - 8, "Legenda (notação GRL)", 13, "bold", ancora="start")]
    itens = [("goal", "Objetivo (goal)"), ("softgoal", "Softgoal (qualidade)"), ("task", "Tarefa"), ("resource", "Recurso")]
    x = 60
    for tipo, nome in itens:
        s.append(forma(tipo, x, y + 20, x + 150, y + 20 + 44))
        s.append(texto(x + 75, y + 42, nome, 11))
        x += 190
    # ator
    s.append('<rect x="%d" y="%d" width="150" height="44" rx="22" fill="#FBFBFB" stroke="#555" stroke-width="2" stroke-dasharray="3,4"/>' % (x, y + 20))
    s.append(texto(x + 75, y + 42, "Ator (limite)", 11))
    # ligações
    yl = y + 120
    s.append('<line x1="60" y1="%d" x2="180" y2="%d" stroke="#000" stroke-width="1.6"/>' % (yl, yl))
    s.append('<line x1="176" y1="%d" x2="176" y2="%d" stroke="#000" stroke-width="3"/>' % (yl - 8, yl + 8))
    s.append(texto(195, yl + 4, "Decomposição: And = o pai precisa de todos os filhos; Or = alternativas (basta uma)", 11.5, ancora="start"))
    s.append('<line x1="60" y1="%d" x2="170" y2="%d" stroke="%s" stroke-width="1.8"/>' % (yl + 40, yl + 40, VERDE))
    s.append(seta(180, yl + 40, 1, 0, VERDE))
    s.append(texto(195, yl + 44, "Contribuição positiva: + Help (ajuda), + Some+ (ajuda de alguma forma)", 11.5, cor=VERDE, ancora="start"))
    s.append('<line x1="60" y1="%d" x2="170" y2="%d" stroke="%s" stroke-width="1.8"/>' % (yl + 80, yl + 80, VERMELHO))
    s.append(seta(180, yl + 80, 1, 0, VERMELHO))
    s.append(texto(195, yl + 84, "Contribuição negativa: − Hurt (prejudica)", 11.5, cor=VERMELHO, ancora="start"))
    s.append('<line x1="1100" y1="%d" x2="1240" y2="%d" stroke="#000" stroke-width="1.6"/>' % (yl, yl))
    s.append(letra_d(1170, yl, 1, 0))
    s.append(texto(1255, yl + 4, "Dependência: quem está à esquerda depende do elemento do lado curvo do D", 11.5, ancora="start"))
    s.append(texto(1100, yl + 44, "Fonte: «Notas dos requisitos do serviço» do enunciado. Justificação de cada elemento em docs/grl/README.md.", 11.5, ancora="start"))
    s.append(texto(1100, yl + 84, "User Stories derivadas: docs/backlog/product-backlog.md (cartões #1 a #11 do Trello).", 11.5, ancora="start"))
    return "".join(s)


def main():
    pasta = Path(__file__).parent
    destino = pasta / "grl.svg"
    destino.write_text(svg(), encoding="utf-8")
    print("escrito", destino)
    if shutil.which("sips"):        # macOS: converte para PNG (para anexar no Trello)
        subprocess.run(["sips", "-s", "format", "png", str(destino), "--out", str(pasta / "grl.png")],
                       check=True, capture_output=True)
        print("escrito", pasta / "grl.png")


if __name__ == "__main__":
    main()
