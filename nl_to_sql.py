import sqlite3
import json
import re
from llm import call_llm


# ===================== LOAD DB SCHEMA =====================

def load_schema(db_path: str) -> str:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    schema_text = ""
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()

    for (table_name,) in tables:
        schema_text += f"\nTable {table_name}:\n"
        cursor.execute(f"PRAGMA table_info({table_name});")
        for col in cursor.fetchall():
            schema_text += f"- {col[1]} ({col[2]})\n"

    conn.close()
    return schema_text


# ===================== LOAD SEMANTIC LAYER =====================

def load_semantics(path="semantic.json") -> dict:
    with open(path, "r") as f:
        return json.load(f)


# ===================== SQL EXTRACTION =====================

def extract_sql(llm_output: str) -> str | None:
    llm_output = llm_output.strip()

    # ```sql ... ```
    match = re.search(r"```sql\s*(.*?)```", llm_output, re.I | re.S)
    if match:
        return match.group(1).strip()

    # SELECT ... ;
    match = re.search(r"(SELECT\s+.*?;)", llm_output, re.I | re.S)
    if match:
        return match.group(1).strip()

    # Direct SELECT
    if llm_output.lower().startswith("select"):
        return llm_output

    return None


# ===================== BASIC SQL SAFETY =====================

def is_safe_sql(sql: str) -> bool:
    sql_lower = sql.lower()

    if not sql_lower.startswith("select"):
        return False

    banned = [
        "insert", "update", "delete", "drop",
        "alter", "truncate", "create",
        "attach", "pragma", "replace"
    ]

    return not any(word in sql_lower for word in banned)


# ===================== JOIN PATH VALIDATION =====================

def extract_joins(sql: str) -> list[tuple[str, str]]:
    """
    Extract (left_table, right_table) from JOIN clauses.
    """
    joins = []
    pattern = re.compile(r"join\s+(\w+)\s+on\s+(\w+)\.", re.I)

    for match in pattern.finditer(sql):
        right_table = match.group(1)
        left_table = match.group(2)
        joins.append((left_table, right_table))

    return joins


def validate_joins(sql: str, semantic_joins: dict) -> bool:
    """
    Ensure all JOINs used in SQL exist in semantic.json join graph.
    """
    joins = extract_joins(sql)

    for left, right in joins:
        if left not in semantic_joins:
            return False
        if right not in semantic_joins[left]:
            return False

    return True


# ===================== NL → SQL =====================

def nl_to_sql(user_question: str, db_path="user.db"):
    schema = load_schema(db_path)
    semantics = load_semantics()

    semantic_joins = semantics.get("joins", {})
    metrics = semantics.get("metrics", {})

    prompt = f"""
You are a professional SQL generation engine.

STRICT RULES (MANDATORY):
- Generate ONLY a SQL SELECT query
- Do NOT add unnecessary JOINs
- Only JOIN tables if required to answer the question
- ONLY use JOIN paths defined in the semantic layer
- NEVER invent join conditions
- Use metrics when applicable
- No explanations, no markdown, SQL ONLY

Database Schema:
{schema}

Metrics:
{json.dumps(metrics, indent=2)}

Allowed Join Graph:
{json.dumps(semantic_joins, indent=2)}

User Question:
{user_question}

SQL:
"""

    raw_output = call_llm(prompt)
    sql = extract_sql(raw_output)

    if not sql:
        return None, "Could not extract SQL from LLM output"

    if not is_safe_sql(sql):
        return None, "Unsafe SQL generated"

    if not validate_joins(sql, semantic_joins):
        return None, "SQL uses invalid JOIN paths"

    return sql, None


# ===================== SQL EXECUTION =====================

def execute_sql(sql: str, db_path="user.db"):
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(sql)
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        conn.close()
        return columns, rows, None
    except Exception as e:
        return None, None, str(e)
