import json
import os
from datetime import datetime

# 游戏统计数据类
class GameStats:
    def __init__(self):
        self.data_file = "game_stats.json"
        self.stats = self.load_stats()
        self.achievements = self.load_achievements()
    
    def load_stats(self):
        """加载游戏统计数据"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        # 默认统计数据结构
        return {
            "total_games": 0,
            "wins": 0,
            "losses": 0,
            "win_rate": 0.0,
            "average_time": 0.0,
            "total_time": 0.0,
            "games_by_difficulty": {
                "easy": 0,
                "medium": 0,
                "hard": 0,
                "extreme": 0
            },
            "wins_by_difficulty": {
                "easy": 0,
                "medium": 0,
                "hard": 0,
                "extreme": 0
            },
            "average_time_by_difficulty": {
                "easy": 0.0,
                "medium": 0.0,
                "hard": 0.0,
                "extreme": 0.0
            },
            "streaks": {
                "current": 0,
                "max": 0
            },
            "perfect_games": 0,  # 无失误获胜
            "game_history": []  # 详细的游戏历史记录
        }
    
    def load_achievements(self):
        """加载成就数据"""
        # 定义20个成就
        achievements = [
            # 基础成就
            {"id": 1, "name": "新手入门", "description": "完成第一局游戏", "unlocked": False, "date": None, "difficulty": "all"},
            {"id": 2, "name": "初尝胜果", "description": "赢得第一局游戏", "unlocked": False, "date": None, "difficulty": "all"},
            {"id": 3, "name": "速通专家", "description": "在10秒内完成简单难度游戏", "unlocked": False, "date": None, "difficulty": "easy"},
            {"id": 4, "name": "完美主义者", "description": "连续3局无失误获胜", "unlocked": False, "date": None, "difficulty": "all"},
            {"id": 5, "name": "冒险家", "description": "完成10局困难难度游戏", "unlocked": False, "date": None, "difficulty": "hard"},
            {"id": 6, "name": "常胜将军", "description": "达到50%的胜率", "unlocked": False, "date": None, "difficulty": "all"},
            {"id": 7, "name": "时间大师", "description": "平均完成时间低于30秒", "unlocked": False, "date": None, "difficulty": "all"},
            {"id": 8, "name": "旗帜专家", "description": "在一局游戏中正确标记所有地雷", "unlocked": False, "date": None, "difficulty": "all"},
            {"id": 9, "name": "连续胜利", "description": "连续赢得5局游戏", "unlocked": False, "date": None, "difficulty": "all"},
            {"id": 10, "name": "全难度精通", "description": "在所有难度下至少赢得1局游戏", "unlocked": False, "date": None, "difficulty": "all"},
            
            # 进阶成就
            {"id": 11, "name": "极速通关", "description": "在20秒内完成中等难度游戏", "unlocked": False, "date": None, "difficulty": "medium"},
            {"id": 12, "name": "雷区王者", "description": "完成50局游戏", "unlocked": False, "date": None, "difficulty": "all"},
            {"id": 13, "name": "无失误大师", "description": "连续10局无失误获胜", "unlocked": False, "date": None, "difficulty": "all"},
            {"id": 14, "name": "极限挑战", "description": "完成1局极限难度游戏", "unlocked": False, "date": None, "difficulty": "extreme"},
            {"id": 15, "name": "极限速通", "description": "在60秒内完成困难难度游戏", "unlocked": False, "date": None, "difficulty": "hard"},
            {"id": 16, "name": "完美记录", "description": "完成10局完美游戏", "unlocked": False, "date": None, "difficulty": "all"},
            {"id": 17, "name": "胜率达人", "description": "达到80%的胜率", "unlocked": False, "date": None, "difficulty": "all"},
            {"id": 18, "name": "时间达人", "description": "平均完成时间低于15秒", "unlocked": False, "date": None, "difficulty": "all"},
            {"id": 19, "name": "连续胜利大师", "description": "连续赢得10局游戏", "unlocked": False, "date": None, "difficulty": "all"},
            {"id": 20, "name": "游戏大师", "description": "解锁所有成就", "unlocked": False, "date": None, "difficulty": "all"}
        ]
        
        # 尝试从文件加载成就状态
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    if "achievements" in data:
                        # 更新成就状态
                        for i, ach in enumerate(achievements):
                            if i < len(data["achievements"]):
                                achievements[i]["unlocked"] = data["achievements"][i]["unlocked"]
                                achievements[i]["date"] = data["achievements"][i]["date"]
            except:
                pass
        
        return achievements
    
    def save_stats(self):
        """保存游戏统计数据"""
        # 更新胜率
        if self.stats["total_games"] > 0:
            self.stats["win_rate"] = round(self.stats["wins"] / self.stats["total_games"] * 100, 2)
        
        # 更新平均时间
        if self.stats["total_games"] > 0:
            self.stats["average_time"] = round(self.stats["total_time"] / self.stats["total_games"], 2)
        
        # 保存到文件
        with open(self.data_file, 'w') as f:
            json.dump({
                **self.stats,
                "achievements": self.achievements
            }, f, indent=4, default=str)
    
    def add_game_result(self, difficulty, won, time_taken, perfect=False, flags_correct=False):
        """添加游戏结果到统计数据"""
        # 更新基本统计
        self.stats["total_games"] += 1
        if won:
            self.stats["wins"] += 1
            self.stats["streaks"]["current"] += 1
            if self.stats["streaks"]["current"] > self.stats["streaks"]["max"]:
                self.stats["streaks"]["max"] = self.stats["streaks"]["current"]
        else:
            self.stats["losses"] += 1
            self.stats["streaks"]["current"] = 0
        
        # 更新难度统计
        self.stats["games_by_difficulty"][difficulty] += 1
        if won:
            self.stats["wins_by_difficulty"][difficulty] += 1
        
        # 更新时间统计
        self.stats["total_time"] += time_taken
        if won:
            # 更新该难度的平均时间
            total_wins = self.stats["wins_by_difficulty"][difficulty]
            if total_wins > 0:
                self.stats["average_time_by_difficulty"][difficulty] = round(
                    (self.stats["average_time_by_difficulty"][difficulty] * (total_wins - 1) + time_taken) / total_wins,
                    2
                )
        
        # 更新完美游戏统计
        if perfect:
            self.stats["perfect_games"] += 1
        
        # 添加游戏历史记录
        game_record = {
            "date": datetime.now().isoformat(),
            "difficulty": difficulty,
            "won": won,
            "time_taken": time_taken,
            "perfect": perfect,
            "flags_correct": flags_correct
        }
        self.stats["game_history"].append(game_record)
        
        # 检查成就解锁
        self.check_achievements(difficulty, won, time_taken, perfect, flags_correct)
        
        # 保存数据
        self.save_stats()
    
    def check_achievements(self, difficulty, won, time_taken, perfect, flags_correct):
        """检查成就解锁条件"""
        # 成就1: 完成第一局游戏
        if self.stats["total_games"] == 1 and not self.achievements[0]["unlocked"]:
            self.unlock_achievement(0)
        
        # 成就2: 赢得第一局游戏
        if won and self.stats["wins"] == 1 and not self.achievements[1]["unlocked"]:
            self.unlock_achievement(1)
        
        # 成就3: 简单难度10秒内完成
        if difficulty == "easy" and won and time_taken < 10 and not self.achievements[2]["unlocked"]:
            self.unlock_achievement(2)
        
        # 成就4: 连续3局无失误获胜
        if perfect and self.stats["streaks"]["current"] >= 3 and not self.achievements[3]["unlocked"]:
            self.unlock_achievement(3)
        
        # 成就5: 10局困难难度游戏
        if self.stats["games_by_difficulty"]["hard"] >= 10 and not self.achievements[4]["unlocked"]:
            self.unlock_achievement(4)
        
        # 成就6: 50%胜率
        if self.stats["win_rate"] >= 50 and not self.achievements[5]["unlocked"]:
            self.unlock_achievement(5)
        
        # 成就7: 平均时间低于30秒
        if self.stats["average_time"] < 30 and not self.achievements[6]["unlocked"]:
            self.unlock_achievement(6)
        
        # 成就8: 一局游戏中正确标记所有地雷
        if flags_correct and not self.achievements[7]["unlocked"]:
            self.unlock_achievement(7)
        
        # 成就9: 连续5局胜利
        if self.stats["streaks"]["current"] >= 5 and not self.achievements[8]["unlocked"]:
            self.unlock_achievement(8)
        
        # 成就10: 所有难度至少赢1局
        all_won = all(self.stats["wins_by_difficulty"][diff] > 0 for diff in ["easy", "medium", "hard", "extreme"])
        if all_won and not self.achievements[9]["unlocked"]:
            self.unlock_achievement(9)
        
        # 成就11: 中等难度20秒内完成
        if difficulty == "medium" and won and time_taken < 20 and not self.achievements[10]["unlocked"]:
            self.unlock_achievement(10)
        
        # 成就12: 完成50局游戏
        if self.stats["total_games"] >= 50 and not self.achievements[11]["unlocked"]:
            self.unlock_achievement(11)
        
        # 成就13: 连续10局无失误获胜
        if perfect and self.stats["streaks"]["current"] >= 10 and not self.achievements[12]["unlocked"]:
            self.unlock_achievement(12)
        
        # 成就14: 完成1局极限难度游戏
        if self.stats["games_by_difficulty"]["extreme"] >= 1 and not self.achievements[13]["unlocked"]:
            self.unlock_achievement(13)
        
        # 成就15: 困难难度60秒内完成
        if difficulty == "hard" and won and time_taken < 60 and not self.achievements[14]["unlocked"]:
            self.unlock_achievement(14)
        
        # 成就16: 完成10局完美游戏
        if self.stats["perfect_games"] >= 10 and not self.achievements[15]["unlocked"]:
            self.unlock_achievement(15)
        
        # 成就17: 80%胜率
        if self.stats["win_rate"] >= 80 and not self.achievements[16]["unlocked"]:
            self.unlock_achievement(16)
        
        # 成就18: 平均时间低于15秒
        if self.stats["average_time"] < 15 and not self.achievements[17]["unlocked"]:
            self.unlock_achievement(17)
        
        # 成就19: 连续10局胜利
        if self.stats["streaks"]["current"] >= 10 and not self.achievements[18]["unlocked"]:
            self.unlock_achievement(18)
        
        # 成就20: 解锁所有成就
        all_unlocked = all(ach["unlocked"] for ach in self.achievements[:-1])  # 除了最后一个成就本身
        if all_unlocked and not self.achievements[19]["unlocked"]:
            self.unlock_achievement(19)
    
    def unlock_achievement(self, index):
        """解锁成就"""
        self.achievements[index]["unlocked"] = True
        self.achievements[index]["date"] = datetime.now().isoformat()
        print(f"成就解锁: {self.achievements[index]['name']} - {self.achievements[index]['description']}")
    
    def export_data(self, filename="game_stats_export.json"):
        """导出统计数据"""
        with open(filename, 'w') as f:
            json.dump(self.stats, f, indent=4, default=str)
        return filename
    
    def import_data(self, filename):
        """导入统计数据"""
        if os.path.exists(filename):
            try:
                with open(filename, 'r') as f:
                    imported_data = json.load(f)
                    # 合并数据
                    self.stats.update(imported_data)
                    self.save_stats()
                    return True
            except:
                return False
        return False
    
    def get_win_rate_data(self):
        """获取胜率曲线图数据"""
        # 返回最近20局游戏的胜负情况
        recent_games = self.stats["game_history"][-20:]
        return [1 if game["won"] else 0 for game in recent_games]
    
    def get_average_time_trend(self):
        """获取平均完成时间趋势图数据"""
        # 返回按难度分组的平均时间
        return {
            "easy": self.stats["average_time_by_difficulty"]["easy"],
            "medium": self.stats["average_time_by_difficulty"]["medium"],
            "hard": self.stats["average_time_by_difficulty"]["hard"],
            "extreme": self.stats["average_time_by_difficulty"]["extreme"]
        }
    
    def get_difficulty_distribution(self):
        """获取难度分布饼图数据"""
        return {
            "easy": self.stats["games_by_difficulty"]["easy"],
            "medium": self.stats["games_by_difficulty"]["medium"],
            "hard": self.stats["games_by_difficulty"]["hard"],
            "extreme": self.stats["games_by_difficulty"]["extreme"]
        }
    
    def get_achievement_progress(self):
        """获取成就解锁进度"""
        unlocked = sum(1 for ach in self.achievements if ach["unlocked"])
        total = len(self.achievements)
        return (unlocked, total)