import os
from openai import OpenAI
import logging
import json

# 从环境变量获取
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

logging.basicConfig(
    filename="agent.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)

def load_memory():
    try:
        with open("memory.json", "r", encoding="utf-8") as f:
            return f.read()
    except:
        return ""

agent_memory = load_memory()

def think_and_write_resume(prompt):
    global agent_memory
    logging.info(f"USER INPUT: {prompt}")

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "你是一个专业的简历撰写顾问。"},
                {"role": "assistant", "content": agent_memory},
                {"role": "user", "content": prompt}
            ]
        )
        reply = response.choices[0].message.content

    except Exception as e:
        print(f"API调用错误: {e}")
        logging.error(f"API调用失败: {e}")
        reply = f"抱歉，服务暂时遇到问题: {e}"

    agent_memory += "\n" + reply
    with open("memory.json", "w", encoding="utf-8") as f:
        f.write(agent_memory)

    return reply

print("=== Resume Agent 已启动 ===")
while True:
    content = input("> ")
    if content.lower() in ["exit", "quit"]:
        break
    answer = think_and_write_resume(content)
    print("Agent:", answer)
