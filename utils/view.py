import streamlit as st
import pandas as pd

def format_fecha(df, col):
    if col in df.columns:
        df[col] = pd.to_datetime(df[col], errors="coerce")
        df[col] = df[col].dt.strftime("%d/%m/%Y %H:%M")
    return df


def show_case_info(case_row):
    st.subheader("🧾 Información del caso")

    if case_row.empty:
        st.warning("No hay información del caso")
        return

    case = case_row.copy()
    case.columns = case.columns.str.lower()

    case = format_fecha(case, "createddate")
    case = format_fecha(case, "lastmodifieddate")
    case = format_fecha(case, "closeddate")

    st.dataframe(case, use_container_width=True)

def show_metrics(emails, tasks):
    col1, col2 = st.columns(2)

    col1.metric("📧 Emails", len(emails))
    col2.metric("📌 Tasks", len(tasks))


def show_emails(emails):
    st.subheader("📧 Emails")
    if emails.empty:
        st.info("No hay emails asociados")
    else:
        emails = emails.copy()
        emails.columns = emails.columns.str.lower()

        # formatear fecha
        emails = format_fecha(emails, "createddate")

        # eliminar columnas de usuario (sin romper)
        cols_remove = ["createdby", "createdby.name","toaddress"]
        emails = emails.drop(columns=[c for c in cols_remove if c in emails.columns])

        st.dataframe(emails, use_container_width=True)


def show_tasks(tasks):
    st.subheader("📌 Tasks / Interacciones")
    if tasks.empty:
        st.info("No hay tasks")
    else:
        st.dataframe(tasks, use_container_width=True)


def show_incident(incident):
    st.subheader("🚨 Incidente asociado")
    if incident.empty:
        st.info("No hay incidente asociado")
    else:
        st.dataframe(incident, use_container_width=True)


def show_timeline(timeline):
    st.subheader("📊 Timeline del caso")

    if timeline.empty:
        st.info("No hay datos para mostrar")
    else:
        st.dataframe(timeline, use_container_width=True)

