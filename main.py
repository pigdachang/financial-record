#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
记账小程序主入口
目录结构：
    accounter/
    ├── code/          # 代码和配置文件
    │   ├── main.py
    │   ├── config.py
    │   ├── data_manager.py
    │   ├── statistics.py
    │   └── ui.py
    └── record/        # 导出的历史记录
"""

from tkinter import Tk

# 导入各个模块
from config import Config
from data_manager import DataManager
from statistics import Statistics
from ui import AccountingUI

def main():
    """主函数"""
    # 初始化配置
    config = Config()
    
    # 初始化数据管理器
    data_manager = DataManager(config)
    
    # 初始化统计模块
    statistics = Statistics(data_manager)
    
    # 创建主窗口
    root = Tk()
    
    # 初始化UI
    app = AccountingUI(root, data_manager, statistics, config)
    
    # 运行主循环
    root.mainloop()

if __name__ == "__main__":
    main()