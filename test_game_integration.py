import sys
import os
import pygame
import json
import zlib

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from Minesweeper import get_game_state, load_game_state, reset
from save_system import save_system, SaveMode

print("=== 游戏存档系统集成测试 ===")

# 初始化pygame
pygame.init()

# 设置游戏窗口
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Minesweeper - 存档系统测试")

# 初始化游戏状态
reset()

# 模拟游戏过程
print("\n1. 模拟游戏过程...")

# 假设玩家已经进行了一些操作
# 这里我们手动修改一些游戏状态
import Minesweeper

# 设置游戏参数
Minesweeper.difficulty = "hard"
Minesweeper.rows = 20
Minesweeper.cols = 20
Minesweeper.current_mines = 60
Minesweeper.game_time = 234.56
Minesweeper.game_over = False

print(f"   难度: {Minesweeper.difficulty}")
print(f"   地图大小: {Minesweeper.rows}x{Minesweeper.cols}")
print(f"   地雷数: {Minesweeper.current_mines}")
print(f"   游戏时间: {Minesweeper.game_time:.2f}秒")

# 2. 测试游戏状态获取
print("\n2. 测试游戏状态获取...")

state = get_game_state()
if state:
    print(f"   ✓ 成功获取游戏状态")
    print(f"   状态包含 {len(state)} 个字段")
    print(f"   难度: {state['difficulty']}")
    print(f"   地图大小: {state['rows']}x{state['cols']}")
    print(f"   地雷数: {state['current_mines']}")
    print(f"   游戏时间: {state['game_time']:.2f}秒")
else:
    print(f"   ✗ 获取游戏状态失败")

# 3. 测试游戏存档
print("\n3. 测试游戏存档...")

# 测试快速存档
success, filename = save_system.quick_save(state)
if success:
    print(f"   ✓ 快速存档成功: {filename}")
else:
    print(f"   ✗ 快速存档失败: {filename}")

# 测试手动存档
success, filename = save_system.manual_save(state, "game_test")
if success:
    print(f"   ✓ 手动存档成功: {filename}")
else:
    print(f"   ✗ 手动存档失败: {filename}")

# 4. 测试游戏加载
print("\n4. 测试游戏加载...")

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

# 5. 测试游戏状态加载
print("\n5. 测试游戏状态加载...")

if loaded_state:
    success = load_game_state(loaded_state)
    if success:
        print(f"   ✓ 成功加载游戏状态到游戏中")
        print(f"   当前游戏难度: {Minesweeper.difficulty}")
        print(f"   当前地图大小: {Minesweeper.rows}x{Minesweeper.cols}")
        print(f"   当前地雷数: {Minesweeper.current_mines}")
        print(f"   当前游戏时间: {Minesweeper.game_time:.2f}秒")
    else:
        print(f"   ✗ 加载游戏状态失败")

# 6. 测试存档数据分析
print("\n6. 测试存档数据分析...")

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

# 清理
pygame.quit()

print("\n=== 所有测试完成 ===")