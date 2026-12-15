import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.graph import START, StateGraph

from agents.etl_analyst import RECURSION_LIMIT, etl_analyst
from agents.sql_analyst import sql_analyst
from Models.schema import DataAgentSchema, RouterSchema
from utils.llm_pick import pick_llm
from utils.logger import get_logger

logger = get_logger(__name__)


llm = pick_llm("agent")

llm_router = llm.with_structured_output(RouterSchema, method="json_schema", strict=True)


# ---------------------------- DATA AGENT GRAPH ---------------------------- #


def router_node(state:DataAgentSchema) -> dict:

    message = state.messages[-1].content

    route_response_dict = llm_router.invoke(message).model_dump()

    route_response = route_response_dict['answer']

    logger.info(f"Router decision: {route_response} ({route_response_dict['comments']})")

    return {"route_response": route_response}

def etl_node(state:DataAgentSchema) -> dict:

    message = state.messages[-1].content

    response = etl_analyst.invoke(
             {"messages":[HumanMessage(content=f"""
            {message}
    """)]},
             config={"recursion_limit": RECURSION_LIMIT},
        )

    # Return the ETL agent's final reply as a chat message
    return {"messages": [AIMessage(content=response["messages"][-1].content)]}

def sql_node(state:DataAgentSchema) -> dict:

    message = state.messages[-1].content

    input_schema = {
        "messages": [],
        "user_question": f"{message}",
        "curated_ques": "",
        "prompt_query_context": "",
        "generated_sql_query": "",
        "is_safe": "No",
        "comments": "",
        "sql_query_execution_result": "",
        "final_answer": ""
    }

    response = sql_analyst.invoke(input_schema)

    # Return the SQL agent's final answer as a chat message
    return {"messages": [AIMessage(content=response["final_answer"])]}




data_agent_graph = StateGraph(DataAgentSchema)

data_agent_graph.add_node("router_node", router_node)
data_agent_graph.add_node("etl_node", etl_node)
data_agent_graph.add_node("sql_node", sql_node)

data_agent_graph.add_edge(START, "router_node")

def route_edge(state: DataAgentSchema) -> str:
    if state.route_response == "sql":
        return "sql_node"
    elif state.route_response == "etl":
        return "etl_node"
    else:
        raise ValueError(f"Invalid route response: {state.route_response}")


data_agent_graph.add_conditional_edges("router_node", route_edge,
                                      {
                                          "sql_node": "sql_node",
                                          "etl_node": "etl_node"
                                      })

data_agent = data_agent_graph.compile()

if __name__ == "__main__":

    # Optional: save a picture of the graph (needs internet for Mermaid rendering).
    # Previously this ran on every import, which made a network call and wrote a
    # file each time the agent was loaded.
    with open("data_agent_graph.png", "wb") as f:
        f.write(data_agent.get_graph().draw_mermaid_png())

    response = data_agent.invoke(
        {"messages":[HumanMessage(content="I want to extract the data from the API endpoint 'https://pokeapi.co/api/v2/pokemon' and save it to data/extract folder in the csv folder")],
         "route_response": ""}
    )

    print(response)




