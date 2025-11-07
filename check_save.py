import os
import zlib
import json
import hashlib

# 获取最新的存档文件
save_files = [f for f in os.listdir('saves') if f.endswith('.sav')]
if not save_files:
    print("没有找到存档文件")
    exit()

# 按修改时间排序，获取最新的存档文件
save_files.sort(key=lambda x: os.path.getmtime(os.path.join('saves', x)), reverse=True)
latest_save = os.path.join('saves', save_files[0])
print(f"检查最新的存档文件: {latest_save}")

# 读取并解压缩存档文件
with open(latest_save, 'rb') as f:
    compressed_data = f.read()

json_data = zlib.decompress(compressed_data)
print(f"解压缩后的JSON数据长度: {len(json_data)}")

# 解析JSON数据
save_data = json.loads(json_data.decode('utf-8'))
print(f"存档数据的键: {list(save_data.keys())}")

# 如果是差分存档，显示差异数据
if 'is_diff' in save_data and save_data['is_diff']:
    print(f"差分存档数据: {save_data}")
else:
    print(f"完整存档数据的前1000个字符: {json_data[:1000]}")