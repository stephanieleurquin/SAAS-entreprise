import streamlit as st
import pandas as pd
import sqlite3
import json

# ======================
# 🧠 APP
# ======================
st.set_page_config(page_title="SaaS Data", layout="wide")
st.title("📊 Mini SaaS Data Analyzer")

# ======================
# 🗄️ SQLITE LOCAL
# ======================
conn = sqlite3.connect("saas.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS uploads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT,
    data TEXT
)
""")
conn.commit()

# ======================
# 📂 UPLOAD CSV
# ======================
file = st.file_uploader("Upload ton CSV")

if file:
    try:
        df = pd.read_csv(file)
    except:
        df = pd.read_csv(file, encoding="latin1")

    st.subheader("📊 Aperçu des données")
    st.dataframe(df)

    st.write("📌 Nombre de lignes :", len(df))

    # ======================
    # 🧠 ANALYSE AUTOMATIQUE
    # ======================
    st.subheader("📈 Analyse automatique")

    numeric_cols = df.select_dtypes(include="number").columns

    if len(numeric_cols) > 0:
        col = numeric_cols[0]

        series = pd.to_numeric(df[col], errors="coerce").dropna()

        st.write("📊 Moyenne :", series.mean())

        if len(series) > 1:
            st.area_chart(series.reset_index(drop=True))
        else:
            st.warning("Pas assez de données pour graphique")

    # ======================
    # 💾 SAUVEGARDE
    # ======================
    cursor.execute(
        "INSERT INTO uploads (filename, data) VALUES (?, ?)",
        (file.name, json.dumps(df.to_dict(orient="records")))
    )
    conn.commit()

# ======================
# 📂 HISTORIQUE
# ======================
st.subheader("📂 Historique")

history = pd.read_sql("SELECT * FROM uploads ORDER BY id DESC", conn)
st.dataframe(history)