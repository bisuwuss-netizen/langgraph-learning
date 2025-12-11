from typing import TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph,START,END

from langgraph.types import interrupt, Command


class State(TypedDict):
    count: int
    user_input: str | None  # receive user input


# simply add the count of State
def step1(state: State):
    print(f"[Step1] now count: {state['count']}")
    return {"count": state['count'] + 1}


# interrupts logic
def approval_node(state: State):
    print(f"[Approval] 当前 count: {state['count']}")
    user_decision = interrupt("please sure whether to continue?[yes/no]")
    print(f"[Approval] received user input: {user_decision}")
    return {"user_input": user_decision}


def step2(state: State):
    if state.get("user_input") != "yes":
        print("[Step2] user deny to continue, quit")
        return state
    print(f"[Step2] continue to execution. count:{state['count']}")
    return {'count': state['count'] + 10}

#constructe graph
workflow = StateGraph(State)
workflow.add_node("step1",step1)
workflow.add_node("step2",step2)
workflow.add_node("approval",approval_node)

workflow.add_edge(START,"step1")
workflow.add_edge("step1","approval")
workflow.add_edge("approval","step2")
workflow.add_edge("step2",END)

checkpointer = MemorySaver()
graph = workflow.compile(checkpointer=checkpointer)

#print before execution each of node
config = {"configurable":{"thread_id":"demo_001"}}
print("=" * 60)
print("第一次调用：图会在 approval 节点暂停")
print("=" * 60)

inital_state = {"count":0,"user_input":None}
result1 = graph.invoke(inital_state,config=config)

print(f"\n第一次结果: {result1}")
print("\n当前图状态:")
state1 = graph.get_state(config)
print(f"  values: {state1.values}")
print(f"  next: {state1.next}")  # 显示暂停在哪个节点

print("\n" + "=" * 60)
print("第二次调用：使用 Command 恢复，用户同意")
print("=" * 60)

result2 = graph.invoke(
    Command(resume="yes"),  # 🔑 关键：传入用户决定
    config=config
)
print(f"\n第二次结果: {result2}")
print("\n最终图状态:")
state2 = graph.get_state(config)
print(f"  values: {state2.values}")
print(f"  next: {state2.next}")