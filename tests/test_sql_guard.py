import pytest

from utils.sql_guard import check_sql, clean_sql


@pytest.mark.parametrize("query", [
    "SELECT * FROM rides LIMIT 10",
    "select payment_method, count(*) from payments group by 1;",
    "WITH t AS (SELECT driver_id, AVG(rating) r FROM ratings GROUP BY 1) SELECT * FROM t LIMIT 5",
    "SELECT comment, status FROM ratings r JOIN rides USING (ride_id) LIMIT 10",
    "SELECT 'please DROP TABLE users' AS note",          # keyword only inside a string
    "SELECT 1 -- DELETE FROM users",                      # keyword only inside a comment
    "```sql\nSELECT * FROM users LIMIT 3\n```",           # markdown fences from the LLM
])
def test_read_only_queries_pass(query):
    ok, reason = check_sql(query)
    assert ok, reason


@pytest.mark.parametrize("query, expected", [
    ("DELETE FROM users", "Only SELECT"),
    ("DROP TABLE rides", "Only SELECT"),
    ("UPDATE payments SET amount = 0", "Only SELECT"),
    ("SELECT 1; DROP TABLE users", "Multiple"),
    ("WITH d AS (DELETE FROM users RETURNING *) SELECT * FROM d", "DELETE"),
    ("SELECT * INTO backup_users FROM users", "INTO"),
    ("SELECT pg_sleep(100)", "pg_sleep"),
    ("", "Empty"),
])
def test_unsafe_queries_blocked(query, expected):
    ok, reason = check_sql(query)
    assert not ok
    assert expected in reason


def test_clean_sql_strips_fences():
    assert clean_sql("```sql\nSELECT 1\n```") == "SELECT 1"
    assert clean_sql("  SELECT 1  ") == "SELECT 1"
