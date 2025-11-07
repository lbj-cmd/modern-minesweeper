import os
import json
import zlib
import hashlib
import datetime
import logging
from enum import Enum

# 配置日志
logging.basicConfig(filename='save_system.log', level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

class SaveMode(Enum):
    """存档模式枚举"""
    QUICK = "quick"
    AUTO = "auto"
    MANUAL = "manual"

class SaveSystem:
    """智能化游戏存档系统"""
    
    def __init__(self):
        self.save_dir = "saves"
        self.version = "1.0.0"
        self.quick_save_slot = "quick_save"
        self.auto_save_interval = 300  # 5分钟自动存档一次
        self.last_auto_save_time = 0
        
        # 确保存档目录存在
        if not os.path.exists(self.save_dir):
            os.makedirs(self.save_dir)
    
    def create_save_filename(self, mode, slot_name=None):
        """创建存档文件名"""
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if mode == SaveMode.QUICK:
            return os.path.join(self.save_dir, f"{self.quick_save_slot}.sav")
        elif mode == SaveMode.AUTO:
            return os.path.join(self.save_dir, f"auto_save_{timestamp}.sav")
        elif mode == SaveMode.MANUAL:
            if not slot_name:
                slot_name = timestamp
            return os.path.join(self.save_dir, f"manual_save_{slot_name}.sav")
        
        return None
    
    def save_game(self, game_state, mode=SaveMode.MANUAL, slot_name=None):
        """保存游戏状态"""
        try:
            # 创建存档文件名
            filename = self.create_save_filename(mode, slot_name)
            if not filename:
                raise ValueError(f"无效的存档模式: {mode}")
            
            # 构建存档数据
            save_data = {
                "version": self.version,
                "timestamp": datetime.datetime.now().isoformat(),
                "mode": mode.value,
                "game_state": game_state
            }
            
            # 尝试获取上一个存档数据以进行差分压缩
            prev_save_data = None
            if mode != SaveMode.QUICK:  # 快速存档不使用差分压缩
                save_files = self.get_save_files()
                if save_files and len(save_files) > 1:
                    # 找到同一模式的上一个存档
                    for file in save_files:
                        if file != filename:  # 排除当前要创建的文件
                            try:
                                with open(file, 'rb') as f:
                                    prev_compressed = f.read()
                                prev_json = zlib.decompress(prev_compressed)
                                prev_save_data = json.loads(prev_json.decode('utf-8'))
                                break
                            except:
                                continue
            
            # 使用差分压缩
            if prev_save_data:
                # 计算当前存档与上一个存档的差异
                diff_data = self._calculate_diff(prev_save_data, save_data)
                # 标记为差分存档
                diff_data["is_diff"] = True
                json_data = json.dumps(diff_data, default=str).encode('utf-8')
            else:
                # 完整存档
                save_data["is_diff"] = False
                json_data = json.dumps(save_data, default=str).encode('utf-8')
            
            # 计算校验和
            checksum = hashlib.sha256(json_data).hexdigest()
            
            # 更新存档数据的校验和
            if prev_save_data:
                diff_data["checksum"] = checksum
                json_data = json.dumps(diff_data, default=str).encode('utf-8')
            else:
                save_data["checksum"] = checksum
                json_data = json.dumps(save_data, default=str).encode('utf-8')
            
            # 使用zlib压缩数据
            compressed_data = zlib.compress(json_data, level=9)
            
            # 写入文件
            with open(filename, 'wb') as f:
                f.write(compressed_data)
            
            # 记录日志
            logging.info(f"存档成功: {filename}")
            logging.info(f"存档版本: {self.version}")
            logging.info(f"压缩率: {len(json_data)/len(compressed_data):.2f}x")
            logging.info(f"数据校验和: {checksum}")
            if prev_save_data:
                logging.info(f"使用差分压缩，基于存档: {save_files[1]}")
            
            return True, filename
            
        except Exception as e:
            logging.error(f"存档失败: {str(e)}")
            return False, str(e)
    
    def load_game(self, filename):
        """加载游戏状态"""
        try:
            if not os.path.exists(filename):
                raise FileNotFoundError(f"存档文件不存在: {filename}")
            
            # 读取压缩数据
            with open(filename, 'rb') as f:
                compressed_data = f.read()
            
            # 解压缩数据
            json_data = zlib.decompress(compressed_data)
            
            # 解析JSON
            save_data = json.loads(json_data.decode('utf-8'))
            
            # 验证校验和 - 兼容旧版本存档
            if "checksum" in save_data:
                expected_checksum = save_data["checksum"]
                # 创建一个不包含checksum的临时数据副本
                temp_save_data = save_data.copy()
                temp_save_data.pop("checksum")
                temp_json = json.dumps(temp_save_data, default=str).encode('utf-8')
                actual_checksum = hashlib.sha256(temp_json).hexdigest()
                
                if expected_checksum != actual_checksum:
                    raise ValueError("存档文件损坏: 校验和不匹配")
            else:
                # 旧版本存档没有校验和，直接加载
                logging.warning("加载旧版本存档: 缺少校验和字段")
            
            # 处理差分存档
            if "is_diff" in save_data and save_data["is_diff"]:
                # 找到基础存档并加载
                base_save_data = self._get_base_save_data(save_data)
                if not base_save_data:
                    raise ValueError("无法找到差分存档的基础存档")
                # 应用差异
                save_data = self._apply_diff(base_save_data, save_data)
            
            # 版本兼容性检查
            if save_data["version"] != self.version:
                logging.info(f"存档版本不匹配: {save_data['version']} -> {self.version}")
                # 执行版本迁移
                migrated_state = self.migrate_save_data(save_data["game_state"], save_data["version"])
                save_data["game_state"] = migrated_state
            
            # 记录日志
            logging.info(f"加载成功: {filename}")
            logging.info(f"存档版本: {save_data['version']}")
            
            return True, save_data["game_state"]
            
        except zlib.error as e:
            logging.error(f"存档解压缩失败: {str(e)}")
            # 尝试修复损坏的存档
            return self.repair_corrupted_save(filename)
        except json.JSONDecodeError as e:
            logging.error(f"存档JSON解析失败: {str(e)}")
            return self.repair_corrupted_save(filename)
        except Exception as e:
            logging.error(f"加载失败: {str(e)}")
            return False, str(e)
    
    def migrate_save_data(self, old_state, old_version):
        """迁移旧版本存档数据"""
        logging.info(f"开始迁移存档数据: {old_version} -> {self.version}")
        
        migrated_state = old_state.copy()
        
        # 版本迁移逻辑
        # 从1.0.0版本迁移到1.1.0版本
        if old_version == "1.0.0" and self.version >= "1.1.0":
            if "theme" not in migrated_state:
                migrated_state["theme"] = 1  # 设置默认主题
            logging.info("已添加默认主题字段")
        
        # 从旧版本迁移到1.2.0版本
        if old_version < "1.2.0" and self.version >= "1.2.0":
            if "sound" not in migrated_state:
                migrated_state["sound"] = True  # 设置默认音效为开启
            logging.info("已添加默认音效字段")
        
        # 从1.2.0版本迁移到1.3.0版本
        if old_version < "1.3.0" and self.version >= "1.3.0":
            if "show_starting_tile" not in migrated_state:
                migrated_state["show_starting_tile"] = True  # 设置默认显示安全起始 tile
            logging.info("已添加默认显示安全起始 tile 字段")
        
        # 从1.3.0版本迁移到1.4.0版本
        if old_version < "1.4.0" and self.version >= "1.4.0":
            if "game_time" not in migrated_state:
                migrated_state["game_time"] = 0  # 设置默认游戏时间为0
            logging.info("已添加默认游戏时间字段")
        
        # 从1.4.0版本迁移到1.5.0版本
        if old_version < "1.5.0" and self.version >= "1.5.0":
            if "difficulty" not in migrated_state:
                migrated_state["difficulty"] = 1  # 设置默认难度为简单
            logging.info("已添加默认难度字段")
        
        logging.info("存档数据迁移完成")
        return migrated_state
    
    def repair_corrupted_save(self, filename):
        """修复损坏的存档文件"""
        logging.info(f"尝试修复损坏的存档: {filename}")
        
        # 策略1: 尝试部分修复JSON数据
        try:
            with open(filename, 'rb') as f:
                compressed_data = f.read()
            
            json_data = zlib.decompress(compressed_data)
            
            # 尝试解析JSON，忽略错误
            import json
            save_data = json.loads(json_data.decode('utf-8'))
            
            # 验证基本字段
            required_fields = ["version", "game_state", "timestamp", "mode"]
            for field in required_fields:
                if field not in save_data:
                    save_data[field] = ""
            
            # 验证game_state的基本字段
            if "game_state" in save_data:
                game_state = save_data["game_state"]
                required_game_fields = ["difficulty", "rows", "cols", "current_mines"]
                for field in required_game_fields:
                    if field not in game_state:
                        game_state[field] = ""
            
            logging.info("存档修复成功: 已修复基本字段")
            return True, save_data["game_state"]
            
        except Exception as e1:
            logging.warning(f"修复策略1失败: {str(e1)}")
        
        # 策略2: 尝试从存档历史中恢复
        try:
            save_files = self.get_save_files()
            if len(save_files) > 1:
                # 找到除当前损坏文件外的最新存档
                latest_save = None
                for file in save_files:
                    if file != filename:
                        latest_save = file
                        break
                
                if latest_save:
                    logging.info(f"尝试从最新存档恢复: {latest_save}")
                    return self.load_game(latest_save)
                
        except Exception as e2:
            logging.warning(f"修复策略2失败: {str(e2)}")
        
        # 策略3: 尝试从自动存档中恢复
        try:
            save_files = self.get_save_files()
            auto_saves = [f for f in save_files if "auto_save" in f and f != filename]
            if auto_saves:
                latest_auto_save = auto_saves[0]
                logging.info(f"尝试从最新自动存档恢复: {latest_auto_save}")
                return self.load_game(latest_auto_save)
                
        except Exception as e3:
            logging.warning(f"修复策略3失败: {str(e3)}")
        
        # 策略4: 尝试从快速存档中恢复
        try:
            quick_save_file = os.path.join(self.save_dir, f"{self.quick_save_slot}.sav")
            if os.path.exists(quick_save_file) and quick_save_file != filename:
                logging.info(f"尝试从快速存档恢复: {quick_save_file}")
                return self.load_game(quick_save_file)
                
        except Exception as e4:
            logging.warning(f"修复策略4失败: {str(e4)}")
        
        # 所有修复策略失败
        logging.error(f"所有修复策略均失败: {filename}")
        return False, "存档文件损坏无法修复"
    
    def quick_save(self, game_state):
        """快速存档"""
        return self.save_game(game_state, mode=SaveMode.QUICK)
    
    def auto_save(self, game_state):
        """自动存档"""
        return self.save_game(game_state, mode=SaveMode.AUTO)
    
    def manual_save(self, game_state, slot_name=None):
        """手动存档"""
        return self.save_game(game_state, mode=SaveMode.MANUAL, slot_name=slot_name)
    
    def get_save_files(self):
        """获取所有存档文件"""
        save_files = []
        for file in os.listdir(self.save_dir):
            if file.endswith('.sav'):
                save_files.append(os.path.join(self.save_dir, file))
        return sorted(save_files, key=os.path.getmtime, reverse=True)
    
    def delete_save(self, filename):
        """删除存档文件"""
        try:
            if os.path.exists(filename):
                os.remove(filename)
                logging.info(f"存档删除成功: {filename}")
                return True
            return False
        except Exception as e:
            logging.error(f"存档删除失败: {str(e)}")
            return False
    
    def analyze_save_data(self, save_data):
        """分析存档数据"""
        try:
            game_state = save_data["game_state"]
            
            # 基本统计信息
            stats = {
                "version": save_data["version"],
                "timestamp": save_data["timestamp"],
                "mode": save_data["mode"],
                "difficulty": game_state.get("difficulty", "unknown"),
                "game_time": game_state.get("game_time", 0),
                "revealed_tiles": 0,
                "flagged_tiles": 0,
                "total_tiles": 0,
                "mines": 0,
                "correct_flags": 0,
                "incorrect_flags": 0,
                "revealed_mine_tiles": 0,
                "revealed_number_tiles": 0,
                "revealed_empty_tiles": 0
            }
            
            # 计算详细统计信息
            if "map" in game_state and game_state["map"]:
                rows = len(game_state["map"])
                cols = len(game_state["map"][0])
                stats["total_tiles"] = rows * cols
                
                for row in game_state["map"]:
                    for tile in row:
                        if tile["revealed"]:
                            stats["revealed_tiles"] += 1
                            if tile["type"] == -1:
                                stats["revealed_mine_tiles"] += 1
                            elif tile["type"] == 0:
                                stats["revealed_empty_tiles"] += 1
                            else:
                                stats["revealed_number_tiles"] += 1
                        if tile["flaged"]:
                            stats["flagged_tiles"] += 1
                            if tile["type"] == -1:
                                stats["correct_flags"] += 1
                            else:
                                stats["incorrect_flags"] += 1
                        if tile["type"] == -1:
                            stats["mines"] += 1
            
            # 玩家行为模式分析
            behavior = {
                "progress": stats["revealed_tiles"] / stats["total_tiles"] if stats["total_tiles"] > 0 else 0,
                "flag_accuracy": stats["correct_flags"] / stats["flagged_tiles"] if stats["flagged_tiles"] > 0 else 0,
                "game_speed": stats["revealed_tiles"] / stats["game_time"] if stats["game_time"] > 0 else 0,
                "mine_reveal_ratio": stats["revealed_mine_tiles"] / stats["mines"] if stats["mines"] > 0 else 0,
                "empty_tile_ratio": stats["revealed_empty_tiles"] / stats["revealed_tiles"] if stats["revealed_tiles"] > 0 else 0,
                "number_tile_ratio": stats["revealed_number_tiles"] / stats["revealed_tiles"] if stats["revealed_tiles"] > 0 else 0
            }
            
            # 高级行为模式识别
            advanced_behavior = {
                "is_beginner": behavior["progress"] < 0.3 and stats["game_time"] < 300,
                "is_expert": behavior["progress"] > 0.8 and behavior["flag_accuracy"] > 0.9,
                "is_risk_taker": stats["revealed_mine_tiles"] > 0,
                "is_cautious": stats["flagged_tiles"] > stats["mines"] * 1.5
            }
            
            # 将高级行为合并到behavior中
            behavior.update(advanced_behavior)
            
            logging.info(f"存档数据分析完成: {stats}")
            logging.info(f"玩家行为模式: {behavior}")
            
            return stats, behavior
            
        except Exception as e:
            logging.error(f"存档数据分析失败: {str(e)}")
            return None, None
    
    def _calculate_diff(self, prev_data, current_data):
        """计算两个存档数据之间的差异"""
        diff = {}
        
        # 比较所有键
        all_keys = set(prev_data.keys()) | set(current_data.keys())
        
        for key in all_keys:
            if key not in prev_data:
                # 新键，直接添加
                diff[key] = current_data[key]
            elif key not in current_data:
                # 键被删除，标记为None
                diff[key] = None
            else:
                # 键存在于两者中，比较值
                prev_val = prev_data[key]
                current_val = current_data[key]
                
                if isinstance(prev_val, dict) and isinstance(current_val, dict):
                    # 递归比较字典
                    sub_diff = self._calculate_diff(prev_val, current_val)
                    if sub_diff:
                        diff[key] = sub_diff
                elif isinstance(prev_val, list) and isinstance(current_val, list):
                    # 比较列表
                    if prev_val != current_val:
                        diff[key] = current_val  # 列表差异直接存储新列表
                else:
                    # 基本类型比较
                    if prev_val != current_val:
                        diff[key] = current_val
        
        return diff
    
    def _get_base_save_data(self, diff_data):
        """获取差分存档的基础存档数据"""
        # 对于差分存档，我们需要找到最旧的完整存档
        save_files = self.get_save_files()
        for file in reversed(save_files):  # 从旧到新遍历
            try:
                with open(file, 'rb') as f:
                    compressed_data = f.read()
                json_data = zlib.decompress(compressed_data)
                save_data = json.loads(json_data.decode('utf-8'))
                
                if "is_diff" in save_data and not save_data["is_diff"]:
                    # 找到完整存档
                    return save_data
            except:
                continue
        
        return None
    
    def _apply_diff(self, base_data, diff_data):
        """将差异应用到基础存档数据上"""
        result = base_data.copy()
        
        for key, value in diff_data.items():
            if key == "is_diff" or key == "checksum":
                continue  # 跳过差分标记和校验和
                
            if key not in result:
                # 新键，直接添加
                result[key] = value
            else:
                if value is None:
                    # 键被删除
                    if key in result:
                        del result[key]
                elif isinstance(value, dict) and isinstance(result[key], dict):
                    # 递归应用字典差异
                    result[key] = self._apply_diff(result[key], value)
                else:
                    # 基本类型或列表，直接替换
                    result[key] = value
        
        return result
    
    def get_save_history(self):
        """获取存档历史记录"""
        save_files = self.get_save_files()
        history = []
        
        for file in save_files:
            try:
                with open(file, 'rb') as f:
                    compressed_data = f.read()
                json_data = zlib.decompress(compressed_data)
                save_data = json.loads(json_data.decode('utf-8'))
                
                # 只保留基本信息
                history.append({
                    "filename": file,
                    "version": save_data["version"],
                    "timestamp": save_data["timestamp"],
                    "mode": save_data["mode"],
                    "is_diff": save_data.get("is_diff", False)
                })
            except Exception as e:
                logging.error(f"读取存档历史失败: {str(e)}")
        
        return history

# 全局存档系统实例
save_system = SaveSystem()