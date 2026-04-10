import pandas as pd

def get_case_related_data(case_id, df_case, df_email, df_task, df_incident):
    case = df_case[df_case["id"] == case_id]

    emails = df_email[df_email["parentid"] == case_id] if not df_email.empty else df_email
    tasks = df_task[df_task["whatid"] == case_id] if not df_task.empty else df_task

    incident = None
    if "related_incident__c" in df_case.columns and not df_incident.empty:
        incident_id = case["related_incident__c"].values[0]
        incident = df_incident[df_incident["id"] == incident_id]

    return case, emails, tasks, incident
    return case, emails, tasks, incident

def get_valid_cases(df_case, df_email, df_task, df_incident):
    case_ids = set(df_case["id"])

    email_ids = set(df_email["parentid"]) if not df_email.empty else set()
    task_ids = set(df_task["whatid"]) if not df_task.empty else set()
    incident_ids = set(df_incident["id"]) if not df_incident.empty else set()

    # casos con emails o tasks
    valid_ids = (email_ids | task_ids) & case_ids

    # sumar casos con incidentes
    if "Related_Incident__c" in df_case.columns:
        incident_cases = df_case[
            df_case["Related_Incident__c"].isin(incident_ids)
        ]["id"]
        valid_ids = valid_ids | set(incident_cases)

    return df_case[df_case["id"].isin(valid_ids)]


def get_case_by_number(df_case, case_number):
    case_row = df_case[df_case["CaseNumber"].astype(str) == str(case_number)]
    if case_row.empty:
        return None, None
    case_id = case_row["id"].values[0]
    return case_row, case_id


def get_emails(df_email, case_id):
    if df_email.empty:
        return pd.DataFrame()
    return df_email[df_email["parentid"] == case_id]


def get_tasks(df_task, case_id):
    if df_task.empty:
        return pd.DataFrame()

    tasks = df_task[df_task["whatid"] == case_id].copy()

    if "Description" in tasks.columns:
        tasks["Tipo"] = tasks["Description"].apply(
            lambda x: "Email Enviado" if pd.notnull(x) else "Tarea"
        )

    return tasks


def get_incident(df_incident, incident_id):
    if df_incident.empty or pd.isna(incident_id):
        return pd.DataFrame()
    return df_incident[df_incident["Id"] == incident_id]


def build_timeline(emails, tasks):

    timeline = []

    # ------------------------
    # EMAILS
    # ------------------------

    if not emails.empty:

        e = emails.copy()
        e.columns = e.columns.str.lower()

        fecha_col = "createddate" if "createddate" in e.columns else None

        if fecha_col:
            e["fecha"] = e[fecha_col]
        else:
            e["fecha"] = None

        e["tipo"] = "Email"

        timeline.append(e[["fecha", "tipo"]])

    # ------------------------
    # TASKS
    # ------------------------

    if not tasks.empty:

        t = tasks.copy()
        t.columns = t.columns.str.lower()

        fecha_col = "createddate" if "createddate" in t.columns else None

        if fecha_col:
            t["fecha"] = t[fecha_col]
        else:
            t["fecha"] = None

        t["tipo"] = "Task"

        timeline.append(t[["fecha", "tipo"]])

    # ------------------------
    # CONCAT
    # ------------------------

    if not timeline:
        return pd.DataFrame()

    timeline_df = pd.concat(timeline, ignore_index=True)

    # ordenar si hay fechas
    if "fecha" in timeline_df.columns:
        timeline_df = timeline_df.sort_values(by="fecha", na_position="last")

    return timeline_df