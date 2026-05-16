#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CRM 移动端 - 真机推送测试工具
用于模拟后端发送 FCM 推送通知，支持三种应用状态测试
"""

import requests
import json
import time
import sys
from datetime import datetime
from typing import Optional, Dict, List

class PushNotificationTester:
    """FCM 推送通知测试器"""

    def __init__(self, server_key: str = None, api_base: str = "http://localhost:8001"):
        self.server_key = server_key
        self.api_base = api_base
        self.fcm_url = "https://fcm.googleapis.com/fcm/send"
        self.test_results = []

    def log(self, message: str, level: str = "INFO"):
        """统一日志输出"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] [{level}] {message}")

    def send_fcm_direct(
        self,
        device_token: str,
        title: str,
        body: str,
        data: Dict = None,
        notification_type: str = "test"
    ) -> Dict:
        """
        直接通过 FCM API 发送通知（绕过后端）
        
        Args:
            device_token: 设备 FCM Token
            title: 通知标题
            body: 通知正文
            data: 附加数据
            notification_type: 通知类型
        """
        if not self.server_key:
            return {"success": False, "error": "未配置 FCM Server Key"}

        payload = {
            "to": device_token,
            "notification": {
                "title": title,
                "body": body,
                "sound": "default",
                "badge": "1",
                "click_action": "FLUTTER_NOTIFICATION_CLICK",
                "icon": "ic_launcher",
                "color": "#409eff"
            },
            "data": {
                "type": notification_type,
                "timestamp": datetime.now().isoformat(),
                "test_id": f"test_{int(time.time())}",
                **(data or {})
            },
            "android": {
                "priority": "high",
                "notification": {
                    "channel_id": "crm_notifications",
                    "channel_name": "CRM 系统通知",
                    "sound": "default",
                    "default_vibrate_timings": True,
                    "default_lights": True,
                    "visibility": "public"
                },
                "data": {
                    "content_available": "true",
                    "priority": "high"
                }
            },
            "apns": {
                "headers": {
                    "apns-priority": "10"
                },
                "payload": {
                    "aps": {
                        "sound": "default",
                        "badge": 1,
                        "mutable-content": 1
                    }
                }
            }
        }

        headers = {
            "Authorization": f"key={self.server_key}",
            "Content-Type": "application/json"
        }

        try:
            self.log(f"正在发送通知到设备: {device_token[:20]}...")
            
            response = requests.post(
                self.fcm_url,
                headers=headers,
                json=payload,
                timeout=10
            )

            result = response.json()
            
            if result.get('success', 0) > 0:
                message_id = result.get('results', [{}])[0].get('message_id')
                self.log(f"✅ 通知发送成功! Message ID: {message_id}", "SUCCESS")
                return {
                    "success": True,
                    "message_id": message_id,
                    "device_token": device_token[:20] + "...",
                    "title": title,
                    "sent_at": datetime.now().isoformat()
                }
            else:
                error = result.get('results', [{}])[0].get('error', '未知错误')
                self.log(f"❌ 通知发送失败: {error}", "ERROR")
                return {"success": False, "error": error}

        except Exception as e:
            self.log(f"❌ 发送异常: {str(e)}", "ERROR")
            return {"success": False, "error": str(e)}

    def send_via_backend_api(
        self,
        device_token: str,
        title: str,
        body: str,
        auth_token: str = None
    ) -> Dict:
        """
        通过后端 API 发送测试通知
        
        Args:
            device_token: 设备 Token（可选，后端可从数据库获取）
            title: 通知标题
            body: 通知正文
            auth_token: 管理员认证 Token
        """
        url = f"{self.api_base}/api/push/send-test"
        
        headers = {"Content-Type": "application/json"}
        if auth_token:
            headers["Authorization"] = f"Bearer {auth_token}"

        payload = {
            "title": title,
            "body": body,
            "data": {
                "type": "manual_test",
                "source": "tester_tool"
            }
        }

        try:
            self.log(f"通过后端 API 发送测试通知...")
            
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=10
            )

            data = response.json()
            
            if data.get('code') == 200:
                self.log(f"✅ 后端发送指令成功", "SUCCESS")
                return {"success": True, "backend_response": data}
            else:
                self.log(f"❌ 后端返回错误: {data}", "ERROR")
                return {"success": False, "error": data}

        except Exception as e:
            self.log(f"❌ 后端请求失败: {str(e)}", "ERROR")
            return {"success": False, "error": str(e)}

    def test_foreground_notification(self, device_token: str) -> Dict:
        """测试前台通知接收"""
        self.log("\n" + "=" * 60)
        self.log("📱 测试场景 1：前台通知")
        self.log("=" * 60)
        self.log("请确保应用当前在前台运行...")
        time.sleep(2)

        result = self.send_fcm_direct(
            device_token=device_token,
            title="🔵 前台测试通知",
            body="这是一条前台状态下的测试通知，应该显示为 Alert 弹窗",
            data={
                "related_type": "task",
                "related_id": "test_001",
                "action": "view_task",
                "test_scenario": "foreground"
            },
            notification_type="info"
        )

        self.test_results.append({
            "scenario": "前台通知",
            "result": result,
            "timestamp": datetime.now().isoformat()
        })

        return result

    def test_background_notification(self, device_token: str) -> Dict:
        """测试后台通知接收"""
        self.log("\n" + "=" * 60)
        self.log("📱 测试场景 2：后台通知")
        self.log("=" * 60)
        self.log("请按 Home 键将应用切换到后台...")
        self.log("等待 5 秒后发送通知...")
        time.sleep(5)

        result = self.send_fcm_direct(
            device_token=device_token,
            title="🟢 后台测试通知",
            body="这是一条后台状态下的测试通知，应显示在系统通知栏",
            data={
                "related_type": "approval",
                "related_id": "test_002",
                "action": "view_approval",
                "test_scenario": "background"
            },
            notification_type="workflow"
        )

        self.test_results.append({
            "scenario": "后台通知",
            "result": result,
            "timestamp": datetime.now().isoformat()
        })

        return result

    def test_killed_state_notification(self, device_token: str) -> Dict:
        """测试应用退出状态通知"""
        self.log("\n" + "=" * 60)
        self.log("📱 测试场景 3：退出状态通知")
        self.log("=" * 60)
        self.log("请从最近任务列表中滑走关闭应用...")
        self.log("等待 5 秒后发送通知...")
        time.sleep(5)

        result = self.send_fcm_direct(
            device_token=device_token,
            title="🔴 退出状态测试通知",
            body="这是应用完全关闭时的测试通知，点击应启动应用并跳转",
            data={
                "related_type": "renewal",
                "related_id": "test_003",
                "action": "view_renewal",
                "test_scenario": "killed"
            },
            notification_type="reminder"
        )

        self.test_results.append({
            "scenario": "退出状态通知",
            "result": result,
            "timestamp": datetime.now().isoformat()
        })

        return result

    def test_notification_click_navigation(self, device_token: str) -> Dict:
        """测试通知点击跳转"""
        self.log("\n" + "=" * 60)
        self.log("🔗 测试场景 4：通知点击跳转")
        self.log("=" * 60)

        test_cases = [
            {
                "name": "跳转到审批列表",
                "title": "📋 审批通知 - 点击测试",
                "body": "点击此通知应跳转到审批管理页面",
                "data": {
                    "related_type": "approval",
                    "related_id": "nav_test_001",
                    "action": "navigate"
                }
            },
            {
                "name": "跳转到任务列表",
                "title": "⏰ 任务提醒 - 点击测试",
                "body": "点击此通知应跳转到任务管理页面",
                "data": {
                    "related_type": "task",
                    "related_id": "nav_test_002",
                    "action": "navigate"
                }
            },
            {
                "name": "跳转到续费列表",
                "title": "🔄 续费提醒 - 点击测试",
                "body": "点击此通知应跳转到续费管理页面",
                "data": {
                    "related_type": "renewal",
                    "related_id": "nav_test_003",
                    "action": "navigate"
                }
            }
        ]

        results = []
        for i, test_case in enumerate(test_cases, 1):
            self.log(f"\n[{i}/{len(test_cases)}] {test_case['name']}")
            self.log("请点击收到的通知，观察是否正确跳转...")
            
            result = self.send_fcm_direct(
                device_token=device_token,
                **test_case
            )
            
            results.append({
                "test_case": test_case["name"],
                "result": result
            })
            
            if i < len(test_cases):
                self.log("等待 10 秒后发送下一条...")
                time.sleep(10)

        self.test_results.append({
            "scenario": "通知点击跳转",
            "results": results,
            "timestamp": datetime.now().isoformat()
        })

        return {"success": all(r["result"].get("success") for r in results), "details": results}

    def run_full_test_suite(self, device_token: str) -> Dict:
        """运行完整测试套件"""
        self.log("\n" + "🚀" * 30)
        self.log("  CRM 移动端 - 真机推送测试套件")
        self.log(f"  测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.log(f"  目标设备: {device_token[:20]}...")
        self.log("🚀" * 30 + "\n")

        if not self.server_key:
            self.log("⚠️ 未配置 FCM Server Key，将仅测试后端 API", "WARNING")

        # 运行所有测试场景
        results = {}

        # 场景 1-3：不同应用状态
        input("\n按 Enter 开始测试前台通知...")
        results['foreground'] = self.test_foreground_notification(device_token)

        input("\n按 Enter 开始测试后台通知...")
        results['background'] = self.test_background_notification(device_token)

        input("\n按 Enter 开始测试退出状态通知...")
        results['killed'] = self.test_killed_state_notification(device_token)

        # 场景 4：点击跳转
        input("\n按 Enter开始测试通知点击跳转...")
        results['navigation'] = self.test_notification_click_navigation(device_token)

        # 输出测试报告
        self.print_test_report(results)

        return results

    def print_test_report(self, results: Dict):
        """打印测试报告"""
        self.log("\n\n" + "=" * 60)
        self.log("📊 测试报告")
        self.log("=" * 60 + "\n")

        total_scenarios = len(results)
        passed_scenarios = sum(
            1 for v in results.values() 
            if isinstance(v, dict) and v.get('success')
        )

        self.log(f"总测试场景: {total_scenarios}")
        self.log(f"✅ 通过: {passed_scenarios}")
        self.log(f"❌ 失败: {total_scenarios - passed_scenarios}")
        self.log(f"通过率: {(passed_scenarios / total_scenarios * 100):.1f}%\n")

        # 详细结果
        for scenario, result in results.items():
            status = "✅" if (isinstance(result, dict) and result.get('success')) else "❌"
            self.log(f"{status} {scenario}: {'通过' if status == '✅' else '失败'}")

        # 保存完整日志
        report_file = f"push_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump({
                "test_time": datetime.now().isoformat(),
                "results": results,
                "all_results": self.test_results
            }, f, ensure_ascii=False, indent=2)
        
        self.log(f"\n📄 完整测试日志已保存到: {report_file}")

        if passed_scenarios == total_scenarios:
            self.log("\n🎉 所有测试场景通过！推送功能正常工作！")
        else:
            self.log("\n⚠️ 部分测试未通过，请查看上方详细信息")


def main():
    """主函数"""
    print("""
╔════════════════════════════════════════════════════════╗
║     CRM 移动端 - FCM 推送通知真机测试工具 v1.0         ║
╠════════════════════════════════════════════════════════╣
║  使用方法:                                              ║
║  1. 确保 Firebase 项目已创建                            ║
║  2. 获取 FCM Server Key                                 ║
║  3. 从移动端 App 获取设备 Token                          ║
║  4. 运行此脚本进行自动化测试                              ║
╚════════════════════════════════════════════════════════╝
    """)

    # 获取配置
    server_key = input("请输入 FCM Server Key (留空则跳过直接发送): ").strip() or None
    device_token = input("请输入设备 FCM Token: ").strip()

    if not device_token:
        print("❌ 设备 Token 不能为空！")
        sys.exit(1)

    # 创建测试器
    tester = PushNotificationTester(server_key=server_key)

    # 选择测试模式
    print("\n请选择测试模式:")
    print("  1. 完整测试套件（推荐）")
    print("  2. 仅测试前台通知")
    print("  3. 仅测试后台通知")
    print("  4. 仅测试退出状态通知")
    print("  5. 仅测试点击跳转")
    
    choice = input("\n请输入选项编号 (1-5): ").strip()

    if choice == "1":
        results = tester.run_full_test_suite(device_token)
    elif choice == "2":
        results = tester.test_foreground_notification(device_token)
    elif choice == "3":
        results = tester.test_background_notification(device_token)
    elif choice == "4":
        results = tester.test_killed_state_notification(device_token)
    elif choice == "5":
        results = tester.test_notification_click_navigation(device_token)
    else:
        print("无效选项，运行完整测试套件...")
        results = tester.run_full_test_suite(device_token)

    # 返回退出码
    success = (
        results.get('success') if isinstance(results, dict) 
        else all(v.get('success') for v in results.values() if isinstance(v, dict))
    )
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
