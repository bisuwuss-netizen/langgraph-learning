#自定义工具 @tool 的使用
    #描述信息
    #模式定义 schema definition
from typing import Literal

from langchain.tools import  tool, ToolRuntime
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field
from rich.pretty import pprint

#定义参数模式
class WeatherInput(BaseModel):
    """Input for weather queries."""
    location:str = Field(...,description='cities or coordinate')
    units: Literal["celsius", "fahrenheit"] = Field(
        default="celsius",
        description="Temperature unit preference"
    )
    include_forecast: bool = Field(
        default=False,
        description="Include 5-day forecast"
    )

#定义工具
@tool('my_get_weather_tool',args_schema=WeatherInput)
def get_weather(location: str, units: str = "celsius", include_forecast: bool = False) -> str:
    """Get current weather and optional forecast."""
    temp = 22 if units == "celsius" else 72
    result = f"Current weather in {location}: {temp} degrees {units[0].upper()}"
    if include_forecast:
        result += "\nNext 5 days: Sunny"
    return result

#演示ToolRunTime
@tool
def summarize_conversation(runtime:ToolRuntime)->str:
    """summarize the conversation so far"""
    messages = runtime.state["message"]

    #统计
    human_msgs = sum(1 for m in messages if m.__class__.__name__ == "HumanMessage")
    ai_msgs = sum(1 for m in messages if m.__class__.__name__ == "AIMessage")
    tool_msgs = sum(1 for m in messages if m.__class__.__name__ == "ToolMessage")
    print(f"runtime 内部信息：")
    pprint(runtime)
    return f"Conversation has {human_msgs} user message, {ai_msgs} AI messages, {tool_msgs} tool messages"


if __name__ == '__main__':

    #调用大模型
    model = ChatOpenAI(
        model='deepseek-r1',
        api_key='sk-a46b0b320c0f47b2a0a41a70031ea32b',
        base_url='https://dashscope.aliyuncs.com/compatible-mode/v1'
    )
    model_with_tools = model.bind_tools([get_weather])
    response = model_with_tools.invoke('统计我们现在为止的聊天信息')
    for tool_call in response.tool_calls:
        pprint(summarize_conversation.invoke(tool_call))
