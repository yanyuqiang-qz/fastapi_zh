import jwt
from passlib.context import CryptContext
from typing import Optional
from datetime import datetime,timedelta
import os
import httpx
from .pymodel import Monnshot

#先获取到身份认证需要使用到的配置
SECRET_KEY=os.getenv('SECRET_KEY')
ALGORITHM=os.getenv('ALGORITHM')

#再获取调用大模型需要使用的配置
MOONSHOT_API_KEY=os.getenv('MOONSHOT_API_KEY')
MOONSHOT_URL=os.getenv('MOONSHOT_URL')

#先将哈希密码的创建一下
pass_wod=CryptContext(
    schemes=['bcrypt'],
    deprecated='auto'
)

#创建jwt身份认证使用的函数
def jwt_response(data:dict,expires_delta:Optional[timedelta]=None)->str:
    to_encode=data.copy()
    if expires_delta:
        expires=datetime.utcnow()+expires_delta
    else:
        expires=datetime.utcnow()+timedelta(minutes=30)
    to_encode.update({'exp':expires})
    return jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)

#发送请求调用大模型的函数
def decode_msg(rep:Monnshot):
    if not MOONSHOT_API_KEY:
        raise ValueError('没有配置大模型的APIKEY')
    with httpx.Client(timeout=30) as client:
        response = client.post(
            MOONSHOT_URL,
            headers={"Authorization": f"Bearer {MOONSHOT_API_KEY}"},
            json={
                "model": "moonshot-v1-8k",
                "messages": [{"role": "user", "content": rep.msg}],
                "temperature": rep.temperature,
                "max_tokens": rep.max_tokens,
            }
        )
        # 修复：正确解析 JSON，并兼容不同返回结构
        if response.status_code != 200:
            return f"请求失败: {response.status_code} {response.text}"
        try:
            data = response.json()
        except Exception as e:
            return f"解析响应失败: {e}"
        # 优先使用 OpenAI/Moonshot 常见结构
        try:
            return data["choices"][0]["message"]["content"]
        except Exception:
            pass
        # 兼容另一种字段名（messages）
        try:
            return data.get("choices", [{}])[0].get("messages", {}).get("content", "")
        except Exception:
            pass
        # 如果还是无法解析，回退为文本内容或原始数据
        return data.get("output_text") or data.get("text") or str(data)