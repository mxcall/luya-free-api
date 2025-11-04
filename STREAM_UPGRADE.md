# 流式返回改造说明

## 问题描述
原项目使用同步的 `requests` 库处理流式响应，在 FastAPI 异步环境中会阻塞事件循环，导致无法实现真正的流式返回。

## 解决方案
将同步的 `requests` 库改为异步的 `httpx` 库处理流式请求。

## 主要修改

### 1. 添加依赖
在 `requirements.txt` 中添加：
```
httpx>=0.27.0
```

### 2. 导入 httpx
在 `qwen_reverse_fastapi.py` 中添加导入：
```python
import httpx
```

### 3. 修改 QwenClient 类

#### 3.1 添加异步客户端
在 `__init__` 方法中添加：
```python
self.async_client = None  # 异步HTTP客户端
```

#### 3.2 添加获取异步客户端的方法
```python
async def _get_async_client(self) -> httpx.AsyncClient:
    """获取或创建异步HTTP客户端"""
    if self.async_client is None:
        headers = dict(self.session.headers)
        cookies = {}
        for cookie in self.session.cookies:
            cookies[cookie.name] = cookie.value
        
        self.async_client = httpx.AsyncClient(
            headers=headers,
            cookies=cookies,
            timeout=300.0,  # 5分钟超时
            follow_redirects=True
        )
    return self.async_client
```

#### 3.3 修改流式处理逻辑
将 `chat_completions` 和 `multimodal_chat_completions` 方法中的流式处理从：
```python
# 旧代码（同步）
with self.session.post(url, json=payload, headers=headers, stream=True) as r:
    for line in r.iter_lines(decode_unicode=True):
        # 处理流式数据
```

改为：
```python
# 新代码（异步）
client = await self._get_async_client()
async with client.stream('POST', url, json=payload, headers=headers) as response:
    async for line in response.aiter_lines():
        # 处理流式数据
```

## 安装依赖

运行以下命令安装新依赖：
```bash
pip install httpx
```

或者：
```bash
pip install -r requirements.txt
```

## 测试

### 1. 启动服务
```bash
python qwen_reverse_fastapi.py
```

### 2. 运行测试脚本
```bash
python test_stream.py
```

测试脚本会分别测试：
- ✅ 流式聊天（stream=True）
- ✅ 非流式聊天（stream=False）

### 3. 手动测试
使用 curl 测试流式返回：

```bash
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "model": "qwen3",
    "messages": [{"role": "user", "content": "你好"}],
    "stream": true
  }'
```

## 主要改进

1. **真正的异步流式返回**：使用 `httpx` 异步客户端，不会阻塞事件循环
2. **更好的性能**：异步处理可以同时处理多个请求
3. **保持兼容性**：非流式请求仍使用同步 `requests`，保证稳定性
4. **统一错误处理**：使用 `httpx.HTTPError` 替代 `requests.exceptions.RequestException`

## 注意事项

1. 确保 Python 版本 >= 3.7（支持 async/await）
2. 如果使用了 API 鉴权（VALID_TOKENS），请在测试脚本中设置正确的 token
3. 异步客户端会复用，提高性能
4. 流式响应超时设置为 300 秒（5分钟），可根据需要调整

## 技术细节

### 为什么使用 httpx？
- ✅ 原生支持异步操作
- ✅ API 设计与 requests 类似，易于迁移
- ✅ 支持 HTTP/2
- ✅ 更好的流式处理性能
- ✅ 与 FastAPI 异步生态集成良好

### 流式响应格式
遵循 Server-Sent Events (SSE) 格式：
```
data: {"id": "chatcmpl-xxx", "object": "chat.completion.chunk", ...}

data: {"id": "chatcmpl-xxx", "object": "chat.completion.chunk", ...}

data: [DONE]
```

## 问题排查

### 1. 如果流式返回仍然不工作
- 检查是否正确安装了 httpx
- 检查 Python 版本是否支持 async/await
- 查看日志中是否有错误信息

### 2. 如果出现连接超时
- 增加 `timeout` 参数值
- 检查网络连接
- 检查千问 API 是否正常

### 3. 如果出现鉴权错误
- 检查 `.env` 文件中的 `QWEN_AUTH_TOKEN` 是否正确
- 检查 Cookie 是否过期
- 查看启动日志中的 Cookie 健康检查信息
