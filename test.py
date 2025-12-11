import requests
import json


def get_completion(api_key, prompt, model="deepseek-v3", temperature=0.7, max_tokens=1000):
    """
    调用豆包DeepSeek-V3 API获取完成文本

    参数:
    api_key (str): 你的豆包API密钥
    prompt (str): 提示文本
    model (str): 模型名称，默认为"deepseek-v3"
    temperature (float): 控制随机性，范围从0到2，默认0.7
    max_tokens (int): 生成的最大token数，默认1000

    返回:
    str: 模型生成的文本
    """
    # API端点URL
    url = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"  # 假设的URL，实际URL请参考豆包文档

    # 请求头
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }

    # 请求体
    payload = {
        "model": model,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": temperature,
        "max_tokens": max_tokens
    }

    try:
        # 发送请求
        response = requests.post(url, headers=headers, data=json.dumps(payload))

        # 检查响应状态码
        if response.status_code == 200:
            return response.json()["choices"][0]["message"]["content"]
        else:
            print(f"请求失败，状态码: {response.status_code}")
            print(f"错误信息: {response.text}")
            return None

    except Exception as e:
        print(f"发生异常: {e}")
        return None


# 使用示例
if __name__ == "__main__":
    # 请替换为你的实际API密钥
    api_key = "d4b21792-4caa-4b2a-92f6-987ef19ab902"

    # 示例提示
    prompt = "请介绍一下Python的asyncio库"

    # 调用API
    result = get_completion(api_key, prompt)

    if result:
        print("模型返回结果:")
        print(result)