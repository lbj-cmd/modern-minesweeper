from collections import defaultdict

# 游戏分析系统
class GameAnalysis:
    def __init__(self, game_stats):
        self.game_stats = game_stats
    
    def analyze_game_patterns(self):
        """分析游戏模式"""
        history = self.game_stats.stats["game_history"]
        if not history:
            return {}
        
        # 计算各难度的胜率
        win_rates = {}
        for diff in ["easy", "medium", "hard", "extreme"]:
            games = self.game_stats.stats["games_by_difficulty"][diff]
            wins = self.game_stats.stats["wins_by_difficulty"][diff]
            win_rates[diff] = wins / games if games > 0 else 0
        
        # 计算平均完成时间
        avg_time = self.game_stats.stats["average_time"]
        
        # 计算完美游戏比例
        perfect_games = self.game_stats.stats["perfect_games"]
        total_games = self.game_stats.stats["total_games"]
        perfect_ratio = perfect_games / total_games if total_games > 0 else 0
        
        return {
            "win_rates": win_rates,
            "average_time": avg_time,
            "perfect_ratio": perfect_ratio,
            "total_games": total_games
        }
    
    def analyze_player_behavior(self):
        """分析玩家行为"""
        history = self.game_stats.stats["game_history"]
        if not history:
            return {}
        
        behavior = {
            "quick_games": 0,  # < 30秒
            "normal_games": 0,  # 30-60秒
            "slow_games": 0,  # > 60秒
            "perfect_streaks": [],
            "total_flags_used": 0
        }
        
        current_streak = 0
        for game in history:
            time_taken = game["time_taken"]
            if time_taken < 30:
                behavior["quick_games"] += 1
            elif time_taken < 60:
                behavior["normal_games"] += 1
            else:
                behavior["slow_games"] += 1
            
            if game["perfect"]:
                current_streak += 1
            else:
                if current_streak > 0:
                    behavior["perfect_streaks"].append(current_streak)
                    current_streak = 0
        
        if current_streak > 0:
            behavior["perfect_streaks"].append(current_streak)
        
        # 计算平均完美连胜
        avg_perfect_streak = sum(behavior["perfect_streaks"]) / len(behavior["perfect_streaks"]) if behavior["perfect_streaks"] else 0
        
        return {
            **behavior,
            "avg_perfect_streak": avg_perfect_streak
        }
    
    def recommend_difficulty(self):
        """智能难度推荐算法"""
        # 基于玩家的胜率和平均时间推荐合适的难度
        win_rates = self.analyze_game_patterns()["win_rates"]
        
        # 难度优先级：easy < medium < hard < extreme
        difficulties = ["easy", "medium", "hard", "extreme"]
        
        # 寻找胜率在60-80%之间的难度
        recommended = "medium"  # 默认推荐
        best_match = None
        min_diff = float('inf')
        
        for diff in difficulties:
            win_rate = win_rates[diff]
            if win_rate == 0:  # 还没有玩过这个难度
                continue
            
            # 计算与目标胜率(70%)的差距
            diff_from_target = abs(win_rate - 0.7)
            if diff_from_target < min_diff:
                min_diff = diff_from_target
                best_match = diff
        
        if best_match:
            recommended = best_match
        
        # 调整推荐：如果玩家在当前推荐难度的胜率超过85%，则提升一个难度
        current_win_rate = win_rates[recommended]
        if current_win_rate > 0.85:
            idx = difficulties.index(recommended)
            if idx < len(difficulties) - 1:
                recommended = difficulties[idx + 1]
        
        # 如果玩家在当前推荐难度的胜率低于40%，则降低一个难度
        elif current_win_rate < 0.4:
            idx = difficulties.index(recommended)
            if idx > 0:
                recommended = difficulties[idx - 1]
        
        return recommended
    
    def predict_game_outcome(self, difficulty):
        """预测游戏结果"""
        # 基于历史数据预测玩家在给定难度下的胜率
        win_rates = self.analyze_game_patterns()["win_rates"]
        
        if difficulty in win_rates:
            return win_rates[difficulty]
        return 0.5  # 默认50%胜率
    
    def get_performance_trend(self):
        """获取玩家表现趋势"""
        history = self.game_stats.stats["game_history"]
        if len(history) < 5:
            return []
        
        # 计算最近10局游戏的胜率趋势
        recent_games = history[-10:]
        trends = []
        
        for i in range(1, len(recent_games) + 1):
            subset = recent_games[:i]
            wins = sum(1 for game in subset if game["won"])
            win_rate = wins / i
            trends.append(win_rate)
        
        return trends

# 初始化游戏分析系统
def init_game_analysis(game_stats):
    return GameAnalysis(game_stats)