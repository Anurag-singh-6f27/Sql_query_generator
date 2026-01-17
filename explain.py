def explain_result(
    question: str,
    sql: str,
    columns: list[str],
    rows: list[tuple],
    max_examples: int = 5
) -> str:
    if not rows:
        return "The query returned no results."

    row_count = len(rows)
    col_idx = {c.lower(): i for i, c in enumerate(columns)}
    sql_lower = sql.lower()

    # ---- Customer ranking explanation ----
    if "customer" in sql_lower and "order by" in sql_lower:
        names = []
        for row in rows[:max_examples]:
            if "firstname" in col_idx and "lastname" in col_idx:
                names.append(
                    f"{row[col_idx['firstname']]} {row[col_idx['lastname']]}"
                )
            elif "customerid" in col_idx:
                names.append(f"Customer {row[col_idx['customerid']]}")

        return (
            f"The query ranks the top {row_count} customers by total spending. "
            f"Some of the top customers include {', '.join(names)}."
        )

    # ---- Simple customer list ----
    if "customer" in sql_lower:
        names = []
        for row in rows[:max_examples]:
            if "firstname" in col_idx and "lastname" in col_idx:
                names.append(
                    f"{row[col_idx['firstname']]} {row[col_idx['lastname']]}"
                )

        if names:
            return (
                f"The query returned {row_count} customers. "
                f"Some of them are {', '.join(names)}."
            )

        return f"The query returned {row_count} customers."

    # ---- Generic ranking ----
    if "order by" in sql_lower:
        return f"The query ranks results and returns {row_count} records."

    # ---- Fallback ----
    return f"The query returned {row_count} records."
