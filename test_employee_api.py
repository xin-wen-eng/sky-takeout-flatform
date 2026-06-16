#!/usr/bin/env python3
"""
员工管理 API 测试脚本
演示新增、查询、编辑、启用禁用员工功能
"""

import requests
from typing import Optional
from datetime import datetime


BASE_URL = "http://127.0.0.1:8000/api/v1"


class EmployeeAPIClient:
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
    
    def create_employee(self, username: str, name: str, phone: str = None, 
                       sex: str = None, id_number: str = None) -> dict:
        """新增员工"""
        payload = {
            "username": username,
            "name": name,
        }
        if phone:
            payload["phone"] = phone
        if sex:
            payload["sex"] = sex
        if id_number:
            payload["idNumber"] = id_number
        
        response = self.session.post(
            f"{self.base_url}/admin/employee",
            json=payload,
            headers=self._get_headers()
        )
        response.raise_for_status()
        data = response.json()
        if data["code"] == 1:
            employee = data["data"]
            print(f"✅ 员工创建成功！")
            print(f"   ID: {employee['id']}")
            print(f"   用户名: {employee['username']}")
            print(f"   姓名: {employee['name']}")
            print(f"   电话: {employee.get('phone', 'N/A')}")
            print(f"   状态: {'启用' if employee['status'] == 1 else '禁用'}")
            return employee
        else:
            raise Exception(f"创建失败: {data['msg']}")
    
    def list_employees(self, page: int = 1, page_size: int = 10, name: str = None) -> dict:
        """分页查询员工"""
        params = {
            "page": page,
            "pageSize": page_size
        }
        if name:
            params["name"] = name
        
        response = self.session.get(
            f"{self.base_url}/admin/employee/page",
            params=params,
            headers=self._get_headers()
        )
        response.raise_for_status()
        data = response.json()
        if data["code"] == 1:
            total = data["data"]["total"]
            employees = data["data"]["records"]
            print(f"📋 共有 {total} 个员工，本页显示 {len(employees)} 个")
            for emp in employees:
                status_str = "✅ 启用" if emp["status"] == 1 else "❌ 禁用"
                print(f"   - ID: {emp['id']}, {emp['username']:15} {emp['name']:10} {status_str}")
            return data["data"]
        else:
            raise Exception(f"查询失败: {data['msg']}")
    
    def get_employee(self, employee_id: int) -> dict:
        """查询单个员工"""
        response = self.session.get(
            f"{self.base_url}/admin/employee/{employee_id}",
            headers=self._get_headers()
        )
        response.raise_for_status()
        data = response.json()
        if data["code"] == 1:
            emp = data["data"]
            print(f"👤 员工信息:")
            print(f"   ID: {emp['id']}")
            print(f"   用户名: {emp['username']}")
            print(f"   姓名: {emp['name']}")
            print(f"   电话: {emp.get('phone', 'N/A')}")
            print(f"   性别: {emp.get('sex', 'N/A')}")
            print(f"   身份证: {emp.get('idNumber', 'N/A')}")
            print(f"   状态: {'启用' if emp['status'] == 1 else '禁用'}")
            return emp
        else:
            raise Exception(f"查询失败: {data['msg']}")
    
    def update_employee(self, employee_id: int, name: str = None, phone: str = None,
                       sex: str = None, id_number: str = None) -> dict:
        """编辑员工信息"""
        payload = {"id": employee_id}
        if name:
            payload["name"] = name
        if phone:
            payload["phone"] = phone
        if sex:
            payload["sex"] = sex
        if id_number:
            payload["idNumber"] = id_number
        
        response = self.session.put(
            f"{self.base_url}/admin/employee",
            json=payload,
            headers=self._get_headers()
        )
        response.raise_for_status()
        data = response.json()
        if data["code"] == 1:
            print(f"✅ 员工信息更新成功！")
            return data["data"]
        else:
            raise Exception(f"更新失败: {data['msg']}")
    
    def set_employee_status(self, employee_id: int, status: int) -> dict:
        """启用/禁用员工账号"""
        response = self.session.post(
            f"{self.base_url}/admin/employee/status/{status}",
            params={"id": employee_id},
            headers=self._get_headers()
        )
        response.raise_for_status()
        data = response.json()
        if data["code"] == 1:
            status_str = "启用" if status == 1 else "禁用"
            print(f"✅ 员工账号已{status_str}！")
            return data["data"]
        else:
            raise Exception(f"操作失败: {data['msg']}")


def main():
    """主测试函数"""
    client = EmployeeAPIClient()
    
    print("=" * 60)
    print("👥 员工管理 API 测试")
    print("=" * 60)
    
    # 1. 登录
    print("\n[1] 执行员工登录...")
    try:
        client.login("admin", "123456")
    except Exception as e:
        print(f"❌ 登录失败: {e}")
        return
    
    # 2. 查询员工列表
    print("\n[2] 查询员工分页...")
    try:
        client.list_employees(page=1, page_size=10)
    except Exception as e:
        print(f"❌ 查询失败: {e}")
        return
    
    # 3. 新增员工
    print("\n[3] 新增多个员工...")
    created_employees = []
    employee_data = [
        ("zhangsan", "张三", "13800138001", "1", "110101199001011234"),
        ("lisi", "李四", "13800138002", "0", "110101199002022345"),
        ("wangwu", "王五", "13800138003", "1", "110101199003033456"),
    ]
    
    for username, name, phone, sex, id_num in employee_data:
        try:
            # 添加时间戳确保用户名唯一
            timestamp = datetime.now().strftime("%H%M%S")
            unique_username = f"{username}_{timestamp}"
            emp = client.create_employee(
                username=unique_username,
                name=name,
                phone=phone,
                sex=sex,
                id_number=id_num
            )
            created_employees.append(emp)
        except Exception as e:
            print(f"❌ 创建失败: {e}")
    
    if not created_employees:
        print("⚠️  没有员工被创建，测试中止")
        return
    
    # 4. 查询新创建的员工
    print("\n[4] 查询新创建的员工...")
    try:
        first_employee = created_employees[0]
        client.get_employee(first_employee["id"])
    except Exception as e:
        print(f"❌ 查询失败: {e}")
        return
    
    # 5. 编辑员工信息
    print("\n[5] 编辑员工信息...")
    try:
        first_employee = created_employees[0]
        client.update_employee(
            employee_id=first_employee["id"],
            name="张三（已更新）",
            phone="13900139001"
        )
        # 再查询一次看更新结果
        client.get_employee(first_employee["id"])
    except Exception as e:
        print(f"❌ 编辑失败: {e}")
        return
    
    # 6. 禁用员工账号
    print("\n[6] 禁用员工账号...")
    try:
        if len(created_employees) > 1:
            second_employee = created_employees[1]
            client.set_employee_status(second_employee["id"], 0)  # 0 = 禁用
    except Exception as e:
        print(f"❌ 禁用失败: {e}")
        return
    
    # 7. 启用员工账号
    print("\n[7] 启用员工账号...")
    try:
        if len(created_employees) > 1:
            second_employee = created_employees[1]
            client.set_employee_status(second_employee["id"], 1)  # 1 = 启用
    except Exception as e:
        print(f"❌ 启用失败: {e}")
        return
    
    # 8. 查询所有员工
    print("\n[8] 最终员工列表...")
    try:
        client.list_employees(page=1, page_size=20)
    except Exception as e:
        print(f"❌ 查询失败: {e}")
        return
    
    print("\n" + "=" * 60)
    print("✅ 所有员工管理测试完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()
