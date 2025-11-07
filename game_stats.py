import sqlite3
import datetime
from os.path import join
from os import getcwd


class GameStats:
    def __init__(self, db_name='game_stats.db'):
        self.db_path = join(getcwd(), db_name)
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 创建游戏记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS game_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                difficulty TEXT NOT NULL,
                start_time DATETIME NOT NULL,
                end_time DATETIME NOT NULL,
                duration INTEGER NOT NULL,  -- 秒数
                result TEXT NOT NULL,       -- 'win'或'lose'
                total_tiles INTEGER NOT NULL,
                mines_count INTEGER NOT NULL,
                revealed_tiles INTEGER NOT NULL,
                flaged_tiles INTEGER NOT NULL,
                clicks_count INTEGER NOT NULL,
                errors_count INTEGER NOT NULL  -- 错误标记或点击雷区的次数
            )
        ''')
        
        # 创建游戏回放表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS game_replays (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                record_id INTEGER NOT NULL,
                timestamp INTEGER NOT NULL,  -- 相对于游戏开始的毫秒数
                action_type TEXT NOT NULL,   -- 'reveal', 'flag', 'chord'
                x INTEGER NOT NULL,
                y INTEGER NOT NULL,
                FOREIGN KEY (record_id) REFERENCES game_records (id)
            )
        ''')
        
        conn.commit()
        conn.close()

    def save_game_record(self, difficulty, start_time, end_time, duration, result,
                       total_tiles, mines_count, revealed_tiles, flaged_tiles,
                       clicks_count, errors_count):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO game_records (difficulty, start_time, end_time, duration, result, 
                                     total_tiles, mines_count, revealed_tiles, flaged_tiles, 
                                     clicks_count, errors_count)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (difficulty, start_time, end_time, duration, result, total_tiles, mines_count,
              revealed_tiles, flaged_tiles, clicks_count, errors_count))
        
        record_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return record_id

    def save_game_replay(self, record_id, replay_data):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        for action in replay_data:
            cursor.execute('''
                INSERT INTO game_replays (record_id, timestamp, action_type, x, y)
                VALUES (?, ?, ?, ?, ?)
            ''', (record_id, action['timestamp'], action['type'], action['x'], action['y']))
        
        conn.commit()
        conn.close()

    def get_all_records(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM game_records ORDER BY start_time DESC')
        records = cursor.fetchall()
        
        conn.close()
        return records

    def get_replay_by_record_id(self, record_id):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM game_replays WHERE record_id = ? ORDER BY timestamp', (record_id,))
        replay = cursor.fetchall()
        
        conn.close()
        return replay

    def get_stats_by_difficulty(self, difficulty):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT COUNT(*) as total_games, 
                   SUM(CASE WHEN result = 'win' THEN 1 ELSE 0 END) as wins,
                   AVG(duration) as avg_duration,
                   AVG(clicks_count) as avg_clicks,
                   AVG(errors_count) as avg_errors
            FROM game_records 
            WHERE difficulty = ?
        ''', (difficulty,))
        
        stats = cursor.fetchone()
        conn.close()
        return stats

    def get_overall_stats(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT COUNT(*) as total_games, 
                   SUM(CASE WHEN result = 'win' THEN 1 ELSE 0 END) as wins,
                   AVG(duration) as avg_duration,
                   AVG(clicks_count) as avg_clicks,
                   AVG(errors_count) as avg_errors
            FROM game_records
        ''')
        
        stats = cursor.fetchone()
        conn.close()
        return stats

    def get_win_rate(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT COUNT(*) as total_games, 
                   SUM(CASE WHEN result = 'win' THEN 1 ELSE 0 END) as wins
            FROM game_records
        ''')
        
        result = cursor.fetchone()
        conn.close()
        
        if result[0] == 0:
            return 0.0
        return round(result[1] / result[0] * 100, 2)

    def get_click_efficiency(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT SUM(revealed_tiles) as total_revealed, 
                   SUM(clicks_count) as total_clicks
            FROM game_records
        ''')
        
        result = cursor.fetchone()
        conn.close()
        
        if result[1] == 0:
            return 0.0
        return round(result[0] / result[1], 2)


if __name__ == '__main__':
    stats = GameStats()
    print("数据库初始化完成")