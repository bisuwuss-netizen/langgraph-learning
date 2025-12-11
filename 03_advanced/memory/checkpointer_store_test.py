"""use checkpointer and store in the same graph"""
from typing import TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.store.memory import InMemoryStore
from langgraph.graph import StateGraph, START, END
from langgraph.store.base import BaseStore
from rich.pretty import pprint


class State(TypedDict):
    user_id: str
    value: int


# create shared_store and checkpointer
checkpointer = MemorySaver()
store = InMemoryStore()

# put some global configurations in advance
store.put(
    namespace=('global', 'config'),
    key='api_url',
    value={'url': 'https://api.example.com'}
)


# define node with 3 functions:
# 1.get the glabal shared data
# 2.save the private user data
# 3.try to access others private data
def node(state: State, *, store: BaseStore):
    user_id = state['user_id']
    # 1. global data
    global_config = store.get(
        namespace=('global', 'config'),
        key='api_url',
    )
    print(f"[{user_id}] read the global data:{global_config.value}")
    #2. save the user data
    store.put(
        namespace=(state["user_id"],'private'),
        key = "data",
        value={"value":state["value"]}
    )
    print(f"[{user_id}] save the private data:{state['value']}")


workflow = StateGraph(State)
workflow.add_node("process", node)
workflow.add_edge(START, "process")
workflow.add_edge("process", END)

# use checkpointer parameter means open the function of checkpointer
graph = workflow.compile(checkpointer=checkpointer, store=store)

print("=" * 60)
print("user 1:")
user_001_state = {"user_id":"user_001","value":20}
config_user_001 = {"configurable":{"thread_id":"thread_001"}}
graph.invoke(user_001_state,config_user_001)
print("=" * 60)
print("user 2:")
user_002_state = {"user_id":"user_002","value":30}
config_user_002 = {"configurable":{"thread_id":"thread_002"}}
graph.invoke(user_002_state,config_user_002)

#validate the shared
print("=" * 60)
print("validate the shared")
#derectly search the store not through the graph
global_data = store.search(
     ('global',)
)
pprint(global_data)

#验证私有数据
print("=" * 60)
print('The private data of user_001:')
user1_data = store.search(
    ("user_001",)
)
for item in user1_data:
    print(f"key={item.key},value={item.value}")
print("=" * 60)

#验证 checkpointer的隔离性
print("验证 Checkpointer 的隔离性:")
state1 = graph.get_state(config_user_001)
state2 = graph.get_state(config_user_002)
print(f"\nThread thread_001 的状态: {state1.values}")
print(f"Thread thread_002 的状态: {state2.values}")