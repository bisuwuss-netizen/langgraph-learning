from typing import TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph,START,END
from langgraph.types import interrupt, Command
from rich.pretty import pprint


class State(TypedDict):
    age:int|None


def collect_age(state:State):
    prompt = "Please enter your age with a number rather than a text"
    while True:
        answer = interrupt(prompt)

        if isinstance(answer,int) and answer > 0 and answer <150:
            return {"age":answer}
        prompt = f"the {answer} is not valided form"

#define node and edge of graph

workflow = StateGraph(State)
workflow.add_node("collect_age",collect_age)

workflow.add_edge(START,"collect_age")
workflow.add_edge("collect_age",END)
config = {"configurable":{"thread_id":"user_001"}}
graph = workflow.compile(checkpointer=MemorySaver()) #open checkpointer

result1 = graph.invoke({"age":None},config=config)
pprint(result1)

result2 = graph.invoke(Command(resume="thirty"),config=config)
pprint(result2)

result3 = graph.invoke(Command(resume=30),config=config)
pprint(result3)



