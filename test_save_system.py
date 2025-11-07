import sys
import os

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from save_system import save_system, SaveMode

# 创建一个模拟的游戏状态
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

print("=== 测试存档系统 ===")

# 测试手动存档
print("\n1. 测试手动存档...")
success, filename = save_system.manual_save(test_game_state, "test_slot")
if success:
    print(f"   ✓ 手动存档成功: {filename}")
else:
    print(f"   ✗ 手动存档失败: {filename}")

# 测试快速存档
print("\n2. 测试快速存档...")
success, filename = save_system.quick_save(test_game_state)
if success:
    print(f"   ✓ 快速存档成功: {filename}")
else:
    print(f"   ✗ 快速存档失败: {filename}")

# 测试自动存档
print("\n3. 测试自动存档...")
success, filename = save_system.auto_save(test_game_state)
if success:
    print(f"   ✓ 自动存档成功: {filename}")
else:
    print(f"   ✗ 自动存档失败: {filename}")

# 测试加载存档
print("\n4. 测试加载存档...")
save_files = save_system.get_save_files()
if save_files:
    latest_save = save_files[0]
    print(f"   加载最新存档: {latest_save}")
    success, loaded_state = save_system.load_game(latest_save)
    if success:
        print(f"   ✓ 加载成功")
        print(f"   难度: {loaded_state['difficulty']}")
        print(f"   游戏时间: {loaded_state['game_time']:.2f}秒")
        print(f"   地图大小: {loaded_state['rows']}x{loaded_state['cols']}")
    else:
        print(f"   ✗ 加载失败: {loaded_state}")

# 测试存档历史
print("\n5. 测试存档历史...")
history = save_system.get_save_history()
if history:
    print(f"   共有 {len(history)} 个存档")
    for i, save in enumerate(history[:3]):  # 显示前3个存档
        print(f"   {i+1}. {save['filename']} - {save['mode']} - {save['timestamp']}")

# 测试存档分析
print("\n6. 测试存档分析...")
if save_files:
    latest_save = save_files[0]
    with open(latest_save, 'rb') as f:
        import zlib, json
        compressed_data = f.read()
        json_data = zlib.decompress(compressed_data)
        save_data = json.loads(json_data.decode('utf-8'))
    
    stats, behavior = save_system.analyze_save_data(save_data)
    if stats and behavior:
        print(f"   ✓ 分析成功")
        print(f"   总方块数: {stats['total_tiles']}")
        print(f"   已揭示方块: {stats['revealed_tiles']}")
        print(f"   已标记方块: {stats['flagged_tiles']}")
        print(f"   地雷数: {stats['mines']}")
        print(f"   游戏进度: {behavior['progress']:.2%}")
        print(f"   标记准确率: {behavior['flag_accuracy']:.2%}")

# 测试删除存档
print("\n7. 测试删除存档...")
if save_files:
    test_save = save_files[-1]  # 删除最旧的存档
    success = save_system.delete_save(test_save)
    if success:
        print(f"   ✓ 删除成功: {test_save}")
    else:
        print(f"   ✗ 删除失败: {test_save}")

print("\n=== 所有测试完成 ===")