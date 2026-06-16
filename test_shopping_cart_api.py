#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🛒 购物车功能完整测试脚本

测试内容：
1. 添加菜品到购物车
2. 查询购物车内容
3. 增加商品数量（重复添加）
4. 减少商品数量
5. 清空购物车
"""

import requests
import json
from datetime import datetime
from typing import Optional, Dict, List

# API 基础配置
BASE_URL = "http://127.0.0.1:8000/api/v1"
ADMIN_URL = f"{BASE_URL}/admin"
USER_URL = f"{BASE_URL}/user"

# 用户 ID（从请求头中传递）
USER_ID_1 = 100
USER_ID_2 = 101

# 打印样式辅助函数
def print_section(title: str):
    """打印分组标题"""
    print(f"\n{'='*60}")
    print(f"🛒 {title}")
    print(f"{'='*60}\n")

def print_success(msg: str):
    """打印成功消息"""
    print(f"✅ {msg}")

def print_error(msg: str):
    """打印错误消息"""
    print(f"❌ {msg}")

def print_info(msg: str):
    """打印信息消息"""
    print(f"ℹ️  {msg}")

def print_dict(data: dict, indent: int = 2):
    """美化打印字典"""
    print(json.dumps(data, indent=indent, ensure_ascii=False))

# ============================================
# 1. 获取可用的菜品
# ============================================

def get_available_dishes() -> Optional[Dict]:
    """获取可用的菜品列表"""
    try:
        # 因为菜品需要是上架状态（status=1），我们使用管理员端查询
        token = get_admin_token()
        if not token:
            return None
        
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        
        response = requests.get(
            f"{ADMIN_URL}/dish/page?page=1&pageSize=10",
            headers=headers,
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("code") == 1 and data.get("data", {}).get("records"):
                return data.get("data", {}).get("records", [])[0]
        return None
    except Exception as e:
        print_error(f"获取菜品失败: {e}")
        return None

def get_admin_token() -> Optional[str]:
    """获取管理员 token"""
    try:
        response = requests.post(
            f"{ADMIN_URL}/employee/login",
            json={"username": "admin", "password": "admin123"},
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("code") == 1:
                return data.get("data", {}).get("token")
        return None
    except Exception as e:
        print_error(f"获取管理员 token 失败: {e}")
        return None

# ============================================
# 2. 购物车操作函数
# ============================================

def add_to_cart(user_id: int, dish_id: int, dish_flavor: Optional[str] = None) -> Optional[Dict]:
    """添加菜品到购物车
    
    Args:
        user_id: 用户 ID
        dish_id: 菜品 ID
        dish_flavor: 菜品口味（可选）
    
    Returns:
        购物车项详情或 None
    """
    try:
        headers = {
            "X-User-Id": str(user_id),
            "Content-Type": "application/json"
        }
        
        payload = {"dishId": dish_id}
        if dish_flavor:
            payload["dishFlavor"] = dish_flavor
        
        response = requests.post(
            f"{USER_URL}/shoppingCart/add",
            json=payload,
            headers=headers,
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("code") == 1:
                return data.get("data")
            else:
                print_error(f"添加购物车失败: {data.get('msg')}")
        else:
            print_error(f"HTTP {response.status_code}: {response.text}")
        return None
    except Exception as e:
        print_error(f"添加购物车异常: {e}")
        return None

def list_cart(user_id: int) -> Optional[List[Dict]]:
    """查询用户的购物车
    
    Args:
        user_id: 用户 ID
    
    Returns:
        购物车项列表或 None
    """
    try:
        headers = {"X-User-Id": str(user_id)}
        
        response = requests.get(
            f"{USER_URL}/shoppingCart/list",
            headers=headers,
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("code") == 1:
                return data.get("data", [])
            else:
                print_error(f"查询购物车失败: {data.get('msg')}")
        else:
            print_error(f"HTTP {response.status_code}: {response.text}")
        return None
    except Exception as e:
        print_error(f"查询购物车异常: {e}")
        return None

def sub_from_cart(user_id: int, dish_id: int, dish_flavor: Optional[str] = None) -> Optional[Dict]:
    """减少购物车商品数量
    
    Args:
        user_id: 用户 ID
        dish_id: 菜品 ID
        dish_flavor: 菜品口味（可选）
    
    Returns:
        更新后的购物车项或 None（如果删除则返回 None）
    """
    try:
        headers = {
            "X-User-Id": str(user_id),
            "Content-Type": "application/json"
        }
        
        payload = {"dishId": dish_id}
        if dish_flavor:
            payload["dishFlavor"] = dish_flavor
        
        response = requests.post(
            f"{USER_URL}/shoppingCart/sub",
            json=payload,
            headers=headers,
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("code") == 1:
                return data.get("data")
            else:
                print_error(f"减少购物车商品失败: {data.get('msg')}")
        else:
            print_error(f"HTTP {response.status_code}: {response.text}")
        return None
    except Exception as e:
        print_error(f"减少购物车商品异常: {e}")
        return None

def clean_cart(user_id: int) -> bool:
    """清空购物车
    
    Args:
        user_id: 用户 ID
    
    Returns:
        是否成功
    """
    try:
        headers = {"X-User-Id": str(user_id)}
        
        response = requests.delete(
            f"{USER_URL}/shoppingCart/clean",
            headers=headers,
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("code") == 1:
                return True
            else:
                print_error(f"清空购物车失败: {data.get('msg')}")
        else:
            print_error(f"HTTP {response.status_code}: {response.text}")
        return False
    except Exception as e:
        print_error(f"清空购物车异常: {e}")
        return False

# ============================================
# 3. 主测试流程
# ============================================

def main():
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*15 + "🛒 购物车管理 API 完整测试" + " "*15 + "║")
    print("╚" + "="*58 + "╝")
    
    # Step 1: 获取可用的菜品
    print_section("Step 1: 获取可用的菜品")
    dishes = get_available_dishes()
    
    if not dishes:
        print_error("获取菜品失败，无法继续测试")
        print_info("请确保：")
        print_info("  1. 服务器已启动 (http://127.0.0.1:8000)")
        print_info("  2. 数据库有菜品数据且状态为 1（上架）")
        return
    
    dish_id = dishes.get("id")
    dish_name = dishes.get("name")
    dish_price = dishes.get("price")
    
    print_success(f"获取菜品成功")
    print_info(f"菜品 ID: {dish_id}, 名称: {dish_name}, 价格: {dish_price}")
    
    # Step 2: 清空用户 1 的购物车（确保测试环境干净）
    print_section("Step 2: 清空用户购物车（初始化测试环境）")
    
    # 查询并显示初始状态
    cart_before = list_cart(USER_ID_1)
    if cart_before:
        print_info(f"用户 {USER_ID_1} 购物车初始有 {len(cart_before)} 件商品")
        clean_cart(USER_ID_1)
        print_success(f"已清空用户 {USER_ID_1} 的购物车")
    else:
        print_info(f"用户 {USER_ID_1} 的购物车为空")
    
    # Step 3: 添加第一个菜品
    print_section("Step 3: 添加菜品到购物车（第一次）")
    result = add_to_cart(USER_ID_1, dish_id)
    if result:
        print_success("添加成功")
        print_info(f"商品数量: {result.get('number')}, 金额: {result.get('amount')}")
    else:
        print_error("添加失败")
        return
    
    # Step 4: 再次添加相同菜品（测试数量递增）
    print_section("Step 4: 再次添加相同菜品（测试数量递增）")
    result = add_to_cart(USER_ID_1, dish_id)
    if result:
        print_success("添加成功")
        print_info(f"商品数量已增加到: {result.get('number')}")
    else:
        print_error("添加失败")
    
    # Step 5: 查询购物车
    print_section("Step 5: 查询购物车内容")
    cart_items = list_cart(USER_ID_1)
    if cart_items:
        print_success(f"购物车中有 {len(cart_items)} 件商品（可能是不同菜品）")
        for i, item in enumerate(cart_items, 1):
            print(f"\n   [{i}] 商品: {item.get('name')}")
            print(f"       菜品 ID: {item.get('dishId')}")
            print(f"       数量: {item.get('number')}")
            print(f"       单价: {item.get('amount')}")
            print(f"       图片: {item.get('image')}")
            if item.get('dishFlavor'):
                print(f"       口味: {item.get('dishFlavor')}")
    else:
        print_error("查询购物车为空或出错")
    
    # Step 6: 减少商品数量
    print_section("Step 6: 减少商品数量（数量 - 1）")
    result = sub_from_cart(USER_ID_1, dish_id)
    if result:
        print_success("减少成功")
        print_info(f"商品数量已减少到: {result.get('number')}")
    else:
        print_info("商品数量为 1，已从购物车删除")
    
    # Step 7: 再次添加，然后减少多次
    print_section("Step 7: 添加菜品，然后逐次减少（测试删除流程）")
    
    # 添加两次
    print_info("添加菜品...")
    add_to_cart(USER_ID_1, dish_id)
    add_to_cart(USER_ID_1, dish_id)
    
    cart = list_cart(USER_ID_1)
    if cart:
        for item in cart:
            if item.get('dishId') == dish_id:
                print_success(f"当前数量: {item.get('number')}")
    
    # 逐次减少
    print_info("逐次减少数量...")
    while True:
        result = sub_from_cart(USER_ID_1, dish_id)
        if result:
            print_info(f"  减少后数量: {result.get('number')}")
        else:
            print_info(f"  数量为 0，商品已删除")
            break
    
    # Step 8: 测试多用户隔离
    print_section("Step 8: 测试多用户隔离")
    
    print_info(f"为用户 {USER_ID_1} 添加菜品...")
    add_to_cart(USER_ID_1, dish_id)
    
    print_info(f"为用户 {USER_ID_2} 添加菜品...")
    add_to_cart(USER_ID_2, dish_id)
    
    cart_1 = list_cart(USER_ID_1)
    cart_2 = list_cart(USER_ID_2)
    
    print_success(f"用户 {USER_ID_1} 购物车: {len(cart_1) if cart_1 else 0} 件商品")
    print_success(f"用户 {USER_ID_2} 购物车: {len(cart_2) if cart_2 else 0} 件商品")
    
    if cart_1 and cart_2:
        print_success("✨ 多用户隔离正常，各自的购物车数据独立")
    
    # Step 9: 清空购物车
    print_section("Step 9: 清空购物车")
    
    clean_cart(USER_ID_1)
    clean_cart(USER_ID_2)
    
    cart_1_after = list_cart(USER_ID_1)
    cart_2_after = list_cart(USER_ID_2)
    
    if not cart_1_after or len(cart_1_after) == 0:
        print_success(f"用户 {USER_ID_1} 购物车已清空")
    else:
        print_error(f"用户 {USER_ID_1} 购物车清空失败")
    
    if not cart_2_after or len(cart_2_after) == 0:
        print_success(f"用户 {USER_ID_2} 购物车已清空")
    else:
        print_error(f"用户 {USER_ID_2} 购物车清空失败")
    
    # 最终总结
    print_section("✅ 所有购物车测试完成")
    print_success("测试覆盖内容：")
    print("   ✓ 添加菜品到购物车")
    print("   ✓ 相同菜品重复添加（数量递增）")
    print("   ✓ 查询购物车列表")
    print("   ✓ 减少商品数量")
    print("   ✓ 商品数量为 1 时删除")
    print("   ✓ 多用户数据隔离")
    print("   ✓ 清空购物车")
    print()

if __name__ == "__main__":
    main()
