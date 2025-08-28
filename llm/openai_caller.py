# llm/chatglm_caller.py
import requests
import concurrent.futures
import time
from requests.exceptions import RequestException

# ✅ 使用你提供的 URL 和 API Key
API_URL = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
API_KEYS = [
    "8ea2e688f25f4686b0289f48acd49597.NfV3NyQDNEVvWGAv",
    "f2ee26a2040b4ffd897e5fc8a95565c1.CoX7jcIlCVCydk6a"
]

def call_llm_with_key(prompt: str, api_key: str, retries: int = 3, delay: int = 5) -> str:
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }

    payload = {
        "model": "GLM-4-Flash-250414",
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7,
        "top_p": 0.9
    }

    for attempt in range(retries):
        try:
            response = requests.post(API_URL, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]
        except RequestException as e:
            print(f"ChatGLM 调用失败 (API Key: {api_key}, 尝试 {attempt + 1}/{retries}): {e}")
            if attempt < retries - 1:
                time.sleep(delay)  # 等待一段时间后重试
            else:
                print("重试次数已用尽，返回空字符串。")
                return ""

def call_llm_parallel(prompt: str) -> list:
    with concurrent.futures.ThreadPoolExecutor() as executor:
        futures = [executor.submit(call_llm_with_key, prompt, api_key) for api_key in API_KEYS]
        results = [future.result() for future in concurrent.futures.as_completed(futures)]
    return results