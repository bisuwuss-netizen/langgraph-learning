from langchain_openai import ChatOpenAI
from rich.pretty import pprint # 导入 rich 库中的 pprint 函数
from langchain.messages import HumanMessage, AIMessage, SystemMessage
from langchain.tools import  tool
from pydantic import BaseModel, Field, ConfigDict  # 格式化输出
#调用模型
model = ChatOpenAI(
    model='qwen-plus',
    api_key='sk-a46b0b320c0f47b2a0a41a70031ea32b',
    base_url='https://dashscope.aliyuncs.com/compatible-mode/v1'
)

#模拟历史对话
# conversation = [
#     {"role": "system", "content": "You are a helpful assistant that translates English to Chinese."},
#     {"role": "user", "content": "Translate: I love programming."},
#     {"role": "assistant", "content": "我爱编程."},
#     {"role": "user", "content": "Translate: I love building applications."}
# ]

#标准的历史对话，采用 Message 类（后续学到）
# conversation = [
#     SystemMessage("You are a helpful assistant that translates English to Chinese."),
#     HumanMessage("Translate: I love programming."),
#     AIMessage("J'adore la programmation."),
#     HumanMessage("Translate: I love building applications.")
# ]

#使用 rich 库中的pprint，能够更好显示成 json 信息
# response = model.invoke(conversation)
# pprint(response.model_dump()) #model_dump()方法是将输出结果转换成字典dict

#流式输出
# full_content = None
# for chunk in  model.stream("你被开发多久了"):
#     full_content = chunk if full_content is None else full_content+chunk
#     print(full_content.content)

#工具调用
#绑定工具
@tool
def get_height(name:str)->str:
    """get someone's height"""
    return f"{name} is very tall, just like 三阿哥"

model_with_tools = model.bind_tools([get_height])

response = model_with_tools.invoke("甄嬛多高")
# for tools_call in response.tool_calls:
#     print(f"Tool: {tools_call['name']}") #Tool: get_height
#     print(f"Args: {tools_call['args']}") #Args: {'name': '甄嬛'}

#人工调用工具
#1.调用工具，生成回答，添加到历史记录
# messages = [{'role':'user','content':'皇后多高？'}]
# ai_msg = model_with_tools.invoke(messages)
# messages.append(ai_msg) #[HumanMessage,AIMessage]
# #2.遍历回答
# for tool_call in ai_msg.tool_calls:
#     tool_result = get_height.invoke(tool_call)
#     messages.append(tool_result) ##[HumanMessage,AIMessage,ToolMessage]
# #3.将 messages 丢给大模型
# final_response = model_with_tools.invoke(messages)
# pprint(final_response)

#pydantic格式化输出
#定义格式化输出类
class Candidate(BaseModel):
    "A candidate with detailed basic information"
    name:str = Field(...,description="姓名",alias="姓名")
    tel:str = Field(...,description="电话",alias="电话")
    email:str = Field(...,description="邮箱",alias="邮箱")
    address:str = Field(...,description="地址",alias="地址")
model_config = ConfigDict(populate_by_name=True)
model_with_structure = model.with_structured_output(Candidate,include_raw=True)
response = model_with_structure.invoke("请根据你的知识，虚拟一位名为'姚明'的求职者，**并只以 JSON 格式输出其基础信息，包括姓名、电话、邮箱和地址**。")
pprint(response)



