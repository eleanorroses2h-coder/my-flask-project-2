from openai import OpenAI
import logging
import json
import os

# logging 设置
logging.basicConfig(
    filename="agent.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)

# 用环境变量里的 API KEY
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# 尝试加载旧记忆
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
        # 新API调用：chat.completions.create
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "你是一个专业的简历写作专家，请优化用户的职业简历。"},
                {"role": "assistant", "content": agent_memory},
                {"role": "user", "content": prompt}
            ]
        )

        reply = response.choices[0].message.content.strip()
        logging.info(f"AGENT OUTPUT: {reply}")

    except Exception as e:
        print(f"API调用错误: {e}")
        reply = f"抱歉，服务暂时遇到问题: {str(e)}"
        logging.error(f"API调用失败: {e}")

    # 保存记忆
    agent_memory += "\n" + reply
    with open("memory.json", "w", encoding="utf-8") as f:
        f.write(agent_memory)

    return reply


print("=== Resume Agent 已启动 ===")

# 主循环
try:
    while True:
        content = input("> 你想让简历怎么写？\n> ")
        if content.lower() in ["exit", "quit"]:
            print("=== Agent 退出 ===")
            break
        answer = think_and_write_resume(content)
        print("\nAgent: ", answer, "\n")

except KeyboardInterrupt:
    print("\n=== 程序中断 ===")

