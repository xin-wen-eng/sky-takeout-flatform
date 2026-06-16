#!/usr/bin/env python3
"""
菜品管理 API 测试脚本
演示如何使用新增菜品功能
"""

import requests
import json
from typing import Optional
from datetime import datetime

BASE_URL = "http://127.0.0.1:8000/api/v1"

class DishAPIClient:
    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url
        self.token: Optional[str] = None
        self.session = requests.Session()
    
    def login(self, username: str, password: str) -> dict:
        """员工登录，获取 token"""
        response = self.session.post(
            f"{self.base_url}/admin/employee/login",
            json={"username": username, "password": password}
        )
        response.raise_for_status()
        data = response.json()
        if data["code"] == 1:
            self.token = data["data"]["token"]
            print(f"✅ 登录成功！Token: {self.token[:50]}...")
            return data["data"]
        else:
            raise Exception(f"登录失败: {data['msg']}")
    
    def _get_headers(self) -> dict:
        """获取请求头"""
        if not self.token:
            raise Exception("未登录，请先调用 login()")
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
    
    def create_dish(self, name: str, category_id: int, price: float, 
                   image: str, description: str = "", flavors: list = None) -> dict:
        """新增菜品"""
        payload = {
            "name": name,
            "categoryId": category_id,
            "price": str(price),
            "image": image,
            "description": description,
            "flavors": flavors or []
        }
        response = self.session.post(
            f"{self.base_url}/admin/dish",
            json=payload,
            headers=self._get_headers()
        )
        response.raise_for_status()
        data = response.json()
        if data["code"] == 1:
            print(f"✅ 菜品创建成功！ID: {data['data']['id']}, 名称: {data['data']['name']}")
            return data["data"]
        else:
            raise Exception(f"创建失败: {data['msg']}")
    
    def create_dish_with_flavors(self, name: str, category_id: int, price: float,
                                 image: str, description: str, flavors: list) -> dict:
        """新增菜品（带风味）"""
        payload = {
            "name": name,
            "categoryId": category_id,
            "price": str(price),
            "image": image,
            "description": description,
            "flavors": [{"name": f["name"], "value": f["value"]} for f in flavors]
        }
        response = self.session.post(
            f"{self.base_url}/admin/dish",
            json=payload,
            headers=self._get_headers()
        )
        response.raise_for_status()
        data = response.json()
        if data["code"] == 1:
            print(f"✅ 菜品创建成功！ID: {data['data']['id']}")
            print(f"   名称: {data['data']['name']}")
            print(f"   价格: ¥{data['data']['price']}")
            print(f"   风味数: {len(data['data']['flavors'])}")
            return data["data"]
        else:
            raise Exception(f"创建失败: {data['msg']}")
    
    def list_dishes(self, page: int = 1, page_size: int = 10) -> dict:
        """查询菜品列表"""
        response = self.session.get(
            f"{self.base_url}/admin/dish/page",
            params={"page": page, "pageSize": page_size},
            headers=self._get_headers()
        )
        response.raise_for_status()
        data = response.json()
        if data["code"] == 1:
            total = data["data"]["total"]
            dishes = data["data"]["records"]
            print(f"📋 共有 {total} 个菜品，本页显示 {len(dishes)} 个")
            return data["data"]
        else:
            raise Exception(f"查询失败: {data['msg']}")
    
    def get_dish(self, dish_id: int) -> dict:
        """查询单个菜品"""
        response = self.session.get(
            f"{self.base_url}/admin/dish/{dish_id}",
            headers=self._get_headers()
        )
        response.raise_for_status()
        data = response.json()
        if data["code"] == 1:
            dish = data["data"]
            print(f"📖 菜品信息:")
            print(f"   ID: {dish['id']}")
            print(f"   名称: {dish['name']}")
            print(f"   分类: {dish['categoryName']}")
            print(f"   价格: ¥{dish['price']}")
            print(f"   描述: {dish['description']}")
            print(f"   状态: {'上架' if dish['status'] == 1 else '下架'}")
            return dish
        else:
            raise Exception(f"查询失败: {data['msg']}")
    
    def list_categories(self) -> dict:
        """查询分类列表"""
        response = self.session.get(
            f"{self.base_url}/admin/category/list",
            headers=self._get_headers()
        )
        response.raise_for_status()
        data = response.json()
        if data["code"] == 1:
            categories = data["data"]
            print(f"📂 共有 {len(categories)} 个分类")
            for cat in categories:
                print(f"   - ID: {cat['id']}, 名称: {cat['name']}")
            return categories
        else:
            raise Exception(f"查询失败: {data['msg']}")


def main():
    """主测试函数"""
    client = DishAPIClient()
    
    print("=" * 50)
    print("🍽️  菜品管理 API 测试")
    print("=" * 50)
    
    # 1. 登录
    print("\n[1] 执行员工登录...")
    try:
        client.login("admin", "123456")
    except Exception as e:
        print(f"❌ 登录失败: {e}")
        return
    
    # 2. 查询分类
    print("\n[2] 查询可用的菜品分类...")
    try:
        categories = client.list_categories()
        if not categories:
            print("⚠️  没有可用的分类，请先创建分类")
            return
        category_id = categories[0]["id"]
    except Exception as e:
        print(f"❌ 查询分类失败: {e}")
        return
    
    # 3. 创建简单菜品
    print("\n[3] 创建简单菜品...")
    try:
        timestamp = datetime.now().strftime("%H%M%S")
        dish1 = client.create_dish(
            name=f"宫保鸡丁_{timestamp}",
            category_id=category_id,
            price=32.00,
            image="https://img.example.com/gongbao.jpg",
            description="川菜经典，鸡丁鲜嫩，花生脆香"
        )
    except Exception as e:
        print(f"❌ 创建失败: {e}")
        return
    
    # 4. 创建带风味的菜品
    print("\n[4] 创建带风味的菜品...")
    try:
        timestamp = datetime.now().strftime("%H%M%S")
        dish2 = client.create_dish_with_flavors(
            name=f"红油小面_{timestamp}",
            category_id=category_id,
            price=12.00,
            image="https://img.example.com/xiaomian.jpg",
            description="重庆特色小吃，麻辣开胃",
            flavors=[
                {"name": "辣度", "value": "微辣|中辣|重辣"},
                {"name": "配菜", "value": "豆芽|青菜|鸡蛋"}
            ]
        )
    except Exception as e:
        print(f"❌ 创建失败: {e}")
        return
    
    # 5. 查询菜品列表
    print("\n[5] 查询菜品列表...")
    try:
        client.list_dishes()
    except Exception as e:
        print(f"❌ 查询失败: {e}")
        return
    
    # 6. 查询单个菜品
    print(f"\n[6] 查询菜品详情 (ID: {dish1['id']})...")
    try:
        client.get_dish(dish1["id"])
    except Exception as e:
        print(f"❌ 查询失败: {e}")
        return
    
    print("\n" + "=" * 50)
    print("✅ 所有测试完成！")
    print("=" * 50)


if __name__ == "__main__":
    main()
