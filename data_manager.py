import json
import os
from datetime import datetime
from datetime import datetime, timedelta 
from typing import List, Dict

class DataManager:
    """数据管理类 - 负责所有数据的读写操作"""
    
    def __init__(self, config):
        self.config = config
        self.records = []
        self.budgets = {}
        self.load_all()
    
    def load_all(self):
        """加载所有数据"""
        self.records = self.load_records()
        self.budgets = self.load_budgets()
    
    def load_records(self) -> List[Dict]:
        """加载消费记录"""
        records_file = self.config.get_records_path()
        if os.path.exists(records_file):
            try:
                with open(records_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def load_budgets(self) -> Dict:
        """加载预算设置"""
        budget_file = self.config.get_budget_path()
        if os.path.exists(budget_file):
            try:
                with open(budget_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def save_records(self):
        """保存消费记录"""
        with open(self.config.get_records_path(), 'w', encoding='utf-8') as f:
            json.dump(self.records, f, ensure_ascii=False, indent=2)
    
    def save_budgets(self):
        """保存预算设置"""
        with open(self.config.get_budget_path(), 'w', encoding='utf-8') as f:
            json.dump(self.budgets, f, ensure_ascii=False, indent=2)
    
    def add_record(self, category: str, amount: float) -> Dict:
        """添加新记录"""
        record = {
            "id": len(self.records) + 1,
            "category": category,
            "amount": amount,
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.records.append(record)
        self.save_records()
        return record
    
    def set_budget(self, category: str, amount: float):
        """设置预算"""
        self.budgets[category] = amount
        self.save_budgets()
    
    def get_records_by_date_range(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """按日期范围查询记录"""
        end_date = end_date + timedelta(days=1)  # 包含结束日期
        result = []
        for record in self.records:
            record_time = datetime.strptime(record['time'], "%Y-%m-%d %H:%M:%S")
            if start_date <= record_time < end_date:
                result.append(record)
        return result
    
    def get_records_by_category(self, category: str) -> List[Dict]:
        """按类别查询记录"""
        return [r for r in self.records if r['category'] == category]
    
    def export_to_file(self, filename: str, content: str) -> str:
        """导出内容到文件"""
        filepath = self.config.get_export_path(filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return filepath