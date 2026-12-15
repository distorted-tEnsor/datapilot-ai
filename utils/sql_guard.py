"""
Deterministic SQL guardrail.

The SQL Analyst already asks an LLM "judge" whether a query is safe. LLM judges
can be wrong or manipulated (prompt injection), so this module adds a
rule-based check that runs *before* the judge. A query must pass both.

Rules:
  * exactly one statement
  * must start with SELECT or WITH
  * must not contain any data- or schema-changing keyword
"""

import re

# Because a query must already start with SELECT/WITH and be a single statement,
# this list targets what can still hide inside one: data-modifying CTEs
# (WITH ... DELETE), SELECT ... INTO, and DDL/DCL. Words that are common column
# names (e.g. "comment", "status") are deliberately not listed.
FORBIDDEN_KEYWORDS = (
    "INSERT", "UPDATE", "DELETE", "MERGE", "DROP", "ALTER", "CREATE",
    "TRUNCATE", "GRANT", "REVOKE", "COPY", "INTO", "CALL", "EXECUTE",
)

_FORBIDDEN_RE = re.compile(r"\b(" + "|".join(FORBIDDEN_KEYWORDS) + r")\b", re.IGNORECASE)
_FORBIDDEN_FUNCS_RE = re.compile(
    r"\b(pg_sleep|pg_read_file|pg_read_binary_file|pg_ls_dir|lo_import|lo_export|"
    r"dblink\w*|pg_terminate_backend|pg_cancel_backend)\s*\(",
    re.IGNORECASE,
)


def clean_sql(sql: str) -> str:
    """Removes markdown code fences that LLMs sometimes wrap around SQL."""
    sql = sql.strip()
    sql = re.sub(r"^```(?:sql)?\s*", "", sql, flags=re.IGNORECASE)
    sql = re.sub(r"\s*```$", "", sql)
    return sql.strip()


def _strip_comments_and_literals(sql: str) -> str:
    """Blanks out comments and quoted text so keywords inside them are ignored."""
    sql = re.sub(r"--[^\n]*", " ", sql)
    sql = re.sub(r"/\*.*?\*/", " ", sql, flags=re.DOTALL)
    sql = re.sub(r"'(?:[^']|'')*'", "''", sql)
    sql = re.sub(r'"(?:[^"]|"")*"', '""', sql)
    return sql


def check_sql(sql: str) -> tuple[bool, str]:
    """
    Checks whether a SQL query is read-only.

    Returns:
        (is_safe, reason)
    """
    if not sql or not sql.strip():
        return False, "Empty SQL query."

    body = _strip_comments_and_literals(clean_sql(sql)).strip().rstrip(";").strip()

    if ";" in body:
        return False, "Multiple SQL statements are not allowed."

    if not re.match(r"^(SELECT|WITH)\b", body, re.IGNORECASE):
        return False, "Only SELECT queries (optionally starting with WITH) are allowed."

    match = _FORBIDDEN_RE.search(body)
    if match:
        return False, f"Forbidden keyword found: {match.group(1).upper()}."

    match = _FORBIDDEN_FUNCS_RE.search(body)
    if match:
        return False, f"Forbidden function found: {match.group(1)}."

    return True, "Query passed rule-based safety checks."
