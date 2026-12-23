import hmac
import time
from pathlib import Path

import streamlit as st

import tema

AQUI = Path(__file__).parent


def _favicon():
    try:
        from PIL import Image

        return Image.open(AQUI / "assets" / "favicon.png")
    except Exception:
        return "🏦"


# O layout muda conforme o estado: acesso centralizado / painel em tela larga.
_logado = st.session_state.get("logado", False)
st.set_page_config(
    page_title="PRICING AD",
    page_icon=_favicon(),
    layout="wide" if _logado else "centered",
    initial_sidebar_state="expanded",
)

if "logado" not in st.session_state:
    st.session_state.logado = False
if "usuario_atual" not in st.session_state:
    st.session_state.usuario_atual = None
if "tentativas" not in st.session_state:
    st.session_state.tentativas = 0
if "bloqueado_ate" not in st.session_state:
    st.session_state.bloqueado_ate = 0.0
if "tema_claro" not in st.session_state:
    st.session_state.tema_claro = False

MAX_TENTATIVAS = 5
BLOQUEIO_SEGUNDOS = 60


def verificar_credenciais(usuario_digitado: str, senha_digitada: str) -> bool:
    usuarios = st.secrets.get("usuarios", {})
    senha_correta = usuarios.get(usuario_digitado)
    if not senha_correta:
        return False
    # Comparação em bytes: compare_digest com str só aceita ASCII.
    return hmac.compare_digest(
        str(senha_digitada).encode("utf-8"), str(senha_correta).encode("utf-8")
    )


CSS_LOGIN = """
.block-container {
    padding-top: max(2.5rem, calc(50vh - 285px)); padding-bottom: 4.5rem;
    padding-left: 1rem; padding-right: 1rem; max-width: calc(400px + 2rem); margin: 0 auto;
}

/* cartão de acesso */
[data-testid="stForm"] {
    background: rgba(17, 17, 20, .80); backdrop-filter: blur(24px); -webkit-backdrop-filter: blur(24px);
    border: 1px solid #1F1F23; border-radius: 16px; padding: 2.5rem;
    box-shadow: 0 24px 60px -15px rgba(0, 0, 0, .85); position: relative; overflow: hidden; width: 100%;
}
[data-testid="stForm"]::before {
    content: ""; position: absolute; top: 0; left: 2rem; right: 2rem; height: 1px;
    background: linear-gradient(to right, transparent, rgba(113, 113, 122, .30), transparent);
}
.lg-head {display: flex; flex-direction: column; align-items: center; text-align: center; margin-bottom: .6rem;}
.lg-head svg {margin-bottom: 1.5rem; transition: transform .5s;}
.lg-head svg:hover {transform: scale(1.03);}
.lg-title {font-size: 1.125rem; font-weight: 500; letter-spacing: .1em; text-transform: uppercase; color: #f4f4f5;}
.lg-sub {font-size: .75rem; color: #71717a; margin-top: .4rem;}

/* campos do acesso */
.stTextInput input {padding: 0 .875rem !important; height: 44px;}
.stTextInput [data-baseweb="input"] {height: 44px;}
.st-key-login_senha input {letter-spacing: .05em;}

/* botão Entrar: brandLight, largura total */
.st-key-btn_entrar, [data-testid="stElementContainer"]:has(> [data-testid="stFormSubmitButton"]),
[data-testid="stFormSubmitButton"], [data-testid="stFormSubmitButton"] > div {
    width: 100% !important; max-width: 100% !important;
}
[data-testid="stFormSubmitButton"] button {
    width: 100% !important; min-height: 44px; margin-top: .4rem; border-radius: 12px !important;
    font-size: .875rem !important;
}
.lg-foot {
    margin-top: .6rem; padding-top: 1.25rem; border-top: 1px solid rgba(31, 31, 35, .8);
    font-size: 11px; color: #71717a;
}

/* botão de tema (pílula fixa no rodapé da tela) */
.stApp [data-testid="stElementContainer"].st-key-btn_tema {
    position: fixed !important; bottom: 22px; left: 50%; transform: translateX(-50%);
    width: auto !important; z-index: 50;
}
.st-key-btn_tema button {
    min-height: 32px; height: 32px; width: auto !important; padding: 0 16px; border-radius: 999px;
    font-size: .72rem; gap: .4rem;
}
.st-key-btn_tema button p {font-size: .72rem;}
"""


def css_tema(claro: bool) -> str:
    """Escuro: fundo liso e botão claro. Claro: mesma tela em tons claros."""
    if not claro:
        return """
html, body {background: #09090B;}
.stApp {background: #09090B !important;}
[data-testid="stFormSubmitButton"] button {
    background: #E6E6E6 !important; color: #09090B !important; border: none !important;
    box-shadow: 0 0 25px rgba(230, 230, 230, .08) !important;
}
[data-testid="stFormSubmitButton"] button:hover {background: #ffffff !important;}
.st-key-btn_tema button {background: rgba(17, 17, 20, .85); border: 1px solid #1F1F23; color: #a1a1aa;}
.st-key-btn_tema button:hover {border-color: #71717a; color: #ffffff; background: rgba(17, 17, 20, .85);}
"""
    return """
html, body {background: #F4F5F7;}
.stApp {background: #F4F5F7 !important; color: #09090B;}
[data-testid="stForm"] {
    background: #FFFFFF !important; border: 1px solid #E4E4E7 !important;
    box-shadow: 0 24px 60px -20px rgba(24, 24, 27, .18) !important;
}
[data-testid="stForm"]::before {background: linear-gradient(to right, transparent, rgba(24, 24, 27, .14), transparent);}
.lg-title {color: #09090B;} .lg-sub {color: #71717a;}
[data-testid="stWidgetLabel"] p {color: #52525b !important;}
[data-testid="stTextInputRootElement"], [data-baseweb="input"], [data-baseweb="base-input"],
[data-baseweb="input"] > div {background-color: #FFFFFF !important;}
[data-baseweb="input"] {border: 1px solid #D4D4D8 !important;}
[data-baseweb="input"]:hover {border-color: #A1A1AA !important;}
[data-baseweb="input"]:focus-within {border-color: #52525B !important;}
[data-baseweb="input"] input {color: #09090B !important; -webkit-text-fill-color: #09090B !important;}
input::placeholder {color: #A1A1AA !important; -webkit-text-fill-color: #A1A1AA !important;}
[data-baseweb="input"] button {color: #71717a !important;}
[data-baseweb="input"] button:hover {color: #09090B !important;}
.lg-foot {border-top: 1px solid #E4E4E7; color: #71717a;}
[data-testid="stFormSubmitButton"] button {
    background: #09090B !important; color: #FFFFFF !important; border: none !important;
    box-shadow: 0 8px 20px -8px rgba(9, 9, 11, .45) !important;
}
[data-testid="stFormSubmitButton"] button p {color: #FFFFFF !important;}
[data-testid="stFormSubmitButton"] button:hover {background: #27272A !important;}
[data-testid="stAlert"] {background: #FEF2F2 !important; border: 1px solid #FECACA !important;}
[data-testid="stAlert"], [data-testid="stAlert"] * {color: #B91C1C !important;}
.st-key-btn_tema button {background: #FFFFFF; border: 1px solid #D4D4D8; color: #52525b;}
.st-key-btn_tema button:hover {border-color: #71717a; color: #09090B; background: #FFFFFF;}
"""


def _botao(funcao, rotulo, **extra):
    """Botão em largura total; recua se a versão do Streamlit não tiver o parâmetro."""
    for kw in ({"width": "stretch"}, {}):
        try:
            return funcao(rotulo, **extra, **kw)
        except TypeError:
            continue
    return funcao(rotulo)


def _alternar_tema():
    st.session_state.tema_claro = not st.session_state.tema_claro


def tela_login():
    claro = st.session_state.tema_claro
    st.markdown("<style>" + tema.CSS_BASE + CSS_LOGIN + css_tema(claro) + "</style>", unsafe_allow_html=True)
    logo = tema.logo(78, 38, cor="#18181B", glifo="#F4F4F5") if claro else tema.logo(78, 38)

    with st.form("login_form", clear_on_submit=False):
        st.markdown(
            '<div class="lg-head">' + logo
            + '<div class="lg-title">PRICING</div>'
            '<div class="lg-sub">Insira suas credenciais corporativas para continuar</div></div>',
            unsafe_allow_html=True,
        )
        aviso = st.empty()
        usuario = st.text_input(
            "E-mail ou Usuário",
            placeholder="usuário ou e-mail corporativo",
            key="login_usuario",
        ).strip()
        senha = st.text_input(
            "Senha",
            type="password",
            placeholder="••••••••••••",
            key="login_senha",
        )
        entrar = _botao(st.form_submit_button, "Entrar  →", key="btn_entrar", type="primary")
        st.markdown(
            '<div class="lg-foot"><span>Acesso exclusivo</span></div>',
            unsafe_allow_html=True,
        )

        if entrar:
            agora = time.time()
            if not usuario or not senha:
                aviso.error("Preencha seu usuário e senha para autenticar.")
            elif agora < st.session_state.bloqueado_ate:
                restante = int(st.session_state.bloqueado_ate - agora) + 1
                aviso.error(f"Muitas tentativas. Aguarde {restante}s e tente novamente.")
            elif verificar_credenciais(usuario, senha):
                st.session_state.logado = True
                st.session_state.usuario_atual = usuario
                st.session_state.tentativas = 0
                st.rerun()
            else:
                st.session_state.tentativas += 1
                if st.session_state.tentativas >= MAX_TENTATIVAS:
                    st.session_state.tentativas = 0
                    st.session_state.bloqueado_ate = agora + BLOQUEIO_SEGUNDOS
                aviso.error("Usuário ou senha inválidos.")

    rotulo, icone = ("Tema Escuro", ":material/dark_mode:") if claro else ("Tema Claro", ":material/light_mode:")
    try:
        st.button(rotulo, key="btn_tema", icon=icone, on_click=_alternar_tema)
    except TypeError:
        st.button(rotulo, key="btn_tema", on_click=_alternar_tema)


def sair():
    st.session_state.logado = False
    st.session_state.usuario_atual = None
    st.session_state.pop("ultima_execucao", None)
    st.rerun()


if not st.session_state.logado:
    tela_login()
else:
    import painel

    painel.render(st.session_state.usuario_atual, sair)
