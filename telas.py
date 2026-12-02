
import html
import json
import os
import time
from datetime import datetime, timedelta

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from sqlalchemy import text

from autenticacao import autenticar
from conexao_banco import conectar_banco, criar_engine
from Classe_OPC import Conexao_Opc


# =====================================
# IDENTIDADE VISUAL INDUSTRIAL
# =====================================

def aplicar_estilo():
    st.markdown(
        """
        <style>
        :root {
            color-scheme: dark;
        }

        html, body, .stApp,
        [data-testid="stAppViewContainer"] {
            background: #07111f !important;
            color: #e7eef8 !important;
        }

        [data-testid="stHeader"] {
            background: rgba(7, 17, 31, 0.95) !important;
        }

        [data-testid="stMainBlockContainer"],
        .main .block-container {
            max-width: 1500px;
            padding: 2.5rem 4rem 3rem;
        }

        h1, h2, h3, h4 {
            color: #f4f7fc !important;
            letter-spacing: -0.5px;
        }

        .stApp p, .stApp label, .stApp span {
            color: #dce6f2;
        }

        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0c1b2d, #081422) !important;
            border-right: 1px solid #20354c;
        }

        [data-testid="stSidebar"] * {
            color: #dce6f2 !important;
        }

        [data-testid="stMetric"] {
            background: linear-gradient(145deg, #10243a, #0b1a2b) !important;
            border: 1px solid #263f59 !important;
            border-radius: 13px;
            padding: 20px;
        }

        [data-testid="stMetricLabel"] {
            color: #91a9c2 !important;
            font-size: 13px !important;
            font-weight: 600;
        }

        [data-testid="stMetricValue"] {
            color: #25d8cd !important;
            font-size: 30px !important;
            font-weight: 750;
        }

        [data-baseweb="input"],
        [data-baseweb="textarea"] {
            background: #0a1929 !important;
            border: 1px solid #29435d !important;
            border-radius: 9px !important;
        }

        [data-baseweb="input"] input,
        [data-baseweb="textarea"] textarea {
            background: transparent !important;
            color: #f1f5f9 !important;
        }

        [data-baseweb="select"] > div {
            background: #0a1929 !important;
            border-color: #29435d !important;
            color: #f1f5f9 !important;
        }

        .stButton > button {
            background: #12263c !important;
            color: #e8f2fc !important;
            border: 1px solid #31506c !important;
            border-radius: 9px !important;
            min-height: 43px;
            font-weight: 650;
            transition: all 0.2s ease;
        }

        .stButton > button:hover {
            border-color: #20d8ce !important;
            color: #20d8ce !important;
            background: #17334b !important;
        }

        .stButton > button[kind="primary"] {
            background: linear-gradient(110deg, #00bdb3, #13d7cc) !important;
            border: none !important;
            color: #061721 !important;
            font-weight: 800;
        }

        [data-testid="stVerticalBlockBorderWrapper"] {
            background: #0c1b2b !important;
            border: 1px solid #263c53 !important;
            border-radius: 14px !important;
        }

        [data-testid="stExpander"] {
            background: #0c1b2b !important;
            border: 1px solid #29435d !important;
            border-radius: 10px !important;
        }

        [data-testid="stDataFrame"] {
            border: 1px solid #263c53;
            border-radius: 10px;
            overflow: hidden;
        }

        hr {
            border-color: #253b52 !important;
        }

        .hero {
            background: linear-gradient(115deg, #10243a 0%, #153a55 60%, #075b60 100%);
            border: 1px solid #28526a;
            border-radius: 16px;
            padding: 30px 32px;
            margin-bottom: 27px;
            box-shadow: 0 12px 35px rgba(0, 0, 0, 0.22);
        }

        .hero-label {
            color: #46d8d0;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 2.5px;
            margin-bottom: 12px;
        }

        .hero-title {
            color: #ffffff;
            font-size: 31px;
            font-weight: 800;
            margin-bottom: 8px;
        }

        .hero-description {
            color: #bdcede;
            font-size: 14px;
        }

        .section-label {
            color: #41d2ca;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 2px;
            margin-bottom: 12px;
        }

        .login-brand {
            min-height: 430px;
            padding: 35px 15px;
            display: flex;
            flex-direction: column;
            justify-content: center;
        }

        .brand-mark {
            font-size: 48px;
            margin-bottom: 24px;
        }

        .brand-eyebrow {
            color: #2ed8ce;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 3px;
        }

        .brand-title {
            color: #ffffff;
            font-size: clamp(32px, 4vw, 52px);
            line-height: 1.12;
            font-weight: 850;
            margin: 15px 0;
        }

        .brand-description {
            color: #9cb1c8;
            font-size: 15px;
            line-height: 1.8;
            max-width: 520px;
        }

        .brand-status {
            display: inline-block;
            margin-top: 28px;
            padding: 9px 14px;
            border: 1px solid #245c61;
            border-radius: 30px;
            background: #0d3037;
            color: #4fe0c9;
            font-size: 12px;
            width: fit-content;
        }

        .login-footer {
            color: #6f869e;
            font-size: 11px;
            text-align: center;
            margin-top: 24px;
            letter-spacing: 1px;
        }

        @media (max-width: 800px) {
            [data-testid="stMainBlockContainer"],
            .main .block-container {
                padding: 1.2rem 1rem;
            }

            .hero-title {
                font-size: 24px;
            }

            .login-brand {
                min-height: auto;
                padding: 10px 5px;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# =====================================
# CABEÇALHO DAS TELAS
# =====================================

def cabecalho(titulo, descricao, secao):
    st.html(
        f"""
        <div class="hero">
            <div class="hero-label">
                SUPERVISORY INDUSTRIAL &nbsp; / &nbsp; {secao}
            </div>
            <div class="hero-title">{titulo}</div>
            <div class="hero-description">{descricao}</div>
        </div>
        """
    )


# =====================================
# TELA DE LOGIN
# =====================================

def tela_login(log):
    aplicar_estilo()
    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2 = st.columns([1.2, 0.85], gap="large")

    with col1:
        st.html(
            """
            <div class="login-brand">
                <div class="brand-mark">⚙️</div>
                <div class="brand-eyebrow">INDUSTRIAL CONTROL SYSTEM</div>
                <div class="brand-title">SUPERVISORY<br>INDUSTRIAL</div>
                <div class="brand-description">
                    Plataforma de supervisão e controle de processos industriais,
                    com acompanhamento operacional, monitoramento de variáveis
                    e gerenciamento de eventos.
                </div>
                <div class="brand-status">● AMBIENTE DE SIMULAÇÃO ATIVO</div>
            </div>
            """
        )

    with col2:
        with st.container(border=True):
            st.html('<div class="section-label">ACESSO AO SISTEMA</div>')
            st.subheader("Autenticação")
            st.caption("Entre com suas credenciais de acesso.")
            st.divider()

            usuario = st.text_input(
                "Usuário",
                placeholder="Digite seu usuário",
            )
            senha = st.text_input(
                "Senha",
                type="password",
                placeholder="Digite sua senha",
            )

            if st.button(
                "Entrar no sistema  →",
                use_container_width=True,
                type="primary",
            ):
                if autenticar(usuario, senha, log):
                    st.rerun()
                else:
                    st.error("Usuário ou senha inválidos.")

            st.divider()

            with st.expander("Informações sobre os perfis"):
                st.write("**Administrador:** acesso às telas administrativas e operacionais.")
                st.write("**Operador:** acesso ao processo e aos gráficos.")
                st.write("**Engenheiro:** acesso às telas permitidas pelo perfil.")

            st.html(
                """
                <div class="login-footer">
                    SISTEMA SUPERVISÓRIO INDUSTRIAL<br>
                    PROJETO INTEGRADOR
                </div>
                """
            )


# =====================================
# COMUNICAÇÃO OPC UA COM O SIMULADOR
# =====================================

# =====================================
# COMUNICAÇÃO OPC UA — NOVO PROCESSO OIP
# =====================================

# O IP abaixo é o endpoint usado no diagnóstico realizado no Mac.
# Pode ser substituído no .env por OPC_UA_URL, sem alterar o código.
URL_OPC = os.getenv(
    "OPC_UA_URL",
    "opc.tcp://10.211.55.3:4843",
).strip()

OPC_NAMESPACE_INDEX = int(os.getenv("OPC_NAMESPACE_INDEX", "1"))
OPC_NODE_PREFIX = os.getenv("OPC_NODE_PREFIX", "Main").strip()

if OPC_NAMESPACE_INDEX < 0:
    raise ValueError("OPC_NAMESPACE_INDEX não pode ser negativo.")
if not OPC_NODE_PREFIX:
    raise ValueError("OPC_NODE_PREFIX não pode ficar vazio.")


def _node_id(nome):
    return f"ns={OPC_NAMESPACE_INDEX};s={OPC_NODE_PREFIX}.{nome}"


# Os 34 sinais abaixo correspondem às variáveis do programa Main.
# Os três temporizadores publicam ET e Q (seis nós adicionais), mas não
# precisam ser gravados no histórico principal do supervisório.
TAGS_OIP = {}

_TAGS_BOOL = [
    "Start", "Reset", "Sensor1", "Sensor2", "SensorEntrada",
    "Esteira1Rodando", "Esteira2Rodando", "Esteira3Rodando",
    "Esteira4Rodando", "Esteira5Rodando",
    "ExecutarRobo", "RoboConcluido", "HabilitarRobo", "VacuoRobo",
    "ExecutarRobo2", "RoboConcluido2", "HabilitarRobo2", "VacuoRobo2",
    "MemoriaSensor1", "TravaSensor2",
    "MotorEsteira1", "MotorEsteira2", "MotorEsteira3",
    "MotorEsteira4", "MotorEsteira5",
]
_TAGS_INT = ["ComandoRobo", "ComandoRobo2", "Etapa", "Etapa2"]
_TAGS_REAL = [
    "VelocidadeEsteira1", "VelocidadeEsteira2", "VelocidadeEsteira3",
    "VelocidadeEsteira4", "VelocidadeEsteira5",
]

for _nome in _TAGS_BOOL:
    TAGS_OIP[_nome] = {"node": _node_id(_nome), "tipo": "BOOL"}
for _nome in _TAGS_INT:
    TAGS_OIP[_nome] = {"node": _node_id(_nome), "tipo": "INT"}
for _nome in _TAGS_REAL:
    TAGS_OIP[_nome] = {"node": _node_id(_nome), "tipo": "REAL"}

# Apenas essas duas entradas são comandos do supervisório.
NODE_START = TAGS_OIP["Start"]["node"]
NODE_RESET = TAGS_OIP["Reset"]["node"]

ETAPAS_ROBO_1 = {
    0: "Aguardando início do ciclo",
    10: "Indo buscar caixas no pallet",
    20: "Aguardando tempo de vácuo / transporte",
    30: "Posicionando caixas na esteira",
    40: "Aguardando tempo de vácuo / retorno",
    50: "Retornando para Home",
    60: "Ciclo do robô finalizado",
}

ETAPAS_ROBO_2 = {
    0: "Aguardando Sensor 2",
    5: "Parada temporizada antes do movimento",
    10: "Confirmando início do movimento",
    15: "Deslocando-se até as caixas",
    20: "Aguardando tempo de vácuo / transporte ao pallet",
    30: "Depositando caixas no pallet",
    40: "Aguardando tempo de vácuo / retorno",
    50: "Retornando para Home",
    60: "Finalizando e liberando as esteiras",
}


def obter_conexao_opc():
    """Reutiliza a classe OPC UA do projeto com o endpoint do novo OIP."""
    if not URL_OPC:
        raise RuntimeError("A variável OPC_UA_URL não contém um endpoint OPC UA.")

    if (
        "opc_oip" not in st.session_state
        or st.session_state.get("opc_oip_url") != URL_OPC
    ):
        st.session_state.opc_oip = Conexao_Opc(URL_OPC)
        st.session_state.opc_oip_url = URL_OPC

    return st.session_state.opc_oip


def _normalizar_valor_oip(nome, valor, tipo):
    if valor is None:
        raise ValueError(f"A variável {nome} retornou valor vazio.")

    if tipo == "BOOL":
        if isinstance(valor, bool):
            return valor
        if isinstance(valor, (int, float)) and valor in (0, 1):
            return bool(valor)
        raise TypeError(f"A variável {nome} deveria ser BOOL; retornou {valor!r}.")

    if tipo == "INT":
        if isinstance(valor, bool):
            raise TypeError(f"A variável {nome} retornou BOOL em vez de INT.")
        return int(valor)

    if tipo == "REAL":
        if isinstance(valor, bool):
            raise TypeError(f"A variável {nome} retornou BOOL em vez de REAL.")
        return float(valor)

    raise ValueError(f"Tipo IEC não reconhecido para {nome}: {tipo}")


def ler_tags_oip():
    """Lê as 34 tags do processo usando uma única sessão OPC UA."""
    opc = obter_conexao_opc()
    nomes = list(TAGS_OIP)
    node_ids = [TAGS_OIP[nome]["node"] for nome in nomes]
    valores_brutos = opc.leitura_varios(node_ids)

    leitura = {}
    for nome in nomes:
        item = TAGS_OIP[nome]
        leitura[nome] = _normalizar_valor_oip(
            nome,
            valores_brutos[item["node"]],
            item["tipo"],
        )

    leitura["data_hora"] = datetime.now()
    return leitura


def _equipamento_da_tag_oip(nome):
    for indice in range(1, 6):
        if nome in (
            f"Esteira{indice}Rodando",
            f"MotorEsteira{indice}",
            f"VelocidadeEsteira{indice}",
        ):
            return f"Esteira {indice:02d}"

    if nome == "Sensor1" or nome == "MemoriaSensor1":
        return "Sensor 01"
    if nome == "Sensor2" or nome == "TravaSensor2":
        return "Sensor 02"
    if nome == "SensorEntrada":
        return "Sensor de Entrada"

    if nome in {
        "ComandoRobo", "ExecutarRobo", "RoboConcluido",
        "HabilitarRobo", "VacuoRobo", "Etapa",
    }:
        return "Robô 01"
    if nome in {
        "ComandoRobo2", "ExecutarRobo2", "RoboConcluido2",
        "HabilitarRobo2", "VacuoRobo2", "Etapa2",
    }:
        return "Robô 02"

    return "Sistema"


def _valor_para_mysql_oip(valor):
    if isinstance(valor, bool):
        return int(valor)
    if isinstance(valor, (int, float)):
        return valor
    raise TypeError(f"Valor OPC UA não suportado: {type(valor).__name__}")


def _tag_mudou_oip(nome, atual, anterior):
    if TAGS_OIP[nome]["tipo"] == "REAL":
        return abs(float(atual) - float(anterior)) >= 0.001
    return atual != anterior


def _descricao_evento_tag_oip(nome, valor):
    if nome == "Start":
        return "Processo geral habilitado" if valor else "Processo geral desabilitado"
    if nome == "Reset":
        return "Sinal de RESET ativo" if valor else "Sinal de RESET liberado"
    if nome in ("Sensor1", "Sensor2"):
        numero = "01" if nome == "Sensor1" else "02"
        return f"Caixa detectada no Sensor {numero}" if valor else f"Sensor {numero} livre"
    if nome == "SensorEntrada":
        return "Caixa detectada no Sensor de Entrada" if valor else "Sensor de Entrada livre"
    if nome == "TravaSensor2":
        return "Intertravamento do Sensor 02 ativo" if valor else "Intertravamento do Sensor 02 liberado"
    if nome == "MemoriaSensor1":
        return "Memória do Sensor 01 ativa" if valor else "Memória do Sensor 01 limpa"

    for indice in range(1, 6):
        if nome == f"MotorEsteira{indice}":
            return f"Comando do motor da Esteira {indice:02d}: {'LIGADO' if valor else 'DESLIGADO'}"
        if nome == f"Esteira{indice}Rodando":
            return f"Feedback da Esteira {indice:02d}: {'RODANDO' if valor else 'PARADA'}"
        if nome == f"VelocidadeEsteira{indice}":
            return f"Referência de velocidade da Esteira {indice:02d}: {float(valor):+.2f}"

    if nome in ("Etapa", "Etapa2"):
        robo = "01" if nome == "Etapa" else "02"
        return f"Robô {robo} avançou para a etapa {valor}"

    if nome in ("ComandoRobo", "ComandoRobo2"):
        robo = "01" if nome == "ComandoRobo" else "02"
        return f"Robô {robo}: comando {valor}"

    return f"{nome}: {valor}"


def registrar_dados_oip(leitura_atual, leitura_anterior, log):
    """Grava alterações imediatas e uma amostra completa a cada 10 segundos."""
    nomes = list(TAGS_OIP)
    alteradas = []

    if leitura_anterior is not None:
        alteradas = [
            nome for nome in nomes
            if _tag_mudou_oip(nome, leitura_atual[nome], leitura_anterior.get(nome))
        ]

    agora = leitura_atual["data_hora"]
    ultima_amostra_completa = st.session_state.get("oip_ultima_amostra_completa")
    intervalo_vencido = (
        ultima_amostra_completa is None
        or (agora - ultima_amostra_completa).total_seconds() >= 10
    )

    # Na primeira leitura e a cada 10 segundos grava-se uma fotografia completa.
    # Entre essas amostras, grava apenas as variáveis que mudaram.
    if leitura_anterior is None or intervalo_vencido:
        nomes_para_gravar = nomes
    else:
        nomes_para_gravar = alteradas

    if nomes_para_gravar:
        conexao = None
        cursor = None
        linhas = []
        for nome in nomes_para_gravar:
            item = TAGS_OIP[nome]
            unidade = "m/s" if item["tipo"] == "REAL" and nome.startswith("Velocidade") else item["tipo"]
            if item["tipo"] == "INT":
                unidade = "INT"
            linhas.append((
                _equipamento_da_tag_oip(nome),
                nome,
                _valor_para_mysql_oip(leitura_atual[nome]),
                unidade,
            ))

        try:
            conexao = conectar_banco()
            cursor = conexao.cursor()
            cursor.executemany(
                """
                INSERT INTO leituras_sensores (
                    equipamento, sensor, valor, unidade
                ) VALUES (%s, %s, %s, %s)
                """,
                linhas,
            )
            conexao.commit()
            st.session_state.oip_ultima_gravacao = agora
            if leitura_anterior is None or intervalo_vencido:
                st.session_state.oip_ultima_amostra_completa = agora
            st.session_state.oip_erro_mysql = None
        except Exception as erro:
            if conexao is not None:
                conexao.rollback()
            mensagem = str(erro)
            if st.session_state.get("oip_erro_mysql") != mensagem:
                st.warning(f"OPC UA está lendo o processo, mas o MySQL não gravou as leituras: {mensagem}")
                log.registrar("ERROR", f"Falha ao gravar leituras do OIP no MySQL: {mensagem}")
                st.session_state.oip_erro_mysql = mensagem
        finally:
            if cursor is not None:
                cursor.close()
            if conexao is not None:
                conexao.close()

    # Eventos operacionais entram no MySQL apenas quando há transição de estado.
    if leitura_anterior is not None:
        for nome in alteradas:
            equipamento = _equipamento_da_tag_oip(nome)
            mensagem = _descricao_evento_tag_oip(nome, leitura_atual[nome])
            if hasattr(log, "registrar_evento_processo"):
                log.registrar_evento_processo(equipamento, mensagem, nivel="INFO")


def renderizar_planta_oip(leitura):
    """Representação HTML/CSS animada das cinco esteiras, sensores e robôs."""
    cartoes_esteiras = []
    for indice in range(1, 6):
        motor = leitura[f"MotorEsteira{indice}"]
        feedback = leitura[f"Esteira{indice}Rodando"]
        velocidade = leitura[f"VelocidadeEsteira{indice}"]
        direcao = "←" if velocidade < 0 else "→" if velocidade > 0 else "—"
        sentido = "Reverso" if velocidade < 0 else "Direto" if velocidade > 0 else "Parada"
        cartoes_esteiras.append(f"""
          <div class="oip-belt-card">
            <div class="oip-belt-title">ESTEIRA {indice:02d}</div>
            <div class="oip-belt-track {'running' if feedback else 'stopped'}">
              <span class="oip-box"></span>
            </div>
            <div class="oip-belt-arrow">{direcao}</div>
            <div class="oip-states">
              <span class="oip-state {'on' if motor else 'off'}">MOTOR {'ON' if motor else 'OFF'}</span>
              <span class="oip-state {'on' if feedback else 'off'}">{'RODANDO' if feedback else 'PARADA'}</span>
            </div>
            <div class="oip-speed">{velocidade:+.2f} · {sentido}</div>
          </div>
        """)

    def cartao_robo(sufixo, titulo, etapa, mapa_etapas):
        if sufixo:
            habilitado = leitura[f"HabilitarRobo{sufixo}"]
            executando = leitura[f"ExecutarRobo{sufixo}"]
            concluido = leitura[f"RoboConcluido{sufixo}"]
            vacuo = leitura[f"VacuoRobo{sufixo}"]
            comando = leitura[f"ComandoRobo{sufixo}"]
        else:
            habilitado = leitura["HabilitarRobo"]
            executando = leitura["ExecutarRobo"]
            concluido = leitura["RoboConcluido"]
            vacuo = leitura["VacuoRobo"]
            comando = leitura["ComandoRobo"]
        descricao = html.escape(mapa_etapas.get(etapa, "Etapa não mapeada"))
        return f"""
          <div class="oip-robot {'active' if executando else ''}">
            <div class="oip-robot-head">
              <span class="oip-robot-icon">🤖</span>
              <div><div class="oip-robot-name">{titulo}</div>
              <div class="oip-robot-command">Comando {comando}</div></div>
            </div>
            <div class="oip-robot-states">
              <span class="oip-state {'on' if habilitado else 'off'}">{'HABILITADO' if habilitado else 'DESABILITADO'}</span>
              <span class="oip-state {'on' if executando else 'off'}">{'EXECUTANDO' if executando else 'EM ESPERA'}</span>
              <span class="oip-state {'on' if vacuo else 'off'}">{'VÁCUO ON' if vacuo else 'VÁCUO OFF'}</span>
              <span class="oip-state {'on' if concluido else 'off'}">{'CONCLUÍDO' if concluido else 'PENDENTE'}</span>
            </div>
            <div class="oip-step">ETAPA {etapa} · {descricao}</div>
          </div>
        """

    robo1 = cartao_robo("", "ROBÔ 01", leitura["Etapa"], ETAPAS_ROBO_1)
    robo2 = cartao_robo("2", "ROBÔ 02", leitura["Etapa2"], ETAPAS_ROBO_2)
    sensor1 = leitura["Sensor1"]
    sensor2 = leitura["Sensor2"]
    sensor_entrada = leitura["SensorEntrada"]
    trava = leitura["TravaSensor2"]

    return f"""
    <section class="oip-plant">
      <style>
        .oip-plant {{background:#0b1b2b;border:1px solid #29445d;border-radius:15px;padding:18px;color:#e6eef8;margin:12px 0 18px}}
        .oip-plant * {{box-sizing:border-box}}
        .oip-head {{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;align-items:center;margin-bottom:14px}}
        .oip-title {{font-size:13px;font-weight:850;letter-spacing:1.2px}}
        .oip-live {{font-size:10px;font-weight:800;color:#55dfc8;background:#10332f;border:1px solid #22665c;border-radius:20px;padding:5px 9px}}
        .oip-robots {{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-bottom:12px}}
        .oip-robot {{background:#10243a;border:1px solid #304d69;border-radius:11px;padding:12px}}
        .oip-robot.active {{border-color:#19c8b8;box-shadow:0 0 0 1px rgba(25,200,184,.15)}}
        .oip-robot-head {{display:flex;align-items:center;gap:10px;margin-bottom:10px}}
        .oip-robot-icon {{font-size:30px}}
        .oip-robot-name {{font-size:12px;font-weight:850;letter-spacing:1px}}
        .oip-robot-command {{font-size:10px;color:#91abc5;margin-top:3px}}
        .oip-robot-states,.oip-states {{display:flex;flex-wrap:wrap;gap:5px}}
        .oip-state {{display:inline-block;border-radius:20px;padding:4px 7px;font-size:9px;font-weight:800;letter-spacing:.2px}}
        .oip-state.on {{background:#103c35;color:#65e6c8;border:1px solid #216b5b}}
        .oip-state.off {{background:#253342;color:#9eb0c2;border:1px solid #3b5064}}
        .oip-step {{font-size:10px;color:#c5d5e5;padding-top:9px}}
        .oip-sensors {{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 13px}}
        .oip-sensor {{background:#10243a;border:1px solid #304d69;border-radius:9px;padding:8px 10px;font-size:10px;display:flex;align-items:center;gap:7px}}
        .oip-lamp {{width:11px;height:11px;border-radius:50%;background:#16b981;box-shadow:0 0 7px #16b981;display:inline-block}}
        .oip-lamp.detected {{background:#ef4444;box-shadow:0 0 7px #ef4444}}
        .oip-sensor.locked {{border-color:#b7791f;color:#f6c76b}}
        .oip-belts {{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:8px}}
        .oip-belt-card {{position:relative;min-width:0;background:#10243a;border:1px solid #304d69;border-radius:10px;padding:9px 8px;text-align:center}}
        .oip-belt-title {{font-size:10px;font-weight:850;letter-spacing:.6px;margin-bottom:8px}}
        .oip-belt-track {{height:40px;position:relative;overflow:hidden;border:4px solid #71869b;border-radius:7px;background:repeating-linear-gradient(90deg,#34495b 0 8px,#1e2e3e 8px 16px)}}
        .oip-belt-track.running {{animation:oip-track .6s linear infinite}}
        .oip-box {{position:absolute;top:6px;left:12%;width:18px;height:18px;border:1px solid #f4c47d;background:#d99b4a;border-radius:3px}}
        .oip-belt-track.running .oip-box {{animation:oip-box 3s linear infinite}}
        .oip-belt-arrow {{font-size:16px;font-weight:900;color:#4dd8ca;margin:3px 0}}
        .oip-states {{justify-content:center}}
        .oip-belt-card .oip-state {{font-size:8px;padding:3px 5px}}
        .oip-speed {{font-size:9px;color:#adbed0;margin-top:7px}}
        .oip-note {{font-size:10px;color:#91a9c2;margin-top:12px}}
        @keyframes oip-track {{from{{background-position:0 0}}to{{background-position:16px 0}}}}
        @keyframes oip-box {{from{{left:8%}}to{{left:78%}}}}
        @media(max-width:900px){{.oip-belts{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
        @media(max-width:600px){{.oip-robots{{grid-template-columns:1fr}}.oip-belts{{grid-template-columns:1fr}}}}
      </style>
      <div class="oip-head">
        <div class="oip-title">CÉLULA AUTOMATIZADA · CINCO ESTEIRAS / DOIS ROBÔS</div>
        <div class="oip-live">● LEITURA OPC UA</div>
      </div>
      <div class="oip-robots">{robo1}{robo2}</div>
      <div class="oip-sensors">
        <div class="oip-sensor"><span class="oip-lamp {'detected' if sensor1 else ''}"></span>SENSOR 01 · {'CAIXA DETECTADA' if sensor1 else 'LIVRE'}</div>
        <div class="oip-sensor"><span class="oip-lamp {'detected' if sensor2 else ''}"></span>SENSOR 02 · {'CAIXA DETECTADA' if sensor2 else 'LIVRE'}</div>
        <div class="oip-sensor"><span class="oip-lamp {'detected' if sensor_entrada else ''}"></span>SENSOR DE ENTRADA · {'CAIXA DETECTADA' if sensor_entrada else 'LIVRE'}</div>
        <div class="oip-sensor {'locked' if trava else ''}">INTERTRAVAMENTO · {'ATIVO' if trava else 'LIBERADO'}</div>
      </div>
      <div class="oip-belts">{''.join(cartoes_esteiras)}</div>
      <div class="oip-note">Os estados, velocidades, etapas e animações são alimentados pelas variáveis do PLC. O supervisório não comanda os motores nem os movimentos individuais dos robôs.</div>
    </section>
    """


def _escrever_bool_oip(nome, valor, log, descricao):
    if nome not in ("Start", "Reset"):
        st.error("O supervisório só está autorizado a escrever Start e Reset nesta etapa.")
        return False

    try:
        sucesso = obter_conexao_opc().escrita_bool(TAGS_OIP[nome]["node"], bool(valor))
        if not sucesso:
            st.error(f"O CLP não confirmou a escrita da variável {nome}.")
            return False

        if hasattr(log, "registrar_evento_processo"):
            log.registrar_evento_processo("Sistema", descricao, nivel="INFO")
        st.success(descricao)
        return True
    except Exception as erro:
        mensagem = f"Falha ao escrever {nome} no PLC via OPC UA: {erro}"
        log.registrar("ERROR", mensagem)
        st.error(mensagem)
        return False


@st.fragment(run_every=2)
def monitorar_processo_opc(log):
    """Lê o processo OIP, grava o histórico e apresenta estados em tempo real."""
    try:
        leitura_atual = ler_tags_oip()
        leitura_anterior = st.session_state.get("oip_ultima_leitura")

        registrar_dados_oip(leitura_atual, leitura_anterior, log)
        st.session_state.oip_ultima_leitura = leitura_atual
        st.session_state.oip_ultimo_erro = None

        esteiras_rodando = sum(
            1 for indice in range(1, 6)
            if leitura_atual[f"Esteira{indice}Rodando"]
        )
        # Um robô só conta como executando quando está habilitado pelo PLC
        # e recebeu o sinal de execução. Isso evita contar um Execute antigo
        # quando o processo já foi desabilitado.
        robos_executando = sum((
            leitura_atual["Start"] and leitura_atual["HabilitarRobo"] and leitura_atual["ExecutarRobo"],
            leitura_atual["Start"] and leitura_atual["HabilitarRobo2"] and leitura_atual["ExecutarRobo2"],
        ))
        sensores_acionados = sum((
            leitura_atual["Sensor1"],
            leitura_atual["Sensor2"],
            leitura_atual["SensorEntrada"],
        ))

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Processo", "HABILITADO" if leitura_atual["Start"] else "PARADO")
        col2.metric("Esteiras em movimento", f"{esteiras_rodando}/5")
        col3.metric("Sensores acionados", f"{sensores_acionados}/3")
        col4.metric("Robôs executando", f"{robos_executando}/2")

        st.markdown("#### Comandos gerais do processo")
        cmd1, cmd2, cmd3 = st.columns(3)
        with cmd1:
            if st.button(
                "▶ Habilitar processo",
                type="primary",
                use_container_width=True,
                disabled=leitura_atual["Start"],
                key="oip_btn_start",
            ):
                if _escrever_bool_oip(
                    "Start", True, log,
                    "Comando START enviado: célula industrial habilitada pelo supervisório",
                ):
                    st.rerun()
        with cmd2:
            if st.button(
                "■ Desabilitar processo",
                use_container_width=True,
                disabled=not leitura_atual["Start"],
                key="oip_btn_stop",
            ):
                if _escrever_bool_oip(
                    "Start", False, log,
                    "Comando START desligado: célula industrial desabilitada pelo supervisório",
                ):
                    st.rerun()
        with cmd3:
            reset_seguro = (
                not leitura_atual["Start"]
                and not leitura_atual["Sensor1"]
                and not leitura_atual["Sensor2"]
                and not leitura_atual["SensorEntrada"]
                and not leitura_atual["ExecutarRobo"]
                and not leitura_atual["ExecutarRobo2"]
                and all(not leitura_atual[f"MotorEsteira{i}"] for i in range(1, 6))
                and all(not leitura_atual[f"Esteira{i}Rodando"] for i in range(1, 6))
            )
            if st.button(
                "↻ Pulso de RESET",
                use_container_width=True,
                disabled=not reset_seguro,
                help="Disponível com Start desligado, sensores livres, esteiras paradas e robôs sem movimento.",
                key="oip_btn_reset",
            ):
                if _escrever_bool_oip("Reset", True, log, "Pulso de RESET enviado ao PLC"):
                    try:
                        time.sleep(0.25)
                        if not obter_conexao_opc().escrita_bool(NODE_RESET, False):
                            st.error("O RESET foi acionado, mas não foi possível confirmar sua liberação.")
                        else:
                            st.success("Sinal de RESET liberado.")
                    except Exception as erro:
                        log.registrar("ERROR", f"Falha ao liberar RESET no PLC: {erro}")
                        st.error(f"Falha ao liberar RESET: {erro}")
                    st.rerun()

        st.caption(
            "START habilita a lógica geral dos dois robôs e das esteiras, conforme o PLC. "
            "A desabilitação comum não substitui um botão de emergência físico."
        )

        st.markdown("#### Representação visual da célula")
        st.html(renderizar_planta_oip(leitura_atual))

        st.markdown("#### Diagnóstico das cinco esteiras")
        linhas_esteiras = []
        for indice in range(1, 6):
            velocidade = leitura_atual[f"VelocidadeEsteira{indice}"]
            sentido = "Reverso" if velocidade < 0 else "Direto" if velocidade > 0 else "Parado"
            linhas_esteiras.append({
                "Equipamento": f"Esteira {indice:02d}",
                "Motor": "Ligado" if leitura_atual[f"MotorEsteira{indice}"] else "Desligado",
                "Feedback": "Rodando" if leitura_atual[f"Esteira{indice}Rodando"] else "Parada",
                "Referência (m/s)": f"{velocidade:+.2f}",
                "Sentido": sentido,
            })
        st.dataframe(pd.DataFrame(linhas_esteiras), use_container_width=True, hide_index=True)

        st.markdown("#### Sequência dos robôs")
        robo1, robo2 = st.columns(2)
        with robo1:
            etapa1 = leitura_atual["Etapa"]
            st.markdown("**Robô 01**")
            st.write(f"Habilitado: {'Sim' if leitura_atual['HabilitarRobo'] else 'Não'}")
            st.write(f"Executando: {'Sim' if leitura_atual['ExecutarRobo'] else 'Não'}")
            st.write(f"Vácuo: {'Ligado' if leitura_atual['VacuoRobo'] else 'Desligado'}")
            st.write(f"Movimento concluído: {'Sim' if leitura_atual['RoboConcluido'] else 'Não'}")
            st.caption(f"Etapa {etapa1}: {ETAPAS_ROBO_1.get(etapa1, 'Etapa não mapeada')} · Comando {leitura_atual['ComandoRobo']}")
        with robo2:
            etapa2 = leitura_atual["Etapa2"]
            st.markdown("**Robô 02**")
            st.write(f"Habilitado: {'Sim' if leitura_atual['HabilitarRobo2'] else 'Não'}")
            st.write(f"Executando: {'Sim' if leitura_atual['ExecutarRobo2'] else 'Não'}")
            st.write(f"Vácuo: {'Ligado' if leitura_atual['VacuoRobo2'] else 'Desligado'}")
            st.write(f"Movimento concluído: {'Sim' if leitura_atual['RoboConcluido2'] else 'Não'}")
            st.caption(f"Etapa {etapa2}: {ETAPAS_ROBO_2.get(etapa2, 'Etapa não mapeada')} · Comando {leitura_atual['ComandoRobo2']}")

        if leitura_atual["TravaSensor2"]:
            st.info("Intertravamento do Sensor 02 ativo: o PLC está mantendo a condição de bloqueio prevista na sequência.")

        # Histórico curto de velocidade na sessão para acompanhar alterações ao vivo.
        historico = st.session_state.get("oip_historico_velocidade", [])
        amostra = {"Horário": leitura_atual["data_hora"].strftime("%H:%M:%S")}
        for indice in range(1, 6):
            amostra[f"Esteira {indice:02d}"] = leitura_atual[f"VelocidadeEsteira{indice}"]
        historico.append(amostra)
        historico = historico[-60:]
        st.session_state.oip_historico_velocidade = historico
        st.markdown("#### Referências de velocidade em tempo real")
        st.line_chart(pd.DataFrame(historico).set_index("Horário"), height=230)

        with st.expander("Diagnóstico das 34 variáveis OPC UA"):
            diagnostico = pd.DataFrame([
                {
                    "Variável": nome,
                    "Tipo": item["tipo"],
                    "Valor atual": leitura_atual[nome],
                    "NodeId": item["node"],
                }
                for nome, item in TAGS_OIP.items()
            ])
            st.dataframe(diagnostico, use_container_width=True, hide_index=True)

        st.caption("Leitura automática a cada 2 segundos. Histórico operacional salvo no MySQL em cada mudança e, no máximo, a cada 10 segundos.")

    except Exception as erro:
        mensagem = str(erro)
        if st.session_state.get("oip_ultimo_erro") != mensagem:
            log.registrar("ERROR", f"Falha de comunicação com o novo OIP via OPC UA: {mensagem}")
            st.session_state.oip_ultimo_erro = mensagem
        st.error("Não foi possível ler todas as variáveis do novo processo pelo OPC UA.")
        st.caption(f"Detalhe técnico: {mensagem}")
        st.info(
            "Confirme se o Open Industry Project está em execução, se o PLC está em Play "
            "e se o endpoint OPC_UA_URL aponta para o computador Windows acessível pelo Mac."
        )


def tela_processo(log):
    aplicar_estilo()
    cabecalho(
        "Supervisão do Processo Industrial",
        "Célula automatizada com cinco esteiras, dois robôs e três sensores de presença.",
        "PROCESSO",
    )
    monitorar_processo_opc(log)


# =====================================
# TELA DE ACESSO AO BANCO DE DADOS
# =====================================

def tela_banco_dados():
    aplicar_estilo()

    cabecalho(
        "Acesso ao Banco de Dados",
        "Consulta dos registros de eventos armazenados no MySQL.",
        "BANCO DE DADOS",
    )

    st.caption(
        "Esta consulta exibe somente eventos operacionais associados aos equipamentos. "
        "Eventos de login, segurança e atividades administrativas ficam no AWS CloudWatch."
    )

    engine = None

    try:
        engine = criar_engine()

        with engine.connect() as conexao:
            resultado = conexao.execute(
                text(
                    """
                    SELECT MIN(data_hora), MAX(data_hora)
                    FROM eventos
                    WHERE equipamento IS NOT NULL
                      AND equipamento <> 'Sistema'
                    """
                )
            ).one()

            primeira_data, ultima_data = resultado

            if primeira_data is None or ultima_data is None:
                st.info("Ainda não existem eventos registrados no banco de dados.")
                return

            equipamentos = pd.read_sql_query(
                text(
                    """
                    SELECT DISTINCT equipamento
                    FROM eventos
                    WHERE equipamento IS NOT NULL
                      AND equipamento <> 'Sistema'
                    ORDER BY equipamento
                    """
                ),
                con=conexao,
            )["equipamento"].dropna().tolist()

            usuarios = pd.read_sql_query(
                text(
                    """
                    SELECT DISTINCT usuario
                    FROM eventos
                    WHERE usuario IS NOT NULL
                      AND equipamento IS NOT NULL
                      AND equipamento <> 'Sistema'
                    ORDER BY usuario
                    """
                ),
                con=conexao,
            )["usuario"].dropna().tolist()

            st.html('<div class="section-label">FILTROS DE CONSULTA</div>')

            col1, col2 = st.columns(2)

            with col1:
                equipamento = st.selectbox("Equipamento", ["Todos"] + equipamentos)

            with col2:
                usuario = st.selectbox("Usuário", ["Todos"] + usuarios)

            col3, col4 = st.columns(2)

            with col3:
                data_inicial = st.date_input(
                    "Data inicial",
                    value=primeira_data.date(),
                    min_value=primeira_data.date(),
                    max_value=ultima_data.date(),
                )

            with col4:
                data_final = st.date_input(
                    "Data final",
                    value=ultima_data.date(),
                    min_value=primeira_data.date(),
                    max_value=ultima_data.date(),
                )

            evento = st.text_input(
                "Pesquisar evento",
                placeholder="Digite uma palavra ou trecho do evento",
            )

            st.divider()

            if data_inicial > data_final:
                st.warning("A data inicial não pode ser posterior à data final.")
                return

            sql = """
                SELECT
                    data_hora AS 'Data e hora',
                    equipamento AS 'Equipamento',
                    evento AS 'Evento',
                    usuario AS 'Usuário',
                    nivel AS 'Nível'
                FROM eventos
                WHERE equipamento IS NOT NULL
                  AND equipamento <> 'Sistema'
                  AND data_hora >= :inicio
                  AND data_hora < :fim
            """

            parametros = {
                "inicio": datetime.combine(data_inicial, datetime.min.time()),
                "fim": datetime.combine(
                    data_final + timedelta(days=1),
                    datetime.min.time(),
                ),
            }

            if equipamento != "Todos":
                sql += " AND equipamento = :equipamento"
                parametros["equipamento"] = equipamento

            if usuario != "Todos":
                sql += " AND usuario = :usuario"
                parametros["usuario"] = usuario

            if evento.strip():
                sql += " AND evento LIKE :evento"
                parametros["evento"] = f"%{evento.strip()}%"

            sql += " ORDER BY data_hora DESC"

            dados = pd.read_sql_query(
                text(sql),
                con=conexao,
                params=parametros,
            )

            st.html('<div class="section-label">RESULTADO DA CONSULTA</div>')

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Registros encontrados", len(dados))

            with col2:
                total_equipamentos = dados["Equipamento"].nunique() if not dados.empty else 0
                st.metric("Equipamentos", total_equipamentos)

            with col3:
                total_usuarios = dados["Usuário"].nunique() if not dados.empty else 0
                st.metric("Usuários", total_usuarios)

            if dados.empty:
                st.info("Nenhum registro encontrado com os filtros selecionados.")
            else:
                st.dataframe(
                    dados,
                    use_container_width=True,
                    hide_index=True,
                )

            st.divider()
            with st.expander("Consultar leituras das variáveis do processo (MySQL)", expanded=False):
                leituras_db = pd.read_sql_query(
                    text(
                        """
                        SELECT data_hora AS 'Data e hora',
                               equipamento AS 'Equipamento',
                               sensor AS 'Variável',
                               valor AS 'Valor',
                               unidade AS 'Unidade'
                        FROM leituras_sensores
                        ORDER BY data_hora DESC
                        LIMIT 5000
                        """
                    ),
                    con=conexao,
                )
                st.caption("Últimas 5.000 amostras registradas pelo supervisório.")
                if leituras_db.empty:
                    st.info("Ainda não existem leituras armazenadas em leituras_sensores.")
                else:
                    st.metric("Amostras consultadas", len(leituras_db))
                    st.dataframe(leituras_db, use_container_width=True, hide_index=True)

    except Exception:
        st.error(
            "Não foi possível consultar os registros do MySQL. "
            "Verifique a conexão e a estrutura da tabela eventos."
        )

    finally:
        if engine is not None:
            engine.dispose()


def formatar_tempo(segundos):
    """Formata uma duração em HH:MM:SS."""
    segundos = max(0, int(segundos))
    horas, resto = divmod(segundos, 3600)
    minutos, segundos = divmod(resto, 60)
    return f"{horas:02d}:{minutos:02d}:{segundos:02d}"


def _ultimos_valores_por_tag(dados):
    if dados.empty:
        return {}
    ordenados = dados.sort_values("data_hora")
    ultimos = ordenados.groupby("sensor", as_index=False).tail(1)
    return dict(zip(ultimos["sensor"], ultimos["valor_numerico"]))


def _grafico_tags_oip(dados, nomes, titulo, altura=330):
    """Gera gráficos interativos e legíveis a partir do histórico MySQL."""
    recorte = dados[dados["sensor"].isin(nomes)].copy()
    recorte = recorte.dropna(subset=["data_hora", "valor_numerico"])
    if recorte.empty:
        st.info("Ainda não existem amostras suficientes para este gráfico no período.")
        return

    fig = go.Figure()
    discretas = all(
        TAGS_OIP.get(nome, {}).get("tipo") in ("BOOL", "INT")
        for nome in nomes
    )
    for nome in nomes:
        serie = recorte[recorte["sensor"] == nome].sort_values("data_hora")
        if serie.empty:
            continue
        if nome.startswith("VelocidadeEsteira"):
            rotulo = f"Velocidade da Esteira {nome.removeprefix('VelocidadeEsteira')}"
        elif nome.startswith("MotorEsteira"):
            rotulo = f"Motor da Esteira {nome.removeprefix('MotorEsteira')}"
        elif nome.startswith("Esteira") and nome.endswith("Rodando"):
            indice = nome.removeprefix("Esteira").removesuffix("Rodando")
            rotulo = f"Feedback da Esteira {indice}"
        else:
            rotulos = {
                "Sensor1": "Sensor 01",
                "Sensor2": "Sensor 02",
                "SensorEntrada": "Sensor de Entrada",
                "Etapa": "Etapa do Robô 01",
                "Etapa2": "Etapa do Robô 02",
                "ExecutarRobo": "Execução do Robô 01",
                "ExecutarRobo2": "Execução do Robô 02",
            }
            rotulo = rotulos.get(nome, nome)
        fig.add_trace(go.Scatter(
            x=serie["data_hora"],
            y=serie["valor_numerico"],
            mode="lines+markers" if len(serie) < 80 else "lines",
            name=rotulo,
            line={"shape": "hv" if discretas else "linear", "width": 2.4},
            marker={"size": 5},
            connectgaps=False,
            hovertemplate="%{x|%d/%m/%Y %H:%M:%S}<br>%{y}<extra>%{fullData.name}</extra>",
        ))
    # O título já aparece no cabeçalho da seção do Streamlit. Deixá-lo
    # novamente dentro do Plotly fazia o título disputar espaço com a legenda.
    fig.update_layout(
        template="plotly_dark",
        height=altura,
        margin={"l": 52, "r": 24, "t": 82, "b": 48},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(12,25,40,0.65)",
        hovermode="x unified",
        legend={
            "orientation": "h", "y": 1.12, "x": 0,
            "yanchor": "bottom", "xanchor": "left",
            "font": {"size": 11}, "itemwidth": 90,
        },
        xaxis={"title": "Data e hora", "showgrid": True, "gridcolor": "rgba(130,155,180,.15)"},
        yaxis={"title": "Valor", "showgrid": True, "gridcolor": "rgba(130,155,180,.15)"},
    )
    if discretas:
        valores = pd.to_numeric(recorte["valor_numerico"], errors="coerce").dropna()
        minimo = float(valores.min()) if not valores.empty else 0
        maximo = float(valores.max()) if not valores.empty else 1
        # Para etapas inteiras, evita dezenas de rótulos sobrepostos no eixo Y.
        passo = 1 if maximo - minimo <= 5 else (5 if maximo - minimo <= 30 else 10)
        fig.update_yaxes(dtick=passo, rangemode="tozero")
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})


def _indicadores_esteira(dados, indice, intervalo_maximo_segundos=15):
    nome = f"Esteira{indice}Rodando"
    recorte = dados[dados["sensor"] == nome][["data_hora", "valor_numerico"]].copy()
    recorte = recorte.dropna().sort_values("data_hora")
    if recorte.empty:
        return 0, 0.0

    recorte["estado"] = (recorte["valor_numerico"] >= 1).astype(int)
    anterior = recorte["estado"].shift(1)
    acionamentos = int(((recorte["estado"] == 1) & (anterior == 0)).sum())
    recorte["proxima_data"] = recorte["data_hora"].shift(-1)
    recorte["intervalo"] = (recorte["proxima_data"] - recorte["data_hora"]).dt.total_seconds()
    valido = (
        (recorte["estado"] == 1)
        & (recorte["intervalo"] > 0)
        & (recorte["intervalo"] <= intervalo_maximo_segundos)
    )
    tempo_segundos = float(recorte.loc[valido, "intervalo"].sum())
    return acionamentos, tempo_segundos


# =====================================
# TELA DE GRÁFICOS E INDICADORES
# =====================================

def tela_graficos():
    aplicar_estilo()
    cabecalho(
        "Gráficos e Indicadores",
        "Histórico das variáveis reais recebidas do novo processo via OPC UA e armazenadas no MySQL.",
        "GRÁFICOS",
    )

    periodo = st.selectbox(
        "Selecione o período dos registros",
        ["Últimas 24 horas", "Últimos 7 dias", "Últimos 30 dias", "Todo o histórico"],
        index=2,
        key="periodo_graficos_oip",
    )
    if periodo == "Últimas 24 horas":
        inicio = datetime.now() - timedelta(hours=24)
    elif periodo == "Últimos 7 dias":
        inicio = datetime.now() - timedelta(days=7)
    elif periodo == "Últimos 30 dias":
        inicio = datetime.now() - timedelta(days=30)
    else:
        inicio = None

    engine = None
    try:
        engine = criar_engine()
        with engine.connect() as conexao:
            if inicio is None:
                filtro = ""
                parametros = {}
            else:
                filtro = "WHERE data_hora >= :inicio"
                parametros = {"inicio": inicio}

            leituras = pd.read_sql_query(
                text(
                    f"""
                    SELECT data_hora, equipamento, sensor, valor, unidade
                    FROM leituras_sensores
                    {filtro}
                    ORDER BY data_hora ASC
                    """
                ),
                con=conexao,
                params=parametros,
            )

            if inicio is None:
                filtro_eventos = ""
            else:
                filtro_eventos = "AND data_hora >= :inicio"
            eventos = pd.read_sql_query(
                text(
                    f"""
                    SELECT data_hora, equipamento, evento, usuario, nivel
                    FROM eventos
                    WHERE equipamento IS NOT NULL
                      AND equipamento <> 'Sistema'
                      {filtro_eventos}
                    ORDER BY data_hora ASC
                    """
                ),
                con=conexao,
                params=parametros,
            )

        if leituras.empty:
            st.info("Ainda não existem leituras do novo OIP no período. Abra a tela Processo e mantenha o monitoramento ativo para alimentar o histórico.")
            return

        leituras["data_hora"] = pd.to_datetime(leituras["data_hora"], errors="coerce")
        leituras["valor_numerico"] = pd.to_numeric(leituras["valor"], errors="coerce")
        leituras["sensor"] = leituras["sensor"].fillna("").astype(str).str.strip()
        leituras = leituras.dropna(subset=["data_hora", "valor_numerico"])
        ultimos = _ultimos_valores_por_tag(leituras)

        # O resumo da tela de Gráficos é histórico: cada tag usa sua última
        # amostra gravada no MySQL. A execução dos robôs exige habilitação e
        # comando de execução simultâneos, tal como no supervisório ao vivo.
        esteiras_rodando = sum(int(ultimos.get(f"Esteira{i}Rodando", 0) >= 1) for i in range(1, 6))
        motores_ligados = sum(int(ultimos.get(f"MotorEsteira{i}", 0) >= 1) for i in range(1, 6))
        sensores_acionados = sum(int(ultimos.get(nome, 0) >= 1) for nome in ("Sensor1", "Sensor2", "SensorEntrada"))
        processo_ativo = bool(ultimos.get("Start", 0) >= 1)
        robos_executando = sum((
            int(processo_ativo and ultimos.get("HabilitarRobo", 0) >= 1 and ultimos.get("ExecutarRobo", 0) >= 1),
            int(processo_ativo and ultimos.get("HabilitarRobo2", 0) >= 1 and ultimos.get("ExecutarRobo2", 0) >= 1),
        ))
        ultima_amostra = leituras["data_hora"].max()

        st.html('<div class="section-label">RESUMO DA ÚLTIMA AMOSTRA</div>')
        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Processo", "HABILITADO" if processo_ativo else "PARADO")
        c2.metric("Esteiras rodando", f"{esteiras_rodando}/5")
        c3.metric("Motores ligados", f"{motores_ligados}/5")
        c4.metric("Sensores acionados", f"{sensores_acionados}/3")
        c5.metric("Robôs executando", f"{robos_executando}/2")

        st.caption(
            f"{len(leituras):,} leituras numéricas consultadas no MySQL para o período selecionado. "
            f"Última amostra registrada: {ultima_amostra.strftime('%d/%m/%Y %H:%M:%S')}. "
            "Este resumo representa o último estado salvo no banco, não uma leitura ao vivo."
        )

        st.divider()
        st.subheader("Referências de velocidade das cinco esteiras")
        _grafico_tags_oip(
            leituras,
            [f"VelocidadeEsteira{i}" for i in range(1, 6)],
            "Velocidade das esteiras",
        )
        st.caption("Os valores negativos representam o sentido reverso, conforme definido no programa Structured Text.")

        st.divider()
        st.subheader("Comando dos motores e feedback das esteiras")
        nomes_estado = [
            nome
            for i in range(1, 6)
            for nome in (f"MotorEsteira{i}", f"Esteira{i}Rodando")
        ]
        _grafico_tags_oip(leituras, nomes_estado, "Estados das esteiras")
        st.caption("MotorEsteiraN representa o comando do motor; EsteiraNRodando representa o feedback de funcionamento.")

        st.divider()
        st.subheader("Sensores de presença")
        _grafico_tags_oip(leituras, ["Sensor1", "Sensor2", "SensorEntrada"], "Sensores de presença")
        st.caption("0 = livre | 1 = caixa detectada. Cada sensor possui uma série identificada na legenda.")

        st.divider()
        st.subheader("Etapas e execução dos robôs")
        _grafico_tags_oip(leituras, ["Etapa", "Etapa2"], "Etapas dos robôs")
        _grafico_tags_oip(leituras, ["ExecutarRobo", "ExecutarRobo2"], "Estado de execução dos robôs", altura=220)

        st.divider()
        st.subheader("Tempo ligado observado e acionamentos por esteira")
        indicadores = []
        for indice in range(1, 6):
            acionamentos, tempo = _indicadores_esteira(leituras, indice)
            indicadores.append({
                "Esteira": f"Esteira {indice:02d}",
                "Acionamentos observados": acionamentos,
                "Tempo ligado observado": formatar_tempo(tempo),
            })
        st.dataframe(pd.DataFrame(indicadores), use_container_width=True, hide_index=True)
        st.caption("O tempo ligado é estimado somente entre amostras consecutivas separadas por até 15 segundos; lacunas maiores são desconsideradas.")

        if not eventos.empty:
            eventos["data_hora"] = pd.to_datetime(eventos["data_hora"], errors="coerce")
            eventos_validos = eventos.dropna(subset=["data_hora"]).copy()
            st.divider()
            st.subheader("Eventos operacionais por dia")
            if not eventos_validos.empty:
                eventos_validos["dia"] = eventos_validos["data_hora"].dt.date
                por_dia = eventos_validos.groupby("dia").size().reset_index(name="Eventos")
                fig_eventos = go.Figure(go.Bar(
                    x=por_dia["dia"].astype(str),
                    y=por_dia["Eventos"],
                    marker={"opacity": 0.88},
                    hovertemplate="%{x}<br>%{y:,} eventos<extra></extra>",
                ))
                fig_eventos.update_layout(
                    template="plotly_dark",
                    height=320,
                    margin={"l": 55, "r": 24, "t": 28, "b": 55},
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(12,25,40,0.65)",
                    xaxis_title="Dia",
                    yaxis_title="Quantidade de eventos",
                    xaxis={"type": "category", "tickangle": -30, "showgrid": False},
                    yaxis={"showgrid": True, "gridcolor": "rgba(130,155,180,.15)", "rangemode": "tozero"},
                    showlegend=False,
                )
                st.plotly_chart(fig_eventos, use_container_width=True, config={"displaylogo": False})
                maior_dia = por_dia.loc[por_dia["Eventos"].idxmax()]
                st.caption(
                    f"Pico: {int(maior_dia['Eventos']):,} eventos em {maior_dia['dia']:%d/%m/%Y}. "
                    "A escala representa a quantidade real registrada no MySQL."
                )


        with st.expander("Consultar amostras brutas do MySQL"):
            st.dataframe(
                leituras.sort_values("data_hora", ascending=False).head(2000).rename(
                    columns={
                        "data_hora": "Data e hora",
                        "equipamento": "Equipamento",
                        "sensor": "Variável",
                        "valor": "Valor",
                        "unidade": "Unidade",
                    }
                ),
                use_container_width=True,
                hide_index=True,
            )

    except Exception as erro:
        st.error("Não foi possível carregar os gráficos do novo processo.")
        st.caption(f"Detalhe técnico: {erro}")
    finally:
        if engine is not None:
            engine.dispose()


# =====================================
# MONITORAMENTO DE SEGURANÇA
# =====================================

def ler_logs_cloudwatch(log, minutos=60, limite_paginas=10):
    """Consulta os eventos do grupo CloudWatch configurado no GerenciadorLog."""
    cliente = getattr(log, "cloudwatch", None)
    grupo = getattr(log, "grupo_cloudwatch", None)

    if cliente is None or not grupo:
        raise RuntimeError(
            "Cliente CloudWatch indisponível. Verifique as credenciais e a região AWS."
        )

    inicio_ms = int(
        (datetime.now().timestamp() - int(minutos) * 60) * 1000
    )

    eventos_brutos = []
    proximo_token = None

    for _ in range(limite_paginas):
        argumentos = {
            "logGroupName": grupo,
            "startTime": inicio_ms,
            "limit": 100,
        }

        if proximo_token:
            argumentos["nextToken"] = proximo_token

        resposta = cliente.filter_log_events(**argumentos)
        eventos_brutos.extend(resposta.get("events", []))

        novo_token = resposta.get("nextToken")

        if not novo_token or novo_token == proximo_token:
            break

        proximo_token = novo_token

    registros = []

    for evento in eventos_brutos:
        mensagem_original = str(evento.get("message", ""))
        timestamp = evento.get("timestamp")

        data_evento = (
            datetime.fromtimestamp(timestamp / 1000)
            if timestamp is not None
            else datetime.now()
        )

        try:
            conteudo = json.loads(mensagem_original)
        except (json.JSONDecodeError, TypeError):
            conteudo = None

        if isinstance(conteudo, dict):
            mensagem = str(conteudo.get("mensagem", mensagem_original))
            nivel = str(conteudo.get("nivel", "INFO")).upper()
            usuario = conteudo.get("usuario") or "Não identificado"
            equipamento = conteudo.get("equipamento") or "Sistema"
        else:
            mensagem = mensagem_original
            nivel = "INFO"
            usuario = "Não identificado"
            equipamento = "Sistema"

            texto_upper = mensagem.upper()

            for nivel_possivel in ("CRITICAL", "ERROR", "WARNING", "INFO"):
                if nivel_possivel in texto_upper:
                    nivel = nivel_possivel
                    break

        registros.append(
            {
                "data": data_evento,
                "nivel": nivel,
                "usuario": usuario,
                "equipamento": equipamento,
                "mensagem": mensagem,
                "origem": "AWS CloudWatch",
            }
        )

    colunas = [
        "data",
        "nivel",
        "usuario",
        "equipamento",
        "mensagem",
        "origem",
    ]

    if not registros:
        return pd.DataFrame(columns=colunas)

    dados = pd.DataFrame(registros, columns=colunas)
    dados["data"] = pd.to_datetime(dados["data"], errors="coerce")

    return dados.dropna(subset=["data"]).sort_values(
        "data",
        ascending=False,
    )


@st.fragment(run_every=10)
def tela_monitoramento(log):
    aplicar_estilo()

    if st.session_state.perfil not in ("admin", "engenheiro"):
        st.error("Acesso não autorizado.")

        log.registrar(
            "WARNING",
            (
                "Tentativa de acesso não autorizado ao Monitoramento - "
                f"usuário: {st.session_state.usuario}"
            ),
        )
        return

    cabecalho(
        "Monitoramento de Segurança",
        "Análise de eventos, registros e atividades do sistema, incluindo logs da AWS CloudWatch.",
        "SEGURANÇA",
    )

    st.html('<div class="section-label">FONTE DOS REGISTROS</div>')
    st.info("Os registros de acesso e segurança são consultados diretamente no AWS CloudWatch.")

    minutos = st.selectbox(
        "Período de consulta",
        [
            "Últimos 15 minutos",
            "Última 1 hora",
            "Últimas 6 horas",
            "Últimas 24 horas",
            "Últimos 7 dias",
        ],
        index=1,
        key="periodo_logs_seguranca",
    )

    mapa_minutos = {
        "Últimos 15 minutos": 15,
        "Última 1 hora": 60,
        "Últimas 6 horas": 360,
        "Últimas 24 horas": 1440,
        "Últimos 7 dias": 10080,
    }

    janela_minutos = mapa_minutos[minutos]

    st.caption("Monitoramento atualizado automaticamente a cada 10 segundos.")

    try:
        with st.spinner("Consultando eventos no AWS CloudWatch..."):
            logs = ler_logs_cloudwatch(log, janela_minutos)

        st.success(
            f"Consulta realizada no grupo {log.grupo_cloudwatch} — "
            f"região {log.regiao_cloudwatch}."
        )

    except Exception as erro:
        st.error(
            "Não foi possível consultar o AWS CloudWatch. "
            "Verifique se a sessão do AWS Academy/VocLabs está ativa "
            "e se as permissões de leitura de logs estão disponíveis."
        )
        st.caption(f"Detalhe técnico: {erro}")
        return

    if logs.empty:
        st.info("Nenhum evento encontrado na fonte e no período selecionados.")
        return

    total_logs = len(logs)
    total_info = int((logs["nivel"] == "INFO").sum())
    total_warn = int((logs["nivel"] == "WARNING").sum())
    total_erro = int((logs["nivel"] == "ERROR").sum())
    total_crit = int((logs["nivel"] == "CRITICAL").sum())

    st.divider()
    st.html('<div class="section-label">RESUMO DOS EVENTOS</div>')

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric("Total", total_logs)

    with col2:
        st.metric("INFO", total_info)

    with col3:
        st.metric("WARNING", total_warn)

    with col4:
        st.metric("ERROR", total_erro)

    with col5:
        st.metric("CRITICAL", total_crit)

    st.divider()
    st.subheader("Análise de Segurança")

    invalidas = logs["mensagem"].astype(str).str.contains(
        "Tentativa de login inválida",
        na=False,
        case=False,
        regex=False,
    )

    tentativas_invalidas = int(invalidas.sum())

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Tentativas inválidas no período", tentativas_invalidas)

    with col2:
        if tentativas_invalidas >= 3:
            st.error("🚨 Possível ataque de força bruta!")
        else:
            st.success("Nenhum alerta de força bruta detectado no período.")

    st.divider()
    st.subheader("Distribuição dos Eventos")

    distribuicao = logs["nivel"].value_counts().reindex(
        ["INFO", "WARNING", "ERROR", "CRITICAL"],
        fill_value=0,
    )

    st.bar_chart(distribuicao)

    st.divider()
    st.subheader("Histórico de Eventos")

    col1, col2 = st.columns(2)

    with col1:
        filtro_nivel = st.selectbox(
            "Filtrar por nível",
            ["Todos", "INFO", "WARNING", "ERROR", "CRITICAL"],
            key="filtro_nivel_logs",
        )

    with col2:
        usuarios_disponiveis = sorted(
            str(item) for item in logs["usuario"].dropna().unique()
        )

        filtro_usuario = st.selectbox(
            "Filtrar por usuário",
            ["Todos"] + usuarios_disponiveis,
            key="filtro_usuario_logs",
        )

    exibicao = logs.copy()

    if filtro_nivel != "Todos":
        exibicao = exibicao[exibicao["nivel"] == filtro_nivel]

    if filtro_usuario != "Todos":
        exibicao = exibicao[
            exibicao["usuario"].astype(str) == filtro_usuario
        ]

    exibicao = exibicao.sort_values("data", ascending=False)

    st.dataframe(
        exibicao[
            ["data", "nivel", "usuario", "equipamento", "mensagem", "origem"]
        ].rename(
            columns={
                "data": "Data e hora",
                "nivel": "Nível",
                "usuario": "Usuário",
                "equipamento": "Equipamento",
                "mensagem": "Evento",
                "origem": "Origem",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )


# =====================================
# TELA DE CADASTRO DE USUÁRIOS
# =====================================

def tela_cadastro_usuarios(log):
    import bcrypt

    aplicar_estilo()

    # Somente administradores podem gerenciar contas.
    if st.session_state.perfil != "admin":
        st.error("Acesso não autorizado. Somente administradores podem gerenciar usuários.")

        log.registrar(
            "WARNING",
            (
                "Tentativa de acesso não autorizado ao Cadastro de Usuários - "
                f"usuário: {st.session_state.usuario}"
            ),
        )
        return

    cabecalho(
        "Cadastro de Usuários",
        "Gerenciamento de contas, perfis e permissões de acesso.",
        "USUÁRIOS",
    )

    perfis = ["admin", "operador", "engenheiro"]

    # Consulta a lista atual de usuários.
    conexao = None
    cursor = None

    try:
        conexao = conectar_banco()
        cursor = conexao.cursor()

        cursor.execute(
            """
            SELECT id, usuario, perfil, status
            FROM usuarios
            ORDER BY usuario
            """
        )

        registros = cursor.fetchall()

        usuarios = pd.DataFrame(
            registros,
            columns=["ID", "Usuário", "Perfil", "Status"],
        )

    except Exception:
        st.error("Não foi possível consultar os usuários no MySQL.")
        return

    finally:
        if cursor is not None:
            cursor.close()

        if conexao is not None:
            conexao.close()

    # Resumo das contas.
    total = len(usuarios)
    ativos = int((usuarios["Status"] == 1).sum()) if not usuarios.empty else 0
    inativos = int((usuarios["Status"] == 0).sum()) if not usuarios.empty else 0

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total de usuários", total)

    with col2:
        st.metric("Contas ativas", ativos)

    with col3:
        st.metric("Contas inativas", inativos)

    st.divider()

    # Cadastro de nova conta.
    st.subheader("Cadastrar novo usuário")

    with st.container(border=True):
        with st.form("form_novo_usuario", clear_on_submit=True):
            novo_usuario = st.text_input(
                "Nome de usuário",
                placeholder="Digite o nome de usuário",
            )

            nova_senha = st.text_input(
                "Senha",
                type="password",
                placeholder="Digite a senha",
            )

            novo_perfil = st.selectbox(
                "Perfil de acesso",
                perfis,
                format_func=lambda perfil: perfil.capitalize(),
            )

            cadastrar = st.form_submit_button(
                "Cadastrar usuário",
                use_container_width=True,
                type="primary",
            )

        if cadastrar:
            if not novo_usuario.strip() or not nova_senha:
                st.error("Preencha o nome de usuário e a senha.")

            else:
                conexao = None
                cursor = None

                try:
                    senha_hash = bcrypt.hashpw(
                        nova_senha.encode("utf-8"),
                        bcrypt.gensalt(),
                    ).decode("utf-8")

                    conexao = conectar_banco()
                    cursor = conexao.cursor()

                    cursor.execute(
                        """
                        INSERT INTO usuarios (usuario, senha_hash, perfil, status)
                        VALUES (%s, %s, %s, 1)
                        """,
                        (novo_usuario.strip(), senha_hash, novo_perfil),
                    )

                    conexao.commit()

                    log.registrar(
                        "INFO",
                        (
                            f"Novo usuário cadastrado: {novo_usuario.strip()} "
                            f"- perfil: {novo_perfil}"
                        ),
                    )

                    st.success("Usuário cadastrado com sucesso!")
                    st.rerun()

                except Exception:

                    st.error(
                        "Não foi possível cadastrar. Verifique se o nome "
                        "de usuário já existe."
                    )

                finally:
                    if cursor is not None:
                        cursor.close()

                    if conexao is not None:
                        conexao.close()

    st.divider()
    st.subheader("Usuários cadastrados")

    tabela = usuarios.copy()
    tabela["Status"] = tabela["Status"].map({1: "Ativo", 0: "Inativo"})

    st.dataframe(
        tabela,
        use_container_width=True,
        hide_index=True,
    )

    if usuarios.empty:
        st.info("Não existem usuários cadastrados para editar.")
        return

    st.divider()
    st.subheader("Editar usuário")

    usuario_selecionado = st.selectbox(
        "Selecione o usuário",
        usuarios["Usuário"].tolist(),
        key="usuario_selecionado_edicao",
    )

    registro = usuarios[
        usuarios["Usuário"] == usuario_selecionado
    ].iloc[0]

    usuario_id = int(registro["ID"])
    perfil_atual = str(registro["Perfil"])
    status_atual = int(registro["Status"])

    with st.container(border=True):
        with st.form("form_editar_usuario"):
            usuario_editado = st.text_input(
                "Nome de usuário",
                value=usuario_selecionado,
            )

            perfil_editado = st.selectbox(
                "Perfil",
                perfis,
                index=perfis.index(perfil_atual) if perfil_atual in perfis else 0,
            )

            senha_editada = st.text_input(
                "Nova senha (opcional)",
                type="password",
                placeholder="Deixe vazio para manter a senha atual",
            )

            salvar_edicao = st.form_submit_button(
                "Salvar alterações",
                use_container_width=True,
                type="primary",
            )

        if salvar_edicao:
            usuario_editado = usuario_editado.strip()

            if not usuario_editado:
                st.error("O nome de usuário não pode ficar vazio.")

            elif (
                usuario_selecionado == st.session_state.usuario
                and perfil_editado != "admin"
            ):
                st.error(
                    "Não é permitido remover o perfil de administrador da própria conta."
                )

            else:
                conexao = None
                cursor = None

                try:
                    conexao = conectar_banco()
                    cursor = conexao.cursor()

                    cursor.execute(
                        """
                        SELECT COUNT(*)
                        FROM usuarios
                        WHERE perfil = 'admin' AND status = 1
                        """
                    )

                    total_admins = int(cursor.fetchone()[0])

                    if (
                        status_atual == 1
                        and perfil_atual == "admin"
                        and perfil_editado != "admin"
                        and total_admins <= 1
                    ):
                        st.error(
                            "O sistema precisa manter pelo menos um administrador ativo."
                        )

                    else:
                        cursor.execute(
                            """
                            UPDATE usuarios
                            SET usuario = %s, perfil = %s
                            WHERE id = %s
                            """,
                            (usuario_editado, perfil_editado, usuario_id),
                        )

                        if senha_editada:
                            senha_hash = bcrypt.hashpw(
                                senha_editada.encode("utf-8"),
                                bcrypt.gensalt(),
                            ).decode("utf-8")

                            cursor.execute(
                                "UPDATE usuarios SET senha_hash = %s WHERE id = %s",
                                (senha_hash, usuario_id),
                            )

                        conexao.commit()

                        if usuario_selecionado == st.session_state.usuario:
                            st.session_state.usuario = usuario_editado
                            st.session_state.perfil = perfil_editado

                        log.registrar(
                            "INFO",
                            (
                                f"Cadastro atualizado: {usuario_selecionado} "
                                f"para {usuario_editado} - perfil: {perfil_editado}"
                            ),
                        )

                        st.success("Cadastro atualizado com sucesso!")
                        st.rerun()

                except Exception:

                    st.error(
                        "Não foi possível atualizar. Verifique se o nome "
                        "de usuário já existe."
                    )

                finally:
                    if cursor is not None:
                        cursor.close()

                    if conexao is not None:
                        conexao.close()

    st.divider()
    st.subheader("Status da conta")

    if status_atual == 1:
        st.success("Esta conta está ativa.")

        if st.button("Desativar usuário", use_container_width=True):
            if usuario_selecionado == st.session_state.usuario:
                st.error(
                    "Você não pode desativar a própria conta enquanto estiver conectado."
                )

            else:
                conexao = None
                cursor = None

                try:
                    conexao = conectar_banco()
                    cursor = conexao.cursor()

                    if perfil_atual == "admin":
                        cursor.execute(
                            """
                            SELECT COUNT(*)
                            FROM usuarios
                            WHERE perfil = 'admin' AND status = 1
                            """
                        )

                        total_admins = int(cursor.fetchone()[0])
                    else:
                        total_admins = 2

                    if perfil_atual == "admin" and total_admins <= 1:
                        st.error(
                            "Não é possível desativar o último administrador ativo."
                        )

                    else:
                        cursor.execute(
                            "UPDATE usuarios SET status = 0 WHERE id = %s",
                            (usuario_id,),
                        )

                        conexao.commit()

                        log.registrar(
                            "WARNING",
                            f"Usuário desativado: {usuario_selecionado}",
                        )

                        st.success("Usuário desativado com sucesso!")
                        st.rerun()

                except Exception:
                    st.error("Não foi possível desativar o usuário.")

                finally:
                    if cursor is not None:
                        cursor.close()

                    if conexao is not None:
                        conexao.close()

    else:
        st.warning("Esta conta está inativa.")

        if st.button(
            "Ativar usuário",
            use_container_width=True,
            type="primary",
        ):
            conexao = None
            cursor = None

            try:
                conexao = conectar_banco()
                cursor = conexao.cursor()

                cursor.execute(
                    "UPDATE usuarios SET status = 1 WHERE id = %s",
                    (usuario_id,),
                )

                conexao.commit()

                log.registrar(
                    "INFO",
                    f"Usuário ativado: {usuario_selecionado}",
                )

                st.success("Usuário ativado com sucesso!")
                st.rerun()

            except Exception:
                st.error("Não foi possível ativar o usuário.")

            finally:
                if cursor is not None:
                    cursor.close()

                if conexao is not None:
                    conexao.close()
