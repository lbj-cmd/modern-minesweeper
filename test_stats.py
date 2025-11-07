import unittest
import datetime
import time
from game_stats import GameStats


class TestGameStats(unittest.TestCase):
    """测试游戏统计功能"""
    
    def setUp(self):
        """在每个测试方法前执行"""
        # 使用测试专用的数据库文件
        self.game_stats = GameStats(db_name='test_game_stats.db')
        
    def test_save_and_retrieve_record(self):
        """测试保存和获取游戏记录"""
        # 保存测试记录
        start_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        end_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        record_id = self.game_stats.save_game_record(
            difficulty='easy',
            start_time=start_time,
            end_time=end_time,
            duration=10,
            result='win',
            total_tiles=100,
            mines_count=10,
            revealed_tiles=90,
            flaged_tiles=10,
            clicks_count=50,
            errors_count=2
        )
        
        # 验证记录ID是整数
        self.assertIsInstance(record_id, int)
        
        # 获取所有记录
        records = self.game_stats.get_all_records()
        self.assertGreater(len(records), 0)
        
        # 验证保存的记录存在
        record_found = False
        for record in records:
            if record[0] == record_id:
                record_found = True
                break
        self.assertTrue(record_found)
    
    def test_save_and_retrieve_replay(self):
        """测试保存和获取游戏回放"""
        # 先保存一个游戏记录
        start_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        end_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        record_id = self.game_stats.save_game_record(
            difficulty='easy',
            start_time=start_time,
            end_time=end_time,
            duration=10,
            result='win',
            total_tiles=100,
            mines_count=10,
            revealed_tiles=90,
            flaged_tiles=10,
            clicks_count=50,
            errors_count=2
        )
        
        # 保存回放数据
        replay_data = [
            {'timestamp': 0, 'type': 'reveal', 'x': 0, 'y': 0},
            {'timestamp': 1000, 'type': 'flag', 'x': 1, 'y': 1},
            {'timestamp': 2000, 'type': 'chord', 'x': 2, 'y': 2}
        ]
        
        self.game_stats.save_game_replay(record_id, replay_data)
        
        # 获取回放数据
        retrieved_replay = self.game_stats.get_replay_by_record_id(record_id)
        
        # 验证回放数据
        self.assertEqual(len(retrieved_replay), len(replay_data))
        for i, action in enumerate(retrieved_replay):
            self.assertEqual(action[1], record_id)
            self.assertEqual(action[2], replay_data[i]['timestamp'])
            self.assertEqual(action[3], replay_data[i]['type'])
            self.assertEqual(action[4], replay_data[i]['x'])
            self.assertEqual(action[5], replay_data[i]['y'])
    
    def test_statistics_calculation(self):
        """测试统计数据计算"""
        # 保存多个测试记录
        start_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        end_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        for i in range(5):
            self.game_stats.save_game_record(
                difficulty='easy',
                start_time=start_time,
                end_time=end_time,
                duration=10 + i,
                result='win' if i % 2 == 0 else 'lose',
                total_tiles=100,
                mines_count=10,
                revealed_tiles=90,
                flaged_tiles=10,
                clicks_count=50 + i * 5,
                errors_count=2 + i
            )
        
        # 测试整体统计
        overall_stats = self.game_stats.get_overall_stats()
        self.assertEqual(overall_stats[0], 5)  # 总游戏数
        self.assertEqual(overall_stats[1], 3)  # 胜场数
        
        # 测试胜率计算
        win_rate = self.game_stats.get_win_rate()
        self.assertEqual(win_rate, 60.0)  # 3/5 = 60%
        
        # 测试点击效率
        click_efficiency = self.game_stats.get_click_efficiency()
        expected_efficiency = (90 * 5) / (50 + 55 + 60 + 65 + 70)  # 450 / 300 = 1.5
        self.assertEqual(click_efficiency, 1.5)
    
    def test_difficulty_stats(self):
        """测试按难度统计"""
        # 保存不同难度的记录
        start_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        end_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # Easy难度记录
        for i in range(3):
            self.game_stats.save_game_record(
                difficulty='easy',
                start_time=start_time,
                end_time=end_time,
                duration=10 + i,
                result='win',
                total_tiles=100,
                mines_count=10,
                revealed_tiles=90,
                flaged_tiles=10,
                clicks_count=50 + i * 5,
                errors_count=2 + i
            )
        
        # Medium难度记录
        for i in range(2):
            self.game_stats.save_game_record(
                difficulty='medium',
                start_time=start_time,
                end_time=end_time,
                duration=20 + i * 5,
                result='lose',
                total_tiles=225,
                mines_count=35,
                revealed_tiles=150,
                flaged_tiles=25,
                clicks_count=100 + i * 10,
                errors_count=5 + i * 2
            )
        
        # 测试Easy难度统计
        easy_stats = self.game_stats.get_stats_by_difficulty('easy')
        self.assertEqual(easy_stats[0], 3)
        self.assertEqual(easy_stats[1], 3)
        
        # 测试Medium难度统计
        medium_stats = self.game_stats.get_stats_by_difficulty('medium')
        self.assertEqual(medium_stats[0], 2)
        self.assertEqual(medium_stats[1], 0)


    def tearDown(self):
        """在每个测试方法后执行"""
        import os
        # 删除测试数据库文件
        if os.path.exists('test_game_stats.db'):
            os.remove('test_game_stats.db')

if __name__ == '__main__':
    unittest.main()