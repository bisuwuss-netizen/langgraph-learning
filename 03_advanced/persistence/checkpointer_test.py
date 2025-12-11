from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.memory import InMemorySaver, MemorySaver
from langgraph.graph import StateGraph,START,END
from typing_extensions import TypedDict, Annotated
from operator import add
from rich.pretty import pprint

#define my state of graph
# class State(TypedDict):
#     foo: str
#     bar: Annotated[list[str],add]
#
# #generate a graph
# workflow = StateGraph(State)
#
# #add two nodes
# #define some node first
# def node_a(state:State):
#     return {"foo":"a","bar":["a"]}
# def node_b(state:State):
#     return {"foo":"b","bar":["b"]}
# workflow.add_node(node_a)
# workflow.add_node(node_b)
#
# #add edge for graph
# workflow.add_edge(START,"node_a")
# workflow.add_edge("node_a","node_b")
# workflow.add_edge("node_b",END)
#
# #get the checkpointer
# checkpointer = InMemorySaver()
# graph = workflow.compile(checkpointer=checkpointer) #what's the function in here?
#
# config:RunnableConfig = {"configurable":{"thread_id":1}}
# result = graph.invoke({"foo":"","bar":[]},config)
# print(result)
# saved_stated = graph.get_state(config)
# pprint(saved_stated)

#multi-user conversation
class State(TypedDict):
    user_name:str
    message_count:int

#define node
def chat(state:State):
    return {"message_count":state["message_count"]+1}

#define graph
workflow = StateGraph(State)
workflow.add_node("chat",chat)
workflow.add_edge(START,"chat")
workflow.add_edge("chat",END)

graph = workflow.compile(checkpointer=MemorySaver())

#lilin's account
config_lilin = {"configurable":{"thread_id":"lilin"}}
#lilin fisrt chat
r1 = graph.invoke({"user_name":"lilin","message_count":0},config_lilin)
print(f"lilin first chat:{r1}")
#lilin second chat
r2 = graph.invoke({},config_lilin)
print(f"lilin first chat:{r2}")

#xiaoming's account
config_xiaoming = {"configurable":{"thread_id":"xiaoming"}}
r3 = graph.invoke({"user_name":"xiaoming","message_count":0},config_xiaoming)
print(f"xiaoming first chat:{r3}")
