import os
from datetime import date

import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="Employee Management", layout="wide")
st.title("Employee Management")

api_url = st.sidebar.text_input(
    "FastAPI base URL",
    value=os.environ.get("EMPLOYEE_API_URL", "http://localhost:8000"),
).rstrip("/")


def api(method: str, path: str, **kwargs) -> requests.Response:
    try:
        return requests.request(method, f"{api_url}{path}", timeout=10, **kwargs)
    except requests.RequestException:
        st.error(f"Cannot reach the API at {api_url}. Start it with `uvicorn main:app`.")
        st.stop()


def fetch_employees() -> list[dict]:
    response = api("GET", "/employees")
    if not response.ok:
        st.error(f"Failed to load employees: {response.text}")
        return []
    return response.json()


def show_error(response: requests.Response) -> None:
    try:
        detail = response.json().get("detail", response.text)
    except ValueError:
        detail = response.text
    st.error(f"{response.status_code}: {detail}")


def employee_form(key: str, defaults: dict | None = None):
    defaults = defaults or {}
    key = f"{key}_{defaults.get('id', 'new')}"
    hire = defaults.get("hire_date")
    return {
        "name": st.text_input("Name", value=defaults.get("name", ""), key=f"{key}_name"),
        "email": st.text_input("Email", value=defaults.get("email", ""), key=f"{key}_email"),
        "department": st.text_input(
            "Department", value=defaults.get("department", ""), key=f"{key}_dept"
        ),
        "position": st.text_input(
            "Position", value=defaults.get("position", ""), key=f"{key}_pos"
        ),
        "salary": st.number_input(
            "Salary",
            min_value=1.0,
            step=1000.0,
            value=float(defaults.get("salary", 50000.0)),
            key=f"{key}_salary",
        ),
        "hire_date": st.date_input(
            "Hire date",
            value=date.fromisoformat(hire) if hire else None,
            key=f"{key}_hire",
        ),
    }


employees = fetch_employees()

tab_list, tab_add, tab_edit = st.tabs(["Employees", "Add employee", "Update / Delete"])

with tab_list:
    if not employees:
        st.info("No employees yet. Use the 'Add employee' tab to create one.")
    else:
        st.dataframe(pd.DataFrame(employees), use_container_width=True, hide_index=True)
        selected = st.selectbox(
            "View details",
            [e["id"] for e in employees],
            format_func=lambda i: f"#{i}",
        )
        st.json(next(e for e in employees if e["id"] == selected))

with tab_add:
    with st.form("add_employee", clear_on_submit=True):
        data = employee_form("add")
        if st.form_submit_button("Add employee"):
            payload = {
                **data,
                "hire_date": str(data["hire_date"]) if data["hire_date"] else None,
            }
            response = api("POST", "/employees", json=payload)
            if response.status_code == 201:
                st.success(f"Created employee #{response.json()['id']}")
            else:
                show_error(response)

with tab_edit:
    if not employees:
        st.info("No employees to edit.")
    else:
        selected = st.selectbox(
            "Employee",
            [e["id"] for e in employees],
            format_func=lambda i: f"#{i} — {next(e['name'] for e in employees if e['id'] == i)}",
        )
        employee = next(e for e in employees if e["id"] == selected)

        with st.form("update_employee"):
            data = employee_form("edit", defaults=employee)
            if st.form_submit_button("Update employee"):
                payload = {
                    **data,
                    "hire_date": str(data["hire_date"]) if data["hire_date"] else None,
                }
                response = api("PUT", f"/employees/{selected}", json=payload)
                if response.ok:
                    st.toast("Employee updated")
                    st.rerun()
                else:
                    show_error(response)

        if st.button("Delete employee", type="primary"):
            response = api("DELETE", f"/employees/{selected}")
            if response.status_code == 204:
                st.toast("Employee deleted")
                st.rerun()
            else:
                show_error(response)
