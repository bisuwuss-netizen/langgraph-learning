import sqlite3
from typing import TypedDict, Annotated

from langchain.tools import tool
from langchain_anthropic import ChatAnthropic
from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langgraph.types import Command, interrupt
from rich.pretty import pprint
from operator import add

from utils.llm_factory import get_deepseek_model, get_qwen_model


class AgentState(TypedDict):
    messages: Annotated[list,add]


@tool
def send_email(to: str, subject: str, body: str):
    """Send an email to a recipient."""

    # Pause before sending; payload surfaces in result["__interrupt__"]
    response = interrupt({
        "action": "send_email",
        "to": to,
        "subject": subject,
        "body": body,
        "message": "Approve sending this email?",
    })

    if response.get("action") == "approve":
        final_to = response.get("to", to)
        final_subject = response.get("subject", subject)
        final_body = response.get("body", body)

        # Actually send the email (your implementation here)
        print(f"[send_email] to={final_to} subject={final_subject} body={final_body}")
        return f"Email sent to {final_to}"

    return "Email cancelled by user"

def should_call_tools(state:AgentState):
    last_msg = state['messages'][-1] #AIMessage
    print(last_msg)
    if hasattr(last_msg,"tool_calls") and last_msg.tool_calls:
        return "tools"
    return END



model = get_qwen_model().bind_tools([send_email])


def agent_node(state: AgentState):
    # LLM may decide to call the tool; interrupt pauses before sending
    result = model.invoke(state["messages"])
    return {"messages": [result]}

tool_node = ToolNode([send_email])

builder = StateGraph(AgentState)
builder.add_node("agent", agent_node)
builder.add_node("tools",tool_node)

builder.add_edge(START, "agent")
builder.add_conditional_edges("agent",should_call_tools)
builder.add_edge("tools","agent")


# checkpointer = SqliteSaver(sqlite3.connect("tool-approval.db"))
checkpointer = MemorySaver()
graph = builder.compile(checkpointer=checkpointer)

config = {"configurable": {"thread_id": "email-workflow"}}
initial = graph.invoke(
    {
        "messages": [
            {"role": "user", "content": "Send an email to alice@example.com about the meeting"}
        ]
    },
    config=config,
)
pprint(initial)
# print(initial["__interrupt__"])  # -> [Interrupt(value={'action': 'send_email', ...})]

# Resume with approval and optionally edited arguments
resumed = graph.invoke(
    Command(resume={"action": "approve", "subject": "Updated subject"}),
    config=config,
)
pprint(resumed["messages"][-1])  # -> Tool result returned by send_email