import streamlit as st
import pandas as pd

from utils.load import load_all
from utils.joins import (
    get_case_related_data,
    build_timeline,
    get_valid_cases
)
from utils.view import (
    show_case_info,
    show_metrics,
    show_emails,
    show_tasks,
    show_incident,
    show_timeline
)

st.set_page_config(layout="wide")
st.title("📂 Visor Integral de Casos")

# ------------------------
# SIDEBAR
# ------------------------

st.sidebar.header("Subir archivos")

case_file = st.sidebar.file_uploader("Case", type=["csv"])
email_file = st.sidebar.file_uploader("EmailMessage", type=["csv"])
task_file = st.sidebar.file_uploader("Task", type=["csv"])
incident_file = st.sidebar.file_uploader("Incident", type=["csv"])

load_button = st.sidebar.button("🚀 Cargar datos")

# ------------------------
# SESSION STATE
# ------------------------

if "data_loaded" not in st.session_state:
    st.session_state.data_loaded = False

# ------------------------
# FUNCIONES AUXILIARES
# ------------------------

def normalize_df(df):
    if df is None or df.empty:
        return pd.DataFrame()

    # 🔥 si vino mal el CSV (una sola columna)
    if len(df.columns) == 1:
        st.error("❌ El CSV parece mal separado (problema de separador)")
        st.write(df.head())
        st.stop()

    # normalizar nombres
    df.columns = df.columns.str.lower().str.strip()

    return df


def clean_id(df, col):
    if col in df.columns:
        df[col] = df[col].astype(str).str.strip()
    return df


def ensure_column(df, col, name):
    if col not in df.columns:
        st.error(f"❌ Falta la columna '{col}' en {name}")
        st.write("Columnas encontradas:", df.columns.tolist())
        st.stop()


# ------------------------
# LOAD DATA
# ------------------------

if load_button:

    st.cache_data.clear()

    if case_file is None:
        st.warning("Tenés que subir el archivo de Case")
        st.stop()

    data = load_all(case_file, email_file, task_file, incident_file)

    df_case = normalize_df(data["case"])
    df_email = normalize_df(data["email"])
    df_task = normalize_df(data["task"])
    df_incident = normalize_df(data["incident"])

    # ------------------------
    # VALIDAR COLUMNAS CLAVE
    # ------------------------

    ensure_column(df_case, "id", "Case")

    # opcionales
    if not df_email.empty:
        ensure_column(df_email, "parentid", "EmailMessage")

    if not df_task.empty:
        ensure_column(df_task, "whatid", "Task")

    # ------------------------
    # LIMPIEZA IDS
    # ------------------------

    df_case = clean_id(df_case, "id")
    df_email = clean_id(df_email, "parentid")
    df_task = clean_id(df_task, "whatid")
    df_incident = clean_id(df_incident, "id")

    if "related_incident__c" in df_case.columns:
        df_case = clean_id(df_case, "related_incident__c")

    # ------------------------
    # DEBUG RELACIONES
    # ------------------------

    case_ids = set(df_case["id"])

    email_matches = (
        set(df_email["parentid"]) & case_ids
        if not df_email.empty and "parentid" in df_email.columns
        else set()
    )

    task_matches = (
        set(df_task["whatid"]) & case_ids
        if not df_task.empty and "whatid" in df_task.columns
        else set()
    )

    st.session_state.data = {
        "case": df_case,
        "email": df_email,
        "task": df_task,
        "incident": df_incident,
        "debug": {
            "total_cases": len(case_ids),
            "cases_with_emails": len(email_matches),
            "cases_with_tasks": len(task_matches),
        },
    }

    st.session_state.data_loaded = True
    st.success("Datos cargados correctamente ✅")

# ------------------------
# APP PRINCIPAL
# ------------------------

if st.session_state.data_loaded:

    data = st.session_state.data

    df_case = data["case"]
    df_email = data["email"]
    df_task = data["task"]
    df_incident = data["incident"]
    debug = data["debug"]


    # ------------------------
    # FILTRAR CASOS
    # ------------------------

    valid_cases = get_valid_cases(df_case, df_email, df_task, df_incident)

    if valid_cases.empty:
        st.error("❌ No hay casos con datos relacionados")
        st.stop()

    # normalizar casenumber
    valid_cases["casenumber"] = (
        valid_cases["casenumber"]
        .astype(str)
        .str.strip()
    )

    case_options = valid_cases["casenumber"].unique()

    selected_case_number = st.selectbox("Seleccionar caso", case_options)

    case_row = valid_cases[
        valid_cases["casenumber"] == str(selected_case_number).strip()
    ]

    # 🔥 PROTECCIÓN TOTAL
    if case_row.empty:
        st.error("❌ No se encontró el caso seleccionado")
        st.write("Valor seleccionado:", selected_case_number)
        st.write("Valores disponibles:", case_options[:10])
        st.stop()

    case_id = case_row["id"].iloc[0]

    # ------------------------
    # JOINS
    # ------------------------

    case, emails, tasks, incident = get_case_related_data(
        case_id, df_case, df_email, df_task, df_incident
    )

    st.divider()

    # ------------------------
    # TASKS
    # ------------------------

    if not tasks.empty and "description" in tasks.columns:
        tasks["tipo"] = tasks["description"].apply(
            lambda x: "Email enviado" if str(x).strip() != "" else "Tarea"
        )

    # ------------------------
    # TIMELINE
    # ------------------------

    timeline = build_timeline(emails, tasks)

    
    # ------------------------
    # DEBUG
    # ------------------------

    st.subheader("📊 Calidad de datos y relaciones")

    col1, col2, col3, col4 = st.columns(4)

    total_cases = len(df_case)
    valid_count = len(valid_cases)

    col1.metric("Casos totales", total_cases)
    col2.metric("Casos con datos", valid_count)
    col3.metric("Casos con emails", debug["cases_with_emails"])
    col4.metric("Casos con tasks", debug["cases_with_tasks"])

    st.caption("📌 Casos con datos = casos que tienen emails, tasks o incident asociados")

    st.progress(valid_count / total_cases if total_cases > 0 else 0)

    # ------------------------
    # UI
    # ------------------------

    show_case_info(case)

    show_emails(emails)
 

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        
        show_tasks(tasks)

    with col2:
        show_incident(incident)

    st.divider()

    show_timeline(timeline)