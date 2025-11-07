import unittest
import time
from game_stats import GameStats
from game_replay import GameReplay


class TestGameReplay(unittest.TestCase):
    """测试游戏回放功能"""
    
    def setUp(self):
        """在每个测试方法前执行"""
        self.game_stats = GameStats()
        
        # 创建一些测试数据
        self.test_record_id = self._create_test_data()
    
    def _create_test_data(self):
        """创建测试数据"""
        import datetime
        start_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        end_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # 保存游戏记录
        record_id = self.game_stats.save_game_record(
            difficulty='easy',
            start_time=start_time,
            end_time=end_time,
            duration=30,
            result='win',
            total_tiles=100,
            mines_count=10,
            revealed_tiles=90,
            flaged_tiles=10,
            clicks_count=50,
            errors_count=2
        )
        
        # 保存回放数据
        replay_data = []
        for i in range(100):  # 创建100个动作
            replay_data.append({
                'timestamp': i * 100,  # 每100毫秒一个动作
                'type': 'reveal' if i % 2 == 0 else 'flag',
                'x': i % 10,
                'y': i // 10
            })
        
        self.game_stats.save_game_replay(record_id, replay_data)
        
        return record_id
    
    def test_replay_loading(self):
        """测试回放加载功能"""
        replay = GameReplay(self.test_record_id)
        
        # 验证回放数据加载正确
        self.assertEqual(len(replay.replay_data), 100)
        self.assertEqual(replay.record_id, self.test_record_id)
        self.assertIsNotNone(replay.record_info)
    
    def test_replay_playback(self):
        """测试回放播放功能"""
        replay = GameReplay(self.test_record_id)
        
        # 测试开始播放
        replay.start()
        
        # 验证播放状态
        self.assertTrue(replay.is_playing)
        self.assertFalse(replay.is_paused)
        self.assertEqual(replay.current_step, 0)
        
        # 测试暂停
        replay.pause()
        self.assertTrue(replay.is_paused)
        
        # 测试继续播放
        replay.pause()  # 再次点击暂停按钮
        self.assertFalse(replay.is_paused)
        
        # 测试停止播放
        replay.stop()
        self.assertFalse(replay.is_playing)
        self.assertEqual(replay.current_step, 0)
    
    def test_replay_speed_control(self):
        """测试回放速度控制"""
        replay = GameReplay(self.test_record_id)
        
        # 测试快进
        initial_speed = replay.speed
        replay.fast_forward()
        self.assertEqual(replay.speed, initial_speed + 0.5)
        
        # 测试慢放
        replay.slow_down()
        self.assertEqual(replay.speed, initial_speed)
        
        # 测试重置速度
        replay.reset_speed()
        self.assertEqual(replay.speed, 1.0)
        
        # 测试速度限制
        for _ in range(10):
            replay.fast_forward()
        self.assertEqual(replay.speed, replay.max_speed)
        
        for _ in range(10):
            replay.slow_down()
        self.assertEqual(replay.speed, replay.min_speed)
    
    def test_replay_jump(self):
        """测试跳转到指定步骤"""
        replay = GameReplay(self.test_record_id)
        
        # 跳转到第50步
        replay.jump_to_step(50)
        self.assertEqual(replay.current_step, 50)
        
        # 跳转到边界步骤
        replay.jump_to_step(0)
        self.assertEqual(replay.current_step, 0)
        
        replay.jump_to_step(99)
        self.assertEqual(replay.current_step, 99)
        
        # 跳转到无效步骤
        replay.jump_to_step(200)  # 超过最大步骤
        self.assertEqual(replay.current_step, 99)  # 应该保持在最后一步
    
    def test_replay_key_points(self):
        """测试关键点标记"""
        replay = GameReplay(self.test_record_id)
        
        # 验证关键点标记
        self.assertGreater(len(replay.key_points), 0)
        
        # 检查是否包含第一次点击
        has_first_click = any(description == "第一次点击" for _, description, _ in replay.key_points)
        self.assertTrue(has_first_click)
    
    def test_replay_performance(self):
        """测试回放性能"""
        replay = GameReplay(self.test_record_id)
        
        # 模拟播放过程
        replay.start()
        
        steps_processed = 0
        start_time = time.time()
        
        while time.time() - start_time < 1.0 and replay.is_playing:
            action = replay.update()
            if action:
                steps_processed += 1
            
            # 模拟游戏循环延迟
            time.sleep(0.01)
        
        replay.stop()
        
        print(f"\n回放性能测试:")
        print(f"处理步骤数: {steps_processed}")
        print(f"每秒处理步骤: {steps_processed:.2f}")
        
        # 验证性能指标
        self.assertGreater(steps_processed, 0)


if __name__ == '__main__':
    unittest.main()