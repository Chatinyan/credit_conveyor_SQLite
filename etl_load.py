import os
import sqlite3
import pandas as pd


# --- Пути ---
BASE_DIR = os.path.dirname(__file__)
DB_PATH = os.path.join(BASE_DIR, "credit_conveyor.db")
EXCEL_PATH = os.path.join(BASE_DIR, "CreditConveyor Data.xlsx")



def get_connection():
    conn = sqlite3.connect(DB_PATH)
    # чтобы pd.read_sql возвращал нормальные имена
    conn.row_factory = sqlite3.Row
    return conn


def create_schema(conn):
    cur = conn.cursor()

    cur.executescript(
        """
        PRAGMA foreign_keys = ON;

        CREATE TABLE IF NOT EXISTS branch (
            branch_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            branch_name TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS product (
            product_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS client (
            client_id TEXT PRIMARY KEY
        );

        CREATE TABLE IF NOT EXISTS loan_application (
            loan_id             INTEGER PRIMARY KEY AUTOINCREMENT,
            application_id      TEXT NOT NULL UNIQUE,
            client_id           TEXT NOT NULL,
            product_id          INTEGER NOT NULL,
            branch_id           INTEGER NOT NULL,
            status              TEXT,
            application_date    DATE,
            final_decision_date DATE,
            FOREIGN KEY (client_id) REFERENCES client(client_id),
            FOREIGN KEY (product_id) REFERENCES product(product_id),
            FOREIGN KEY (branch_id) REFERENCES branch(branch_id)
        );

        CREATE TABLE IF NOT EXISTS loan_phase (
            phase_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            phase_code TEXT NOT NULL UNIQUE,
            phase_name TEXT
        );

        CREATE TABLE IF NOT EXISTS loan_phase_history (
            loan_phase_id INTEGER PRIMARY KEY AUTOINCREMENT,
            loan_id       INTEGER NOT NULL,
            phase_id      INTEGER NOT NULL,
            start_date    DATE,
            end_date      DATE,
            FOREIGN KEY (loan_id) REFERENCES loan_application(loan_id),
            FOREIGN KEY (phase_id) REFERENCES loan_phase(phase_id)
        );

        CREATE TABLE IF NOT EXISTS kpi_definition (
            kpi_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            kpi_code TEXT NOT NULL UNIQUE,
            kpi_name TEXT
        );

        CREATE TABLE IF NOT EXISTS loan_phase_kpi (
            loan_phase_kpi_id INTEGER PRIMARY KEY AUTOINCREMENT,
            loan_phase_id     INTEGER NOT NULL,
            kpi_id            INTEGER NOT NULL,
            value_numeric     REAL,
            FOREIGN KEY (loan_phase_id) REFERENCES loan_phase_history(loan_phase_id),
            FOREIGN KEY (kpi_id)        REFERENCES kpi_definition(kpi_id)
        );
        """
    )

    # seed для фаз
    cur.execute(
        "INSERT OR IGNORE INTO loan_phase (phase_code, phase_name) VALUES ('PHASE1', 'Phase 1');"
    )
    cur.execute(
        "INSERT OR IGNORE INTO loan_phase (phase_code, phase_name) VALUES ('PHASE2', 'Phase 2');"
    )
    cur.execute(
        "INSERT OR IGNORE INTO loan_phase (phase_code, phase_name) VALUES ('PHASE3', 'Phase 3');"
    )

    # seed для KPI
    cur.execute(
        """
        INSERT OR IGNORE INTO kpi_definition (kpi_code, kpi_name)
        VALUES ('PHASE_DURATION_DAYS', 'Phase duration in days');
        """
    )

    conn.commit()


def main():
    print("Working dir:", BASE_DIR)
    print("Files:", os.listdir(BASE_DIR))

    # 1. Читаем Excel
    df = pd.read_excel(EXCEL_PATH, sheet_name="CreditConveyorTest")

    # 2. Создаём/открываем БД и схему
    conn = get_connection()
    create_schema(conn)
    cur = conn.cursor()

    # --- Branch, Product, Client заполнение ---

    # Branch
    branches = df["Branch"].dropna().unique()
    for b in branches:
        cur.execute(
            "INSERT OR IGNORE INTO branch (branch_name) VALUES (?);",
            (str(b),),
        )

    # Product
    products = df["Product"].dropna().unique()
    for p in products:
        cur.execute(
            "INSERT OR IGNORE INTO product (product_name) VALUES (?);",
            (str(p),),
        )

    # Client
    clients = df["ClientID"].dropna().unique()
    for c in clients:
        cur.execute(
            "INSERT OR IGNORE INTO client (client_id) VALUES (?);",
            (str(c),),
        )

    conn.commit()
    print("Basic data inserted successfully! (branch/product/client)")

    # --- Helper-функции для FK ---

    def get_branch_id(branch_name):
        cur.execute(
            "SELECT branch_id FROM branch WHERE branch_name = ?;", (str(branch_name),)
        )
        row = cur.fetchone()
        return row[0] if row else None

    def get_product_id(product_name):
        cur.execute(
            "SELECT product_id FROM product WHERE product_name = ?;",
            (str(product_name),),
        )
        row = cur.fetchone()
        return row[0] if row else None

    def get_client_id(client_id):
        # client_id сам по себе PK
        return None if pd.isna(client_id) else str(client_id)

    # --- Insert Loan Applications ---

    for _, row in df.iterrows():
        application_id = str(row["ApplicationID"])
        client_id = get_client_id(row["ClientID"])
        product_name = row["Product"]
        branch_name = row["Branch"]
        status = None if pd.isna(row["Status"]) else str(row["Status"])
        app_date = (
            None
            if pd.isna(row["ApplicationDate"])
            else pd.to_datetime(row["ApplicationDate"]).date()
        )
        final_decision = (
            None
            if pd.isna(row["FinalDecisionDate"])
            else pd.to_datetime(row["FinalDecisionDate"]).date()
        )

        fk_client = client_id
        fk_product = get_product_id(product_name)
        fk_branch = get_branch_id(branch_name)

        # Пропускаем битые строки без ключей
        if not fk_client or not fk_product or not fk_branch:
            continue

        cur.execute(
            """
            INSERT OR IGNORE INTO loan_application
            (application_id, client_id, product_id, branch_id, status, application_date, final_decision_date)
            VALUES (?, ?, ?, ?, ?, ?, ?);
        """,
            (
                application_id,
                fk_client,
                fk_product,
                fk_branch,
                status,
                app_date,
                final_decision,
            ),
        )

    conn.commit()
    print("Loan applications inserted successfully!")

    # --- Insert Loan Phase History ---

    # Phase IDs
    cur.execute("SELECT phase_id, phase_code FROM loan_phase;")
    phase_map = {row["phase_code"]: row["phase_id"] for row in cur.fetchall()}

    def insert_phase_row(phase_code, loan_id, start_raw, end_raw):
        if pd.isna(start_raw):
            return
        start_date = pd.to_datetime(start_raw).date()
        end_date = (
            pd.to_datetime(end_raw).date()
            if end_raw is not None and not pd.isna(end_raw)
            else None
        )
        cur.execute(
            """
            INSERT INTO loan_phase_history
            (loan_id, phase_id, start_date, end_date)
            VALUES (?, ?, ?, ?);
        """,
            (loan_id, phase_map[phase_code], start_date, end_date),
        )

    for _, row in df.iterrows():
        # Loan ID по ApplicationID
        app_id = str(row["ApplicationID"])
        cur.execute(
            "SELECT loan_id FROM loan_application WHERE application_id = ?;",
            (app_id,),
        )
        loan_row = cur.fetchone()
        if not loan_row:
            continue
        loan_id = loan_row[0]

        insert_phase_row("PHASE1", loan_id, row.get("Phase1_Start"), row.get("Phase1_End"))
        insert_phase_row("PHASE2", loan_id, row.get("Phase2_Start"), row.get("Phase2_End"))
        insert_phase_row("PHASE3", loan_id, row.get("Phase3_Start"), row.get("Phase3_End"))

    conn.commit()
    print("Loan phase history inserted successfully!")

    # --- Calculate KPI: Phase Duration in Days ---

    # 1. Get KPI ID for PHASE_DURATION_DAYS
    cur.execute(
        "SELECT kpi_id FROM kpi_definition WHERE kpi_code = 'PHASE_DURATION_DAYS';"
    )
    kpi_id_row = cur.fetchone()
    if not kpi_id_row:
        raise RuntimeError("kpi_definition for PHASE_DURATION_DAYS not found")
    kpi_id = kpi_id_row[0]

    # Перед пересчётом KPI чистим старые значения
    cur.execute(
        "DELETE FROM loan_phase_kpi WHERE kpi_id = ?;",
        (kpi_id,),
    )

    # 2. Select all phase history rows
    cur.execute(
        "SELECT loan_phase_id, start_date, end_date FROM loan_phase_history;"
    )
    rows = cur.fetchall()

    for loan_phase_id, start, end in rows:
        if start is None or end is None:
            continue

        start_date = pd.to_datetime(start).date()
        end_date = pd.to_datetime(end).date()
        duration_days = (end_date - start_date).days

        cur.execute(
            """
            INSERT INTO loan_phase_kpi
            (loan_phase_id, kpi_id, value_numeric)
            VALUES (?, ?, ?);
        """,
            (loan_phase_id, kpi_id, duration_days),
        )

    conn.commit()
    print("KPI calculation completed successfully!")

    cur.close()
    conn.close()
    print("ETL finished. DB file:", DB_PATH)


if __name__ == "__main__":
    main()
