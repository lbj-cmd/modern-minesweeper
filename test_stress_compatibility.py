import sys
import os
import json
import zlib

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from save_system import save_system, SaveMode

print("=== 存档系统压力测试 ===")

# 创建一个模拟的游戏状态
test_game_state = {
    "difficulty": "hard",
    "rows": 25,
    "cols": 25,
    "current_mines": 100,
    "first_click": False,
    "game_over": False,
    "game_time": 456.78,
    "map": [[{"x": x, "y": y, "type": 0, "revealed": False, "flaged": False, "color": (25, 27, 45), "particle_nb": 30, "particle_color": (160, 32, 240, 255)} for x in range(25)] for y in range(25)],
    "show_starting_tile": True,
    "sound": True,
    "theme": 1
}

# 测试案例1: 存档完整性压力测试
print("\n1. 存档完整性压力测试...")
print("   连续进行100次快速存档和加载操作...")

success_count = 0
for i in range(100):
    # 存档
    success, filename = save_system.quick_save(test_game_state)
    if not success:
        print(f"   ✗ 第 {i+1} 次存档失败: {filename}")
        continue
    
    # 加载
    success, loaded_state = save_system.load_game(filename)
    if success:
        success_count += 1
    else:
        print(f"   ✗ 第 {i+1} 次加载失败: {loaded_state}")

print(f"   ✓ 完成100次操作，成功 {success_count} 次")
print(f"   成功率: {success_count/100*100:.2f}%")

# 测试案例2: 存档兼容性迁移测试
print("\n2. 存档兼容性迁移测试...")

# 创建一个旧版本的存档
old_version = "1.0.0"
old_save_data = {
    "version": old_version,
    "timestamp": "2023-01-01T00:00:00",
    "mode": "manual",
    "game_state": {
        "difficulty": "medium",
        "rows": 15,
        "cols": 15,
        "current_mines": 35,
        "first_click": False,
        "game_over": False,
        "game_time": 123.45,
        "map": [[{"x": x, "y": y, "type": 0, "revealed": False, "flaged": False, "color": (25, 27, 45), "particle_nb": 30, "particle_color": (160, 32, 240, 255)} for x in range(15)] for y in range(15)]
        # 缺少theme和sound字段
    }
}

# 创建一个临时旧版本存档文件
old_save_filename = os.path.join("saves", "old_version_test.sav")
json_data = json.dumps(old_save_data, default=str).encode('utf-8')
compressed_data = zlib.compress(json_data, level=9)

with open(old_save_filename, 'wb') as f:
    f.write(compressed_data)

print(f"   创建旧版本存档: {old_save_filename}")
print(f"   旧版本号: {old_version}")
print(f"   当前版本号: {save_system.version}")

# 尝试加载旧版本存档
print("   尝试加载旧版本存档...")
success, loaded_state = save_system.load_game(old_save_filename)
if success:
    print(f"   ✓ 加载成功")
    print(f"   迁移后是否包含theme字段: {'theme' in loaded_state}")
    print(f"   迁移后是否包含sound字段: {'sound' in loaded_state}")
    if 'theme' in loaded_state:
        print(f"   theme字段值: {loaded_state['theme']}")
    if 'sound' in loaded_state:
        print(f"   sound字段值: {loaded_state['sound']}")
else:
    print(f"   ✗ 加载失败: {loaded_state}")

# 清理测试文件
if os.path.exists(old_save_filename):
    os.remove(old_save_filename)

print("\n=== 所有测试完成 ===")