"""End-to-end tests of the LangGraph agents with fake LLMs and a stub database."""

from langchain_core.messages import AIMessage, HumanMessage

from Models.schema import JudgeSchema, RouterSchema


def _sql_input(question):
    return {
        "messages": [], "user_question": question, "curated_ques": "",
        "prompt_query_context": "", "generated_sql_query": "", "is_safe": "No",
        "comments": "", "sql_query_execution_result": "", "final_answer": "",
    }


class StubDB:
    executed = []

    def __init__(self, config):
        pass

    def schema_details(self, schema):
        return "Table: payments\n  Column: payment_method, Data Type: text\n"

    def execute_sql(self, query):
        StubDB.executed.append(query)
        return "[('credit_card',), ('cash',)]"


def _patch_sql_agent(monkeypatch, fake_llm, generated_sql, judge="Yes"):
    from agents import sql_analyst as mod

    llms = {
        "low": fake_llm(text="Final answer from LLM"),
        "medium": fake_llm(text=generated_sql),
    }
    judge_llm = fake_llm(structured=JudgeSchema(answer=judge, comments="judge says so"))

    def pick(level):
        return llms[level]

    llms["medium"].with_structured_output = lambda schema, **kwargs: judge_llm
    monkeypatch.setattr(mod, "pick_llm", pick)
    monkeypatch.setattr(mod, "DatabaseUtil", StubDB)
    StubDB.executed = []
    return mod


def test_sql_agent_happy_path(monkeypatch, fake_llm):
    mod = _patch_sql_agent(monkeypatch, fake_llm, "```sql\nSELECT DISTINCT payment_method FROM payments\n```")

    result = mod.sql_analyst.invoke(_sql_input("What payment methods exist?"))

    assert StubDB.executed == ["SELECT DISTINCT payment_method FROM payments"]
    assert result["final_answer"] == "Final answer from LLM"
    # One curated question + one final answer; no duplicated history
    assert len(result["messages"]) == 2
    assert isinstance(result["messages"][0], HumanMessage)
    assert isinstance(result["messages"][1], AIMessage)


def test_sql_agent_rule_guard_blocks_even_if_judge_approves(monkeypatch, fake_llm):
    mod = _patch_sql_agent(monkeypatch, fake_llm, "DROP TABLE payments", judge="Yes")

    result = mod.sql_analyst.invoke(_sql_input("Delete everything"))

    assert StubDB.executed == []
    assert result["is_safe"] == "No"
    assert "Rule-based guard" in result["final_answer"]


def test_sql_agent_llm_judge_can_block(monkeypatch, fake_llm):
    mod = _patch_sql_agent(monkeypatch, fake_llm, "SELECT * FROM users", judge="No")

    result = mod.sql_analyst.invoke(_sql_input("Show users"))

    assert StubDB.executed == []
    assert "judge says so" in result["final_answer"]


def test_router_sends_sql_questions_to_sql_agent(monkeypatch, fake_llm):
    from agents import data_agent as mod

    monkeypatch.setattr(mod, "llm_router", fake_llm(structured=RouterSchema(answer="sql", comments="db question")))
    monkeypatch.setattr(mod.sql_analyst, "invoke", lambda state: {"final_answer": "There are 2 methods."})

    result = mod.data_agent.invoke({"messages": [HumanMessage(content="How many payment methods?")], "route_response": ""})

    assert result["route_response"] == "sql"
    assert len(result["messages"]) == 2
    assert result["messages"][-1].content == "There are 2 methods."


def test_router_sends_etl_requests_to_etl_agent(monkeypatch, fake_llm):
    from agents import data_agent as mod

    monkeypatch.setattr(mod, "llm_router", fake_llm(structured=RouterSchema(answer="etl", comments="pipeline")))
    monkeypatch.setattr(
        mod.etl_analyst, "invoke",
        lambda state, config=None: {"messages": [AIMessage(content="Saved to data/extract")]},
    )

    result = mod.data_agent.invoke({"messages": [HumanMessage(content="Extract the API")], "route_response": ""})

    assert result["route_response"] == "etl"
    assert result["messages"][-1].content == "Saved to data/extract"
