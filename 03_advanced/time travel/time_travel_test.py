
import uuid
from pprint import pprint

from typing_extensions import TypedDict, NotRequired
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver

from utils.llm_factory import get_qwen_model


class State(TypedDict):
    topic: NotRequired[str]
    joke: NotRequired[str]


model = get_qwen_model()


def generate_topic(state: State):
    """LLM call to generate a topic for the joke"""
    msg = model.invoke("Give me a funny topic for a joke")
    return {"topic": msg.content}


def write_joke(state: State):
    """LLM call to write a joke based on the topic"""
    msg = model.invoke(f"Write a short joke about {state['topic']}")
    return {"joke": msg.content}


# Build workflow
workflow = StateGraph(State)

# Add nodes
workflow.add_node("generate_topic", generate_topic)
workflow.add_node("write_joke", write_joke)

# Add edges to connect nodes
workflow.add_edge(START, "generate_topic")
workflow.add_edge("generate_topic", "write_joke")
workflow.add_edge("write_joke", END)

# Compile
checkpointer = InMemorySaver()
graph = workflow.compile(checkpointer=checkpointer)

#run graph
config = {"configurable":{"thread_id":"user_A"}}
graph.invoke({},config=config)

#get the all state(checkpoint)
history = list(graph.get_state_history(config))
# pprint(history)

#get the generate_joke checkpoint
selected_state = history[1]

#update this state
updated_config = graph.update_state(selected_state.config,{"topic":"dog"})
print(f"updated_config:{updated_config}")

#run graph with new updated_config
result = graph.invoke(None,updated_config)
print(f'new config running:{result}')