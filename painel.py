import datetime as dt
import hashlib
import html
import io
import json

import pandas as pd
import streamlit as st

import armazenamento
import execucoes as ex
import precificacao as pc
import tema
from painel_css import CSS_PAINEL, FONTES_PAINEL

_e = html.escape
XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

# (chave, nome no menu, ícone, trilha no topo)
PAGINAS = [
    ("inicio", "Início", ":material/home:", "01 / INÍCIO"),
    ("precificacao", "Precificação", ":material/bar_chart:", "02 / PRECIFICAÇÃO"),
    ("extracao", "Extração", ":material/swap_horiz:", "03 / EXTRAÇÃO"),
    ("acompanhamento", "Acompanhamento", ":material/check_circle:", "04 / ACOMPANHAMENTO"),
    ("relatorios", "Relatórios", ":material/description:", "05 / RELATÓRIOS"),
]
NOMES = [p[1] for p in PAGINAS]
STATUS = {
    "executando": ("Executando", "run"),
    "concluida": ("Concluída", "ok"),
    "alertas": ("Com alertas", "warn"),
    "erro": ("Erro", "err"),
}
CORES_BARRA = ["rgba(52,211,153,.80)", "#d4d4d8", "#a1a1aa", "#71717a", "#3f3f46"]
CINZAS = ["#E6E6E6", "#a1a1aa", "#71717a", "#52525b", "#3f3f46", "#27272a"]
# o rótulo descreve a margem retida pela casa (VF − repasse): AD TOP retém mais, AD ZERO menos
BADGES = ["MARGEM MÁX.", "ALTA", "PADRÃO", "REDUZIDA", "MARGEM MÍN."]
DIAS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro",
         "outubro", "novembro", "dezembro"]
ICONE = ('<svg viewBox="0 0 24 24" fill="none" stroke="#52525b" stroke-width="1.5" stroke-linecap="round" '
         'stroke-linejoin="round"><path d="M12 16V4m0 0L7 9m5-5 5 5"/>'
         '<path d="M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3"/></svg>')


# ----------------------------------------------------------------------
# Auxiliares
# ----------------------------------------------------------------------
def _seguro(fn, *args, **kw):
    """Chama o widget com os parâmetros novos e recua se a versão do Streamlit não os tiver."""
    for retirar in ((), ("width",), ("width", "icon")):
        try:
            return fn(*args, **{k: v for k, v in kw.items() if k not in retirar})
        except TypeError:
            continue
    return fn(*args)


def _card():
    return st.container(border=True)


def _card_sem_borda(key):
    try:
        return st.container(key=key)
    except TypeError:
        return st.container()


def _dt(iso):
    return dt.datetime.fromisoformat(iso) if iso else None


def _fmt_dh(iso):
    d = _dt(iso)
    return d.strftime("%d/%m/%Y %H:%M") if d else "-"


def _fmt_hm(iso):
    d = _dt(iso)
    return d.strftime("%d/%m %H:%M") if d else "-"


def _fmt_data(iso):
    return dt.date.fromisoformat(iso).strftime("%d/%m/%Y") if iso else "-"


def _fmt_dur(s):
    if s is None:
        return "-"
    return f"{s:.2f}s" if s < 60 else f"{int(s // 60)}min {int(s % 60)}s"


def _fmt_tam(b):
    if not b:
        return "-"
    return f"{b / 1024:.0f} KB" if b < 1024 * 1024 else f"{b / 1024 / 1024:.1f} MB"


def _n(v):
    try:
        return f"{int(v):,}".replace(",", ".")
    except Exception:  # noqa
        return str(v)


def _pct(d, casas=2):
    return f"{float(d):.{casas}f}".replace(".", ",")


def _n_prob(meta):
    r = meta.get("resumo") or {}
    return r.get("n_problemas", len(r.get("problemas") or []))


def _ir(nome):
    st.session_state.pagina = nome


def _inspecionar(mid):
    st.session_state.inspecionar = mid


def _pt(kicker, titulo, sub):
    return (f'<div><div class="pt-k">{_e(kicker)}</div><div class="pt-h">{_e(titulo)}</div>'
            f'<div class="pt-p">{_e(sub)}</div></div>')


def _titulo(kicker, titulo, sub):
    st.markdown(_pt(kicker, titulo, sub), unsafe_allow_html=True)


def _sl(texto, direita=""):
    st.markdown(f'<div class="sl2"><span>{_e(texto)}</span>{direita}</div>', unsafe_allow_html=True)


def _vazio(titulo, texto):
    st.markdown(f'<div class="vazio">{ICONE}<b>{_e(titulo)}</b>{_e(texto)}</div>', unsafe_allow_html=True)


def _spark(vals, cls=""):
    """Mini gráfico de linha (64x28) a partir de uma lista de valores."""
    w, h, n = 64, 28, len(vals)
    lo, hi = min(vals), max(vals)
    pts = []
    for i, v in enumerate(vals):
        x = 2 + i * (w - 4) / max(n - 1, 1)
        y = h / 2 if hi == lo else (h - 3) - (v - lo) / (hi - lo) * (h - 6)
        pts.append(f"{x:.1f} {y:.1f}")
    return (f'<svg class="spk {cls}" viewBox="0 0 {w} {h}" fill="none"><path d="M{" L".join(pts)}" '
            'stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def _mini(vals):
    hi = max(vals) or 1
    return '<div class="mini">' + "".join(
        f'<span style="height:{max(4, v / hi * 28):.0f}px"></span>' for v in vals) + "</div>"


def _kg(itens, colunas=4):
    """itens: [(rótulo, valor, rodapé, html_direito, classe_valor)]"""
    cel = []
    for i, (rot, val, rod, dir_, cls) in enumerate(itens):
        cel.append(
            f'<div class="spot"><div class="k-h"><span>{_e(rot)}</span><i>{i + 1:02d}</i></div>'
            f'<div class="k-m"><span class="k-v {cls}">{_e(str(val))}</span>{dir_}</div>'
            f'<div class="k-f">{_e(rod)}</div></div>')
    st.markdown(f'<div class="kg" style="--n:{colunas}">{"".join(cel)}</div>', unsafe_allow_html=True)


def _ranking(itens, vazio="Sem dados no período."):
    """itens: [(nome, valor, subtítulo)] já ordenados (maior primeiro)."""
    if not itens:
        st.markdown(f'<div class="msg info">{_e(vazio)}</div>', unsafe_allow_html=True)
        return
    maior = max(v for _, v, _ in itens) or 1
    linhas = []
    for i, (nome, val, sub) in enumerate(itens):
        linhas.append(
            f'<div class="rk-it{" top" if i == 0 else ""}"><div class="rk-row">'
            f'<span class="rk-n">{i + 1:02d}</span><span class="rk-name" title="{_e(str(nome))}">{_e(str(nome))}</span>'
            f'<span class="rk-v">{_n(val)}</span><div class="rk-bar"><i style="width:{val / maior * 100:.1f}%"></i></div>'
            f'{f"<div class=rk-s>{_e(sub)}</div>" if sub else ""}</div></div>')
    st.markdown(f'<div class="rk">{"".join(linhas)}</div>', unsafe_allow_html=True)


def _barra_ops(dados):
    total = sum(dados.values()) or 1
    segs, leg = [], []
    for i, (nome, n) in enumerate(dados.items()):
        cor = CINZAS[i % len(CINZAS)]
        segs.append(f'<span style="width:{n / total * 100:.2f}%;background:{cor}"></span>')
        leg.append(f'<span><i style="background:{cor}"></i>{_e(str(nome).title())} <b>{_n(n)}</b></span>')
    st.markdown(f'<div class="ops-bar">{"".join(segs)}</div><div class="ops-leg">{"".join(leg)}</div>',
                unsafe_allow_html=True)


def _tabela_html(linhas, cab):
    th = "".join(f'<th class="{"r" if n else ""}">{_e(t)}</th>' for t, n in cab)
    tr = "".join("<tr>" + "".join(f'<td class="{"r" if cab[j][1] else ""}">{_e(str(c))}</td>'
                                  for j, c in enumerate(l)) + "</tr>" for l in linhas)
    st.markdown(f'<table class="dt"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>', unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def _analisar(chave, nome, conteudo):
    return ex.analisar_planilha(chave, nome, conteudo)


# ----------------------------------------------------------------------
# Estrutura: barra superior, menu lateral e rodapé
# ----------------------------------------------------------------------
def _topbar(crumb):
    perm = armazenamento.modo() == "github"
    st.markdown(
        '<div class="tb2"><div class="tb2-l"><span class="dot"></span><span class="mono t1">AD PRICING ENGINE V4.2</span>'
        f'<span class="sl">/</span><span class="mono crumb">{_e(crumb)}</span></div>'
        '<div class="tb2-r mono">'
        f'<span class="live {"ok" if perm else ""}"><i></i>HISTÓRICO {"PERMANENTE" if perm else "TEMPORÁRIO"}</span>'
        f'<span>CRIPTOGRAFIA TLS 1.3</span><span class="sep">|</span>'
        f'<span class="clk">{tema.agora_brt():%H:%M} BRT</span></div></div>', unsafe_allow_html=True)


def _sidebar(usuario, sair):
    with st.sidebar:
        st.markdown(
            '<div class="sb-top">' + tema.logo(36, 18, glifo="#07080A") +
            '<div><span class="sb-t">PRICING</span><span class="sb-ativo mono">ATIVO</span></div></div>'
            '<div class="mod-lbl">Módulos operacionais</div>', unsafe_allow_html=True)
        for chave, nome, icone, _ in PAGINAS:
            ativo = st.session_state.pagina == nome
            _seguro(st.button, nome, key=f"nav_{chave}", icon=icone, type="primary" if ativo else "secondary",
                    on_click=_ir, args=(nome,), width="stretch")
        bancos = " · ".join(ex.SCRIPTS)
        st.markdown(
            '<div class="tele"><div class="r"><span>MOTOR DE CÁLCULO</span><span style="color:#34d399">ONLINE</span></div>'
            '<div class="bar"><i></i></div><div class="r"><span>BANCOS CONECTADOS</span>'
            f'<span style="color:#d4d4d8">{_e(bancos)}</span></div></div>', unsafe_allow_html=True)
        with _card_sem_borda("side_bottom"):
            st.markdown(
                f'<div class="op"><div class="av">{_e(usuario[:1].upper())}</div><div style="min-width:0">'
                f'<div class="n">Operador: {_e(usuario)}</div><div class="s"><i></i>Sessão autenticada</div></div></div>',
                unsafe_allow_html=True)
            if _seguro(st.button, "Sair", key="btn_sair_lateral", icon=":material/logout:", width="stretch"):
                sair()


def _rodape():
    st.markdown('<div class="foot"><span>© 2026 AD Pricing Systems. Todos os direitos reservados.</span>'
                '<span><span>Privacidade</span><span>Termos de Uso</span><span>Segurança</span></span></div>',
                unsafe_allow_html=True)


# ----------------------------------------------------------------------
# Downloads e painel de resultado
# ----------------------------------------------------------------------
def _downloads(meta, ctx):
    disp = ex.arquivos_disponiveis(meta)
    if not disp:
        if meta.get("arquivos"):
            st.markdown('<div class="msg info">Os arquivos desta execução expiraram no servidor. '
                        'Os dados continuam no histórico e nos relatórios.</div>', unsafe_allow_html=True)
        return
    cols = st.columns(len(disp))
    for col, (tipo, nome) in zip(cols, disp.items()):
        dados = ex.ler_arquivo(meta["usuario"], meta["id"], nome)
        with col:
            _seguro(st.download_button, tipo, dados, file_name=nome, mime=XLSX,
                    key=f"dl_{ctx}_{meta['id']}_{tipo}", icon=":material/download:", width="stretch")
            st.markdown(f'<div class="fn" title="{_e(nome)}">{_e(nome)}</div>', unsafe_allow_html=True)
    z1, z2 = st.columns(2)
    with z1:
        _seguro(st.download_button, "Baixar todos (.zip)", ex.zip_bytes(meta["usuario"], meta["id"]),
                file_name=f"{meta['script']}_{meta['convenio']}_{meta['id']}.zip".replace(" ", "_"),
                mime="application/zip", key=f"zip_{ctx}_{meta['id']}", icon=":material/folder_zip:", width="stretch")
    with z2:
        orig = ex.ler_origem_bytes(meta["usuario"], meta["id"])
        if orig:
            _seguro(st.download_button, "Planilha original", orig, file_name=meta["arquivo_origem"],
                    key=f"orig_{ctx}_{meta['id']}", icon=":material/description:", width="stretch")


def _painel(meta, ctx):
    rot, cls = STATUS.get(meta["status"], (meta["status"], ""))
    st.markdown(
        f'<div class="res-top"><span class="pl {cls}">{rot.upper()}</span>'
        f'<span class="res-m"><b>{_e(meta["script"])}</b> · {_e(meta["convenio"])} · '
        f'vigência {_fmt_data(meta["vigencia"])}</span>'
        f'<span class="res-m2">{_fmt_dh(meta["inicio"])} · {_fmt_dur(meta.get("duracao_s"))}</span></div>'
        f'<div class="res-f">{_e(meta["arquivo_origem"])}</div>', unsafe_allow_html=True)
    if meta["status"] == "executando":
        st.markdown('<div class="run-bar"></div>', unsafe_allow_html=True)
        return
    if meta["status"] == "erro":
        st.markdown(f'<div class="msg err">{_e(meta.get("erro", "Erro desconhecido."))}</div>', unsafe_allow_html=True)
        if meta.get("traceback"):
            with st.popover("Detalhes técnicos"):
                st.code(meta["traceback"])
        return
    r = meta.get("resumo") or {}
    _kg([("LINHAS NA ORIGEM", _n(r.get("linhas_origem", 0)), "planilha do banco", "", ""),
         ("REGRAS", _n(r.get("regras", 0)), "linhas geradas", "", ""),
         ("ENTIDADE", _n(r.get("entidade", 0)), "linhas geradas", "", ""),
         ("TABELA", _n(r.get("tabela", 0)), "linhas geradas", "", "")])
    if r.get("por_op"):
        _barra_ops(r["por_op"])
    n = _n_prob(meta)
    if n:
        with st.popover(f"⚠ {n} ponto(s) para verificar"):
            if r.get("erros"):
                st.markdown(f'<div class="msg err">{r["erros"]} linha(s) com erro foram gravadas com 0 em todos '
                            'os campos. Corrija ou remova antes de importar.</div>', unsafe_allow_html=True)
            for p in (r.get("problemas") or [])[:30]:
                st.markdown(f"- {p}")
            if n > len(r.get("problemas") or []):
                st.caption(f"... e mais {n - len(r.get('problemas') or [])}")
    else:
        st.markdown('<span class="pl ok">VALIDAÇÕES OK · SEM PENDÊNCIAS</span>', unsafe_allow_html=True)
    _downloads(meta, ctx)


def _etapas(meta):
    """Quatro etapas do lote, com valores reais da execução."""
    r = meta.get("resumo") or {}
    s = meta["status"]
    linhas, erros, n = r.get("linhas_origem", 0), r.get("erros", 0), _n_prob(meta)
    conform = 100.0 if not linhas else max(0.0, (linhas - erros) / linhas * 100)
    arq = len(meta.get("arquivos") or {})
    if s == "erro":
        return [("err", "Ingestão Planilha", "falha ao processar a planilha"), ("pend", "Validação Regras", "não executada"),
                ("pend", "Cálculo AD TOP-ZERO", "não executado"), ("pend", "Pacote Exportado", "nenhum arquivo")]
    if s == "executando":
        return [("ok", "Ingestão Planilha", "lendo..."), ("pend", "Validação Regras", "aguardando"),
                ("pend", "Cálculo AD TOP-ZERO", "aguardando"), ("pend", "Pacote Exportado", "aguardando")]
    return [
        ("ok", "Ingestão Planilha", f"{_n(linhas)} linhas lidas"),
        ("warn" if n else "ok", "Validação Regras", f"{conform:.0f}% conformidade" + (f" · {n} ponto(s)" if n else "")),
        ("ok", "Cálculo AD TOP-ZERO", f"{_n(r.get('regras', 0))} regras · 5 faixas AD"),
        ("ok", "Pacote Exportado", f"{arq} arquivos prontos"),
    ]


def _pipeline(meta, numero):
    rot, cls = STATUS.get(meta["status"], (meta["status"], ""))
    lcls = {"warn": "warn", "err": "err"}.get(cls, "")
    n = _n_prob(meta)
    dur = _fmt_dur(meta.get("duracao_s")).upper()
    fim = {"concluida": f"CONCLUÍDO EM {dur} · 0 ALERTAS", "alertas": f"CONCLUÍDO EM {dur} · {n} ALERTA(S)",
           "erro": "FALHOU · REVISE A PLANILHA", "executando": "EM ANDAMENTO"}.get(meta["status"], rot.upper())
    rotulo = {"ok": "OK", "warn": "ATENÇÃO", "err": "ERRO", "pend": "—"}
    cards = "".join(
        f'<div class="{c}"><div class="e">ETAPA {i + 1:02d} · {rotulo[c]}</div>'
        f'<div class="t">{_e(t)}</div><div class="d">{_e(d)}</div></div>' for i, (c, t, d) in enumerate(_etapas(meta)))
    st.markdown(
        f'<div class="lote-h {lcls}"><div class="a"><i></i><span>LOTE #{numero:02d} · {_e(meta["script"])} · {_e(meta["convenio"])}'
        f'</span></div><span class="b">{fim}</span></div><div class="etp">{cards}</div>', unsafe_allow_html=True)


def _conteudo_pacote(meta):
    st.markdown(
        '<div class="mono" style="font-size:10px;color:#34d399;letter-spacing:.05em">PACOTE VERIFICADO</div>'
        f'<div style="font-size:1.1rem;font-weight:600;color:#f4f4f5;margin:.2rem 0">{_e(meta["script"])} · {_e(meta["convenio"])}</div>'
        f'<div class="ks">Processado em {_fmt_dh(meta["inicio"])} · {_n((meta.get("resumo") or {}).get("linhas_origem", 0))} '
        'linhas extraídas.</div>', unsafe_allow_html=True)
    disp = ex.arquivos_disponiveis(meta)
    itens = "".join(
        f'<tr><td>{_e(nome)}</td><td class="r"><span class="pl {"ok" if tipo in disp else ""}">'
        f'{"OK" if tipo in disp else "EXPIRADO"}</span></td></tr>' for tipo, nome in (meta.get("arquivos") or {}).items())
    if itens:
        st.markdown(f'<table class="dt"><tbody>{itens}</tbody></table>', unsafe_allow_html=True)
    _downloads(meta, "dlg")


# ----------------------------------------------------------------------
# Página: Início
# ----------------------------------------------------------------------
def pagina_inicio(usuario):
    regs, aviso = ex.historico()
    fin = [m for m in regs if m["status"] != "executando"]
    agora = tema.agora_brt()
    saud = "Bom dia" if agora.hour < 12 else ("Boa tarde" if agora.hour < 18 else "Boa noite")

    c1, c2, c3 = st.columns([6, 2.2, 2.6], vertical_alignment="bottom")
    with c1:
        _titulo("01 / INÍCIO", f"{saud}, {usuario}",
                f"{DIAS[agora.weekday()].capitalize()}, {agora.day} de {MESES[agora.month - 1]} de {agora.year}"
                " · visão geral da operação")
    with c2:
        _seguro(st.button, "Importar Planilha Banco", key="qa_extracao", on_click=_ir, args=("Extração",), width="stretch")
    with c3:
        _seguro(st.button, "Simular AD TOP → ZERO  →", key="qa_precificacao", type="primary", on_click=_ir,
                args=("Precificação",), width="stretch")

    # séries dos últimos 7 dias (dados reais do histórico)
    hoje = agora.date()
    dias = [hoje - dt.timedelta(days=6 - i) for i in range(7)]

    def serie(fn):
        c = {d: 0 for d in dias}
        for m in fin:
            d = _dt(m["inicio"]).astimezone(tema.TZ).date()
            if d in c:
                c[d] += fn(m)
        return [c[d] for d in dias]

    s_pl = serie(lambda m: 1)
    s_ar = serie(lambda m: len(m.get("arquivos") or {}))
    s_li = serie(lambda m: (m.get("resumo") or {}).get("linhas_origem", 0))
    total = len(fin)
    arq = sum(len(m.get("arquivos") or {}) for m in fin)
    linhas = sum((m.get("resumo") or {}).get("linhas_origem", 0) for m in fin)
    ok = sum(1 for m in fin if m["status"] in ("concluida", "alertas"))
    taxa = ok / total * 100 if total else None
    sla = (taxa or 0) >= 95
    _kg([
        ("PLANILHAS IMPORTADAS", _n(total), "acumulado", _spark(s_pl), ""),
        ("ARQUIVOS GERADOS", _n(arq), "regras · entidade · tabela · precificação", _mini(s_ar[-4:]), ""),
        ("LINHAS PROCESSADAS", _n(linhas), "somadas das planilhas dos bancos", _spark(s_li, "b"), ""),
        ("TAXA DE SUCESSO", f"{taxa:.0f}%" if taxa is not None else "—", "execuções sem erro",
         f'<span class="pl {"ok" if sla else "warn"}">{"SLA OK" if sla else "REVISAR"}</span>' if taxa is not None else "",
         "ok" if sla else ""),
    ])

    esq, dir_ = st.columns([2, 1], gap="large")
    with esq:
        _sl("Acesso rápido", "<small>4 MÓDULOS DISPONÍVEIS</small>")
        itens = [
            ("EXTRAÇÃO", "Converta as planilhas dos bancos em REGRAS, ENTIDADE, TABELA e PRECIFICAÇÃO.",
             list(ex.SCRIPTS), "Extração", "extracao"),
            ("PRECIFICAÇÃO", "Simule o percentual de AD TOP a AD ZERO a partir de FLAT, bônus e seguro.",
             ["Simulador", "Grade", "Lote"], "Precificação", "precificacao"),
            ("ACOMPANHAMENTO", "Etapas de cada processo, alertas de validação e downloads.",
             ["Etapas", "Alertas"], "Acompanhamento", "acompanhamento"),
            ("RELATÓRIOS", "Ranking de arquivos gerados e exportação do histórico acumulado.",
             ["Ranking", "Excel"], "Relatórios", "relatorios"),
        ]
        for linha in (itens[:2], itens[2:]):
            cols = st.columns(2, gap="medium")
            for col, (nome, desc, tags, destino, k) in zip(cols, linha):
                with col:
                    with _card():
                        idx = [i[3] for i in itens].index(destino) + 1
                        st.markdown(
                            f'<div class="qc-h"><b>{nome}</b><i>{idx:02d}</i></div><div class="qc-p">{_e(desc)}</div>'
                            + "".join(f'<span class="chp">{_e(t)}</span>' for t in tags), unsafe_allow_html=True)
                        _seguro(st.button, "Abrir  →", key=f"abrir_{k}", on_click=_ir, args=(destino,), width="stretch")
    with dir_:
        _sl("Atividade recente", '<span class="live"><i></i>LIVE</span>')
        if not fin:
            with _card():
                _vazio("Nenhuma atividade ainda", "As execuções aparecem aqui.")
        for m in fin[:4]:
            cls = STATUS.get(m["status"], ("", ""))[1]
            r = m.get("resumo") or {}
            try:
                cont = st.container(key=f"act_{m['id']}")
                sobrepor = True
            except TypeError:
                cont, sobrepor = st.container(), False
            with cont:
                st.markdown(
                    f'<div class="spot act {cls}"><div class="act-1"><span class="act-n"><i></i>{_e(m["script"])} · '
                    f'{_e(m["convenio"])}</span><span class="act-t">{_fmt_hm(m["inicio"])}</span></div>'
                    f'<div class="act-2"><span>{_n(r.get("linhas_origem", 0))} linhas · {len(m.get("arquivos") or {})} '
                    f'arquivos · {_e(m["usuario"])}</span><em>inspecionar →</em></div></div>', unsafe_allow_html=True)
                _seguro(st.button, "Inspecionar" if sobrepor else "Inspecionar pacote",
                        key=f"insp_{m['id']}" if sobrepor else f"ver_{m['id']}", on_click=_inspecionar,
                        args=(m["id"],), width="stretch")

        # curva de margem AD: usa o estado atual do simulador
        banco = st.session_state.get("sim_banco", list(ex.SCRIPTS)[0])
        r = pc.calcular(ex.carregar(banco), st.session_state.get("sim_flat", 5.0), st.session_state.get("sim_ant", 0.0),
                        st.session_state.get("sim_bonus", 0.0), st.session_state.get("sim_seg", 0.0),
                        st.session_state.get("sim_desc", 4.5) / 100)
        margens = [max(r["vf"] - a["valor"], pc.Decimal("0")) for a in r["ad"]]
        maior = max(margens + [pc.Decimal("0.01")])
        barras = "".join(
            f'<div class="cv-r"><div class="cv-l"><span>{a["nome"]}</span><span>{_pct(m_)}%</span></div>'
            f'<div class="cv-b"><i style="width:{max(2, float(m_ / maior) * 100):.0f}%;background:{CORES_BARRA[i]}"></i></div></div>'
            for i, (a, m_) in enumerate(zip(r["ad"], margens)))
        st.markdown(
            '<div class="spot"><div class="k-h" style="margin-bottom:.8rem"><span>CURVA DE MARGEM AD</span>'
            f'<span style="color:#71717a">{_e(banco)} · MARGEM RETIDA</span></div><div class="cv">{barras}</div></div>',
            unsafe_allow_html=True)
    if aviso:
        st.markdown(f'<div class="msg warn">Histórico permanente indisponível: {_e(aviso)}</div>', unsafe_allow_html=True)


# ----------------------------------------------------------------------
# Página: Precificação
# ----------------------------------------------------------------------
def _entradas_calculo(prefixo, mostrar_flat=True):
    c1, c2 = st.columns(2)
    kw = dict(min_value=0.0, step=0.05, format="%.2f")
    v = {}
    if mostrar_flat:
        v["flat"] = c1.number_input("FLAT", value=5.00, key=f"{prefixo}_flat", **kw)
    v["antecipacao"] = c2.number_input("Antecipação", value=0.0, key=f"{prefixo}_ant", **kw)
    v["bonus"] = c1.number_input("Bônus", value=0.0, key=f"{prefixo}_bonus", **kw)
    v["seguro"] = c2.number_input("Seguro", value=0.0, key=f"{prefixo}_seg", **kw)
    return v


def _simulador():
    esq, dir_ = st.columns([5, 7], gap="large")
    with esq:
        with _card():
            st.markdown('<div class="cardh"><span>Parâmetros de entrada</span>'
                        '<span style="color:#34d399;font-size:10px">TEMPO REAL</span></div>', unsafe_allow_html=True)
            banco = st.selectbox("Banco / faixas de referência", list(ex.SCRIPTS), key="sim_banco")
            sl = dict(min_value=0.0, step=0.05, format="%.2f%%")
            flat = st.slider("COMISSÃO FLAT (%)", max_value=20.0, value=5.0, key="sim_flat", **sl)
            ant = st.slider("ANTECIPAÇÃO (%)", max_value=6.0, value=0.0, key="sim_ant", **sl)
            bonus = st.slider("BÔNUS CAMPANHA (%)", max_value=8.0, value=0.0, key="sim_bonus", **sl)
            seg = st.slider("SEGURO PRESTAMISTA (%)", max_value=6.0, value=0.0, key="sim_seg", **sl)
            desc = st.slider("DESCONTO SOBRE O VP (%)", min_value=0.0, max_value=10.0, value=4.5, step=0.1,
                             format="%.1f%%", key="sim_desc")
    r = pc.calcular(ex.carregar(banco), flat, ant, bonus, seg, desc / 100)
    with esq:
        st.markdown(f'<div class="total"><span>VP TOTAL (FLAT + ANT. + BÔNUS + SEGURO)</span><b>{_pct(r["vp"])}%</b></div>',
                    unsafe_allow_html=True)
    with dir_:
        with _card():
            st.markdown(
                f'<div class="cardh"><div><span>Grade escalonada gerada</span><small>{_e(banco)} · 5 FAIXAS ATIVAS</small></div>'
                '<span class="pl ok">VALIDADO</span></div>', unsafe_allow_html=True)
            linhas = []
            for i, a in enumerate(r["ad"]):
                spread = r["vf"] - a["valor"]
                linhas.append(
                    f'<tr class="{"hi" if i == 0 else ""}"><td><b>{a["nome"]}</b><span class="bd">{BADGES[i]}</span></td>'
                    f'<td class="mut">{_pct(r["vf"], 4)}%</td><td class="g">{_e(a["regra"])}</td>'
                    f'<td class="pr"><b>{_pct(a["valor"])}%</b></td><td class="r mut">{_pct(spread, 4)}%</td></tr>')
            st.markdown(
                '<table class="dt"><thead><tr><th>Faixa AD</th><th>VF base</th><th>Regra aplicada</th><th>Repasse (%)</th>'
                f'<th class="r">Spread retido</th></tr></thead><tbody>{"".join(linhas)}</tbody></table>',
                unsafe_allow_html=True)
            st.markdown(
                f'<div class="calc" style="margin-top:.9rem">VP <b>{_pct(r["vp"])}</b><span class="op">−</span>{_pct(desc, 1)}% '
                f'<b>{_pct(r["desconto"], 4)}</b><span class="op">=</span>VF <b>{_pct(r["vf"], 4)}</b></div>',
                unsafe_allow_html=True)
            df = pd.DataFrame([{"Faixa AD": a["nome"], "VP": _pct(r["vp"]), "VF": _pct(r["vf"], 4),
                                "Repasse (%)": _pct(a["valor"]), "Regra": a["regra"]} for a in r["ad"]])
            b1, b2, _ = st.columns([1.3, 1.3, 2])
            with b1:
                _seguro(st.download_button, "Baixar grade (.csv)", df.to_csv(index=False, sep=";").encode("utf-8-sig"),
                        file_name="grade_ad.csv", mime="text/csv", key="sim_csv", icon=":material/table_view:", width="stretch")
            with b2:
                _seguro(st.download_button, "Baixar grade (.json)",
                        json.dumps(df.to_dict("records"), ensure_ascii=False, indent=2).encode("utf-8"),
                        file_name="grade_ad.json", mime="application/json", key="sim_json",
                        icon=":material/data_object:", width="stretch")


def _grade():
    with _card():
        st.markdown('<div class="cardh"><span>Parâmetros da grade</span></div>', unsafe_allow_html=True)
        banco = st.selectbox("Banco / faixas de referência", list(ex.SCRIPTS), key="grd_banco")
        c1, c2, c3 = st.columns(3)
        de = c1.number_input("FLAT de", min_value=0.0, value=0.50, step=0.05, format="%.2f", key="grd_de")
        ate = c2.number_input("FLAT até", min_value=0.0, value=10.00, step=0.05, format="%.2f", key="grd_ate")
        passo = c3.number_input("Passo", min_value=0.01, value=0.25, step=0.01, format="%.2f", key="grd_passo")
        v = _entradas_calculo("grd", mostrar_flat=False)
    try:
        df = pc.grade(ex.carregar(banco), de, ate, passo, v["antecipacao"], v["bonus"], v["seguro"])
    except ValueError as e:
        st.markdown(f'<div class="msg err">{_e(str(e))}</div>', unsafe_allow_html=True)
        return
    st.markdown(f'<div class="ks">{_n(len(df))} linhas · VP = FLAT + antecipação + bônus + seguro</div>', unsafe_allow_html=True)
    st.dataframe(df, hide_index=True, height=330)
    b1, b2, _ = st.columns([1.4, 1.4, 3])
    with b1:
        _seguro(st.download_button, "Baixar grade (.xlsx)", pc.para_excel(df, "Grade AD"),
                file_name="grade_precificacao_ad.xlsx", mime=XLSX, key="grd_xlsx", icon=":material/download:", width="stretch")
    with b2:
        _seguro(st.download_button, "Baixar grade (.csv)", df.to_csv(index=False, sep=";").encode("utf-8-sig"),
                file_name="grade_precificacao_ad.csv", mime="text/csv", key="grd_csv",
                icon=":material/table_view:", width="stretch")


def _lote():
    with _card():
        st.markdown('<div class="cardh"><span>Recalcular uma planilha PRECIFICAÇÃO</span></div>', unsafe_allow_html=True)
        c1, c2 = st.columns([3, 1])
        arq = c1.file_uploader("Planilha PRECIFICAÇÃO (.xlsx) gerada pela extração", type=["xlsx", "xlsm"], key="lote_up")
        banco = c2.selectbox("Faixas do banco", list(ex.SCRIPTS), key="lote_banco")
    if arq is None:
        _vazio("Envie a planilha de precificação",
               "O sistema lê FLAT, antecipação, bônus e seguro de cada linha e calcula AD TOP a AD ZERO.")
        return
    try:
        df, avisos = pc.recalcular_planilha(ex.carregar(banco), arq.getvalue())
    except Exception as e:  # noqa
        st.markdown(f'<div class="msg err">Não foi possível ler a planilha: {_e(str(e))}</div>', unsafe_allow_html=True)
        return
    _kg([("LINHAS CALCULADAS", _n(len(df)), arq.name, "", ""), ("AD TOP MÉDIO", _pct(df["AD TOP"].mean()), "média das linhas", "", ""),
         ("AD ZERO MÉDIO", _pct(df["AD ZERO"].mean()), "média das linhas", "", ""),
         ("AVISOS", _n(len(avisos)), "linhas ignoradas", "", "")])
    if avisos:
        with st.popover(f"⚠ {len(avisos)} aviso(s)"):
            for a in avisos[:30]:
                st.markdown(f"- {a}")
    st.dataframe(df, hide_index=True, height=300)
    _seguro(st.download_button, "Baixar resultado (.xlsx)", pc.para_excel(df), file_name="precificacao_recalculada.xlsx",
            mime=XLSX, key="lote_xlsx", icon=":material/download:")


def pagina_precificacao(usuario):
    _titulo("02 / PRECIFICAÇÃO", "Simulador Dinâmico AD TOP → AD ZERO",
            "Calcule a grade completa de comissionamento em tempo real a partir de FLAT, bônus e seguro.")
    t1, t2, t3 = st.tabs(["Simulador", "Grade de referência", "Planilha em lote"])
    with t1:
        _simulador()
    with t2:
        _grade()
    with t3:
        _lote()


# ----------------------------------------------------------------------
# Página: Extração
# ----------------------------------------------------------------------
def _sobre_banco(banco, regs):
    cfg = ex.SCRIPTS[banco]
    do_banco = [m for m in regs if m["script"] == banco and m["status"] != "executando"]
    st.markdown(f'<div class="cardh"><span>Sobre a extração · {_e(banco)}</span></div>'
                f'<div style="font-size:.85rem;color:#d4d4d8">{_e(cfg["descricao"])}</div>'
                f'<div class="ks" style="margin-top:.3rem">{_e(cfg["entrada"])}</div>', unsafe_allow_html=True)
    _sl("Como o arquivo é lido")
    st.markdown("".join(f'<div style="margin:.35rem 0;font-size:.78rem;color:#d4d4d8">• {_e(t)}</div>'
                        for t in cfg["leitura"]), unsafe_allow_html=True)
    _sl("Saídas geradas")
    st.markdown("".join(f'<span class="chp">{t}</span>' for t in ("REGRAS", "ENTIDADE", "TABELA", "PRECIFICAÇÃO")),
                unsafe_allow_html=True)
    ult = do_banco[0]["inicio"] if do_banco else None
    _kg([("PLANILHAS", _n(len(do_banco)), "importadas", "", ""),
         ("ARQUIVOS", _n(sum(len(m.get("arquivos") or {}) for m in do_banco)), "gerados", "", ""),
         ("ÚLTIMA", _fmt_hm(ult) if ult else "—", "importação", "", "")], colunas=3)


def _detalhes_arquivo(info, banco):
    d = info["detalhes"]
    st.markdown(
        f'<div class="res-top"><span class="pl ok">ARQUIVO LIDO</span><span class="res-m"><b>{_e(info["nome"])}</b></span>'
        f'<span class="res-m2">{_fmt_tam(info["tamanho"])} · {banco}</span></div>', unsafe_allow_html=True)
    prazo = "—" if d.get("prazo_min") is None else f'{d["prazo_min"]:.0f} a {d["prazo_max"]:.0f}'
    rem = "—" if d.get("remun_min") is None else f'{_pct(d["remun_min"])} a {_pct(d["remun_max"])}'
    _kg([("LINHAS EXTRAÍDAS", _n(info["linhas"]), "da planilha do banco", "", ""),
         ("TABELAS", _n(d.get("tabelas", 0)), "códigos distintos", "", ""),
         ("PRAZOS", prazo, "meses (mín. a máx.)", "", ""),
         ("REMUNERAÇÃO", rem, f'à vista · {_n(d.get("com_diferido", 0))} com diferido', "", "")])
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        _sl("Por operação")
        _tabela_html([(k, _n(v)) for k, v in list(d["por_operacao"].items())[:8]], [("Operação", False), ("Linhas", True)])
    with c2:
        _sl("Por produto")
        prods = list(d["por_produto"].items())
        linhas = [(k, _n(v)) for k, v in prods[:7]]
        if len(prods) > 7:
            linhas.append((f"+ {len(prods) - 7} outros", _n(sum(v for _, v in prods[7:]))))
        _tabela_html(linhas, [("Produto", False), ("Linhas", True)])
    conv = info["convenios"]
    txt = f'Convênio sugerido: <b>{_e(", ".join(conv))}</b>' if conv else "Convênio não identificado no arquivo"
    if info["data_arquivo"]:
        txt += f' · Início no arquivo: <b>{info["data_arquivo"]:%d/%m/%Y}</b>'
    st.markdown(f'<div class="ks">{txt}</div>', unsafe_allow_html=True)
    if d.get("avisos"):
        with st.popover(f"⚠ {len(d['avisos'])} aviso(s) da leitura"):
            for a in d["avisos"][:25]:
                st.markdown(f"- {a}")


def _console(meta, info, banco, regs):
    """Linhas do terminal do parser, montadas com dados reais."""
    hms = lambda d: d.strftime("%H:%M:%S")  # noqa: E731
    agora = tema.agora_brt()
    L = []
    if not meta:
        L.append(("m", f"[{hms(agora)}] Sistema pronto. Aguardando planilha do banco ({banco})."))
        if info:
            L.append(("m", f"[{hms(agora)}] Planilha carregada: {info['nome']} · {_n(info['linhas'])} linhas · "
                           f"{_fmt_tam(info['tamanho'])}"))
            L.append(("o", f"[{hms(agora)}] ✓ Leitura OK. Confira convênio e vigência e execute a extração."))
        ult = next((m for m in regs if m["script"] == banco and m["status"] != "executando"), None)
        if ult:
            L.append(("m", f"[{hms(agora)}] Último lote: {ult['script']} · {ult['convenio']} "
                           f"({_n((ult.get('resumo') or {}).get('linhas_origem', 0))} linhas)."))
        return L, "AGUARDANDO", ""
    ini, fim = _dt(meta["inicio"]), _dt(meta["fim"]) or _dt(meta["inicio"])
    r = meta.get("resumo") or {}
    L.append(("m", f"[{hms(ini)}] Iniciando extração · {meta['script']} · {meta['convenio']} · vigência {_fmt_data(meta['vigencia'])}"))
    L.append(("m", f"[{hms(ini)}] Planilha: {meta['arquivo_origem']} ({_fmt_tam(meta.get('origem_bytes'))}) · "
                   f"{_n(r.get('linhas_origem', 0))} linhas lidas"))
    for tipo, nome in (meta.get("arquivos") or {}).items():
        L.append(("o", f"[{hms(fim)}] ✓ Gerado: {nome}"))
    for p in (r.get("problemas") or [])[:6]:
        L.append(("w", f"[{hms(fim)}] ⚠ {p}"))
    if meta["status"] == "erro":
        L.append(("e", f"[{hms(fim)}] ✗ Falha: {meta.get('erro', 'erro desconhecido')}"))
    L.append(("m", f"[{hms(fim)}] Encerrado em {_fmt_dur(meta.get('duracao_s'))} · "
                   f"{len(meta.get('arquivos') or {})} arquivo(s) · {_n_prob(meta)} ponto(s) de atenção"))
    badge = {"concluida": "CONCLUÍDO", "alertas": "COM ALERTAS", "erro": "ERRO"}.get(meta["status"], "EXECUTANDO")
    return L, badge, {"concluida": "ok", "alertas": "warn", "erro": "err"}.get(meta["status"], "")


def _terminal(meta, info, banco, regs):
    linhas, badge, cls = _console(meta, info, banco, regs)
    corpo = "".join(f'<p class="{c}">{_e(t)}</p>' for c, t in linhas)
    st.markdown(
        f'<div class="term-h"><span>TERMINAL DE PARSER · STDOUT</span><span class="term-b {cls}">{badge}</span></div>'
        f'<div class="term">{corpo}</div>'
        '<div class="term-f"><span>SAÍDA PADRÃO: 4 ARTEFATOS NORMALIZADOS</span><span>XLSX · UTF-8</span></div>',
        unsafe_allow_html=True)
    if meta and meta["status"] in ("concluida", "alertas"):
        _downloads(meta, "term")


def pagina_extracao(usuario):
    _titulo("03 / EXTRAÇÃO", "Motor de Extração & Normalização",
            "Converta as planilhas brutas dos bancos nos 4 arquivos estruturados do sistema.")
    regs, _ = ex.historico()
    banco = st.radio("Banco", list(ex.SCRIPTS), horizontal=True, key="ext_banco", label_visibility="collapsed")
    if "uploader_key" not in st.session_state:
        st.session_state.uploader_key = 0
    st.session_state.setdefault("ext_vista", "Arquivo")

    col_e, col_r = st.columns([5, 7], gap="large")
    with col_r:
        with _card():
            slot = st.empty()

    info = None
    with col_e:
        with _card():
            st.markdown(f'<div class="cardh"><span>Entrada · {_e(banco)}</span></div>', unsafe_allow_html=True)
            arquivo = st.file_uploader("Planilha do banco (.xlsx)", type=["xlsx", "xlsm"],
                                       key=f"up_{banco}_{st.session_state.uploader_key}")
            convenio, vigencia = "", dt.date.today()
            if arquivo is not None:
                conteudo = arquivo.getvalue()
                sha = hashlib.md5(conteudo).hexdigest()[:10]
                try:
                    info = _analisar(banco, arquivo.name, conteudo)
                except Exception as e:  # noqa
                    st.markdown(f'<div class="msg err">Não foi possível ler a planilha: {_e(str(e))}</div>', unsafe_allow_html=True)
                if info:
                    padrao = info["convenios"][0] if info["convenios"] else ""
                    c1, c2 = st.columns(2)
                    convenio = c1.text_input("Convênio", value=padrao, key=f"conv_{banco}_{sha}").strip()
                    vigencia = c2.date_input("Data (vigência)", value=dt.date.today(), format="DD/MM/YYYY",
                                             key=f"vig_{banco}_{sha}")
                    dica = f"{_n(info['linhas'])} linhas lidas"
                    if info["data_arquivo"]:
                        dica += f" · Início no arquivo do banco: {info['data_arquivo']:%d/%m/%Y}"
                    st.caption(dica)
                    if info["conhecidos"]:
                        st.caption("Convênios conhecidos: " + " · ".join(info["conhecidos"]))
                    if len(info["convenios"]) > 1:
                        st.caption(f"⚠ A planilha tem {len(info['convenios'])} empregadores "
                                   f"({', '.join(info['convenios'][:4])}); todas as linhas serão gravadas com o convênio informado.")
            b1, b2 = st.columns([3, 2])
            with b1:
                pronto = bool(arquivo is not None and info and convenio)
                executar = _seguro(st.button, "Executar extração", type="primary", key="btn_exec",
                                   icon=":material/play_arrow:", disabled=not pronto, width="stretch")
            with b2:
                if _seguro(st.button, "Limpar", key="btn_limpar", icon=":material/restart_alt:", width="stretch"):
                    st.session_state.uploader_key += 1
                    st.session_state.ext_vista = "Arquivo"
                    st.session_state.pop("ultima_execucao", None)
                    st.rerun()

            if executar:
                with slot.container():
                    st.markdown(
                        '<div class="term-h"><span>TERMINAL DE PARSER · STDOUT</span><span class="term-b">EXECUTANDO</span></div>'
                        '<div class="run-bar"></div><div class="vazio"><b>Processando a planilha...</b>'
                        f'{_e(banco)} · {_e(convenio)} · aplicando as regras e gerando os 4 arquivos.</div>',
                        unsafe_allow_html=True)
                meta = ex.executar(banco, usuario, arquivo.name, conteudo, convenio, vigencia)
                st.session_state.ultima_execucao = meta["id"]
                st.session_state.ext_vista = "Terminal"

    with slot.container():
        vista = st.radio("Vista", ["Arquivo", "Terminal", "Resultado"], horizontal=True, key="ext_vista",
                         label_visibility="collapsed")
        ult = st.session_state.get("ultima_execucao")
        meta = ex.obter(usuario, ult) if ult else None
        if vista == "Arquivo":
            if info:
                _detalhes_arquivo(info, banco)
            else:
                _sobre_banco(banco, regs)
        elif vista == "Terminal":
            _terminal(meta, info, banco, regs)
        else:
            if meta:
                _painel(meta, "ext")
            else:
                _vazio("Aguardando execução", "Envie a planilha, confira convênio e vigência e clique em Executar extração.")
        if meta and meta.get("historico") == "falhou":
            st.markdown('<div class="msg warn">Execução concluída, mas não foi possível gravar no histórico permanente: '
                        f'{_e(meta.get("historico_erro", ""))}</div>', unsafe_allow_html=True)


# ----------------------------------------------------------------------
# Página: Acompanhamento
# ----------------------------------------------------------------------
def pagina_acompanhamento(usuario):
    _titulo("04 / ACOMPANHAMENTO", "Esteira de Processamento & Downloads",
            "Monitoramento etapa por etapa, alertas de validação e pacotes prontos para download.")
    regs, aviso = ex.historico()
    if aviso:
        st.markdown(f'<div class="msg warn">Histórico permanente indisponível: {_e(aviso)}</div>', unsafe_allow_html=True)
    if not regs:
        _vazio("Nenhum processo ainda", "Use o menu Extração para começar.")
        return
    numero = {m["id"]: i + 1 for i, m in enumerate(sorted(regs, key=lambda m: m["inicio"]))}

    _kg([("PROCESSOS", _n(len(regs)), "registrados", "", ""),
         ("CONCLUÍDOS", _n(sum(m["status"] == "concluida" for m in regs)), "sem pendências", "", "ok"),
         ("COM ALERTAS", _n(sum(m["status"] == "alertas" for m in regs)), "validar antes de importar", "", ""),
         ("COM ERRO", _n(sum(m["status"] == "erro" for m in regs)), "revisar a planilha", "", "")])

    f1, f2, f3 = st.columns([2, 2, 1.3], vertical_alignment="bottom")
    with f1:
        fb = st.multiselect("Banco", sorted({m["script"] for m in regs}))
    with f2:
        fs = st.multiselect("Status", list(STATUS), format_func=lambda s: STATUS[s][0])
    with f3:
        minhas = st.toggle("Só os meus", value=False)
    vis = [m for m in regs if (not fb or m["script"] in fb) and (not fs or m["status"] in fs)
           and (not minhas or m["usuario"] == usuario)]
    if not vis:
        st.markdown('<div class="msg info">Nenhum processo com esses filtros.</div>', unsafe_allow_html=True)
        return

    with _card():
        rot = {m["id"]: f"#{numero[m['id']]:02d} · {_fmt_hm(m['inicio'])} · {m['script']} · {m['convenio']}" for m in vis}
        esc = st.selectbox("Lote", list(rot), format_func=rot.get)
        meta = next(m for m in vis if m["id"] == esc)
        _pipeline(meta, numero[meta["id"]])
        if meta["status"] == "erro":
            st.markdown(f'<div class="msg err" style="margin-top:1rem">{_e(meta.get("erro", "Erro desconhecido."))}</div>',
                        unsafe_allow_html=True)
            if meta.get("traceback"):
                with st.popover("Detalhes técnicos"):
                    st.code(meta["traceback"])
        elif _n_prob(meta):
            with st.popover(f"⚠ {_n_prob(meta)} ponto(s) para verificar"):
                for p in ((meta.get("resumo") or {}).get("problemas") or [])[:30]:
                    st.markdown(f"- {p}")
        st.write("")
        _downloads(meta, "acomp")

    _sl("Histórico de lotes")
    df = pd.DataFrame([{
        "Lote": f"#{numero[m['id']]:02d}", "Data/Hora": _fmt_dh(m["inicio"]), "Banco": m["script"], "Convênio": m["convenio"],
        "Vigência": _fmt_data(m["vigencia"]), "Planilha": m["arquivo_origem"],
        "Status": STATUS.get(m["status"], (m["status"],))[0],
        "Linhas": (m.get("resumo") or {}).get("linhas_origem", 0), "Usuário": m["usuario"],
    } for m in vis])
    st.dataframe(df, hide_index=True, height=300)


# ----------------------------------------------------------------------
# Página: Relatórios
# ----------------------------------------------------------------------
def _df_relatorio(regs):
    linhas = []
    for m in regs:
        r = m.get("resumo") or {}
        ini = _dt(m["inicio"])
        linhas.append(dict(
            id=m["id"], inicio=ini, data=ini.date(), mes=ini.strftime("%Y-%m"), banco=m["script"],
            convenio=m["convenio"], usuario=m["usuario"], planilha=m["arquivo_origem"], status=m["status"],
            linhas=r.get("linhas_origem", 0), regras=r.get("regras", 0), entidade=r.get("entidade", 0),
            tabela=r.get("tabela", 0), arquivos=len(m.get("arquivos") or {}), alertas=_n_prob(m),
            duracao=m.get("duracao_s") or 0))
    return pd.DataFrame(linhas)


def _excel(sheets):
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        for nome, df in sheets.items():
            df.to_excel(w, sheet_name=nome, index=False)
        for ws in w.book.worksheets:
            ws.freeze_panes = "A2"
            for col in ws.columns:
                tam = max(len(str(c.value)) if c.value is not None else 0 for c in col)
                ws.column_dimensions[col[0].column_letter].width = min(max(tam + 2, 10), 60)
    return buf.getvalue()


def _rank_de(f, campo, topo=8):
    g = (f.groupby(campo).agg(arquivos=("arquivos", "sum"), planilhas=("id", "count"), linhas=("linhas", "sum"))
         .reset_index().sort_values(["arquivos", "planilhas"], ascending=False).head(topo))
    return [(r[campo], int(r["arquivos"]), f'{int(r["planilhas"])} planilhas · {_n(r["linhas"])} linhas')
            for _, r in g.iterrows()]


def pagina_relatorios(usuario):
    regs, aviso = ex.historico()
    regs = [m for m in regs if m["status"] != "executando"]
    slot_cab = st.empty()
    if armazenamento.modo() != "github":
        st.markdown('<div class="msg warn">Histórico temporário: os números zeram quando o app reinicia. '
                    'Configure o armazenamento permanente em Secrets (bloco [armazenamento]).</div>', unsafe_allow_html=True)
    if aviso:
        st.markdown(f'<div class="msg err">Não foi possível ler o histórico permanente: {_e(aviso)}</div>', unsafe_allow_html=True)
    cab = ("05 / RELATÓRIOS", "Ranking & Histórico Acumulado",
           "Auditoria de execuções, volume de linhas por convênio e exportação consolidada.")
    if not regs:
        with slot_cab.container():
            _titulo(*cab)
        _vazio("Sem dados ainda", "Os relatórios são gerados a partir das extrações registradas.")
        return

    df = _df_relatorio(regs)
    por_id = {m["id"]: m for m in regs}
    f1, f2, f3, f4 = st.columns(4)
    with f1:
        fb = st.multiselect("Banco", sorted(df["banco"].unique()))
    with f2:
        fc = st.multiselect("Convênio", sorted(df["convenio"].unique()))
    with f3:
        fu = st.multiselect("Usuário", sorted(df["usuario"].unique()))
    with f4:
        per = st.date_input("Período", value=(df["data"].min(), df["data"].max()), format="DD/MM/YYYY")
    if isinstance(per, (tuple, list)):
        ini_p, fim_p = per[0], (per[1] if len(per) > 1 else per[0])
    else:
        ini_p = fim_p = per
    f = df[(df["data"] >= ini_p) & (df["data"] <= fim_p)]
    for campo, sel in (("banco", fb), ("convenio", fc), ("usuario", fu)):
        if sel:
            f = f[f[campo].isin(sel)]
    if f.empty:
        with slot_cab.container():
            _titulo(*cab)
        st.markdown('<div class="msg info">Nenhum registro com esses filtros.</div>', unsafe_allow_html=True)
        return

    resumo = f.groupby("banco").agg(
        planilhas=("id", "count"), arquivos=("arquivos", "sum"), linhas=("linhas", "sum"), regras=("regras", "sum"),
        entidade=("entidade", "sum"), tabela=("tabela", "sum"),
        alertas=("status", lambda s: int((s == "alertas").sum())), erros=("status", lambda s: int((s == "erro").sum())),
        ultima=("inicio", "max")).reset_index()
    resumo["ultima"] = resumo["ultima"].dt.strftime("%d/%m/%Y %H:%M")
    resumo.columns = ["Banco", "Planilhas importadas", "Arquivos gerados", "Linhas processadas", "Regras", "Entidade",
                      "Tabela", "Com alertas", "Com erro", "Última importação"]
    rank_conv = f.groupby(["banco", "convenio"]).agg(planilhas=("id", "count"), arquivos=("arquivos", "sum"),
                                                     linhas=("linhas", "sum")).reset_index() \
        .sort_values(["arquivos", "planilhas"], ascending=False)
    rank_conv.columns = ["Banco", "Convênio", "Planilhas importadas", "Arquivos gerados", "Linhas processadas"]
    mensal = f.groupby("mes").agg(planilhas=("id", "count"), arquivos=("arquivos", "sum")).reset_index()
    mensal.columns = ["Mês", "Planilhas importadas", "Arquivos gerados"]
    detalhe = f.sort_values("inicio", ascending=False).copy()
    detalhe["inicio"] = detalhe["inicio"].dt.strftime("%d/%m/%Y %H:%M")
    detalhe = detalhe.drop(columns=["id", "data", "mes"])
    detalhe.columns = ["Data/Hora", "Banco", "Convênio", "Usuário", "Planilha", "Status", "Linhas", "Regras", "Entidade",
                       "Tabela", "Arquivos gerados", "Pontos de atenção", "Duração (s)"]
    detalhe["Status"] = detalhe["Status"].map(lambda s: STATUS.get(s, (s,))[0])
    stamp = tema.agora_brt().strftime("%Y%m%d_%H%M")

    with slot_cab.container():
        h1, h2, h3 = st.columns([6, 2, 2], vertical_alignment="bottom")
        with h1:
            _titulo(*cab)
        with h2:
            _seguro(st.download_button, "Exportar Excel",
                    _excel({"Resumo por banco": resumo, "Ranking convênios": rank_conv, "Por mês": mensal, "Execuções": detalhe}),
                    file_name=f"relatorio_pricing_{stamp}.xlsx", mime=XLSX, key="rel_xlsx",
                    icon=":material/download:", width="stretch")
        with h3:
            _seguro(st.download_button, "Exportar CSV", detalhe.to_csv(index=False, sep=";").encode("utf-8-sig"),
                    file_name=f"relatorio_pricing_{stamp}.csv", mime="text/csv", key="rel_csv",
                    icon=":material/table_view:", width="stretch")

    ok = int(f["status"].isin(["concluida", "alertas"]).sum())
    taxa = ok / len(f) * 100
    _kg([("PLANILHAS IMPORTADAS", _n(len(f)), "no período", "", ""),
         ("ARQUIVOS GERADOS", _n(int(f["arquivos"].sum())), "regras · entidade · tabela · precificação", "", ""),
         ("LINHAS PROCESSADAS", _n(int(f["linhas"].sum())), "dos arquivos dos bancos", "", ""),
         ("TAXA DE SUCESSO", f"{taxa:.0f}%", f'{int((f["status"] == "erro").sum())} com erro', "", "ok" if taxa >= 95 else "")])

    arquivos = []
    for _, r in f.iterrows():
        m = por_id[r["id"]]
        disp = ex.arquivos_disponiveis(m)
        for tipo, nome in (m.get("arquivos") or {}).items():
            arquivos.append(dict(m=m, tipo=tipo, nome=nome, disp=tipo in disp))

    t1, t2, t3 = st.tabs(["Ranking", "Histórico", "Arquivos gerados"])
    with t1:
        g1, g2, g3 = st.columns(3, gap="medium")
        for col, titulo, campo in ((g1, "Bancos", "banco"), (g2, "Convênios", "convenio"), (g3, "Usuários", "usuario")):
            with col:
                with _card():
                    _sl(f"Ranking · {titulo}", "<small>ARQUIVOS GERADOS</small>")
                    _ranking(_rank_de(f, campo))
        h1, h2 = st.columns([5, 7], gap="medium")
        with h1:
            with _card():
                _sl("Ranking · Tipos de arquivo")
                cont = {}
                for a in arquivos:
                    cont[a["tipo"]] = cont.get(a["tipo"], 0) + 1
                _ranking(sorted([(k, v, "") for k, v in cont.items()], key=lambda x: -x[1]))
        with h2:
            with _card():
                _sl("Atividade por mês")
                st.bar_chart(mensal.set_index("Mês"), color=["#E6E6E6", "#52525b"], height=200)
    with t2:
        p1, p2 = st.columns([3, 9], gap="medium")
        with p1:
            with _card():
                _sl("Situação dos processos")
                cont = {STATUS[s][0]: int((f["status"] == s).sum()) for s in ("concluida", "alertas", "erro")}
                _barra_ops({k: v for k, v in cont.items() if v})
                st.markdown(f'<div class="ks" style="margin-top:.8rem">Tempo médio: <b style="color:#e4e4e7">'
                            f'{_fmt_dur(float(f["duracao"].mean()))}</b></div>', unsafe_allow_html=True)
        with p2:
            with _card():
                topo = f.sort_values(["linhas", "arquivos"], ascending=False).head(25)
                linhas = []
                for i, (_, r) in enumerate(topo.iterrows()):
                    pill = {"concluida": '<span class="pl ok">100% OK</span>',
                            "alertas": f'<span class="pl warn">{int(r["alertas"])} ALERTA(S)</span>',
                            "erro": '<span class="pl err">ERRO</span>'}.get(r["status"], "")
                    linhas.append(
                        f'<tr><td class="g">#{i + 1:02d}</td><td><b>{_e(r["banco"])} · {_e(r["convenio"])}</b></td>'
                        f'<td>{_n(r["linhas"])}</td><td>{int(r["arquivos"])}</td><td class="mut">{_e(r["usuario"])}</td>'
                        f'<td class="mut">{r["inicio"].strftime("%d/%m %H:%M")}</td><td class="r">{pill}</td></tr>')
                st.markdown(
                    '<table class="dt"><thead><tr><th>Rank</th><th>Banco / Convênio</th><th>Linhas</th><th>Arquivos</th>'
                    f'<th>Operador</th><th>Data/Hora</th><th class="r">Status</th></tr></thead><tbody>{"".join(linhas)}</tbody></table>',
                    unsafe_allow_html=True)
    with t3:
        if not arquivos:
            st.markdown('<div class="msg info">Nenhum arquivo gerado com esses filtros.</div>', unsafe_allow_html=True)
        else:
            st.dataframe(pd.DataFrame([{
                "Gerado em": _fmt_dh(a["m"]["inicio"]), "Banco": a["m"]["script"], "Convênio": a["m"]["convenio"],
                "Tipo": a["tipo"], "Arquivo": a["nome"], "Situação": "Disponível" if a["disp"] else "Expirado",
            } for a in arquivos]), hide_index=True, height=300)
            baixaveis = [a for a in arquivos if a["disp"]][:60]
            if baixaveis:
                c1, c2 = st.columns([4, 1.4], vertical_alignment="bottom")
                with c1:
                    i = st.selectbox("Baixar arquivo disponível", range(len(baixaveis)),
                                     format_func=lambda k: f"{_fmt_dh(baixaveis[k]['m']['inicio'])} · {baixaveis[k]['nome']}")
                a = baixaveis[i]
                with c2:
                    _seguro(st.download_button, "Baixar", ex.ler_arquivo(a["m"]["usuario"], a["m"]["id"], a["nome"]),
                            file_name=a["nome"], mime=XLSX, key=f"arq_{a['m']['id']}_{a['tipo']}",
                            icon=":material/download:", width="stretch")
            st.caption("Os arquivos expiram quando o servidor reinicia. Os dados continuam no histórico.")


# ----------------------------------------------------------------------
# Entrada
# ----------------------------------------------------------------------
def render(usuario, sair):
    st.markdown("<style>" + FONTES_PAINEL + "</style>", unsafe_allow_html=True)
    st.markdown("<style>" + tema.css_base_painel() + CSS_PAINEL + "</style>", unsafe_allow_html=True)
    st.session_state.setdefault("pagina", NOMES[0])
    if st.session_state.pagina not in NOMES:
        st.session_state.pagina = NOMES[0]
    pagina = st.session_state.pagina
    crumb = next(p[3] for p in PAGINAS if p[1] == pagina)

    _sidebar(usuario, sair)
    _topbar(crumb)
    if _seguro(st.button, "Sair", key="btn_sair_topo", icon=":material/logout:"):
        sair()

    {
        "Início": pagina_inicio,
        "Precificação": pagina_precificacao,
        "Extração": pagina_extracao,
        "Acompanhamento": pagina_acompanhamento,
        "Relatórios": pagina_relatorios,
    }[pagina](usuario)
    _rodape()

    # janela de inspeção do pacote (aberta pelos cartões de atividade recente)
    mid = st.session_state.pop("inspecionar", None)
    if mid and hasattr(st, "dialog"):
        regs, _ = ex.historico()
        meta = next((m for m in regs if m["id"] == mid), None)
        if meta:
            def _dlg():
                _conteudo_pacote(meta)

            st.dialog("Pacote verificado")(_dlg)()
