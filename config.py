import os
import json
import sys

class Config:
    """配置文件管理类"""
    
    def __init__(self):
        # 获取程序所在目录
        if getattr(sys, 'frozen', False):
            self.code_dir = os.path.dirname(sys.executable)
        else:
            self.code_dir = os.path.dirname(os.path.abspath(__file__))
        
        # 项目根目录 (accounter)
        self.project_root = os.path.dirname(self.code_dir)
        
        # 设置两个文件夹
        self.code_folder = self.code_dir  # code文件夹
        self.record_folder = os.path.join(self.project_root, "record")  # record文件夹
        
        # 确保record文件夹存在
        os.makedirs(self.record_folder, exist_ok=True)
        
        # 数据文件路径
        self.records_file = os.path.join(self.code_folder, "records.json")
        self.budget_file = os.path.join(self.code_folder, "budget.json")
        
        print(f"📁 代码目录: {self.code_folder}")
        print(f"📁 记录目录: {self.record_folder}")
    
    def get_records_path(self):
        """获取records.json路径"""
        return self.records_file
    
    def get_budget_path(self):
        """获取budget.json路径"""
        return self.budget_file
    
    def get_export_path(self, filename):
        """获取导出文件的完整路径"""
        return os.path.join(self.record_folder, filename)