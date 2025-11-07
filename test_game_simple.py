import sys
import os
import json
import zlib

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入存档系统
from save_system import save_system, SaveMode

print("=== 游戏存档系统简单集成测试 ===")

# 1. 创建模拟游戏状态
print("\n1. 创建模拟游戏状态...")

test_game_state = {
    "difficulty": "medium",
    "rows": 15,
    "cols": 15,
    "current_mines": 35,
    "first_click": False,
    "game_over": False,
    "game_time": 123.45,
    "map": [[{"x": x, "y": y, "type": 0, "revealed": False, "flaged": False, "color": (25, 27, 45), "particle_nb": 30, "particle_color": (160, 32, 240, 255)} for x in range(15)] for y in range(15)],
    "show_starting_tile": True,
    "sound": True,
    "theme": 1
}

print(f"   难度: {test_game_state['difficulty']}")
print(f"   地图大小: {test_game_state['rows']}x{test_game_state['cols']}")
print(f"   地雷数: {test_game_state['current_mines']}")
print(f"   游戏时间: {test_game_state['game_time']:.2f}秒")

# 2. 测试存档功能
print("\n2. 测试存档功能...")

# 快速存档
success, filename = save_system.quick_save(test_game_state)
if success:
    print(f"   ✓ 快速存档成功: {filename}")
else:
    print(f"   ✗ 快速存档失败: {filename}")

# 手动存档
success, filename = save_system.manual_save(test_game_state, "test_slot")
if success:
    print(f"   ✓ 手动存档成功: {filename}")
else:
    print(f"   ✗ 手动存档失败: {filename}")

# 自动存档
success, filename = save_system.auto_save(test_game_state)
if success:
    print(f"   ✓ 自动存档成功: {filename}")
else:
    print(f"   ✗ 自动存档失败: {filename}")

# 3. 测试加载功能
print("\n3. 测试加载功能...")

# 获取所有存档文件
save_files = save_system.get_save_files()
if save_files:
    latest_save = save_files[0]
    print(f"   加载最新存档: {latest_save}")
    success, loaded_state = save_system.load_game(latest_save)
    if success:
        print(f"   ✓ 加载成功")
        print(f"   难度: {loaded_state['difficulty']}")
        print(f"   地图大小: {loaded_state['rows']}x{loaded_state['cols']}")
        print(f"   地雷数: {loaded_state['current_mines']}")
        print(f"   游戏时间: {loaded_state['game_time']:.2f}秒")
    else:
        print(f"   ✗ 加载失败: {loaded_state}")

# 4. 测试存档分析
print("\n4. 测试存档分析...")

if save_files:
    latest_save = save_files[0]
    with open(latest_save, 'rb') as f:
        compressed_data = f.read()
        json_data = zlib.decompress(compressed_data)
        save_data = json.loads(json_data.decode('utf-8'))
    
    stats, behavior = save_system.analyze_save_data(save_data)
    if stats and behavior:
        print(f"   ✓ 分析成功")
        print(f"   存档版本: {stats['version']}")
        print(f"   存档时间: {stats['timestamp']}")
        print(f"   存档模式: {stats['mode']}")
        print(f"   总方块数: {stats['total_tiles']}")
        print(f"   已揭示方块: {stats['revealed_tiles']}")
        print(f"   已标记方块: {stats['flagged_tiles']}")
        print(f"   地雷数: {stats['mines']}")
        print(f"   游戏进度: {behavior['progress']:.2%}")
        print(f"   标记准确率: {behavior['flag_accuracy']:.2%}")

# 5. 测试存档历史
print("\n5. 测试存档历史...")

history = save_system.get_save_history()
if history:
    print(f"   共有 {len(history)} 个存档历史记录")
    for i, save in enumerate(history[:5]):  # 显示前5个存档
        print(f"   {i+1}. {os.path.basename(save['filename'])} - {save['mode']} - {save['timestamp']}")

# 6. 测试存档删除
print("\n6. 测试存档删除...")

if save_files:
    # 删除所有存档
    for file in save_files:
        success = save_system.delete_save(file)
        if success:
            print(f"   ✓ 删除成功: {os.path.basename(file)}")
        else:
            print(f"   ✗ 删除失败: {os.path.basename(file)}")

print("\n=== 所有测试完成 ===")