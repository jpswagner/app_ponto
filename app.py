
# streamlit_app: Calculadora de Ponto
# -*- coding: utf-8 -*-
# Para rodar: streamlit run app_ponto_streamlit.py
import datetime as dt
import re
import streamlit as st

st.set_page_config(page_title="Calculadora de Ponto", page_icon="⏰", layout="centered")

def td(hours=0, minutes=0, seconds=0):
    return dt.timedelta(hours=hours, minutes=minutes, seconds=seconds)

def parse_hhmm(texto: str) -> dt.time:
    """
    Aceita 'HH:MM' ou 'HHhMM' (ex.: '08:30', '8h30').
    Também aceita 'HH' (interpreta como HH:00) e 'HHh'.
    """
    if texto is None:
        raise ValueError("Campo vazio.")
    s = texto.strip().lower()
    if not s:
        raise ValueError("Campo vazio.")
    s = s.replace(" ", "")
    # Normaliza 'h' para ':'
    if "h" in s:
        s = s.replace("h", ":")
        if s.endswith(":"):
            s += "00"
    # Permite somente dígitos e ':'
    if not re.fullmatch(r"\d{1,2}(:\d{2})?", s):
        raise ValueError("Use HH:MM ou HHhMM (ex.: 9:00, 09h30).")
    if ":" not in s:
        s = f"{s}:00"
    hh, mm = s.split(":")
    h, m = int(hh), int(mm)
    if not (0 <= h <= 23 and 0 <= m <= 59):
        raise ValueError("Hora deve estar entre 00:00 e 23:59.")
    return dt.time(h, m)

def format_dt(target: dt.datetime, base: dt.datetime) -> str:
    # Retorna HH:MM com sufixo (+N dias) se houver virada
    diff_days = (target.date() - base.date()).days
    label = target.strftime("%H:%M")
    if diff_days == 1:
        label += " (+1 dia)"
    elif diff_days > 1:
        label += f" (+{diff_days} dias)"
    elif diff_days == -1:
        label += " (-1 dia)"
    elif diff_days < -1:
        label += f" ({diff_days} dias)"
    return label

st.title("⏰ Calculadora de Ponto (Saída e Intervalo)")
st.write("Informe sua **hora de chegada**, a **carga diária** e a **duração do intervalo**. "
         "Eu calculo a hora de **início do intervalo**, **fim do intervalo** e a **hora de saída**. "
         "Os campos de hora aceitam `HH:MM` ou `HHhMM` (ex.: `08:00`, `9h30`).")

with st.sidebar:
    st.header("Configurações")
    st.caption("Personalize a carga de trabalho e o intervalo.")

    colA, colB = st.columns(2)
    horas = colA.number_input("Horas de trabalho", min_value=0, max_value=16, value=8, step=1)
    minutos = colB.number_input("Minutos de trabalho", min_value=0, max_value=55, value=0, step=5)
    carga_trabalho = td(hours=int(horas), minutes=int(minutos))

    tipo_intervalo = st.radio(
        "Intervalo",
        options=["30 min", "1 h", "Personalizar…"],
        index=1,
        help="Escolha 30 minutos, 1 hora ou personalize a duração do intervalo."
    )
    if tipo_intervalo == "30 min":
        intervalo = td(minutes=30)
    elif tipo_intervalo == "1 h":
        intervalo = td(hours=1)
    else:
        colC, colD = st.columns(2)
        ih = colC.number_input("Horas de intervalo", min_value=0, max_value=4, value=1, step=1)
        im = colD.number_input("Minutos de intervalo", min_value=0, max_value=55, value=0, step=5)
        intervalo = td(hours=int(ih), minutes=int(im))

st.subheader("Entradas")
chegada_str = st.text_input("Hora de chegada (HH:MM ou HHhMM)", value="09:00", max_chars=10, placeholder="08:00")
intervalo_inicio_str = st.text_input("Início do intervalo (HH:MM ou HHhMM)", value="12:00", max_chars=10, placeholder="12:00")

erros = []
chegada_time = None
inicio_intervalo_time = None
try:
    chegada_time = parse_hhmm(chegada_str)
except ValueError as e:
    erros.append(f"Chegada: {e}")

try:
    inicio_intervalo_time = parse_hhmm(intervalo_inicio_str)
except ValueError as e:
    erros.append(f"Início do intervalo: {e}")

if erros:
    for msg in erros:
        st.error(msg)
    st.stop()

hoje = dt.date.today()
chegada_dt = dt.datetime.combine(hoje, chegada_time)
inicio_intervalo_dt = dt.datetime.combine(hoje, inicio_intervalo_time)

# Regras: o início do intervalo deve ser >= chegada.
if inicio_intervalo_dt < chegada_dt:
    st.error("O **início do intervalo** não pode ser antes da **chegada**. Ajuste os horários.")
    st.stop()

fim_intervalo_dt = inicio_intervalo_dt + intervalo

# Saída = chegada + carga de trabalho + intervalo (independente do horário escolhido do intervalo)
saida_dt = chegada_dt + carga_trabalho + intervalo

# Validações
if intervalo <= dt.timedelta(0):
    st.error("O intervalo deve ser maior que zero.")
    st.stop()

# Exibição dos resultados
st.subheader("Resultado")
c1, c2, c3 = st.columns(3)
c1.metric("Saída", format_dt(saida_dt, chegada_dt))
c2.metric("Início do intervalo", format_dt(inicio_intervalo_dt, chegada_dt))
c3.metric("Fim do intervalo", format_dt(fim_intervalo_dt, chegada_dt))

tab_saida, tab_intervalo = st.tabs(["🕔 Saída", "🍽️ Intervalo"])
with tab_saida:
    st.markdown(
        f"**Chegada:** {chegada_dt.strftime('%H:%M')}  \n"
        f"**Carga de trabalho:** {int(horas)}h {int(minutos):02d}min  \n"
        f"**Intervalo:** {int(intervalo.total_seconds()//3600)}h {int((intervalo.total_seconds()%3600)//60):02d}min"
    )
    st.info(f"**Hora de saída:** {format_dt(saida_dt, chegada_dt)}")
    st.caption("A saída considera a carga de trabalho *excluindo* o intervalo; por isso, soma-se o intervalo ao total da presença.")

with tab_intervalo:
    st.markdown(
        f"**Início do intervalo:** {format_dt(inicio_intervalo_dt, chegada_dt)}  \n"
        f"**Fim do intervalo:** {format_dt(fim_intervalo_dt, chegada_dt)}"
    )
    st.caption("Os campos de hora aceitam `HH:MM` ou `HHhMM` (ex.: `12:30` ou `12h30`).")