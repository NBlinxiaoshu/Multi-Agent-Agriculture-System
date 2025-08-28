import json
import re

def extract_decision(llm_output: str) -> dict:
    try:
        match = re.search(r"\{.*?\}", llm_output, re.DOTALL)
        if match:
            return json.loads(match.group())
    except Exception as e:
        print("解析失败:", e)
    return {"error": "无法解析LLM输出", "raw": llm_output}