import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI


load_dotenv()

DASHSCOPE_API_KEY = os.getenv('DASHSCOPE_API_KEY')
DASHSCOPE_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
def get_qwen_model(model_name="qwen3-max", temperature=0, streaming=False):
    """
    获取通义千问模型

    参数：
        model: 模型名称（qwen-turbo/qwen-plus/qwen-max）
        temperature: 温度 0-1，控制随机性
        streaming: 是否流式输出

    返回：
        ChatOpenAI实例
    """


    model = ChatOpenAI(
        model=model_name,
        api_key=DASHSCOPE_API_KEY,
        base_url=DASHSCOPE_BASE_URL,
        temperature=temperature
    )
    return model

def get_deepseek_model(model_name="deepseek-r1", temperature=0):
    model = ChatOpenAI(
        model=model_name,
        api_key=DASHSCOPE_API_KEY,
        base_url=DASHSCOPE_BASE_URL,
        temperature=temperature
    )
    return model


if __name__ == '__main__':
    model = get_qwen_model()
    response = model.invoke('什么是 agent')
    print(response)