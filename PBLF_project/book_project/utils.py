import csv
import os
import json
from logger_config import logger

def save_to_json(data, filename):
    try:
        # 创建输出目录（如果不存在）
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        with open(filename, 'w', newline='', encoding='utf-8') as file:
                json.dump(data, file, ensure_ascii=False,indent=2)
        logger.info(f"数据已保存到 {filename}")
    except Exception as e:
        logger.error(f"保存数据失败: {e}")
        raise
