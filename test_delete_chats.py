"""
测试删除历史会话接口
用于验证 DELETE /v1/chats/ 接口是否正常工作
"""

import requests
import json
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class TestDeleteChats:
    """测试删除历史会话功能"""
    
    def __init__(self, base_url="http://localhost:8000"):
        """
        初始化测试类
        
        Args:
            base_url: API服务地址，默认为 http://localhost:8000
        """
        self.base_url = base_url
        # 从环境变量获取测试token
        valid_tokens_str = os.environ.get("VALID_TOKENS", "")
        self.test_token = None
        
        if valid_tokens_str:
            try:
                # 尝试JSON格式解析
                tokens = json.loads(valid_tokens_str)
                if tokens:
                    self.test_token = tokens[0]
            except json.JSONDecodeError:
                # 尝试逗号分隔格式
                tokens = [t.strip() for t in valid_tokens_str.split(',') if t.strip()]
                if tokens:
                    self.test_token = tokens[0]
        
        if not self.test_token:
            print("⚠️  警告: 未找到有效的测试token，部分测试可能失败")
            print("请在 .env 文件中设置 VALID_TOKENS")
    
    def test_delete_all_chats(self):
        """测试删除所有历史会话"""
        print("\n" + "="*60)
        print("🧪 测试: 删除所有历史会话")
        print("="*60)
        
        url = f"{self.base_url}/v1/chats/"
        headers = {
            "Authorization": f"Bearer {self.test_token}",
            "Content-Type": "application/json"
        }
        
        print(f"\n📡 发送请求: DELETE {url}")
        print(f"🔑 使用Token: {self.test_token[:10] if self.test_token else 'None'}...")
        
        try:
            response = requests.delete(url, headers=headers)
            print(f"\n📥 响应状态码: {response.status_code}")
            
            # 尝试解析JSON响应
            try:
                result = response.json()
                print(f"📦 响应内容: {json.dumps(result, indent=2, ensure_ascii=False)}")
                
                # 验证响应格式
                if response.status_code == 200:
                    if result.get("success"):
                        print("\n✅ 测试通过: 成功删除所有历史会话")
                        print(f"   消息: {result.get('message', '无')}")
                        return True
                    else:
                        print("\n⚠️  测试警告: API返回success=False")
                        print(f"   消息: {result.get('message', '无')}")
                        return False
                elif response.status_code == 401:
                    print("\n❌ 测试失败: 鉴权失败")
                    print("   请检查VALID_TOKENS配置")
                    return False
                elif response.status_code == 403:
                    print("\n❌ 测试失败: Token无效或已过期")
                    return False
                else:
                    print(f"\n❌ 测试失败: 未预期的状态码 {response.status_code}")
                    return False
                    
            except json.JSONDecodeError:
                print(f"\n❌ 测试失败: 无法解析响应JSON")
                print(f"原始响应: {response.text}")
                return False
                
        except requests.exceptions.ConnectionError:
            print("\n❌ 测试失败: 无法连接到服务器")
            print(f"   请确认服务已启动在 {self.base_url}")
            return False
        except Exception as e:
            print(f"\n❌ 测试失败: {type(e).__name__}: {e}")
            return False
    
    def test_delete_single_chat(self, chat_id=None):
        """测试删除单个会话（可选测试）"""
        if not chat_id:
            print("\n⏭️  跳过单个会话删除测试（未提供chat_id）")
            return None
            
        print("\n" + "="*60)
        print(f"🧪 测试: 删除单个会话 {chat_id}")
        print("="*60)
        
        url = f"{self.base_url}/v1/chats/{chat_id}"
        headers = {
            "Authorization": f"Bearer {self.test_token}",
            "Content-Type": "application/json"
        }
        
        print(f"\n📡 发送请求: DELETE {url}")
        
        try:
            response = requests.delete(url, headers=headers)
            print(f"\n📥 响应状态码: {response.status_code}")
            
            try:
                result = response.json()
                print(f"📦 响应内容: {json.dumps(result, indent=2, ensure_ascii=False)}")
                
                if response.status_code == 200 and result.get("success"):
                    print("\n✅ 测试通过: 成功删除单个会话")
                    return True
                else:
                    print("\n⚠️  测试结果不符合预期")
                    return False
                    
            except json.JSONDecodeError:
                print(f"\n❌ 无法解析响应: {response.text}")
                return False
                
        except Exception as e:
            print(f"\n❌ 测试失败: {e}")
            return False
    
    def test_health_check(self):
        """测试服务健康状态"""
        print("\n" + "="*60)
        print("🧪 测试: 健康检查")
        print("="*60)
        
        url = f"{self.base_url}/health"
        print(f"\n📡 发送请求: GET {url}")
        
        try:
            response = requests.get(url)
            print(f"\n📥 响应状态码: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"📦 响应内容: {json.dumps(result, indent=2, ensure_ascii=False)}")
                if result.get("status") == "healthy":
                    print("\n✅ 测试通过: 服务运行正常")
                    return True
            
            print("\n❌ 测试失败: 服务状态异常")
            return False
            
        except Exception as e:
            print(f"\n❌ 测试失败: {e}")
            return False
    
    def run_all_tests(self, test_chat_id=None):
        """运行所有测试"""
        print("\n" + "="*60)
        print("🚀 开始运行删除历史会话测试套件")
        print("="*60)
        print(f"🌐 测试服务: {self.base_url}")
        
        results = []
        
        # 1. 健康检查
        results.append(("健康检查", self.test_health_check()))
        
        # 2. 删除所有历史会话
        results.append(("删除所有历史会话", self.test_delete_all_chats()))
        
        # 3. 删除单个会话（可选）
        if test_chat_id:
            results.append(("删除单个会话", self.test_delete_single_chat(test_chat_id)))
        
        # 输出测试结果汇总
        print("\n" + "="*60)
        print("📊 测试结果汇总")
        print("="*60)
        
        passed = 0
        failed = 0
        skipped = 0
        
        for name, result in results:
            if result is True:
                status = "✅ PASS"
                passed += 1
            elif result is False:
                status = "❌ FAIL"
                failed += 1
            else:
                status = "⏭️  SKIP"
                skipped += 1
            
            print(f"{status} - {name}")
        
        print("\n" + "-"*60)
        print(f"总计: {len(results)} | 通过: {passed} | 失败: {failed} | 跳过: {skipped}")
        print("="*60 + "\n")
        
        return passed, failed, skipped


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="测试删除历史会话接口")
    parser.add_argument(
        "--base-url",
        default="http://localhost:8000",
        help="API服务地址（默认: http://localhost:8000）"
    )
    parser.add_argument(
        "--chat-id",
        default=None,
        help="要测试删除的单个会话ID（可选）"
    )
    parser.add_argument(
        "--token",
        default=None,
        help="测试用的Bearer Token（可选，默认从.env读取）"
    )
    
    args = parser.parse_args()
    
    # 创建测试实例
    tester = TestDeleteChats(base_url=args.base_url)
    
    # 如果命令行提供了token，使用命令行的
    if args.token:
        tester.test_token = args.token
    
    # 运行所有测试
    tester.run_all_tests(test_chat_id=args.chat_id)


if __name__ == "__main__":
    main()
