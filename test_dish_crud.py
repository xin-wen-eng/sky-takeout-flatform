#!/usr/bin/env python3
"""
菜品管理 API 测试脚本
演示菜品的增删改查功能
"""

import requests
from typing import Optional, List
from datetime import datetime


BASE_URL = "http://127.0.0.1:8000/api/v1"


class DishAPIClient:
    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url
        self.token: Optional[str] = None
        self.session = requests.Session()
    
    def login(self, username: str, password: str) -> dict:
        """员工登录"""
        response = self.session.post(
            f"{self.base_url}/admin/employee/login",
            json={"username": username, "password": password}
        )
        response.raise_for_status()
        data = response.json()
        if data["code"] == 1:
            self.token = data["data"]["token"]
            print(f"✅ 登录成功！员工: {data['data']['name']}")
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
    
    def get_categories(self) -> List[dict]:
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
            raise Exception(f"查询分类失败: {data['msg']}")
    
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
            dish = data["data"]
            print(f"✅ 菜品创建成功！")
            print(f"   ID: {dish['id']}, 名称: {dish['name']}, 价格: ¥{dish['price']}")
            return dish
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
            dish = data["data"]
            print(f"✅ 菜品创建成功！")
            print(f"   ID: {dish['id']}, 名称: {dish['name']}, 价格: ¥{dish['price']}, 风味: {len(dish['flavors'])}个")
            return dish
        else:
            raise Exception(f"创建失败: {data['msg']}")
    
    def list_dishes(self, page: int = 1, page_size: int = 10, name: str = None,
                   category_id: int = None, status: int = None) -> dict:
        """分页查询菜品"""
        params = {
            "page": page,
            "pageSize": page_size
        }
        if name:
            params["name"] = name
        if category_id:
            params["categoryId"] = category_id
        if status is not None:
            params["status"] = status
        
        response = self.session.get(
            f"{self.base_url}/admin/dish/page",
            params=params,
            headers=self._get_headers()
        )
        response.raise_for_status()
        data = response.json()
        if data["code"] == 1:
            total = data["data"]["total"]
            dishes = data["data"]["records"]
            print(f"📋 共有 {total} 个菜品，本页显示 {len(dishes)} 个")
            for dish in dishes:
                status_str = "⬆️ 上架" if dish["status"] == 1 else "⬇️ 下架"
                print(f"   - ID: {dish['id']:3} {dish['name']:20} ¥{dish['price']:6} [{dish['categoryName']:10}] {status_str}")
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
            print(f"📖 菜品详情 (ID: {dish['id']}):")
            print(f"   名称: {dish['name']}")
            print(f"   分类: {dish['categoryName']}")
            print(f"   价格: ¥{dish['price']}")
            print(f"   描述: {dish['description']}")
            print(f"   状态: {'上架' if dish['status'] == 1 else '下架'}")
            if dish['flavors']:
                print(f"   风味数: {len(dish['flavors'])} 个")
                for flavor in dish['flavors']:
                    print(f"      - {flavor['name']}: {flavor['value']}")
            return dish
        else:
            raise Exception(f"查询失败: {data['msg']}")
    
    def update_dish(self, dish_id: int, name: str = None, price: float = None,
                   description: str = None, image: str = None, 
                   category_id: int = None, flavors: list = None) -> dict:
        """编辑菜品"""
        payload = {"id": dish_id}
        if name:
            payload["name"] = name
        if price:
            payload["price"] = str(price)
        if description:
            payload["description"] = description
        if image:
            payload["image"] = image
        if category_id:
            payload["categoryId"] = category_id
        if flavors is not None:
            payload["flavors"] = [{"name": f["name"], "value": f["value"]} for f in flavors]
        
        response = self.session.put(
            f"{self.base_url}/admin/dish",
            json=payload,
            headers=self._get_headers()
        )
        response.raise_for_status()
        data = response.json()
        if data["code"] == 1:
            print(f"✅ 菜品更新成功！")
            return data["data"]
        else:
            raise Exception(f"更新失败: {data['msg']}")
    
    def set_dish_status(self, dish_id: int, status: int) -> dict:
        """上架/下架菜品"""
        response = self.session.post(
            f"{self.base_url}/admin/dish/status/{status}",
            params={"id": dish_id},
            headers=self._get_headers()
        )
        response.raise_for_status()
        data = response.json()
        if data["code"] == 1:
            status_str = "上架" if status == 1 else "下架"
            print(f"✅ 菜品已{status_str}！")
            return data["data"]
        else:
            raise Exception(f"操作失败: {data['msg']}")
    
    def delete_dishes(self, dish_ids: List[int]) -> None:
        """批量删除菜品"""
        ids_str = ",".join(str(id) for id in dish_ids)
        response = self.session.delete(
            f"{self.base_url}/admin/dish",
            params={"ids": ids_str},
            headers=self._get_headers()
        )
        response.raise_for_status()
        data = response.json()
        if data["code"] == 1:
            print(f"✅ 菜品删除成功！删除了 {len(dish_ids)} 个菜品")
        else:
            raise Exception(f"删除失败: {data['msg']}")


def main():
    """主测试函数"""
    client = DishAPIClient()
    
    print("=" * 70)
    print("🍽️  菜品管理 API 测试 (增删改查)")
    print("=" * 70)
    
    # 1. 登录
    print("\n[1] 执行员工登录...")
    try:
        client.login("admin", "123456")
    except Exception as e:
        print(f"❌ 登录失败: {e}")
        return
    
    # 2. 查询分类
    print("\n[2] 查询菜品分类...")
    try:
        categories = client.get_categories()
        if not categories:
            print("⚠️  没有可用的分类")
            return
        category_id = categories[0]["id"]
    except Exception as e:
        print(f"❌ 查询分类失败: {e}")
        return
    
    # 3. 查询现有菜品
    print("\n[3] 查询现有菜品列表...")
    try:
        client.list_dishes(page=1, page_size=20)
    except Exception as e:
        print(f"❌ 查询失败: {e}")
        return
    
    created_dishes = []
    
    # 4. 新增简单菜品
    print("\n[4] 新增简单菜品...")
    try:
        timestamp = datetime.now().strftime("%H%M%S")
        dish1 = client.create_dish(
            name=f"宫保鸡丁_{timestamp}",
            category_id=category_id,
            price=32.00,
            image="https://img.example.com/gongbao.jpg",
            description="川菜经典，鸡丁鲜嫩，花生脆香"
        )
        created_dishes.append(dish1)
    except Exception as e:
        print(f"❌ 创建失败: {e}")
    
    # 5. 新增带风味的菜品
    print("\n[5] 新增带风味的菜品...")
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
        created_dishes.append(dish2)
    except Exception as e:
        print(f"❌ 创建失败: {e}")
    
    # 6. 新增第三个菜品
    print("\n[6] 新增第三个菜品...")
    try:
        timestamp = datetime.now().strftime("%H%M%S")
        dish3 = client.create_dish(
            name=f"麻辣豆腐_{timestamp}",
            category_id=category_id,
            price=18.00,
            image="https://img.example.com/maladoufu.jpg",
            description="招牌麻辣豆腐，口感酥嫩"
        )
        created_dishes.append(dish3)
    except Exception as e:
        print(f"❌ 创建失败: {e}")
    
    if not created_dishes:
        print("⚠️  没有菜品被创建，无法继续")
        return
    
    # 7. 查询单个菜品详情
    print(f"\n[7] 查询菜品详情 (ID: {created_dishes[0]['id']})...")
    try:
        client.get_dish(created_dishes[0]["id"])
    except Exception as e:
        print(f"❌ 查询失败: {e}")
    
    # 8. 编辑菜品（更新价格和描述）
    print(f"\n[8] 编辑菜品 (ID: {created_dishes[0]['id']})...")
    try:
        client.update_dish(
            dish_id=created_dishes[0]["id"],
            price=35.00,
            description="川菜经典，鸡丁鲜嫩，花生脆香（已优化价格）"
        )
        # 再查询一次看更新结果
        client.get_dish(created_dishes[0]["id"])
    except Exception as e:
        print(f"❌ 编辑失败: {e}")
    
    # 9. 上架菜品
    print(f"\n[9] 上架菜品 (ID: {created_dishes[1]['id']})...")
    try:
        client.set_dish_status(created_dishes[1]["id"], 1)  # 1 = 上架
    except Exception as e:
        print(f"❌ 上架失败: {e}")
    
    # 10. 下架菜品
    print(f"\n[10] 下架菜品 (ID: {created_dishes[2]['id']})...")
    try:
        client.set_dish_status(created_dishes[2]["id"], 0)  # 0 = 下架
    except Exception as e:
        print(f"❌ 下架失败: {e}")
    
    # 11. 查询菜品列表（查看所有操作结果）
    print("\n[11] 查询菜品列表（查看更新结果）...")
    try:
        client.list_dishes(page=1, page_size=20)
    except Exception as e:
        print(f"❌ 查询失败: {e}")
    
    # 12. 删除菜品
    if len(created_dishes) >= 3:
        print(f"\n[12] 删除菜品 (ID: {created_dishes[2]['id']})...")
        try:
            client.delete_dishes([created_dishes[2]["id"]])
        except Exception as e:
            print(f"❌ 删除失败: {e}")
        
        # 查询最终列表
        print("\n[13] 最终菜品列表...")
        try:
            client.list_dishes(page=1, page_size=20)
        except Exception as e:
            print(f"❌ 查询失败: {e}")
    
    print("\n" + "=" * 70)
    print("✅ 菜品管理 (增删改查) 测试完成！")
    print("=" * 70)


if __name__ == "__main__":
    main()
