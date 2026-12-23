"""CSS da parte interna (Command Center): tokens e componentes do HTML de referência.

Tokens: obsidian #07080A, surface #0D0E12, panel #12141A, hairline rgba(255,255,255,.08),
brandLight #E6E6E6. A tela de acesso NÃO usa este arquivo.
"""

FONTES_PAINEL = ("@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700"
                 "&family=JetBrains+Mono:wght@400;500;600&display=swap');")

CSS_PAINEL = """
html, body {background: #07080A;}
::-webkit-scrollbar {width: 5px; height: 5px;}
::-webkit-scrollbar-track {background: #07080A;}
::-webkit-scrollbar-thumb {background: #1F222A; border-radius: 9999px;}
::-webkit-scrollbar-thumb:hover {background: #323744;}

/* fundo: grade arquitetônica + brilho ambiente */
.stApp {
    background:
        radial-gradient(ellipse 24rem 14rem at 50% -4rem, rgba(16, 185, 129, .03), transparent 70%),
        radial-gradient(ellipse 75% 65% at 50% 40%, transparent 60%, #07080A 100%),
        linear-gradient(to right, rgba(255, 255, 255, .03) 1px, transparent 1px) 0 0 / 3.5rem 3.5rem,
        linear-gradient(to bottom, rgba(255, 255, 255, .03) 1px, transparent 1px) 0 0 / 3.5rem 3.5rem,
        #07080A !important;
    background-attachment: fixed !important;
}
header[data-testid="stHeader"] {background: transparent; pointer-events: none; height: 0;}
header[data-testid="stHeader"] button, [data-testid="stExpandSidebarButton"],
[data-testid="stSidebarCollapsedControl"] {pointer-events: auto; color: #e4e4e7; z-index: 300;}
.block-container {padding: 5.6rem 2rem 2rem; max-width: 80rem;}
[data-testid="stVerticalBlock"] {gap: 1rem;}

.mono {font-family: 'JetBrains Mono', ui-monospace, monospace !important;}
.stApp .tb2 *, .stApp .sb-top *, .stApp .tele *, .stApp .spot .k-h *, .stApp .mono * {
    font-family: 'JetBrains Mono', ui-monospace, monospace !important;
}

/* ===================== BARRA DE TELEMETRIA (topo) ===================== */
.tb2 {
    position: fixed; top: 0; left: 0; right: 0; height: 64px; z-index: 100; pointer-events: none;
    display: flex; align-items: center; justify-content: space-between; padding: 0 8.5rem 0 1.5rem;
    border-bottom: 1px solid rgba(255, 255, 255, .08); background: rgba(7, 8, 10, .60);
    backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px); font-size: 11px;
}
.stApp:has([data-testid="stSidebar"][aria-expanded="true"]) .tb2 {left: 256px;}
.stApp:has([data-testid="stSidebar"][aria-expanded="false"]) .tb2 {padding-left: 3.6rem;}
.tb2-l, .tb2-r {display: flex; align-items: center; gap: .75rem;}
.tb2-r {gap: 1.5rem; color: #71717a;}
.tb2 .t1 {letter-spacing: .05em; color: #d4d4d8;} .tb2 .sl {color: #3f3f46;}
.tb2 .crumb {padding: 2px 8px; border-radius: 6px; background: #18181b; border: 1px solid rgba(255, 255, 255, .08);
             color: #a1a1aa;}
.tb2 .clk {color: #d4d4d8;} .tb2 .sep {color: #27272a;}
.tb2 .live {display: inline-flex; align-items: center; gap: .5rem; color: #a1a1aa;}
.tb2 .live i {width: 6px; height: 6px; border-radius: 50%; background: #71717a; display: inline-block;}
.tb2 .live.ok i {background: #34d399;}
.stApp [data-testid="stElementContainer"].st-key-btn_sair_topo {position: fixed !important; top: 13px; right: 1.4rem; z-index: 300; width: auto !important;}
.st-key-btn_sair_topo button {min-height: 38px; padding: 0 .9rem; font-size: .72rem;}

/* ===================== BARRA LATERAL ===================== */
[data-testid="stSidebar"] {background: rgba(13, 14, 18, .95); border-right: 1px solid rgba(255, 255, 255, .08);}
[data-testid="stSidebar"][aria-expanded="true"] {width: 256px !important; min-width: 256px !important; max-width: 256px !important;}
[data-testid="stSidebarHeader"] {position: absolute; top: 18px; right: .6rem; z-index: 20; padding: 0; height: auto;
                                 background: transparent;}
[data-testid="stSidebarCollapseButton"], [data-testid="stSidebarCollapseButton"] button {
    opacity: 1 !important; visibility: visible !important; color: #a1a1aa;
}
[data-testid="stSidebarUserContent"] {padding: 0 !important;}
[data-testid="stSidebarUserContent"] > div > [data-testid="stVerticalBlock"],
[data-testid="stSidebarUserContent"] [data-testid="stVerticalBlock"] {gap: .25rem;}
[data-testid="stSidebarUserContent"] > div > [data-testid="stVerticalBlock"] {
    padding: 0 .75rem; min-height: 100vh; display: flex; flex-direction: column;
}
.sb-top {margin: 0 -.75rem .6rem; height: 64px; padding: 0 1rem; border-bottom: 1px solid rgba(255, 255, 255, .08);
         display: flex; align-items: center; gap: .75rem;}
.sb-t {font-weight: 600; font-size: .85rem; letter-spacing: .16em; color: #f4f4f5;}
.sb-ativo {padding: 2px 6px; font-size: 9px; border-radius: 4px; background: rgba(16, 185, 129, .10);
           color: #34d399; border: 1px solid rgba(16, 185, 129, .20); margin-left: .5rem;}
.mod-lbl {padding: .5rem .6rem .2rem; font-size: 10px; letter-spacing: .1em; text-transform: uppercase; color: #52525b;
          font-family: 'JetBrains Mono', monospace !important;}

[data-testid="stSidebar"] .stButton > button {
    width: 100%; justify-content: flex-start; gap: .75rem; background: transparent; border: 1px solid transparent;
    color: #a1a1aa; border-radius: 12px; padding: .62rem .75rem; font-size: .75rem; font-weight: 500; box-shadow: none;
}
[data-testid="stSidebar"] .stButton > button p {font-size: .75rem; color: inherit !important;}
[data-testid="stSidebar"] .stButton > button:hover {background: rgba(24, 24, 27, .45); color: #f4f4f5; border-color: transparent;}
[data-testid="stSidebar"] .stButton > button span[data-testid="stIconMaterial"] {color: #71717a; font-size: 1.05rem;}
[data-testid="stSidebar"] .stButton > button:hover span[data-testid="stIconMaterial"] {color: #e4e4e7;}
[data-testid="stSidebar"] .stButton > button::after {
    margin-left: auto; font-family: 'JetBrains Mono', monospace; font-size: 10px; color: #52525b;
}
.st-key-nav_inicio button::after {content: "01";} .st-key-nav_precificacao button::after {content: "02";}
.st-key-nav_extracao button::after {content: "03";} .st-key-nav_acompanhamento button::after {content: "04";}
.st-key-nav_relatorios button::after {content: "05";}
[data-testid="stSidebar"] .stButton > button[kind="primary"],
[data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-primary"] {
    background: rgba(24, 24, 27, .90); color: #f4f4f5; border: 1px solid rgba(63, 63, 70, .70);
}
[data-testid="stSidebar"] .stButton > button[kind="primary"]::before,
[data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-primary"]::before {
    content: ""; width: 8px; height: 8px; border-radius: 50%; background: #f43f5e; box-shadow: 0 0 8px #f43f5e;
    margin: 0 .3rem 0 .25rem; flex-shrink: 0;
}
[data-testid="stSidebar"] .stButton > button[kind="primary"] span[data-testid="stIconMaterial"],
[data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-primary"] span[data-testid="stIconMaterial"] {display: none;}

.tele {margin: .6rem 0 0; padding: .75rem; border-radius: 12px; background: rgba(7, 8, 10, .80);
       border: 1px solid rgba(255, 255, 255, .08); font-size: 10px; color: #71717a;}
.tele .r {display: flex; justify-content: space-between; align-items: center;}
.tele .bar {height: 4px; background: #18181b; border-radius: 999px; overflow: hidden; margin: .5rem 0 .6rem;}
.tele .bar i {display: block; height: 100%; width: 80%; border-radius: 999px;
              background: linear-gradient(90deg, rgba(16, 185, 129, .70), #d4d4d8); animation: scan 2.5s infinite ease-in-out;}
@keyframes scan {0%, 100% {opacity: .35;} 50% {opacity: 1;}}
.st-key-side_bottom {margin-top: auto; padding: .75rem 0 .9rem; border-top: 1px solid rgba(255, 255, 255, .08);}
.op {display: flex; align-items: center; gap: .65rem; padding: .5rem .65rem; border-radius: 12px;
     background: rgba(7, 8, 10, .60); border: 1px solid rgba(255, 255, 255, .06); margin-bottom: .5rem;}
.op .av {width: 28px; height: 28px; border-radius: 8px; background: #27272a; border: 1px solid #3f3f46;
         display: flex; align-items: center; justify-content: center; font-size: .75rem; font-weight: 600; color: #e4e4e7;
         font-family: 'JetBrains Mono', monospace !important; flex-shrink: 0;}
.op .n {font-size: .75rem; font-weight: 500; color: #e4e4e7; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;}
.op .s {font-size: 10px; color: rgba(52, 211, 153, .90); display: flex; align-items: center; gap: .3rem;
        font-family: 'JetBrains Mono', monospace !important;}
.op .s i {width: 6px; height: 6px; border-radius: 50%; background: #34d399; display: inline-block;}
.st-key-btn_sair_lateral button {border-color: rgba(255, 255, 255, .08); color: #a1a1aa; justify-content: flex-start;}
.st-key-btn_sair_lateral button:hover {border-color: rgba(244, 63, 94, .40); background: rgba(244, 63, 94, .05); color: #fda4af;}
.st-key-btn_sair_lateral button::after {content: "" !important;}

/* ===================== CARTÕES (spotlight) ===================== */
[data-testid="stVerticalBlockBorderWrapper"], .spot {
    background: rgba(13, 14, 18, .78) !important; border: 1px solid rgba(255, 255, 255, .08) !important;
    border-radius: 16px; box-shadow: none; backdrop-filter: none; position: relative; overflow: hidden;
    transition: border-color .25s ease;
}
[data-testid="stVerticalBlockBorderWrapper"]::before {display: none;}
[data-testid="stVerticalBlockBorderWrapper"]::after, .spot::after {
    content: ""; position: absolute; inset: 0; border-radius: inherit; pointer-events: none; opacity: 0;
    background: radial-gradient(420px circle at 50% 0%, rgba(255, 255, 255, .055), transparent 40%);
    transition: opacity .3s ease;
}
[data-testid="stVerticalBlockBorderWrapper"]:hover, .spot:hover {border-color: rgba(255, 255, 255, .17) !important;}
[data-testid="stVerticalBlockBorderWrapper"]:hover::after, .spot:hover::after {opacity: 1;}
.spot {padding: 1.25rem;}

/* ===================== TÍTULOS ===================== */
.pt-k {font-family: 'JetBrains Mono', monospace !important; font-size: 11px; letter-spacing: .1em;
       text-transform: uppercase; color: #71717a; margin-bottom: .25rem;}
.pt-h {font-size: 1.85rem; font-weight: 600; letter-spacing: -.02em; color: #f4f4f5; line-height: 1.15;}
.pt-p {font-size: .8rem; color: #71717a; margin-top: .3rem;}
.sl2 {display: flex; justify-content: space-between; align-items: center; font-family: 'JetBrains Mono', monospace !important;
      font-size: 11px; letter-spacing: .1em; text-transform: uppercase; color: #71717a;}
.sl2 small {font-size: 10px; color: #52525b; letter-spacing: normal;}
.sl2 .live {color: #34d399; font-size: 10px; display: flex; align-items: center; gap: .3rem; letter-spacing: normal;}
.sl2 .live i {width: 6px; height: 6px; border-radius: 50%; background: #34d399; display: inline-block; animation: pulso 1.6s infinite;}
.cardh {display: flex; justify-content: space-between; align-items: center; padding-bottom: .75rem; margin-bottom: .25rem;
        border-bottom: 1px solid rgba(255, 255, 255, .08); font-family: 'JetBrains Mono', monospace !important;
        font-size: 12px; text-transform: uppercase; letter-spacing: .05em; color: #d4d4d8;}
.cardh small {display: block; font-size: 11px; color: #71717a; text-transform: none; letter-spacing: normal; margin-top: 2px;}

/* ===================== KPIs ===================== */
.kg {display: grid; grid-template-columns: repeat(var(--n, 4), 1fr); gap: 1rem;}
.k-h {display: flex; justify-content: space-between; font-family: 'JetBrains Mono', monospace !important; font-size: 11px;
      color: #a1a1aa; letter-spacing: .05em; text-transform: uppercase;}
.k-h i {font-style: normal; color: #52525b;}
.k-m {display: flex; align-items: flex-end; justify-content: space-between; margin: 1rem 0;}
.k-v {font-family: 'JetBrains Mono', monospace !important; font-size: 1.875rem; font-weight: 600; color: #f4f4f5;
      letter-spacing: -.02em; line-height: 1;}
.k-v.ok {color: #34d399;}
.k-f {font-family: 'JetBrains Mono', monospace !important; font-size: 12px; color: #71717a; white-space: nowrap;
      overflow: hidden; text-overflow: ellipsis;}
.spk {width: 64px; height: 28px; color: rgba(52, 211, 153, .80);}
.spk.b {color: #d4d4d8;}
.mini {display: flex; align-items: flex-end; gap: 4px; height: 28px;}
.mini span {width: 6px; border-radius: 2px; background: #3f3f46;}
.mini span:last-child {background: #e4e4e7;}
.pl {padding: 2px 8px; border-radius: 6px; font-family: 'JetBrains Mono', monospace !important; font-size: 10px;
     background: #27272a; color: #a1a1aa; white-space: nowrap;}
.pl.ok {background: rgba(16, 185, 129, .10); color: #34d399; border: 1px solid rgba(16, 185, 129, .20);}
.pl.warn {background: rgba(245, 158, 11, .10); color: #fbbf24; border: 1px solid rgba(245, 158, 11, .20);}
.pl.err {background: rgba(244, 63, 94, .10); color: #fb7185; border: 1px solid rgba(244, 63, 94, .20);}
.chp {display: inline-block; padding: 2px 10px; border-radius: 999px; background: #18181b; color: #d4d4d8; font-size: 10px;
      border: 1px solid rgba(255, 255, 255, .08); font-family: 'JetBrains Mono', monospace !important; margin: 0 .35rem .35rem 0;}
.qc-h {display: flex; justify-content: space-between; font-family: 'JetBrains Mono', monospace !important; font-size: 12px;
       margin-bottom: .6rem;}
.qc-h b {letter-spacing: .05em; color: #e4e4e7; font-weight: 500;} .qc-h i {font-style: normal; color: #52525b;}
.qc-p {font-size: .75rem; color: #a1a1aa; line-height: 1.55; min-height: 2.9em; margin-bottom: .8rem;}

/* atividade recente */
.act {padding: 1rem; display: block;}
.act-1 {display: flex; justify-content: space-between; align-items: center;}
.act-n {display: flex; align-items: center; gap: .6rem; font-family: 'JetBrains Mono', monospace !important; font-size: .75rem;
        font-weight: 600; color: #f4f4f5;}
.act-n i {width: 8px; height: 8px; border-radius: 50%; background: #52525b; display: inline-block;}
.act.ok .act-n i {background: #34d399; box-shadow: 0 0 8px #34d399;}
.act.warn .act-n i {background: #fbbf24; box-shadow: 0 0 8px #fbbf24;}
.act.err .act-n i {background: #fb7185; box-shadow: 0 0 8px #fb7185;}
.act-t {font-family: 'JetBrains Mono', monospace !important; font-size: 11px; color: #71717a;}
.act-2 {margin-top: .4rem; padding-left: 1.1rem; display: flex; justify-content: space-between;
        font-family: 'JetBrains Mono', monospace !important; font-size: 11px; color: #71717a;}
.act-2 em {font-style: normal; color: #a1a1aa;}
[class*="st-key-act_"] {position: relative;}
[class*="st-key-insp_"] {position: absolute !important; inset: 0; z-index: 5; width: 100% !important; height: 100%;}
[class*="st-key-insp_"] button {width: 100%; height: 100%; opacity: 0; cursor: pointer;}

/* curva de margem AD */
.cv {font-family: 'JetBrains Mono', monospace !important; font-size: 11px;}
.cv-r {margin-bottom: .7rem;} .cv-l {display: flex; justify-content: space-between; margin-bottom: 4px; color: #a1a1aa;}
.cv-b {height: 6px; background: #18181b; border-radius: 999px; overflow: hidden;}
.cv-b i {display: block; height: 100%; border-radius: 999px;}

/* ===================== TABELAS HTML ===================== */
.dt {width: 100%; border-collapse: collapse; font-family: 'JetBrains Mono', monospace !important; font-size: 12px;}
.dt th {text-align: left; padding: .7rem .75rem; font-size: 10px; letter-spacing: .05em; text-transform: uppercase;
        color: #71717a; font-weight: 500; border-bottom: 1px solid rgba(255, 255, 255, .08);}
.dt td {padding: .75rem; color: #d4d4d8; border-bottom: 1px solid rgba(255, 255, 255, .05);}
.dt tr:last-child td {border-bottom: none;} .dt th.r, .dt td.r {text-align: right;}
.dt tr.hi td {background: rgba(24, 24, 27, .60);} .dt tbody tr:hover td {background: rgba(24, 24, 27, .30);}
.dt td b {color: #f4f4f5;} .dt td.mut {color: #a1a1aa;} .dt td.g {color: #71717a;}
.dt .bd {margin-left: .5rem; padding: 1px 6px; border-radius: 4px; font-size: 9px; background: #27272a; color: #71717a;}
.dt tr.hi .bd {background: rgba(16, 185, 129, .15); color: #34d399;}
.dt tr.hi td.pr {color: #34d399;}

/* ===================== ESTEIRA / ETAPAS ===================== */
.lote-h {display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: .5rem; padding-bottom: 1.1rem;
         border-bottom: 1px solid rgba(255, 255, 255, .08); font-family: 'JetBrains Mono', monospace !important;}
.lote-h .a {display: flex; align-items: center; gap: .6rem; font-size: 12px; font-weight: 600; color: #f4f4f5;}
.lote-h .a i {width: 8px; height: 8px; border-radius: 50%; background: #34d399; display: inline-block;}
.lote-h.warn .a i {background: #fbbf24;} .lote-h.err .a i {background: #fb7185;}
.lote-h .b {font-size: 11px; color: #a1a1aa;}
.etp {display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; margin-top: 1.1rem;
      font-family: 'JetBrains Mono', monospace !important; font-size: 12px;}
.etp > div {padding: 1rem; border-radius: 12px; background: #07080A; border: 1px solid rgba(16, 185, 129, .30);}
.etp > div.warn {border-color: rgba(245, 158, 11, .35);} .etp > div.err {border-color: rgba(244, 63, 94, .35);}
.etp > div.pend {border-color: rgba(255, 255, 255, .08); opacity: .6;}
.etp .e {font-size: 10px; color: #34d399; margin-bottom: 4px;}
.etp .warn .e {color: #fbbf24;} .etp .err .e {color: #fb7185;} .etp .pend .e {color: #71717a;}
.etp .t {color: #e4e4e7; font-weight: 500;} .etp .d {font-size: 11px; color: #71717a; margin-top: 4px;}

/* terminal do parser */
.term-h {display: flex; justify-content: space-between; align-items: center; padding-bottom: .75rem; margin-bottom: .75rem;
         border-bottom: 1px solid rgba(255, 255, 255, .08); font-family: 'JetBrains Mono', monospace !important; font-size: 12px;
         color: #d4d4d8;}
.term-b {font-family: 'JetBrains Mono', monospace !important; font-size: 11px; padding: 2px 8px; border-radius: 4px;
         background: #18181b; color: #a1a1aa;}
.term-b.ok {background: rgba(16, 185, 129, .10); color: #34d399;} .term-b.warn {background: rgba(245, 158, 11, .10); color: #fbbf24;}
.term-b.err {background: rgba(244, 63, 94, .10); color: #fb7185;}
.term {font-family: 'JetBrains Mono', monospace !important; font-size: 11px; color: #a1a1aa; height: 13rem; overflow-y: auto;
       padding-right: .5rem; background: rgba(7, 8, 10, .90); border-radius: 12px; padding: .9rem;
       border: 1px solid rgba(255, 255, 255, .05);}
.term p {margin: 0 0 .4rem; line-height: 1.5; word-break: break-all;}
.term .m {color: #71717a;} .term .o {color: rgba(52, 211, 153, .90);} .term .w {color: #fbbf24;} .term .e {color: #fb7185;}
.term-f {display: flex; justify-content: space-between; padding-top: .75rem; margin-top: .75rem;
         border-top: 1px solid rgba(255, 255, 255, .08); font-family: 'JetBrains Mono', monospace !important; font-size: 10px;
         color: #71717a;}

/* ranking */
.rk {display: flex; flex-direction: column; gap: .85rem; margin-top: .5rem;}
.rk-row {display: grid; grid-template-columns: 1.7rem 1fr auto; gap: .6rem; align-items: baseline;}
.rk-n {font-family: 'JetBrains Mono', monospace !important; font-size: 11px; color: #52525b;}
.rk-name {font-size: .8rem; color: #d4d4d8; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;}
.rk-v {font-family: 'JetBrains Mono', monospace !important; font-size: .8rem; color: #f4f4f5;}
.rk-bar {grid-column: 2 / 4; height: 3px; background: #18181b; border-radius: 999px; margin-top: .3rem;}
.rk-bar i {display: block; height: 100%; background: #52525b; border-radius: 999px;}
.rk-it.top .rk-n {color: #34d399;} .rk-it.top .rk-bar i {background: #34d399;}
.rk-s {font-size: .68rem; color: #52525b; grid-column: 2 / 4; font-family: 'JetBrains Mono', monospace !important;}

/* mensagens e estados */
.msg {border-radius: 12px; padding: .75rem 1rem; font-size: .78rem; border: 1px solid;}
.msg.err {background: rgba(69, 10, 10, .40); color: #fca5a5; border-color: rgba(127, 29, 29, .60);}
.msg.warn {background: rgba(69, 52, 10, .30); color: #fcd34d; border-color: rgba(133, 100, 20, .50);}
.msg.info {background: rgba(24, 24, 27, .80); color: #a1a1aa; border-color: rgba(255, 255, 255, .08);}
.vazio {text-align: center; padding: 2.6rem 1rem; color: #71717a; font-size: .8rem;}
.vazio b {display: block; color: #d4d4d8; font-size: .95rem; font-weight: 500; margin: .7rem 0 .25rem;}
.vazio svg {width: 34px; height: 34px;}
.run-bar {height: 3px; border-radius: 999px; background: #18181b; overflow: hidden; position: relative; margin: .4rem 0;}
.run-bar::after {content: ""; position: absolute; inset: 0; width: 40%; animation: mover 1.2s ease-in-out infinite;
                 background: linear-gradient(90deg, transparent, #E6E6E6, transparent);}
@keyframes mover {0% {transform: translateX(-100%);} 100% {transform: translateX(260%);}}
.res-top {display: flex; align-items: center; gap: .7rem; flex-wrap: wrap;}
.res-m {color: #e4e4e7; font-size: .85rem;}
.res-m2 {color: #71717a; font-size: .72rem; margin-left: auto; font-family: 'JetBrains Mono', monospace !important;}
.res-f {color: #52525b; font-size: .72rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
        font-family: 'JetBrains Mono', monospace !important;}
.fn {font-size: .66rem; color: #52525b; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; margin-top: -.55rem;
     font-family: 'JetBrains Mono', monospace !important;}
.ops-bar {display: flex; height: 6px; border-radius: 999px; overflow: hidden; background: #18181b; gap: 2px;}
.ops-bar span {display: block; height: 100%;}
.ops-leg {display: flex; flex-wrap: wrap; gap: .35rem 1.1rem; margin-top: .6rem; font-size: .72rem; color: #71717a;
          font-family: 'JetBrains Mono', monospace !important;}
.ops-leg i {display: inline-block; width: 7px; height: 7px; border-radius: 50%; margin-right: .4rem;}
.ops-leg b {color: #f4f4f5; font-weight: 500;}
.ks {font-size: .7rem; color: #71717a;}
.calc {display: flex; align-items: center; gap: .6rem; flex-wrap: wrap; font-family: 'JetBrains Mono', monospace !important;
       font-size: .8rem; color: #a1a1aa;}
.calc b {color: #f4f4f5; font-weight: 500;} .calc .op {color: #52525b;}
.total {display: flex; justify-content: space-between; padding-top: 1rem; margin-top: .5rem; border-top: 1px solid rgba(255, 255, 255, .08);
        font-family: 'JetBrains Mono', monospace !important; font-size: 12px; color: #71717a;}
.total b {color: #f4f4f5; font-size: 1rem; font-weight: 600;}
.foot {margin-top: 2.2rem; padding-top: 1.2rem; border-top: 1px solid rgba(255, 255, 255, .08); display: flex;
       justify-content: space-between; font-size: 11px; color: #52525b;}
.foot span + span {display: flex; gap: 1.25rem;}

/* ===================== CONTROLES ===================== */
[data-testid="stWidgetLabel"] p {font-family: 'JetBrains Mono', monospace !important;}
[data-testid="stTextInputRootElement"], [data-testid="stNumberInputContainer"], [data-baseweb="input"],
[data-baseweb="base-input"], [data-baseweb="input"] > div, [data-baseweb="select"] > div,
[data-testid="stDateInputField"], [data-baseweb="textarea"] {background-color: #07080A !important;}
[data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="textarea"] {border-color: rgba(255, 255, 255, .08) !important;}
[data-baseweb="popover"] ul, [data-baseweb="menu"] {background-color: #0D0E12 !important;}
[data-testid="stFileUploaderDropzone"] {background: rgba(7, 8, 10, .50); border: 1px dashed #3f3f46; border-radius: 16px;
                                        padding: 1.4rem 1rem;}
[data-testid="stFileUploaderDropzone"]:hover {border-color: #a1a1aa;}
[data-testid="stSlider"] [role="slider"] {background: #E6E6E6 !important; border: 2px solid #07080A !important;
    box-shadow: 0 0 10px rgba(230, 230, 230, .4) !important; width: 14px !important; height: 14px !important;}
[data-testid="stSlider"] [data-testid="stSliderThumbValue"] {font-family: 'JetBrains Mono', monospace !important;
    color: #f4f4f5 !important; font-size: .75rem;}
[data-testid="stSlider"] [data-testid="stTickBarMin"], [data-testid="stSlider"] [data-testid="stTickBarMax"] {
    font-family: 'JetBrains Mono', monospace !important; color: #52525b; font-size: 10px;}

.stButton > button, [data-testid="stDownloadButton"] > button, [data-testid="stPopover"] > button {
    background: #18181b; border: 1px solid rgba(255, 255, 255, .08); color: #e4e4e7; border-radius: 12px; font-size: .75rem;
    font-weight: 500; padding: .55rem 1rem;
}
.stButton > button:hover, [data-testid="stDownloadButton"] > button:hover, [data-testid="stPopover"] > button:hover {
    background: #27272a; border-color: #52525b; color: #fff;
}
[data-testid="stMain"] .stButton > button[kind="primary"], [data-testid="stMain"] .stButton > button[data-testid="stBaseButton-primary"] {
    background: #E6E6E6; color: #07080A; border: none; font-weight: 600; box-shadow: 0 0 25px rgba(230, 230, 230, .08);
}
[data-testid="stMain"] .stButton > button[kind="primary"]:hover, [data-testid="stMain"] .stButton > button[data-testid="stBaseButton-primary"]:hover {
    background: #fff;
}
[data-testid="stMain"] .stButton > button[kind="primary"] p, [data-testid="stMain"] .stButton > button[data-testid="stBaseButton-primary"] p {
    color: #07080A !important; font-weight: 600;
}
.st-key-qa_extracao button::before {content: ""; width: 6px; height: 6px; border-radius: 50%; background: #34d399; margin-right: .5rem;}
[class*="st-key-abrir_"] button {background: rgba(7, 8, 10, .90); width: 100%;}
[class*="st-key-abrir_"] button:hover {background: #18181b; border-color: #71717a;}
[data-testid="stElementContainer"]:has(> [data-testid="stButton"]), [data-testid="stElementContainer"]:has(> [data-testid="stDownloadButton"]),
[data-testid="stDownloadButton"], div[data-testid="stButton"] {width: 100% !important;}
[data-testid="stPopoverBody"], [data-testid="stDialog"] [role="dialog"] {background: #0D0E12 !important;
    border: 1px solid rgba(255, 255, 255, .08) !important; border-radius: 16px !important;}
[data-testid="stDialog"] > div {background: rgba(0, 0, 0, .75);}

[data-testid="stRadio"] [role="radiogroup"] {background: #07080A; border-color: rgba(255, 255, 255, .08);}
.stTabs [data-baseweb="tab-list"] {border-bottom-color: rgba(255, 255, 255, .08);}
[data-testid="stDataFrame"] {border-color: rgba(255, 255, 255, .08);}

@media (max-width: 900px) {.kg {grid-template-columns: repeat(2, 1fr);} .etp {grid-template-columns: repeat(2, 1fr);}
    .tb2 {padding-right: 6rem;} .tb2-r span:not(.clk) {display: none;}}
"""
