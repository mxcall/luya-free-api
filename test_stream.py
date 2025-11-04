#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测试流式返回功能"""

import requests
import json
import sys

# 配置
API_BASE_URL = "http://localhost:8000"
# 如果配置了VALID_TOKENS，请在这里设置
API_TOKEN = "your-api-token-here"  # 如果没有配置鉴权，可以留空

def test_stream_chat():
    """测试流式聊天"""
    url = f"{API_BASE_URL}/v1/chat/completions"
    
    headers = {
        "Content-Type": "application/json",
    }
    
    # 如果配置了API_TOKEN，添加到headers
    if API_TOKEN and API_TOKEN != "your-api-token-here":
        headers["Authorization"] = f"Bearer {API_TOKEN}"
    
    data = {
        "model": "qwen3",
        "messages": [
            {"role": "user", "content": "请用一句话介绍一下Python编程语言"}
        ],
        "stream": True,  # 启用流式返回
        "enable_thinking": True  # 启用思考模式
    }
    
    print("🚀 开始测试流式聊天...")
    print(f"📤 请求URL: {url}")
    print(f"📝 请求内容: {data['messages'][0]['content']}")
    print(f"🧠 思考模式: {'\u5f00\u542f' if data.get('enable_thinking') else '\u5173\u95ed'}")
    print("\n💬 AI回复（流式）:")
    print("-" * 60)
    
    try:
        response = requests.post(
            url,
            headers=headers,
            json=data,
            stream=True,
            timeout=60
        )
        
        response.raise_for_status()
        
        full_content = ""
        reasoning_content = ""
        chunk_count = 0
        thinking_chunks = 0
        answer_chunks = 0
        
        # 逐块处理流式响应
        for line in response.iter_lines(decode_unicode=True):
            if line:
                # SSE格式: "data: {...}"
                if line.startswith("data: "):
                    data_str = line[6:]  # 移除 "data: " 前缀
                    
                    if data_str.strip() == "[DONE]":
                        print("\n" + "-" * 60)
                        print("✅ 流式响应完成")
                        break
                    
                    try:
                        chunk_data = json.loads(data_str)
                        chunk_count += 1
                        
                        # 提取内容
                        if "choices" in chunk_data and len(chunk_data["choices"]) > 0:
                            delta = chunk_data["choices"][0].get("delta", {})
                            
                            # 处理思考内容
                            if "reasoning_content" in delta:
                                reasoning = delta["reasoning_content"]
                                if reasoning:
                                    if thinking_chunks == 0:
                                        print("\n🧠 [思考中] ", end="", flush=True)
                                    print(reasoning, end="", flush=True)
                                    reasoning_content += reasoning
                                    thinking_chunks += 1
                            
                            # 处理答案内容
                            if "content" in delta:
                                content = delta["content"]
                                if content:
                                    if answer_chunks == 0 and reasoning_content:
                                        print("\n\n💬 [回答] ", end="", flush=True)
                                    elif answer_chunks == 0:
                                        print("💬 [回答] ", end="", flush=True)
                                    print(content, end="", flush=True)
                                    full_content += content
                                    answer_chunks += 1
                        
                    except json.JSONDecodeError as e:
                        print(f"\n⚠️ JSON解析错误: {e}")
                        print(f"原始数据: {data_str}")
        
        print(f"\n📊 统计信息:")
        print(f"   - 接收到的数据块数: {chunk_count}")
        print(f"   - 思考块数: {thinking_chunks}")
        print(f"   - 回答块数: {answer_chunks}")
        print(f"   - 思考内容长度: {len(reasoning_content)} 字符")
        print(f"   - 完整回复长度: {len(full_content)} 字符")
        
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"\n❌ 请求失败: {e}")
        return False
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_non_stream_chat():
    """测试非流式聊天（对比）"""
    url = f"{API_BASE_URL}/v1/chat/completions"
    
    headers = {
        "Content-Type": "application/json",
    }
    
    if API_TOKEN and API_TOKEN != "your-api-token-here":
        headers["Authorization"] = f"Bearer {API_TOKEN}"
    
    data = {
        "model": "qwen3",
        "messages": [
            {"role": "user", "content": "请用一句话介绍一下Python编程语言"}
        ],
        "stream": False  # 禁用流式返回
    }
    
    print("\n🚀 开始测试非流式聊天...")
    print(f"📤 请求URL: {url}")
    print(f"📝 请求内容: {data['messages'][0]['content']}")
    
    try:
        response = requests.post(
            url,
            headers=headers,
            json=data,
            timeout=60
        )
        
        response.raise_for_status()
        result = response.json()
        
        print("\n💬 AI回复（非流式）:")
        print("-" * 60)
        
        if "choices" in result and len(result["choices"]) > 0:
            content = result["choices"][0]["message"]["content"]
            print(content)
        
        print("-" * 60)
        print("✅ 非流式响应完成")
        
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"\n❌ 请求失败: {e}")
        return False
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("🧪 Qwen FastAPI 流式返回测试")
    print("=" * 60)
    
    # 测试流式
    stream_success = test_stream_chat()
    
    print("\n" + "=" * 60)
    
    # 测试非流式
    non_stream_success = test_non_stream_chat()
    
    print("\n" + "=" * 60)
    print("📋 测试总结:")
    print(f"   - 流式测试: {'✅ 通过' if stream_success else '❌ 失败'}")
    print(f"   - 非流式测试: {'✅ 通过' if non_stream_success else '❌ 失败'}")
    print("=" * 60)
    
    sys.exit(0 if (stream_success and non_stream_success) else 1)
