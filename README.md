# Lab 10 — Student Academic Performance & Attendance Analysis

Streamlit CRUD application using the existing Lab 9 databases and tables.

## Existing Lab 9 tables (not recreated)
- SQLite: `student_performance.db` → `student_records`
- MySQL: `student_performance_db` → `mysql_student_records`

Expected columns:
`student_id, student_name, gender, semester, subject, subject_type, attendance, study_hours, internal_marks, final_qualification`

The app verifies that the tables and columns exist. It does not create new tables. If your Lab 9 schema differs, update the constants/column names in `app.py` to match your actual Lab 9 schema.

## Files
- `app.py` — Streamlit application
- `requirements.txt` — dependencies
- `.env.example` — local MySQL configuration template
- `.gitignore` — excludes secrets
- `README.md` — instructions

## 1. VS Code setup (Windows PowerShell)

Copy your existing Lab 9 `student_performance.db` into this folder, beside `app.py`.

Open this folder in VS Code. Open Terminal:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If activation is blocked:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

## 2. Local MySQL configuration

Ensure MySQL Server is running and the Lab 9 database/table already exists. Copy `.env.example` to `.env` and set your actual credentials:

```env
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_actual_password
MYSQL_DATABASE=student_performance_db
```

The app loads `.env` automatically using `python-dotenv`. (See the note below.)

Verify in MySQL Workbench:

```sql
USE student_performance_db;
SHOW TABLES;
SELECT * FROM mysql_student_records;
```

## 3. Run

```powershell
streamlit run app.py
```

Open `http://localhost:8501`. Select SQLite or MySQL in the sidebar.

## 4. Test and take screenshots
1. Create: add a disposable test student and capture the success message.
2. Read: show all records, search by ID/name/subject, apply attendance filters.
3. Update: change a test record and verify it in Read.
4. Delete: select a disposable test record, confirm deletion and capture success.
5. Capture both database selections showing successful connection.

Do not delete important Lab 9 records. Use a test record that can safely be removed.

## 5. GitHub
Create a repository, then run (replace the URL):

```powershell
git init
git add app.py requirements.txt README.md .gitignore .env.example
git commit -m "Complete Lab 10 Streamlit CRUD application"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

Never upload `.env` or passwords. If your instructor requires the SQLite DB file, confirm it contains only sample academic data before committing it.

## 6. Streamlit Community Cloud deployment
1. Push the code to GitHub.
2. Go to https://share.streamlit.io/ and sign in with GitHub.
3. Create app → choose your repository → branch `main` → main file `app.py`.
4. Deploy and copy the public URL.

### MySQL on the cloud
Your local MySQL `localhost` server is not reachable from Streamlit Community Cloud. To select MySQL in the deployed app, use a hosted MySQL service that allows external connections and put its credentials in Streamlit app Settings → Secrets:

```toml
[mysql]
host = "YOUR_HOSTED_MYSQL_HOST"
port = 3306
user = "YOUR_MYSQL_USER"
password = "YOUR_MYSQL_PASSWORD"
database = "student_performance_db"
```

The hosted database must already contain the Lab 9 `mysql_student_records` table with the expected columns. Do not put real credentials in GitHub.

### SQLite persistence
A SQLite file deployed with the app is suitable for a demonstration, but Streamlit Cloud's local filesystem should not be treated as permanent storage across app restarts/redeployments. Keep your Lab 9 database backed up. For durable cloud writes, use a hosted database.

## Concepts for viva
- SQLite DB-API: `sqlite3.connect()`, `cursor()`, `execute()`, `fetchone()`, `fetchall()`
- MySQL DB-API: `mysql.connector.connect()`, cursor and parameterized execution
- Placeholders: `?` in SQLite and `%s` in MySQL
- Transactions: `commit()` saves; `rollback()` undoes a failed transaction
- `close()` releases cursor and connection
- Streamlit: `selectbox`, `radio`, `form`, `form_submit_button`, `dataframe`, `metric`, `checkbox`, `download_button`
- Validation prevents invalid attendance/marks and empty required fields
- Search and attendance filters support conditional retrieval

## Submission checklist
- [ ] `app.py`
- [ ] `requirements.txt`
- [ ] Existing SQLite database file (if required)
- [ ] MySQL database/table details (never password)
- [ ] Screenshots of all CRUD operations
- [ ] GitHub repository link
- [ ] Deployed Streamlit URL
