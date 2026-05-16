#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
设备 Token 获取辅助工具
帮助从移动端应用获取 FCM 设备 Token
"""

import json
import time
from datetime import datetime

def print_banner():
    print("""
╔════════════════════════════════════════════════════╗
║   CRM 移动端 - 设备 Token 获取工具 v1.0           ║
╠════════════════════════════════════════════════════╣
║                                                  ║
║  使用方法:                                        ║
║  1. 在移动端 App 中进入"推送设置"页面             ║
║  2. 开启推送通知开关                               ║
║  3. 复制显示的设备 Token                          ║
║  4. 粘贴到本工具中进行测试                         ║
║                                                  ║
║  或者:                                           ║
║  • 查看 Logcat 日志搜索 [FCM] 关键词              ║
║  • 查看后端数据库 device_tokens 表                 ║
║                                                  ║
╚════════════════════════════════════════════════════╝
    """)

def validate_token(token: str) -> dict:
    """
    验证设备 Token 格式是否正确
    
    Args:
        token: FCM 设备 Token 字符串
        
    Returns:
        验证结果字典
    """
    result = {
        "valid": False,
        "token": token,
        "length": len(token),
        "prefix": token[:20] if len(token) >= 20 else token,
        "issues": []
    }
    
    # 基本长度检查
    if len(token) < 100:
        result["issues"].append("Token 长度过短，可能不完整")
    elif len(token) > 200:
        result["issues"].append("Token 长度异常，可能包含额外字符")
    
    # 格式检查（FCM Token 通常以特定前缀开头）
    valid_prefixes = ['e', 'd', 'c', 'f', 'a']  # 可能的前缀
    if token[0].lower() not in valid_prefixes:
        result["issues"].append(f"异常前缀 '{token[0]}'，FCM Token 通常以 {valid_prefixes} 开头")
    
    # 字符检查（应只包含字母数字和特殊字符）
    import re
    if not re.match(r'^[a-zA-Z0-9:_-]+$', token):
        result["issues"].append("Token 包含非法字符")
    
    # 如果没有问题则标记为有效
    if not result["issues"]:
        result["valid"] = True
    
    return result

def format_token_display(token: str) -> str:
    """格式化 Token 显示（分段显示便于阅读）"""
    if len(token) <= 40:
        return token
    
    # 每 20 个字符换行显示
    chunks = [token[i:i+20] for i in range(0, len(token), 20)]
    return '\n'.join(chunks)

def save_token_to_file(token: str, filename: str = None):
    """保存 Token 到文件"""
    if not filename:
        filename = f"device_token_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(f"# CRM Mobile Device Token\n")
        f.write(f"# Generated: {datetime.now().isoformat()}\n")
        f.write(f"# Length: {len(token)} characters\n\n")
        f.write(token)
    
    return filename

def main():
    print_banner()
    
    while True:
        print("\n" + "=" * 50)
        print("请输入设备 FCM Token（输入 q 退出）:")
        print("-" * 50)
        
        token = input("> ").strip()
        
        if token.lower() == 'q':
            print("\n感谢使用！再见 👋")
            break
        
        if not token:
            print("❌ Token 不能为空！请重新输入。\n")
            continue
        
        # 验证 Token
        print("\n正在验证 Token...")
        validation = validate_token(token)
        
        print(f"\n📊 验证结果:")
        print(f"   长度: {validation['length']} 字符")
        print(f"   前缀: {validation['prefix']}...")
        
        if validation['valid']:
            print(f"   状态: ✅ 格式有效\n")
            
            # 显示格式化的 Token
            print("完整 Token:")
            print("-" * 50)
            print(format_token_display(token))
            print("-" * 50)
            
            # 询问是否保存
            save = input("\n是否保存到文件? (y/n): ").strip().lower()
            if save == 'y':
                filename = save_token_to_file(token)
                print(f"\n✅ 已保存到: {filename}")
                
                # 同时生成可直接用于测试脚本的配置
                config = {
                    "server_key": "YOUR_FCM_SERVER_KEY_HERE",
                    "device_token": token,
                    "api_base": "http://localhost:8001",
                    "note": "请将 server_key 替换为实际的 FCM Server Key"
                }
                config_file = f"test_config_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(config, f, indent=2)
                print(f"✅ 测试配置已生成: {config_file}")
                print(f"   可使用: python push_tester.py --config {config_file}")
        
        else:
            print(f"\n   状态: ❌ 发现问题:")
            for issue in validation['issues']:
                print(f"      ⚠️ {issue}")
            print("\n请检查 Token 是否复制完整，或从应用中重新获取。")
        
        print("\n")

if __name__ == "__main__":
    main()
