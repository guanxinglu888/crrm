"""
CRM客户管理模块 Locust 性能测试
模拟多用户并发访问客户列表、详情、搜索、统计等操作

使用方式：
  # Web UI模式
  locust -f tests/performance/locustfile_customer.py
  
  # 命令行模式（50用户，每秒启动5个，运行5分钟）
  locust -f tests/performance/locustfile_customer.py --headless --users 50 --spawn-rate 5 --run-time 5m
"""
from locust import HttpUser, task, between
import random


class CustomerUser(HttpUser):
    """客户操作用户模拟"""
    
    wait_time = between(1, 3)
    
    def on_start(self):
        """用户启动时登录获取token"""
        self.client.verify = False
        
        response = self.client.post("/api/auth/login", json={
            "username": "admin",
            "password": "admin123"
        })
        
        if response.status_code == 200:
            data = response.json()
            if data.get("code") == 200 and data.get("data"):
                self.token = data["data"].get("access_token", "")
                self.user_id = data["data"].get("user", {}).get("id", 1)
            else:
                self.token = ""
                self.user_id = 1
        else:
            self.token = ""
            self.user_id = 1
        
        self.headers = {
            "Authorization": f"Bearer {self.token}" if self.token else "",
            "Content-Type": "application/json"
        }
    
    @task(3)
    def list_customers(self):
        """查看客户列表 - 高频操作（60%请求）"""
        page = random.randint(1, 5)
        size = random.choice([10, 20, 50])
        
        with self.client.get(
            "/api/customer/list",
            headers=self.headers,
            params={"page": page, "size": size},
            name="/api/customer/list"
        ) as response:
            if response.status_code == 200:
                assert response.json().get("code") == 200
    
    @task(2)
    def search_customers(self):
        """搜索客户 - 中频操作（30%请求）"""
        keywords = ["科技", "公司", "网络", "信息", "软件", "有限"]
        keyword = random.choice(keywords)
        
        with self.client.get(
            "/api/customer/list",
            headers=self.headers,
            params={"keyword": keyword, "page": 1, "size": 20},
            name="/api/customer/search [keyword]"
        ):
            pass
    
    @task(1)
    def get_customer_detail(self):
        """查看客户详情 - 低频操作（10%请求）"""
        customer_id = random.randint(1, 100)
        
        with self.client.get(
            f"/api/customer/{customer_id}",
            headers=self.headers,
            name="/api/customer/detail [id]"
        ) as response:
            if response.status_code == 404:
                pass
            elif response.status_code == 200:
                assert response.json().get("code") == 200
    
    @task(2)
    def get_customer_stats(self):
        """获取客户统计数据 - 中频操作"""
        with self.client.get(
            "/api/customer/stats",
            headers=self.headers,
            name="/api/customer/stats"
        ) as response:
            if response.status_code == 200:
                data = response.json().get("data", {})
                assert "total" in data or "private" in data
    
    @task(1)
    def get_introducer_stats(self):
        """获取介绍人业绩统计 - 低频操作"""
        year = random.choice([2024, 2025, 2026])
        
        with self.client.get(
            "/api/customer/introducer-stats",
            headers=self.headers,
            params={"year": year},
            name="/api/customer/introducer-stats"
        ):
            pass
