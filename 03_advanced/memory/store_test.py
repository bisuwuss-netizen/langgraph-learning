from langgraph.store.memory import InMemoryStore
from rich.pretty import pprint

#create Store
store = InMemoryStore()

#使用三层表示存储数据
#格式： store.put(namespace,memory_id,value,thread_id)

#user_001's preference setting
store.put(
    namespace=("user_001","preferences"),
    key="theme",
    value={"mode","dark"},
)
store.put(
    namespace=("user_001","preferences"),
    key="language",
    value={"lang","zh-CN"},
)

#user_001's chat history
store.put(
    namespace=("user_001","history",),
    key="msg_001",
    value={"content": "你好", "timestamp": "2024-01-01"},
)

#search the data from store
prefs = store.search(("user_001", "preferences"))
for item in prefs:
    print(f"key={item.key},value={item.valuer}")