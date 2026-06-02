from tkinter import *
from tkinter import messagebox, ttk
from tkinter.simpledialog import askstring
from datetime import datetime, timedelta

class AccountingUI:
    """界面类 - 负责所有UI相关操作"""
    
    def __init__(self, root, data_manager, statistics, config):
        self.root = root
        self.data_manager = data_manager
        self.statistics = statistics
        self.config = config
        
        self.root.title("个人记账小助手")
        self.root.geometry("900x700")
        
        # 常用消费类别
        self.common_categories = ["餐饮", "购物", "交通", "娱乐", "住房", "医疗", "教育", "其他"]
        
        self.setup_ui()
        self.update_stats()
    
    def setup_ui(self):
        """设置用户界面"""
        
        # 顶部输入区域
        input_frame = Frame(self.root, bg='#f0f0f0', height=100)
        input_frame.pack(fill=X, padx=10, pady=10)
        
        Label(input_frame, text="消费类别:", bg='#f0f0f0').grid(row=0, column=0, padx=5, pady=10)
        
        # 类别输入
        self.category_var = StringVar()
        self.category_combo = ttk.Combobox(input_frame, textvariable=self.category_var,
                                           values=self.common_categories, width=15)
        self.category_combo.grid(row=0, column=1, padx=5, pady=10)
        self.category_combo.bind('<KeyRelease>', self.on_category_input)
        
        Label(input_frame, text="金额(元):", bg='#f0f0f0').grid(row=0, column=2, padx=5, pady=10)
        self.amount_entry = Entry(input_frame, width=15)
        self.amount_entry.grid(row=0, column=3, padx=5, pady=10)
        
        # 记账按钮
        self.add_btn = Button(input_frame, text="📝 记账", command=self.add_record,
                              bg='#4CAF50', fg='white', font=('Arial', 10, 'bold'),
                              padx=20, pady=5)
        self.add_btn.grid(row=0, column=4, padx=20, pady=10)
        
        # 预算设置按钮
        self.budget_btn = Button(input_frame, text="💰 设置预算", command=self.set_budget,
                                 bg='#2196F3', fg='white', font=('Arial', 10))
        self.budget_btn.grid(row=0, column=5, padx=5, pady=10)
        
        # 主统计区域
        main_frame = Frame(self.root)
        main_frame.pack(fill=BOTH, expand=True, padx=10, pady=5)
        
        # 左侧：时间维度统计
        time_frame = LabelFrame(main_frame, text="📊 时间维度统计", font=('Arial', 11, 'bold'))
        time_frame.pack(side=LEFT, fill=BOTH, expand=True, padx=5)
        
        self.time_stats_text = Text(time_frame, height=8, width=30, font=('Arial', 10))
        self.time_stats_text.pack(fill=BOTH, expand=True, padx=5, pady=5)
        
        # 右侧：类别维度统计
        category_frame = LabelFrame(main_frame, text="🏷️ 类别维度统计", font=('Arial', 11, 'bold'))
        category_frame.pack(side=RIGHT, fill=BOTH, expand=True, padx=5)
        
        self.category_stats_text = Text(category_frame, height=8, width=40, font=('Arial', 10))
        self.category_stats_text.pack(fill=BOTH, expand=True, padx=5, pady=5)
        
        # 底部按钮区域
        bottom_frame = Frame(self.root, bg='#f0f0f0', height=60)
        bottom_frame.pack(fill=X, padx=10, pady=10)
        
        self.query_btn = Button(bottom_frame, text="🔍 查询", command=self.open_query_window,
                                bg='#FF9800', fg='white', font=('Arial', 10, 'bold'),
                                padx=30, pady=5)
        self.query_btn.pack(side=LEFT, padx=10)
        
        self.export_btn = Button(bottom_frame, text="📄 生成历史记录", command=self.export_records,
                                 bg='#9C27B0', fg='white', font=('Arial', 10, 'bold'),
                                 padx=30, pady=5)
        self.export_btn.pack(side=LEFT, padx=10)
        
        # 状态栏
        self.status_bar = Label(self.root, text="就绪", bd=1, relief=SUNKEN, anchor=W)
        self.status_bar.pack(side=BOTTOM, fill=X)
    
    def on_category_input(self, event):
        """当用户输入类别时，更新下拉建议"""
        typed = self.category_var.get()
        if typed:
            filtered = [cat for cat in self.common_categories if typed.lower() in cat.lower()]
            self.category_combo['values'] = filtered if filtered else self.common_categories
    
    def add_record(self):
        """添加消费记录"""
        category = self.category_var.get().strip()
        amount_str = self.amount_entry.get().strip()
        
        if not category:
            messagebox.showwarning("提示", "请输入消费类别")
            return
        
        if not amount_str:
            messagebox.showwarning("提示", "请输入消费金额")
            return
        
        try:
            amount = float(amount_str)
            if amount <= 0:
                messagebox.showwarning("提示", "金额必须大于0")
                return
        except ValueError:
            messagebox.showwarning("提示", "请输入有效的数字")
            return
        
        # 添加记录
        record = self.data_manager.add_record(category, amount)
        
        # 清空输入
        self.category_var.set("")
        self.amount_entry.delete(0, END)
        
        # 更新统计
        self.update_stats()
        
        # 检查预算
        self.check_budget_alert(category)
        
        self.status_bar.config(text=f"已记录：{category} {amount}元")
        messagebox.showinfo("成功", "记账成功！")
    
    def check_budget_alert(self, category):
        """检查预算并提醒"""
        category_stats = self.statistics.get_category_stats()
        for cat, stats in category_stats:
            if cat == category:
                need_alert, percentage = self.statistics.check_budget_status(cat, stats["monthly"])
                if need_alert:
                    budget = self.data_manager.budgets[cat]
                    if percentage >= 100:
                        messagebox.showwarning("预算警告",
                            f"⚠️ {cat} 本月消费 {stats['monthly']:.2f}元\n已超出预算 {budget:.2f}元！")
                    else:
                        messagebox.showinfo("预算提醒",
                            f"📢 {cat} 本月消费 {stats['monthly']:.2f}元\n已达到预算的 {percentage:.1f}%")
                break
    
    def update_stats(self):
        """更新统计信息"""
        # 更新时间统计
        time_stats = self.statistics.get_time_stats()
        self.time_stats_text.delete(1.0, END)
        for period, amount in time_stats.items():
            self.time_stats_text.insert(END, f"{period}消费：{amount:.2f} 元\n")
        
        # 更新类别统计
        category_stats = self.statistics.get_category_stats()
        self.category_stats_text.delete(1.0, END)
        
        for category, stats in category_stats:
            total = stats["total"]
            monthly = stats["monthly"]
            
            # 检查预算状态
            need_alert, percentage = self.statistics.check_budget_status(category, monthly)
            
            # 添加状态标识
            status_symbol = ""
            if need_alert:
                if percentage >= 100:
                    status_symbol = " 🔴"
                else:
                    status_symbol = " 🟡"
            
            self.category_stats_text.insert(END, 
                f"{category}{status_symbol}：{total:.2f} 元 (本月：{monthly:.2f}元)\n")
    
    def set_budget(self):
        """设置预算"""
        # 获取或输入类别
        if self.category_var.get().strip():
            category = self.category_var.get().strip()
        else:
            category = askstring("设置预算", "请输入要设置预算的类别：")
        
        if not category:
            return
        
        # 当前预算
        current_budget = self.data_manager.budgets.get(category, 0)
        
        # 输入新预算
        budget_str = askstring("设置预算",
                              f"为【{category}】设置月度预算上限（当前：{current_budget}元）：")
        
        if budget_str:
            try:
                budget = float(budget_str)
                if budget < 0:
                    messagebox.showwarning("提示", "预算不能为负数")
                    return
                
                self.data_manager.set_budget(category, budget)
                self.update_stats()
                messagebox.showinfo("成功", f"{category} 月度预算已设置为 {budget}元")
                
            except ValueError:
                messagebox.showwarning("提示", "请输入有效的数字")
    
    def open_query_window(self):
        """打开查询窗口"""
        query_window = Toplevel(self.root)
        query_window.title("查询消费记录")
        query_window.geometry("600x500")
        
        # 查询条件框架
        condition_frame = Frame(query_window)
        condition_frame.pack(fill=X, padx=10, pady=10)
        
        Label(condition_frame, text="查询方式：").grid(row=0, column=0, padx=5)
        
        query_type = StringVar(value="date")
        Radiobutton(condition_frame, text="按日期范围", variable=query_type,
                   value="date").grid(row=0, column=1, padx=5)
        Radiobutton(condition_frame, text="按消费类别", variable=query_type,
                   value="category").grid(row=0, column=2, padx=5)
        
        # 日期范围选择
        date_frame = Frame(condition_frame)
        date_frame.grid(row=1, column=0, columnspan=3, pady=10)
        
        Label(date_frame, text="开始日期(YYYY-MM-DD):").pack(side=LEFT)
        start_date = Entry(date_frame, width=12)
        start_date.pack(side=LEFT, padx=5)
        start_date.insert(0, (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d"))
        
        Label(date_frame, text="结束日期:").pack(side=LEFT)
        end_date = Entry(date_frame, width=12)
        end_date.pack(side=LEFT, padx=5)
        end_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        # 类别选择
        category_frame = Frame(condition_frame)
        category_frame.grid(row=2, column=0, columnspan=3, pady=10)
        
        Label(category_frame, text="选择类别:").pack(side=LEFT)
        category_combo = ttk.Combobox(category_frame, values=self.common_categories, width=15)
        category_combo.pack(side=LEFT, padx=5)
        
        # 查询按钮
        def perform_query():
            result_text.delete(1.0, END)
            
            if query_type.get() == "date":
                try:
                    s_date = datetime.strptime(start_date.get(), "%Y-%m-%d")
                    e_date = datetime.strptime(end_date.get(), "%Y-%m-%d")
                    records = self.data_manager.get_records_by_date_range(s_date, e_date)
                except ValueError:
                    messagebox.showwarning("提示", "日期格式不正确")
                    return
            else:
                selected = category_combo.get()
                if not selected:
                    messagebox.showwarning("提示", "请选择消费类别")
                    return
                records = self.data_manager.get_records_by_category(selected)
            
            # 按时间倒序
            records.sort(key=lambda x: x['time'], reverse=True)
            
            if records:
                total = sum(r['amount'] for r in records)
                result_text.insert(END, f"找到 {len(records)} 条记录，总计：{total:.2f} 元\n")
                result_text.insert(END, "-" * 50 + "\n")
                for r in records:
                    result_text.insert(END, f"{r['time']} | {r['category']} | {r['amount']:.2f}元\n")
            else:
                result_text.insert(END, "未找到符合条件的记录")
        
        Button(condition_frame, text="查询", command=perform_query,
               bg='#4CAF50', fg='white').grid(row=3, column=0, columnspan=3, pady=10)
        
        # 结果显示区域
        result_frame = LabelFrame(query_window, text="查询结果")
        result_frame.pack(fill=BOTH, expand=True, padx=10, pady=10)
        
        result_text = Text(result_frame, height=15, width=70)
        result_text.pack(fill=BOTH, expand=True, padx=5, pady=5)
        
        # 滚动条
        scrollbar = ttk.Scrollbar(result_text)
        scrollbar.pack(side=RIGHT, fill=Y)
        result_text.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=result_text.yview)
    
    def export_records(self):
        """导出所有记录到文本文件"""
        if not self.data_manager.records:
            messagebox.showwarning("提示", "没有记录可导出")
            return
        
        filename = f"我的账单_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
        # 生成内容
        content = "=" * 60 + "\n"
        content += "个人消费记录\n"
        content += f"导出时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        content += "=" * 60 + "\n\n"
        
        # 统计
        sorted_records = sorted(self.data_manager.records, key=lambda x: x['time'], reverse=True)
        total_amount = self.statistics.get_total_amount()
        
        content += f"总记录数：{len(self.data_manager.records)} 条\n"
        content += f"消费总额：{total_amount:.2f} 元\n\n"
        
        # 类别统计
        content += "【消费类别统计】\n"
        category_stats = self.statistics.get_category_stats()
        for cat, stats in category_stats:
            content += f"  {cat}：{stats['total']:.2f}元\n"
        content += "\n"
        
        # 详细记录
        content += "【详细消费记录】\n"
        content += "-" * 50 + "\n"
        for record in sorted_records:
            content += f"时间：{record['time']}\n"
            content += f"类别：{record['category']}\n"
            content += f"金额：{record['amount']:.2f}元\n"
            content += "-" * 50 + "\n"
        
        # 导出文件
        filepath = self.data_manager.export_to_file(filename, content)
        self.status_bar.config(text=f"已导出到 {filepath}")
        messagebox.showinfo("成功", f"记录已导出到：{filepath}")