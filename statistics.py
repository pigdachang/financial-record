from datetime import datetime
from typing import Dict, List, Tuple

class Statistics:
    """统计类 - 负责所有数据统计计算"""
    
    def __init__(self, data_manager):
        self.data_manager = data_manager
    
    def get_time_stats(self) -> Dict[str, float]:
        """获取时间维度统计"""
        now = datetime.now()
        today = now.strftime("%Y-%m-%d")
        current_week = now.strftime("%Y-W%W")
        current_month = now.strftime("%Y-%m")
        current_year = now.strftime("%Y")
        
        stats = {"今日": 0, "本周": 0, "本月": 0, "今年": 0}
        
        for record in self.data_manager.records:
            amount = record['amount']
            record_date = datetime.strptime(record['time'], "%Y-%m-%d %H:%M:%S")
            record_day = record_date.strftime("%Y-%m-%d")
            record_week = record_date.strftime("%Y-W%W")
            record_month = record_date.strftime("%Y-%m")
            record_year = record_date.strftime("%Y")
            
            if record_day == today:
                stats["今日"] += amount
            if record_week == current_week:
                stats["本周"] += amount
            if record_month == current_month:
                stats["本月"] += amount
            if record_year == current_year:
                stats["今年"] += amount
        
        return stats
    
    def get_category_stats(self) -> List[Tuple[str, Dict]]:
        """获取类别维度统计"""
        current_month = datetime.now().strftime("%Y-%m")
        category_stats = {}
        
        for record in self.data_manager.records:
            category = record['category']
            amount = record['amount']
            record_month = record['time'][:7]
            
            if category not in category_stats:
                category_stats[category] = {
                    "total": 0,
                    "monthly": 0
                }
            
            category_stats[category]["total"] += amount
            if record_month == current_month:
                category_stats[category]["monthly"] += amount
        
        # 按总金额排序
        return sorted(category_stats.items(), 
                     key=lambda x: x[1]["total"], 
                     reverse=True)
    
    def check_budget_status(self, category: str, monthly: float) -> Tuple[bool, float]:
        """检查预算状态，返回 (是否需要提醒, 百分比)"""
        budgets = self.data_manager.budgets
        if category not in budgets:
            return False, 0
        
        budget = budgets[category]
        if monthly <= 0:
            return False, 0
        
        percentage = (monthly / budget) * 100
        return percentage >= 90, percentage
    
    def get_total_amount(self) -> float:
        """获取总消费金额"""
        return sum(r['amount'] for r in self.data_manager.records)