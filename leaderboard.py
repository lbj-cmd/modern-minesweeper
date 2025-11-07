import sqlite3
from os.path import join, getcwd


class Leaderboard:
    def __init__(self):
        self.db_path = join(getcwd(), 'game_stats.db')
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 创建排行榜表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS leaderboard (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player_name TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                time INTEGER NOT NULL,  -- 秒数
                date DATETIME NOT NULL,
                is_online INTEGER NOT NULL DEFAULT 0
            )
        ''')
        
        conn.commit()
        conn.close()

    def add_score(self, player_name, difficulty, time_seconds, date=None, is_online=False):
        """添加分数到排行榜"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if date is None:
            import datetime
            date = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        cursor.execute('''
            INSERT INTO leaderboard (player_name, difficulty, time, date, is_online)
            VALUES (?, ?, ?, ?, ?)
        ''', (player_name, difficulty, time_seconds, date, 1 if is_online else 0))
        
        conn.commit()
        conn.close()

    def get_top_scores(self, difficulty, limit=10, online_only=False):
        """获取指定难度的排行榜前N名"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if online_only:
            cursor.execute('''
                SELECT player_name, time, date FROM leaderboard 
                WHERE difficulty = ? AND is_online = 1
                ORDER BY time ASC
                LIMIT ?
            ''', (difficulty, limit))
        else:
            cursor.execute('''
                SELECT player_name, time, date FROM leaderboard 
                WHERE difficulty = ?
                ORDER BY time ASC
                LIMIT ?
            ''', (difficulty, limit))
        
        scores = cursor.fetchall()
        conn.close()
        return scores

    def get_global_ranking(self, difficulty, time_seconds):
        """获取指定时间在全球排行榜中的排名"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT COUNT(*) + 1 FROM leaderboard 
            WHERE difficulty = ? AND time < ? AND is_online = 1
        ''', (difficulty, time_seconds))
        
        rank = cursor.fetchone()[0]
        conn.close()
        return rank

    def get_local_ranking(self, difficulty, time_seconds):
        """获取指定时间在本地排行榜中的排名"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT COUNT(*) + 1 FROM leaderboard 
            WHERE difficulty = ? AND time < ? AND is_online = 0
        ''', (difficulty, time_seconds))
        
        rank = cursor.fetchone()[0]
        conn.close()
        return rank

    def clear_local_scores(self, difficulty=None):
        """清除本地排行榜分数"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if difficulty:
            cursor.execute('''
                DELETE FROM leaderboard 
                WHERE difficulty = ? AND is_online = 0
            ''', (difficulty,))
        else:
            cursor.execute('DELETE FROM leaderboard WHERE is_online = 0')
        
        conn.commit()
        conn.close()

    def sync_online_scores(self):
        """同步在线排行榜（模拟实现）"""
        # 这里可以实现与在线服务器的同步逻辑
        # 目前只是模拟功能
        print("模拟同步在线排行榜...")
        return True


if __name__ == '__main__':
    # 测试排行榜功能
    leaderboard = Leaderboard()
    
    # 添加测试分数
    leaderboard.add_score("Player1", "easy", 10)
    leaderboard.add_score("Player2", "easy", 15)
    leaderboard.add_score("Player3", "easy", 8)
    
    # 获取排行榜
    top_scores = leaderboard.get_top_scores("easy", 5)
    print("Easy难度排行榜:")
    for i, (name, time, date) in enumerate(top_scores):
        print(f"{i+1}. {name} - {time}秒 ({date})")
    
    # 获取排名
    rank = leaderboard.get_local_ranking("easy", 12)
    print(f"12秒在本地Easy难度的排名: {rank}")