import sys
import os

# 添加当前目录到系统路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from game_stats import GameStats
from game_replay import GameReplay
from game_analysis import init_game_analysis

def test_game_stats():
    """测试游戏统计系统"""
    print("=== 测试游戏统计系统 ===")
    
    # 创建统计实例
    stats = GameStats()
    
    # 模拟5局游戏
    print("\n1. 模拟5局游戏...")
    
    # 第1局：简单难度，胜利，15秒，完美，标记正确
    stats.add_game_result("easy", True, 15.5, True, True)
    
    # 第2局：中等难度，失败，30秒
    stats.add_game_result("medium", False, 30.2, False, False)
    
    # 第3局：困难难度，胜利，45秒，完美
    stats.add_game_result("hard", True, 45.8, True, False)
    
    # 第4局：简单难度，胜利，8秒，完美，标记正确
    stats.add_game_result("easy", True, 8.3, True, True)
    
    # 第5局：中等难度，胜利，25秒
    stats.add_game_result("medium", True, 25.1, False, True)
    
    # 查看统计数据
    print("\n2. 统计数据：")
    print(f"总游戏数：{stats.stats['total_games']}")
    print(f"胜利数：{stats.stats['wins']}")
    print(f"失败数：{stats.stats['losses']}")
    print(f"胜率：{stats.stats['win_rate']}%")
    print(f"平均时间：{stats.stats['average_time']}秒")
    
    print("\n3. 难度分布：")
    for diff, count in stats.stats['games_by_difficulty'].items():
        print(f"{diff}: {count}局")
    
    print("\n4. 成就解锁情况：")
    unlocked_achievements = [ach for ach in stats.achievements if ach['unlocked']]
    for ach in unlocked_achievements:
        print(f"- {ach['name']}: {ach['description']}")
    
    # 测试数据导出
    print("\n5. 测试数据导出...")
    export_file = stats.export_data("test_export.json")
    print(f"数据已导出到：{export_file}")
    
    # 测试分析功能
    print("\n6. 测试游戏分析...")
    analysis = init_game_analysis(stats)
    patterns = analysis.analyze_game_patterns()
    print(f"各难度胜率：{patterns['win_rates']}")
    
    # 测试难度推荐
    recommended = analysis.recommend_difficulty()
    print(f"推荐难度：{recommended}")
    
    print("\n=== 测试完成 ===")

def test_replay_system():
    """测试游戏回放系统"""
    print("\n=== 测试游戏回放系统 ===")
    
    replay = GameReplay()
    
    # 模拟记录一局游戏
    replay.start_recording("easy")
    replay.record_action("reveal", 0, 0, 0.5)
    replay.record_action("flag", 1, 2, 1.2)
    replay.record_action("chord", 0, 0, 2.5)
    replay.stop_recording("win", 5.8)
    
    # 列出回放文件
    replays = replay.list_replays()
    print(f"回放文件列表：{replays}")
    
    print("\n=== 测试完成 ===")

if __name__ == "__main__":
    test_game_stats()
    test_replay_system()