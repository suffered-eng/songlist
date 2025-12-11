# export ARK_API_KEY="84de89d0-d4f3-48e2-90f0-b425e47b190d"

import os
from volcenginesdkarkruntime import Ark

# 请确保您已将 API Key 存储在环境变量 ARK_API_KEY 中
# 初始化Ark客户端，从环境变量中读取您的API Key
client = Ark(
    # 此为默认路径，您可根据业务所在地域进行配置
    base_url="https://ark.cn-beijing.volces.com/api/v3",
    # 从环境变量中获取您的 API Key。此为默认方式，您可根据需要进行修改
    api_key=os.environ.get("ARK_API_KEY"),
)

# Non-streaming:
print("----- standard request -----")
completion = client.chat.completions.create(
   # 您可以前往 在线推理页 创建接入点后进行使用
    model="<YOUR_ENDPOINT_ID>",
    messages=[
        {"role": "system", "content": "你叫豆包，是由字节跳动开发的AI。"},
        {"role": "user", "content": "你好"},
    ],
    # 免费开启推理会话应用层加密，访问 https://www.volcengine.com/docs/82379/1389905 了解更多
    extra_headers={'x-is-encrypted': 'true'},
    temperature=1,
    top_p=0.7,
    max_tokens=4096,
    frequency_penalty=0,
)
print(completion.choices[0].message.content)

# Streaming:
print("----- streaming request -----")
stream = client.chat.completions.create(
    model="<YOUR_ENDPOINT_ID>",
    messages=[
        {"role": "system", "content": "你叫豆包，是由字节跳动开发的AI。"},
        {"role": "user", "content": "你好"},
    ],

    extra_headers={'x-is-encrypted': 'true'},
    temperature=1,
    top_p=0.7,
    max_tokens=4096,
    frequency_penalty=0,
    # 响应内容是否流式返回
    stream=True,
)
for chunk in stream:
    if not chunk.choices:
        continue
    print(chunk.choices[0].delta.content, end="")
print()