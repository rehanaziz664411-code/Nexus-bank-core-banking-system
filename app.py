import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

# --- DATABASE SETUP ---
def get_db_connection():
    return sqlite3.connect('bank_pk.sqlite', check_same_thread=False)

conn = get_db_connection()
c = conn.cursor()

def init_db():
    c.execute('''CREATE TABLE IF NOT EXISTS accounts 
                 (acc_number TEXT PRIMARY KEY, name TEXT, balance REAL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS transactions 
                 (acc_number TEXT, type TEXT, amount REAL, date TEXT)''')
    conn.commit()

init_db()

# --- UI CONFIG ---
st.set_page_config(page_title="Nexus Bank PK", page_icon="🏦", layout="wide")

# --- BACKGROUND + SIDEBAR STYLE ---
def add_bg_from_url():
    st.markdown(
        """
        <style>

        /* App Background */
        .stApp {
            background: linear-gradient(
                rgba(0,0,0,0.6),
                rgba(0,0,0,0.6)
            ),
            url("https://images.unsplash.com/photo-1450101499163-c8848c66ca85?q=80&w=2070&auto=format&fit=crop");

            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        }

        /* Sidebar Blue */
        [data-testid="stSidebar"] {
            background-color: #003366;
        }

        /* Sidebar Title White */
        [data-testid="stSidebar"] h1 {
            color: white !important;
        }

        /* Navigation Label RED */
        [data-testid="stSidebar"] label {
            color: red !important;
            font-weight: bold;
            font-size: 18px;
        }

        /* Menu Items BLACK */
        [data-testid="stSidebar"] .stSelectbox div {
            color: black !important;
            font-weight: bold;
        }

        /* Main Text White */
        h1, h2, h3 {
            color: white !important;
        }

        p {
            color: white !important;
        }

        /* Metric Cards */
        .stMetric {
            background: rgba(255,255,255,0.1);
            padding: 15px;
            border-radius: 10px;
            backdrop-filter: blur(5px);
        }

        </style>
        """,
        unsafe_allow_html=True
    )

add_bg_from_url()

# --- SIDEBAR ---
st.sidebar.title("🏦 Nexus Bank PK")

menu = [
    "Dashboard",
    "Open Account",
    "Transactions",
    "Bank Ledger"
]

choice = st.sidebar.selectbox("Navigation", menu)

# --- 1. DASHBOARD ---
if choice == "Dashboard":

    st.title("📊 Pakistan Branch Management")

    st.write(
        f"**Live Status:** Online | **Date:** {datetime.now().strftime('%d %B %Y')}"
    )

    st.divider()

    df_acc = pd.read_sql_query(
        "SELECT * FROM accounts",
        conn
    )

    total_users = len(df_acc)

    total_vault = (
        df_acc['balance'].sum()
        if not df_acc.empty
        else 0.0
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            label="Total Customers",
            value=f"{total_users}"
        )

    with col2:
        st.metric(
            label="Total Vault (PKR)",
            value=f"Rs. {total_vault:,.2f}"
        )

    with col3:
        st.metric(
            label="Branch Status",
            value="Active",
            delta="Verified"
        )

    st.markdown("---")

    c1, c2 = st.columns([2, 1])

    with c1:
        st.subheader("📋 Account Database")

        if not df_acc.empty:
            st.dataframe(
                df_acc,
                use_container_width=True
            )

    with c2:
        st.subheader("🛡️ Compliance")

        st.write("✅ SECP Registered")
        st.write("✅ SBP Data Standards")

# --- 2. OPEN ACCOUNT ---
elif choice == "Open Account":

    st.header("👤 New Customer Registration")

    with st.form("reg_form", clear_on_submit=True):

        acc_num = st.text_input(
            "Account Number"
        ).upper().strip()

        name = st.text_input(
            "Full Name"
        ).strip()

        deposit = st.number_input(
            "Initial Deposit (PKR)",
            min_value=500.0
        )

        if st.form_submit_button("Register Account"):

            if acc_num and name:

                try:

                    c.execute(
                        "INSERT INTO accounts VALUES (?, ?, ?)",
                        (acc_num, name, deposit)
                    )

                    c.execute(
                        "INSERT INTO transactions VALUES (?, ?, ?, ?)",
                        (
                            acc_num,
                            "Initial Deposit",
                            deposit,
                            datetime.now().strftime("%Y-%m-%d %H:%M")
                        )
                    )

                    conn.commit()

                    st.success(
                        f"Success! Welcome {name}."
                    )

                except:

                    st.error(
                        "Account ID exists."
                    )

# --- 3. TRANSACTIONS ---
elif choice == "Transactions":

    st.header("💳 Cash Portal")

    acc_id = st.text_input(
        "Enter ID"
    ).upper().strip()

    if acc_id:

        c.execute(
            "SELECT name, balance FROM accounts WHERE acc_number=?",
            (acc_id,)
        )

        user = c.fetchone()

        if user:

            st.write(
                f"**Customer:** {user[0]} | **Balance:** Rs. {user[1]:,.2f}"
            )

            t1, t2 = st.columns(2)

            ttype = t1.selectbox(
                "Type",
                ["Deposit", "Withdraw"]
            )

            tamt = t2.number_input(
                "Amount",
                min_value=1.0
            )

            if st.button("Confirm"):

                if ttype == "Withdraw" and tamt > user[1]:

                    st.error("Insufficient Funds.")

                else:

                    new_bal = (
                        user[1] + tamt
                        if ttype == "Deposit"
                        else user[1] - tamt
                    )

                    c.execute(
                        "UPDATE accounts SET balance=? WHERE acc_number=?",
                        (new_bal, acc_id)
                    )

                    c.execute(
                        "INSERT INTO transactions VALUES (?, ?, ?, ?)",
                        (
                            acc_id,
                            ttype,
                            tamt,
                            datetime.now().strftime("%Y-%m-%d %H:%M")
                        )
                    )

                    conn.commit()

                    st.rerun()

# --- 4. BANK LEDGER ---
elif choice == "Bank Ledger":

    st.header("📑 Ledger Record")

    df_trans = pd.read_sql_query(
        "SELECT * FROM transactions ORDER BY date DESC",
        conn
    )

    st.dataframe(
        df_trans,
        use_container_width=True
    )