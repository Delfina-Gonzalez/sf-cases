import pandas as pd
import streamlit as st


@st.cache_data

def load_file(file):
    if file is None:
        return pd.DataFrame()

    try:
        df = pd.read_csv(file)

        # Si está vacío o sin columnas
        if df.empty or len(df.columns) == 0:
            return pd.DataFrame()

        return df

    except Exception as e:
        print(f"Error leyendo archivo: {e}")
        return pd.DataFrame()


def load_all(case_file, email_file, task_file, incident_file):
    return {
        "case": load_file(case_file),
        "email": load_file(email_file),
        "task": load_file(task_file),
        "incident": load_file(incident_file),
    }