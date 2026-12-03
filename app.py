import os
import sqlite3
from contextlib import contextmanager

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
load_dotenv()

try:
    import mysql.connector
    MYSQL_AVAILABLE = True
except ImportError:
    MYSQL_AVAILABLE = False

st.set_page_config(page_title="Student Performance Manager", page_icon="🎓", layout="wide")

SQLITE_DB = os.getenv("SQLITE_DB", "student_performance.db")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "student_performance_db")
TABLES = {"SQLite": "student_records", "MySQL": "mysql_student_records"}
COLUMNS = [
    "student_id", "student_name", "gender", "semester", "subject",
    "subject_type", "attendance", "study_hours", "internal_marks",
    "final_qualification"
]

def mysql_config():
    try:
        s = st.secrets["mysql"]
        return {"host": s["host"], "port": int(s.get("port", 3306)),
                "user": s["user"], "password": s["password"],
                "database": s.get("database", MYSQL_DATABASE)}
    except Exception:
        return {"host": os.getenv("MYSQL_HOST", "localhost"),
                "port": int(os.getenv("MYSQL_PORT", "3306")),
                "user": os.getenv("MYSQL_USER", "root"),
                "password": os.getenv("MYSQL_PASSWORD", ""),
                "database": MYSQL_DATABASE}

@contextmanager
def db_session(db):
    conn = cur = None
    try:
        if db == "SQLite":
            conn = sqlite3.connect(SQLITE_DB)
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()
        else:
            if not MYSQL_AVAILABLE:
                raise RuntimeError("Install mysql-connector-python to use MySQL.")
            cfg = mysql_config()
            if not cfg["password"]:
                raise RuntimeError("MySQL password missing. Configure .env locally or Streamlit Secrets online.")
            conn = mysql.connector.connect(**cfg)
            cur = conn.cursor(dictionary=True)
        yield conn, cur
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()

def table(db):
    return TABLES[db]

def ph(db):
    return "?" if db == "SQLite" else "%s"

def verify_table(db):
    t = table(db)
    with db_session(db) as (conn, cur):
        if db == "SQLite":
            cur.execute("SELECT name FROM sqlite_master WHERE type=? AND name=?", ("table", t))
            if not cur.fetchone():
                raise RuntimeError(f"Existing Lab 9 table '{t}' not found in {SQLITE_DB}.")
            cur.execute(f"PRAGMA table_info({t})")
            actual = [r["name"] for r in cur.fetchall()]
        else:
            cur.execute("SELECT TABLE_NAME FROM information_schema.tables WHERE table_schema=%s AND table_name=%s",
                        (MYSQL_DATABASE, t))
            if not cur.fetchone():
                raise RuntimeError(f"Existing Lab 9 table '{t}' not found in {MYSQL_DATABASE}.")
            cur.execute("SELECT COLUMN_NAME FROM information_schema.columns WHERE table_schema=%s AND table_name=%s",
                        (MYSQL_DATABASE, t))
            actual = [r["COLUMN_NAME"] for r in cur.fetchall()]
    missing = [c for c in COLUMNS if c not in actual]
    if missing:
        raise RuntimeError("Lab 9 table is missing columns: " + ", ".join(missing))

# CREATE
def insert_record(db, record):
    marks = ", ".join([ph(db)] * len(COLUMNS))
    vals = tuple(record[c] for c in COLUMNS)
    with db_session(db) as (conn, cur):
        try:
            cur.execute(f"INSERT INTO {table(db)} ({', '.join(COLUMNS)}) VALUES ({marks})", vals)
            conn.commit()
            return cur.rowcount
        except Exception:
            conn.rollback()
            raise

# READ
def read_all(db):
    with db_session(db) as (conn, cur):
        cur.execute(f"SELECT {', '.join(COLUMNS)} FROM {table(db)} ORDER BY student_id")
        return pd.DataFrame(cur.fetchall(), columns=COLUMNS)

def read_one(db, sid):
    with db_session(db) as (conn, cur):
        cur.execute(f"SELECT {', '.join(COLUMNS)} FROM {table(db)} WHERE student_id={ph(db)}", (sid,))
        row = cur.fetchone()
        return dict(row) if row else None

def search_records(db, search="", attendance_filter="All records",
                   semester_filter="All semesters", subject_filter="All subjects"):
    # User-entered values are always SQL parameters; table/column names are fixed constants.
    p = ph(db)
    id_expression = "CAST(student_id AS TEXT)" if db == "SQLite" else "CAST(student_id AS CHAR)"
    sql = f"SELECT {', '.join(COLUMNS)} FROM {table(db)} WHERE 1=1"
    args = []
    if search.strip():
        like = "%" + search.strip() + "%"
        sql += f" AND ({id_expression} LIKE {p} OR student_name LIKE {p} OR subject LIKE {p})"
        args.extend([like, like, like])
    if attendance_filter == "Below 75%":
        sql += f" AND attendance < {p}"
        args.append(75)
    elif attendance_filter == "75% and above":
        sql += f" AND attendance >= {p}"
        args.append(75)
    elif attendance_filter == "90% and above":
        sql += f" AND attendance >= {p}"
        args.append(90)
    if semester_filter != "All semesters":
        sql += f" AND semester = {p}"
        args.append(int(semester_filter))
    if subject_filter != "All subjects":
        sql += f" AND subject = {p}"
        args.append(subject_filter)
    sql += " ORDER BY student_id"
    with db_session(db) as (conn, cur):
        cur.execute(sql, tuple(args))
        return pd.DataFrame(cur.fetchall(), columns=COLUMNS)

# UPDATE
def update_record(db, sid, record):
    cols = [c for c in COLUMNS if c != "student_id"]
    set_sql = ", ".join(f"{c}={ph(db)}" for c in cols)
    values = tuple(record[c] for c in cols) + (sid,)
    with db_session(db) as (conn, cur):
        try:
            cur.execute(f"UPDATE {table(db)} SET {set_sql} WHERE student_id={ph(db)}", values)
            count = cur.rowcount
            conn.commit()
            return count
        except Exception:
            conn.rollback()
            raise

# DELETE
def delete_record(db, sid):
    with db_session(db) as (conn, cur):
        try:
            cur.execute(f"DELETE FROM {table(db)} WHERE student_id={ph(db)}", (sid,))
            count = cur.rowcount
            conn.commit()
            return count
        except Exception:
            conn.rollback()
            raise

def validate(r):
    errors = []
    if r["student_id"] <= 0: errors.append("Student ID must be positive.")
    if not r["student_name"].strip(): errors.append("Student name is required.")
    if r["gender"] not in ["Male", "Female", "Other"]: errors.append("Select a valid gender.")
    if r["semester"] < 1: errors.append("Semester must be at least 1.")
    if not r["subject"].strip(): errors.append("Subject is required.")
    if r["subject_type"] not in ["Quantitative", "Theoretical"]: errors.append("Select a valid subject type.")
    if not 0 <= r["attendance"] <= 100: errors.append("Attendance must be between 0 and 100.")
    if not 0 <= r["study_hours"] <= 24: errors.append("Study hours must be between 0 and 24.")
    if not 0 <= r["internal_marks"] <= 100: errors.append("Internal marks must be between 0 and 100.")
    if not 0 <= r["final_qualification"] <= 100: errors.append("Final qualification must be between 0 and 100.")
    return errors

def show_errors(errors):
    for message in errors:
        st.error(message)

st.title("🎓 Student Academic Performance & Attendance Analysis")
st.caption("Lab Exercise 10 | Streamlit + Python DB-API | CRUD Application")

with st.sidebar:
    st.header("Database Selection")
    db = st.selectbox("Choose database", ["SQLite", "MySQL"])
    st.divider()
    operation = st.radio("Navigation", ["Create", "Read", "Update", "Delete"])
    st.caption("SQLite: student_records")
    st.caption("MySQL: mysql_student_records")

try:
    verify_table(db)
    st.success(f"{db} connected.")
except Exception as e:
    st.error(f"Database connection/table error: {e}")
    st.info("SQLite: copy your Lab 9 database beside app.py. MySQL: start the local server and check .env credentials.")
    st.stop()

try:
    current_df = read_all(db)
    c1, c2, c3 = st.columns(3)
    c1.metric("Total records", len(current_df))
    c2.metric("Average attendance", f"{current_df.attendance.mean():.1f}%" if len(current_df) else "—")
    c3.metric("Average final qualification", f"{current_df.final_qualification.mean():.1f}" if len(current_df) else "—")
except Exception as e:
    st.error(f"Could not retrieve records: {e}")
    st.stop()

st.divider()

if operation == "Create":
    st.subheader("➕ Create — Insert New Student Record")
    with st.form("create_form", clear_on_submit=True):
        a, b = st.columns(2)
        with a:
            sid = st.number_input("Student ID", min_value=1, step=1)
            name = st.text_input("Student name")
            gender = st.selectbox("Gender", ["Male", "Female", "Other"])
            semester = st.number_input("Semester", min_value=1, max_value=12, step=1)
            subject = st.text_input("Subject")
        with b:
            stype = st.selectbox("Subject type", ["Quantitative", "Theoretical"])
            attendance = st.number_input("Attendance (%)", 0.0, 100.0, 80.0)
            hours = st.number_input("Daily study hours", 0.0, 24.0, 2.0)
            internal = st.number_input("Internal marks", 0.0, 100.0, 70.0)
            final = st.number_input("Final qualification", 0.0, 100.0, 70.0)
        submitted = st.form_submit_button("Insert Record", use_container_width=True)
    if submitted:
        record = dict(student_id=int(sid), student_name=name.strip(), gender=gender,
            semester=int(semester), subject=subject.strip(), subject_type=stype,
            attendance=float(attendance), study_hours=float(hours),
            internal_marks=float(internal), final_qualification=float(final))
        errors = validate(record)
        if errors:
            show_errors(errors)
        else:
            try:
                insert_record(db, record)
                st.success(f"Student ID {sid} inserted successfully into {db}!")
                st.balloons()
            except Exception as e:
                st.error(f"Insert failed: {e}")

elif operation == "Read":
    st.subheader("📋 Read — Display, Search and Filter Records")
    try:
        options_df = read_all(db)
        semesters = sorted(int(v) for v in options_df.semester.dropna().unique())
        subjects = sorted(str(v) for v in options_df.subject.dropna().unique())
        with st.form("read_form"):
            search = st.text_input("Search by Student ID, name or subject")
            x, y, z = st.columns(3)
            with x:
                attendance_filter = st.selectbox("Attendance", ["All records", "Below 75%", "75% and above", "90% and above"])
            with y:
                semester_filter = st.selectbox("Semester", ["All semesters"] + [str(v) for v in semesters])
            with z:
                subject_filter = st.selectbox("Subject", ["All subjects"] + subjects)
            apply_filter = st.form_submit_button("Apply Search / Filters")
        result = search_records(db, search, attendance_filter, semester_filter, subject_filter) if apply_filter else options_df
        st.caption(f"Records found: {len(result)}")
        if result.empty:
            st.warning("No records found. Change your search or filter criteria.")
        else:
            st.dataframe(result, use_container_width=True, hide_index=True)
            st.download_button("Download displayed records as CSV",
                result.to_csv(index=False).encode("utf-8"),
                "student_performance_records.csv", "text/csv")
        with st.expander("Self-learning: Attendance below 75%"):
            low = search_records(db, attendance_filter="Below 75%")
            if low.empty:
                st.success("No records are below 75% attendance.")
            else:
                st.warning(f"{len(low)} record(s) are below 75% attendance.")
                st.dataframe(low[["student_id", "student_name", "subject", "attendance"]],
                             use_container_width=True, hide_index=True)
    except Exception as e:
        st.error(f"Read/search failed: {e}")

elif operation == "Update":
    st.subheader("✏️ Update — Modify Existing Student Record")
    try:
        data = read_all(db)
        if data.empty:
            st.info("No records are available to update.")
        else:
            sid = st.selectbox("Select existing Student ID", data.student_id.tolist())
            old = read_one(db, int(sid))
            if old is None:
                st.warning("The selected record no longer exists.")
            else:
                st.info("Existing values are loaded. Edit the fields and save.")
                with st.form("update_form"):
                    a, b = st.columns(2)
                    with a:
                        st.text_input("Student ID (fixed)", str(old["student_id"]), disabled=True)
                        name = st.text_input("Student name", str(old["student_name"]))
                        genders = ["Male", "Female", "Other"]
                        gender = st.selectbox("Gender", genders, index=genders.index(old["gender"]) if old["gender"] in genders else 0)
                        semester = st.number_input("Semester", 1, 12, int(old["semester"]))
                        subject = st.text_input("Subject", str(old["subject"]))
                    with b:
                        types = ["Quantitative", "Theoretical"]
                        stype = st.selectbox("Subject type", types, index=types.index(old["subject_type"]) if old["subject_type"] in types else 0)
                        attendance = st.number_input("Attendance (%)", 0.0, 100.0, float(old["attendance"]))
                        hours = st.number_input("Daily study hours", 0.0, 24.0, float(old["study_hours"]))
                        internal = st.number_input("Internal marks", 0.0, 100.0, float(old["internal_marks"]))
                        final = st.number_input("Final qualification", 0.0, 100.0, float(old["final_qualification"]))
                    submitted = st.form_submit_button("Update Record", use_container_width=True)
                if submitted:
                    record = dict(student_id=int(sid), student_name=name.strip(), gender=gender,
                        semester=int(semester), subject=subject.strip(), subject_type=stype,
                        attendance=float(attendance), study_hours=float(hours),
                        internal_marks=float(internal), final_qualification=float(final))
                    errors = validate(record)
                    if errors:
                        show_errors(errors)
                    else:
                        try:
                            count = update_record(db, int(sid), record)
                            if count:
                               st.success(f"Student ID {sid} updated successfully!")
                            else:
                                st.warning("No record was updated. Please enter correct data.")
                        except Exception as e:
                            st.error(f"Update failed: {e}")
    except Exception as e:
        st.error(f"Unable to load update form: {e}")

elif operation == "Delete":
    st.subheader("🗑️ Delete — Remove Student Record")
    try:
        data = read_all(db)
        if data.empty:
            st.info("No records are available to delete.")
        else:
            sid = st.selectbox("Select Student ID to delete", data.student_id.tolist())
            selected = read_one(db, int(sid))
            if selected is None:
                st.warning("The selected record no longer exists.")
            else:
                st.warning("Review the record. Deletion cannot be undone.")
                st.dataframe(pd.DataFrame([selected], columns=COLUMNS),
                             use_container_width=True, hide_index=True)
                confirm = st.checkbox(f"I confirm deletion of Student ID {sid}.")
                if st.button("Confirm Delete", type="primary", disabled=not confirm):
                    try:
                        count = delete_record(db, int(sid))
                        if count:
                            st.success(f"Student ID {sid} deleted successfully!")
                        else:
                            st.warning("No matching record was found.")
                    except Exception as e:
                        st.error(f"Delete failed: {e}")
    except Exception as e:
        st.error(f"Unable to load delete form: {e}")

st.divider()
st.caption("Made by Sohom Chakraborty | Parameterized SQL | Commit/Rollback | Safe cursor and connection cleanup")
