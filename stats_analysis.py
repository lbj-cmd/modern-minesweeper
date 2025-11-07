import sqlite3
import datetime
from os.path import join, getcwd


class StatsAnalysis:
    def __init__(self):
        self.db_path = join(getcwd(), 'game_stats.db')

    def get_error_analysis(self):
        """分析玩家常犯的错误模式"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 总游戏数和失败数
        cursor.execute('''
            SELECT COUNT(*) as total_games, 
                   SUM(CASE WHEN result = 'lose' THEN 1 ELSE 0 END) as lose_games
            FROM game_records
        ''')
        total_stats = cursor.fetchone()
        
        if total_stats[0] == 0:
            conn.close()
            return {}
        
        # 失败率
        lose_rate = round(total_stats[1] / total_stats[0] * 100, 2)
        
        # 按难度分析错误
        cursor.execute('''
            SELECT difficulty, 
                   COUNT(*) as games, 
                   SUM(errors_count) as total_errors,
                   AVG(errors_count) as avg_errors_per_game
            FROM game_records
            GROUP BY difficulty
        ''')
        difficulty_errors = cursor.fetchall()
        
        # 错误类型分析（假设errors_count包含错误标记和点击雷区的次数）
        cursor.execute('''
            SELECT 
                CASE 
                    WHEN errors_count = 0 THEN '无错误' 
                    WHEN errors_count BETWEEN 1 AND 2 THEN '少量错误' 
                    WHEN errors_count BETWEEN 3 AND 5 THEN '中等错误' 
                    ELSE '大量错误' 
                END as error_category, 
                COUNT(*) as games
            FROM game_records
            GROUP BY error_category
        ''')
        error_categories = cursor.fetchall()
        
        # 游戏时长与错误的关系
        cursor.execute('''
            SELECT 
                CASE 
                    WHEN duration < 60 THEN '1分钟以内' 
                    WHEN duration BETWEEN 60 AND 120 THEN '1-2分钟' 
                    WHEN duration BETWEEN 121 AND 300 THEN '2-5分钟' 
                    ELSE '5分钟以上' 
                END as time_category, 
                AVG(errors_count) as avg_errors
            FROM game_records
            GROUP BY time_category
        ''')
        time_error_relation = cursor.fetchall()
        
        conn.close()
        
        # 整理分析结果
        analysis = {
            'total_games': total_stats[0],
            'lose_games': total_stats[1],
            'lose_rate': lose_rate,
            'difficulty_errors': difficulty_errors,
            'error_categories': error_categories,
            'time_error_relation': time_error_relation
        }
        
        return analysis

    def get_performance_trend(self, days=7):
        """获取最近几天的表现趋势"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 获取最近days天的日期范围
        end_date = datetime.datetime.now()
        start_date = end_date - datetime.timedelta(days=days)
        
        cursor.execute('''
            SELECT 
                DATE(start_time) as date,
                COUNT(*) as games,
                SUM(CASE WHEN result = 'win' THEN 1 ELSE 0 END) as wins,
                AVG(duration) as avg_duration,
                AVG(errors_count) as avg_errors
            FROM game_records
            WHERE DATE(start_time) BETWEEN ? AND ?
            GROUP BY DATE(start_time)
            ORDER BY date
        ''', (start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d')))
        
        trend_data = cursor.fetchall()
        conn.close()
        
        return trend_data

    def get_click_efficiency_analysis(self):
        """分析点击效率"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT difficulty, 
                   AVG(revealed_tiles / clicks_count) as avg_efficiency
            FROM game_records
            WHERE clicks_count > 0
            GROUP BY difficulty
        ''')
        
        efficiency_data = cursor.fetchall()
        conn.close()
        
        return efficiency_data

    def generate_detailed_report(self):
        """生成详细的分析报告"""
        error_analysis = self.get_error_analysis()
        performance_trend = self.get_performance_trend()
        efficiency_analysis = self.get_click_efficiency_analysis()
        
        report = {
            'error_analysis': error_analysis,
            'performance_trend': performance_trend,
            'efficiency_analysis': efficiency_analysis
        }
        
        return report

    def print_analysis_report(self):
        """打印分析报告"""
        report = self.generate_detailed_report()
        
        print("=== 游戏错误分析报告 ===")
        print()
        
        if report['error_analysis']:
            ea = report['error_analysis']
            print(f"总游戏数: {ea['total_games']}")
            print(f"失败数: {ea['lose_games']}")
            print(f"失败率: {ea['lose_rate']}%")
            print()
            
            print("按难度错误分析:")
            for difficulty, games, total_errors, avg_errors in ea['difficulty_errors']:
                print(f"  {difficulty}: {games}局, 总错误{total_errors}, 每局平均错误{round(avg_errors, 2)}")
            print()
            
            print("错误类型分布:")
            for category, games in ea['error_categories']:
                print(f"  {category}: {games}局")
            print()
            
            print("游戏时长与错误关系:")
            for time_cat, avg_errors in ea['time_error_relation']:
                print(f"  {time_cat}: 平均错误{round(avg_errors, 2)}")
        
        print()
        print("=== 表现趋势分析 ===")
        if report['performance_trend']:
            for date, games, wins, avg_duration, avg_errors in report['performance_trend']:
                win_rate = round(wins / games * 100, 2) if games > 0 else 0
                print(f"{date}: {games}局, 胜率{win_rate}%, 平均时长{round(avg_duration, 1)}秒, 平均错误{round(avg_errors, 2)}")
        
        print()
        print("=== 点击效率分析 ===")
        if report['efficiency_analysis']:
            for difficulty, avg_efficiency in report['efficiency_analysis']:
                print(f"{difficulty}: 平均点击效率{round(avg_efficiency, 2)}")
        
        print()
        print("=== 报告结束 ===")


if __name__ == '__main__':
    # 测试分析功能
    analyzer = StatsAnalysis()
    analyzer.print_analysis_report()