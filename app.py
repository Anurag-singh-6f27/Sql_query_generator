import os
import streamlit as st
import pandas as pd

from nl_to_sql import nl_to_sql, execute_sql
from explain import explain_result


# ===================== PAGE CONFIG =====================

st.set_page_config(
    page_title="NL → SQL Intelligence",
    page_icon="🧠",
    layout="wide"
)

# ===================== TOP-RIGHT CSV UPLOAD (DEMO ONLY) =====================

top_left, top_right = st.columns([8, 2])

with top_right:
    uploaded_files = st.file_uploader(
        "",
        type=["csv"],
        accept_multiple_files=True,
        label_visibility="collapsed"
    )

    if uploaded_files:
        upload_dir = "uploaded_files"
        os.makedirs(upload_dir, exist_ok=True)

        for file in uploaded_files:
            file_path = os.path.join(upload_dir, file.name)
            with open(file_path, "wb") as f:
                f.write(file.getbuffer())

        st.success("Upload successful")

# ===================== TITLE =====================

st.title("Ask your database a question")

# ===================== AMBIGUITY LOGIC =====================

AMBIGUOUS_TERMS = ["popular", "best", "top", "most"]

AMBIGUOUS_INTENTS = {
    "artist": [
        "by total revenue",
        "by number of tracks sold",
        "by number of albums"
    ],
    "customer": [
        "by total spending",
        "by number of invoices"
    ]
}


def detect_ambiguity(question: str) -> list[str]:
    q = question.lower()

    if any(word in q for word in AMBIGUOUS_TERMS):
        if "artist" in q:
            return AMBIGUOUS_INTENTS["artist"]
        if "customer" in q:
            return AMBIGUOUS_INTENTS["customer"]

    return []


# ===================== INPUT =====================

user_input = st.text_input(
    "",
    placeholder="Most popular artists"
)

st.subheader("Examples")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("Top customers"):
        user_input = "Top customers"

with col2:
    if st.button("Revenue by country"):
        user_input = "Revenue by country"

with col3:
    if st.button("Recent invoices"):
        user_input = "Recent invoices"

st.divider()

# ===================== MAIN FLOW =====================

if user_input:
    options = detect_ambiguity(user_input)

    # ---- AMBIGUITY HANDLING ----
    if options and "clarified_question" not in st.session_state:
        st.warning("This question is ambiguous. Please clarify:")

        for opt in options:
            if st.button(opt):
                st.session_state.clarified_question = f"{user_input} {opt}"

        st.stop()

    question = st.session_state.pop(
        "clarified_question",
        user_input
    )

    # ---- NL → SQL ----
    with st.spinner("Generating SQL..."):
        sql, error = nl_to_sql(question)

    if error:
        st.error(error)
        st.stop()

    st.subheader("Generated SQL")
    st.code(sql, language="sql")

    # ---- EXECUTION ----
    columns, rows, exec_error = execute_sql(sql)

    if exec_error:
        st.error(exec_error)
        st.stop()

    # ---- EXPLANATION ----
    with st.spinner("Explaining results..."):
        explanation = explain_result(
            question=question,
            sql=sql,
            columns=columns,
            rows=rows
        )

    st.subheader("Explanation")
    st.success(explanation)

    # ---- DATAFRAME ----
    if rows:
        df = pd.DataFrame(rows, columns=columns)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("Query executed successfully but returned no rows.")
