
# 🎓 Student Academic Performance & Attendance Analysis

## Lab Exercise 10 – Python Programming (MCA411-2)

A Streamlit-based web application developed using Python DB-API to manage student academic performance and attendance records. The application integrates SQLite and MySQL databases and provides an interactive interface to perform Create, Read, Update and Delete (CRUD) operations.

---

## 📌 1. Project Overview

The **Student Academic Performance & Attendance Analysis** application provides a user-friendly web interface for managing student academic records.

Instead of directly executing SQL queries, users can interact with the application through Streamlit components such as forms, buttons, selection boxes, search fields and tables.

The application supports two database systems:

- SQLite using Python's built-in `sqlite3` module.
- MySQL using `mysql.connector`.

The application reuses the existing database structures developed in Lab Exercise 9.

---

## 🎯 2. Objectives

- Establish database connectivity using Python DB-API.
- Integrate existing SQLite and MySQL databases.
- Implement Create, Read, Update and Delete operations.
- Validate user inputs before database operations.
- Use parameterized SQL queries to prevent SQL injection.
- Implement exception handling and transaction management.
- Display database records through an interactive Streamlit interface.
- Manage database connections and cursors properly.

---

## 🛠️ 3. Technologies and Libraries Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Interactive web application |
| SQLite3 | SQLite database connectivity |
| MySQL Connector | MySQL database connectivity |
| Pandas | Tabular data handling and display |
| Python Dotenv | Secure local database configuration |

### Required Python packages

```bash
pip install -r requirements.txt
```

---

## 🗄️ 4. Database Structure

The application uses the existing Lab 9 databases and tables. It does not create replacement tables.

### A. SQLite Database

| Property | Details |
|---|---|
| Database file | `student_performance.db` |
| Table name | `student_records` |
| Python module | `sqlite3` |
| Placeholder | `?` |

### B. MySQL Database

| Property | Details |
|---|---|
| Database name | `student_performance_db` |
| Table name | `mysql_student_records` |
| Python connector | `mysql.connector` |
| Placeholder | `%s` |

### Table Columns

Both tables use the following expected columns:

| Column | Description |
|---|---|
| student_id | Unique student identifier |
| student_name | Student name |
| gender | Student gender |
| semester | Current semester |
| subject | Subject name |
| subject_type | Quantitative or Theoretical |
| attendance | Attendance percentage |
| study_hours | Daily study hours |
| internal_marks | Internal assessment marks |
| final_qualification | Final qualification marks |

### MySQL schema verification

Run the following commands in MySQL Workbench:

```sql
USE student_performance_db;

SHOW TABLES;

DESCRIBE mysql_student_records;

SELECT * FROM mysql_student_records;
```

---

## ✨ 5. Application Features

### 5.1 Database Connectivity

- Database selection between SQLite and MySQL.
- Connection establishment using Python DB-API.
- Separate database connection handling.
- Proper cursor and connection closure.

### 5.2 Create – Insert Records

- Streamlit form to enter student details.
- Input validation before insertion.
- Parameterized INSERT queries.
- Success and error messages.
- Duplicate primary-key handling.

### 5.3 Read – Retrieve and Display Records

- Display all student records using `st.dataframe()`.
- Search records by Student ID.
- Search by student name and subject.
- Conditional retrieval using attendance criteria.
- Semester-wise filtering.
- Subject-wise filtering.
- Appropriate messages when no records are found.

### 5.4 Update – Modify Existing Records

- Select an existing student using Student ID.
- Display existing student information.
- Prefilled editable form.
- Modify attendance, marks and other details.
- Validate updated values.
- Display confirmation after successful modification.

### 5.5 Delete – Remove Records

- Select an existing student using Student ID.
- Display the selected record before deletion.
- Confirmation checkbox before deleting.
- Parameterized DELETE query.
- Success and error messages.

---

## 📊 6. Additional Self-Learning Features

The application also includes some additional features relevant to the selected domain.

### Performance Summary

- Total number of student records.
- Average attendance.
- Average final qualification.

### Low Attendance Warning

Identifies students whose attendance is below 75%.

### CSV Export

Allows users to download the displayed student records as a CSV file.

---

## 🔐 7. Security and Transaction Management

### Parameterized SQL Queries

Parameterized queries are used to prevent SQL injection.

SQLite example:

```python
cursor.execute(
    "SELECT * FROM student_records WHERE student_id = ?",
    (student_id,)
)
```

MySQL example:

```python
cursor.execute(
    "SELECT * FROM mysql_student_records WHERE student_id = %s",
    (student_id,)
)
```

User-provided values are passed separately instead of being directly concatenated into SQL statements.

### Exception Handling

Database operations use `try-except` blocks to handle errors.

### Transaction Management

Successful operations use:

```python
connection.commit()
```

Failed operations use:

```python
connection.rollback()
```

### Resource Management

A `finally` block ensures that the cursor and connection are closed after database operations.

---

## 📁 8. Project Folder Structure

```text
Lab10_Student_Performance_App/
│
├── app.py
├── requirements.txt
├── README.md
├── .env
├── .env.example
├── .gitignore
│
├── student_performance.db
│
└── Screenshots/
    ├── 01_Create.png
    ├── 02_Read.png
    ├── 03_Update.png
    ├── 04_Delete.png
    ├── 05_SQLite_Connection.png
    ├── 06_MySQL_Connection.png
    └── 07_MySQL_Schema.png
```

The SQLite database file is the existing database from Lab Exercise 9.

The `.env` file contains local MySQL credentials and must not be uploaded to GitHub.

---

## 💻 9. Installation and Setup Guide

### Step 1: Install Python

Install Python 3 on your computer.

Verify the installation:

```bash
python --version
```

### Step 2: Clone the GitHub Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

Navigate into the project directory:

```bash
cd Lab10_Student_Performance_App
```

Alternatively, download the repository ZIP and open the extracted folder in Visual Studio Code.

### Step 3: Create a Virtual Environment

For Windows PowerShell:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 5: Configure SQLite

Copy the existing Lab 9 database file:

```text
student_performance.db
```

Place it in the same folder as `app.py`.

The application uses the existing `student_records` table.

### Step 6: Configure MySQL

Ensure MySQL Server is installed and running.

Create a copy of `.env.example` and name it `.env`.

Configure your local MySQL connection:

```env
SQLITE_DB=student_performance.db

MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=YOUR_MYSQL_PASSWORD
MYSQL_DATABASE=student_performance_db
```

Replace `YOUR_MYSQL_PASSWORD` with your actual MySQL password.

Verify the existing MySQL database and table:

```sql
USE student_performance_db;

SHOW TABLES;

SELECT * FROM mysql_student_records;
```

Do not upload `.env` or expose your database password.

### Step 7: Run the Streamlit Application

Execute:

```bash
streamlit run app.py
```

The application will open in your default web browser.

Local application URL:

```text
http://localhost:8501
```

---

## 🧪 10. Testing CRUD Operations

The following tests can be performed to verify the application.

| Test | Expected result |
|---|---|
| Insert a new student | Record inserted successfully |
| Insert duplicate Student ID | Database error displayed |
| Display all records | All existing records displayed |
| Search by Student ID | Matching record displayed |
| Apply attendance filter | Records matching the condition displayed |
| Search for unavailable record | No records found message |
| Update attendance | Updated value saved |
| Delete a selected record | Record deleted after confirmation |

Perform tests using both SQLite and MySQL.

Use disposable test records for Update and Delete testing. Do not remove important Lab 9 sample records.

---

## 🚀 11. GitHub Repository Setup

Create a GitHub repository for this project.

Suggested repository name:

```text
Lab10-Student-Performance-Analysis
```

Open the VS Code terminal inside the project folder.

Initialize Git:

```bash
git init
```

Add the project files:

```bash
git add app.py requirements.txt README.md .gitignore .env.example
```

Commit:

```bash
git commit -m "Complete Lab 10 Streamlit CRUD application"
```

Set the main branch:

```bash
git branch -M main
```

Connect your GitHub repository:

```bash
git remote add origin https://github.com/YOUR_USERNAME/Lab10-Student-Performance-Analysis.git
```

Push the project:

```bash
git push -u origin main
```

Replace `YOUR_USERNAME` with your GitHub username.

**Security:** Never upload `.env`, passwords or database credentials. Include the SQLite database file only if permitted by your instructor and if it contains no private data.

---

## ☁️ 12. Streamlit Community Cloud Deployment

The application can be deployed using Streamlit Community Cloud.

### Deployment steps

1. Push the project to GitHub.
2. Visit https://share.streamlit.io/
3. Sign in using your GitHub account.
4. Select **Create app**.
5. Choose the project repository.
6. Select the `main` branch.
7. Set the main file path to `app.py`.
8. Click **Deploy**.

After successful deployment, Streamlit provides a public application URL.

### MySQL deployment configuration

A MySQL Server running on your personal computer using `localhost` cannot be accessed from Streamlit Community Cloud.

To enable MySQL in the deployed application, use a remotely hosted MySQL server and configure its credentials in Streamlit Cloud under **App Settings → Secrets**.

Example:

```toml
[mysql]
host = "YOUR_HOSTED_MYSQL_HOST"
port = 3306
user = "YOUR_MYSQL_USER"
password = "YOUR_MYSQL_PASSWORD"
database = "student_performance_db"
```

The hosted MySQL database must already contain the existing Lab 9 table `mysql_student_records`.

SQLite can be used for a cloud demonstration, but its local filesystem should not be treated as permanent storage across restarts or redeployments.

---

## 📸 13. Application Screenshots

Add screenshots of the actual running application to the `Screenshots` folder.

The screenshots should demonstrate:

1. Create – Student record insertion and success message.
2. Read – Student records displayed in a table with search and filtering.
3. Update – Existing student details modified successfully.
4. Delete – Record deletion after confirmation.
5. SQLite database connection.
6. MySQL database connection.
7. MySQL table structure.

---

## 🎓 14. Important Concepts for Viva

| Concept | Explanation |
|---|---|
| DB-API | Standard interface for database connectivity in Python |
| Connection | Establishes communication with the database |
| Cursor | Executes SQL queries |
| Execute | Executes an SQL statement |
| Fetchall | Retrieves all returned records |
| Fetchone | Retrieves one returned record |
| Commit | Saves transaction changes |
| Rollback | Reverses uncommitted transaction changes |
| Exception Handling | Handles runtime and database errors |
| Parameterized Query | Separates SQL commands from user-provided values |
| SQL Injection | Malicious SQL input used to manipulate database queries |
| CRUD | Create, Read, Update and Delete |
| Streamlit | Python framework for interactive web applications |

---

## 🔗 15. Project Links

**GitHub Repository:**

YOUR_GITHUB_REPOSITORY_URL

**Live Streamlit Application:**

YOUR_DEPLOYED_STREAMLIT_URL

---

## 📝 16. Conclusion

The Student Academic Performance & Attendance Analysis application demonstrates the integration of Python Streamlit with SQLite and MySQL using DB-API.

It provides an interactive interface for managing student academic and attendance records through Create, Read, Update and Delete operations.

The project demonstrates database connectivity, parameterized SQL queries, input validation, exception handling, transaction management and proper resource management.

Additional features such as performance summaries, attendance warnings, conditional filtering and CSV export improve the usability of the application.

The project successfully demonstrates the practical application of Python programming and database connectivity concepts through a web-based application.
