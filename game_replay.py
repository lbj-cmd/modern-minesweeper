import json
import os
from datetime import datetime

# 游戏回放系统
class GameReplay:
    def __init__(self):
        self.replay_dir = "replays"
        if not os.path.exists(self.replay_dir):
            os.makedirs(self.replay_dir)
        self.current_replay = None
        self.replay_recording = False
    
    def start_recording(self, difficulty):
        """开始记录游戏回放"""
        self.replay_recording = True
        self.current_replay = {
            "difficulty": difficulty,
            "start_time": datetime.now().isoformat(),
            "actions": [],
            "end_time": None,
            "result": None
        }
    
    def record_action(self, action_type, x, y, timestamp):
        """记录玩家操作
        action_type: "reveal", "flag", "chord", "reset"
        x, y: 棋盘坐标
        timestamp: 相对于游戏开始的时间（秒）
        """
        if self.replay_recording:
            action = {
                "type": action_type,
                "x": x,
                "y": y,
                "timestamp": timestamp
            }
            self.current_replay["actions"].append(action)
    
    def stop_recording(self, result, final_time):
        """停止记录游戏回放"""
        if self.replay_recording:
            self.replay_recording = False
            self.current_replay["end_time"] = datetime.now().isoformat()
            self.current_replay["result"] = result
            self.current_replay["final_time"] = final_time
            
            # 保存回放文件
            replay_filename = f"{self.replay_dir}/replay_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(replay_filename, 'w') as f:
                json.dump(self.current_replay, f, indent=4, default=str)
            
            self.current_replay = None
            return replay_filename
        return None
    
    def load_replay(self, filename):
        """加载游戏回放"""
        replay_path = os.path.join(self.replay_dir, filename)
        if os.path.exists(replay_path):
            try:
                with open(replay_path, 'r') as f:
                    return json.load(f)
            except:
                pass
        return None
    
    def list_replays(self):
        """列出所有回放文件"""
        if os.path.exists(self.replay_dir):
            return sorted(os.listdir(self.replay_dir), reverse=True)
        return []
    
    def delete_replay(self, filename):
        """删除回放文件"""
        replay_path = os.path.join(self.replay_dir, filename)
        if os.path.exists(replay_path):
            os.remove(replay_path)
            return True
        return False

# 初始化游戏回放系统
game_replay = GameReplay()