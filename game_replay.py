import pygame
import time
from game_stats import GameStats


class GameReplay:
    def __init__(self, record_id):
        self.record_id = record_id
        self.game_stats = GameStats()
        self.replay_data = []
        self.record_info = None
        self.load_replay()
        
        self.is_playing = False
        self.is_paused = False
        self.current_step = 0
        self.start_time = 0
        self.speed = 1.0  # 播放速度倍率
        self.max_speed = 5.0
        self.min_speed = 0.5
        
        self.key_points = []  # 关键点标记
        self.analyze_key_points()

    def load_replay(self):
        # 获取记录信息
        records = self.game_stats.get_all_records()
        for record in records:
            if record[0] == self.record_id:
                self.record_info = record
                break
        
        if not self.record_info:
            raise ValueError(f"找不到记录ID为 {self.record_id} 的游戏记录")
        
        # 获取回放数据
        self.replay_data = self.game_stats.get_replay_by_record_id(self.record_id)
        
        if not self.replay_data:
            raise ValueError(f"找不到记录ID为 {self.record_id} 的回放数据")

    def analyze_key_points(self):
        """分析回放数据，标记关键点"""
        for i, action in enumerate(self.replay_data):
            action_type = action[3]
            x = action[4]
            y = action[5]
            
            # 标记第一次点击
            if i == 0:
                self.key_points.append((i, "第一次点击", (x, y)))
            
            # 标记揭示雷区（游戏结束）
            if action_type == "reveal":
                # 假设最后一个揭示动作是点击雷区（需要根据实际游戏逻辑调整）
                if i == len(self.replay_data) - 1:
                    self.key_points.append((i, "点击雷区 - 游戏结束", (x, y)))
            
            # 标记成功完成游戏
            if action_type == "reveal" and i == len(self.replay_data) - 1:
                self.key_points.append((i, "成功完成游戏", (x, y)))

    def start(self):
        """开始播放回放"""
        self.is_playing = True
        self.is_paused = False
        self.start_time = time.time()
        self.current_step = 0

    def pause(self):
        """暂停播放"""
        self.is_paused = not self.is_paused

    def stop(self):
        """停止播放"""
        self.is_playing = False
        self.is_paused = False
        self.current_step = 0

    def fast_forward(self):
        """快进"""
        self.speed = min(self.speed + 0.5, self.max_speed)

    def slow_down(self):
        """慢放"""
        self.speed = max(self.speed - 0.5, self.min_speed)

    def reset_speed(self):
        """重置播放速度"""
        self.speed = 1.0

    def jump_to_step(self, step):
        """跳转到指定步骤"""
        if 0 <= step < len(self.replay_data):
            self.current_step = step

    def update(self):
        """更新回放状态"""
        if not self.is_playing or self.is_paused:
            return None
        
        if self.current_step >= len(self.replay_data):
            self.is_playing = False
            return None
        
        # 计算当前应该执行的步骤
        elapsed_time = (time.time() - self.start_time) * 1000  # 转换为毫秒
        target_time = self.replay_data[self.current_step][2] / self.speed
        
        if elapsed_time >= target_time:
            current_action = self.replay_data[self.current_step]
            self.current_step += 1
            return current_action
        
        return None

    def render_info(self, surface, font):
        """渲染回放信息"""
        if not self.record_info:
            return
        
        info_text = [
            f"记录ID: {self.record_id}",
            f"难度: {self.record_info[1]}",
            f"结果: {self.record_info[5]}",
            f"时长: {self.record_info[4]}秒",
            f"总点击: {self.record_info[10]}",
            f"错误次数: {self.record_info[11]}",
            f"播放速度: {self.speed}x",
            f"进度: {self.current_step}/{len(self.replay_data)}"
        ]
        
        for i, text in enumerate(info_text):
            text_surface = font.render(text, True, (228, 218, 167))
            surface.blit(text_surface, (10, 10 + i * 25))

    def render_key_points(self, surface, font):
        """渲染关键点标记"""
        for i, (step, description, (x, y)) in enumerate(self.key_points):
            if step == self.current_step:
                color = (255, 0, 0)
            else:
                color = (228, 218, 167)
            
            text_surface = font.render(f"{step}: {description}", True, color)
            surface.blit(text_surface, (10, 200 + i * 25))

    def get_current_action(self):
        """获取当前步骤的动作"""
        if self.current_step < len(self.replay_data):
            return self.replay_data[self.current_step]
        return None


if __name__ == '__main__':
    # 测试回放功能
    import sys
    if len(sys.argv) != 2:
        print("Usage: python game_replay.py <record_id>")
        sys.exit(1)
    
    record_id = int(sys.argv[1])
    replay = GameReplay(record_id)
    print(f"加载回放: 记录ID {record_id}")
    print(f"回放包含 {len(replay.replay_data)} 个动作")
    print(f"关键点: {replay.key_points}")