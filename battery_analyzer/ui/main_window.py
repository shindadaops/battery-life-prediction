import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import logging
from core.data_model import BatteryDataModel
from ui.plot_canvas import PlotCanvas
from ui.control_panel import ControlPanel
from utils.constants import SUPPORTED_FILE_TYPES, APP_CONFIG, ERROR_MESSAGES, SUCCESS_MESSAGES

class MainWindow(tk.Tk):
    """
    主窗口类，电池数据分析可视化工具的主界面
    """
    
    def __init__(self):
        """
        初始化主窗口
        """
        super().__init__()
        
        # 初始化日志
        self.logger = logging.getLogger(__name__)
        
        # 初始化数据模型
        self.data_model = BatteryDataModel()
        
        # 设置窗口
        self.title(APP_CONFIG['app_name'])
        self.geometry(f"{APP_CONFIG['default_window_size'][0]}x{APP_CONFIG['default_window_size'][1]}")
        self.minsize(APP_CONFIG['min_window_size'][0], APP_CONFIG['min_window_size'][1])
        
        # 创建菜单
        self._create_menu()
        
        # 创建工具栏
        self._create_toolbar()
        
        # 创建主布局
        self._create_main_layout()
        
        # 创建状态栏
        self._create_status_bar()
        
        # 更新状态栏
        self._update_status_bar("就绪")
    
    def _create_menu(self):
        """
        创建菜单栏
        """
        # 创建菜单栏
        menubar = tk.Menu(self)
        
        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="打开文件", command=self._on_file_open, accelerator="Ctrl+O")
        file_menu.add_command(label="导出图表", command=self._on_export_plot, accelerator="Ctrl+E")
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.quit, accelerator="Ctrl+Q")
        menubar.add_cascade(label="文件", menu=file_menu)
        
        # 视图菜单
        view_menu = tk.Menu(menubar, tearoff=0)
        view_menu.add_command(label="刷新", command=self._on_refresh, accelerator="F5")
        view_menu.add_separator()
        view_menu.add_command(label="重置视图", command=self._on_reset_view)
        menubar.add_cascade(label="视图", menu=view_menu)
        
        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="关于", command=self._on_about)
        help_menu.add_command(label="帮助", command=self._on_help)
        menubar.add_cascade(label="帮助", menu=help_menu)
        
        # 设置菜单栏
        self.config(menu=menubar)
        
        # 绑定快捷键
        self.bind("<Control-o>", lambda e: self._on_file_open())
        self.bind("<Control-e>", lambda e: self._on_export_plot())
        self.bind("<Control-q>", lambda e: self.quit())
        self.bind("<F5>", lambda e: self._on_refresh())
    
    def _create_toolbar(self):
        """
        创建工具栏
        """
        self.toolbar = ttk.Frame(self)
        self.toolbar.pack(fill='x', pady=2)
        
        # 打开文件按钮
        self.open_button = ttk.Button(
            self.toolbar, 
            text="打开文件", 
            command=self._on_file_open
        )
        self.open_button.pack(side='left', padx=5)
        
        # 刷新按钮
        self.refresh_button = ttk.Button(
            self.toolbar, 
            text="刷新", 
            command=self._on_refresh
        )
        self.refresh_button.pack(side='left', padx=5)
        
        # 导出图表按钮
        self.export_button = ttk.Button(
            self.toolbar, 
            text="导出图表", 
            command=self._on_export_plot
        )
        self.export_button.pack(side='left', padx=5)
    
    def _create_main_layout(self):
        """
        创建主布局
        """
        # 创建主框架
        self.main_frame = ttk.Frame(self)
        self.main_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # 创建左侧数据树状结构浏览器
        self.left_frame = ttk.LabelFrame(self.main_frame, text="数据结构", width=200)
        self.left_frame.pack(side='left', fill='y', padx=5, pady=5)
        
        # 创建树状视图
        self.treeview = ttk.Treeview(self.left_frame)
        self.treeview.pack(fill='both', expand=True, padx=5, pady=5)
        
        # 创建右侧图表区域
        self.right_frame = ttk.LabelFrame(self.main_frame, text="图表")
        self.right_frame.pack(side='right', fill='both', expand=True, padx=5, pady=5)
        
        # 创建图表画布
        self.plot_canvas = PlotCanvas(self.right_frame)
        
        # 创建底部控制面板
        self.control_panel = ControlPanel(self, self._on_plot)
    
    def _create_status_bar(self):
        """
        创建状态栏
        """
        self.status_var = tk.StringVar()
        self.status_bar = ttk.Label(self, textvariable=self.status_var, relief='sunken', anchor='w')
        self.status_bar.pack(side='bottom', fill='x')
    
    def _update_status_bar(self, message):
        """
        更新状态栏
        
        Args:
            message: 状态栏消息
        """
        self.status_var.set(f" {message}")
    
    def _on_file_open(self):
        """
        打开文件
        """
        try:
            # 打开文件对话框
            filepath = filedialog.askopenfilename(
                title="打开MAT文件",
                filetypes=SUPPORTED_FILE_TYPES
            )
            
            if filepath:
                self._update_status_bar(f"正在加载文件: {os.path.basename(filepath)}")
                
                # 加载文件
                success = self.data_model.load_mat_file(filepath)
                
                if success:
                    # 更新状态栏
                    self._update_status_bar(f"文件加载成功: {os.path.basename(filepath)}")
                    
                    # 更新数据树状结构
                    self._update_data_tree()
                    
                    # 更新控制面板
                    cycle_count = self.data_model.get_cycle_count()
                    self.control_panel.update_cycle_options(cycle_count)
                    
                    # 启用控件
                    self.control_panel.enable_controls(True)
                    
                    # 显示成功消息
                    messagebox.showinfo("成功", SUCCESS_MESSAGES['file_loaded'])
                else:
                    # 更新状态栏
                    self._update_status_bar("文件加载失败")
                    
                    # 显示错误消息
                    messagebox.showerror("错误", ERROR_MESSAGES['file_read_error'])
                    
        except Exception as e:
            self.logger.error(f"打开文件失败: {str(e)}")
            self._update_status_bar(f"错误: {str(e)}")
            messagebox.showerror("错误", str(e))
    
    def _on_export_plot(self):
        """
        导出图表
        """
        try:
            # 打开保存对话框
            filepath = filedialog.asksaveasfilename(
                title="导出图表",
                defaultextension=".png",
                filetypes=[("PNG文件", "*.png"), ("JPG文件", "*.jpg"), ("PDF文件", "*.pdf")]
            )
            
            if filepath:
                self._update_status_bar(f"正在导出图表: {os.path.basename(filepath)}")
                
                # 导出图表
                success = self.plot_canvas.save_figure(filepath)
                
                if success:
                    # 更新状态栏
                    self._update_status_bar(f"图表导出成功: {os.path.basename(filepath)}")
                    messagebox.showinfo("成功", SUCCESS_MESSAGES['export_successful'])
                else:
                    # 更新状态栏
                    self._update_status_bar("图表导出失败")
                    messagebox.showerror("错误", "图表导出失败")
                    
        except Exception as e:
            self.logger.error(f"导出图表失败: {str(e)}")
            self._update_status_bar(f"错误: {str(e)}")
            messagebox.showerror("错误", str(e))
    
    def _on_refresh(self):
        """
        刷新视图
        """
        try:
            self._update_status_bar("刷新中...")
            
            # 清除图表
            self.plot_canvas.clear_plot()
            
            # 更新数据树状结构
            if self.data_model.is_data_loaded():
                self._update_data_tree()
            
            # 更新状态栏
            self._update_status_bar("刷新完成")
            
        except Exception as e:
            self.logger.error(f"刷新失败: {str(e)}")
            self._update_status_bar(f"错误: {str(e)}")
    
    def _on_reset_view(self):
        """
        重置视图
        """
        try:
            # 清除图表
            self.plot_canvas.clear_plot()
            
            # 更新状态栏
            self._update_status_bar("视图已重置")
            
        except Exception as e:
            self.logger.error(f"重置视图失败: {str(e)}")
            self._update_status_bar(f"错误: {str(e)}")
    
    def _on_about(self):
        """
        关于对话框
        """
        about_text = f"{APP_CONFIG['app_name']}\n版本: {APP_CONFIG['app_version']}\n\n电池数据分析可视化工具\n用于读取和分析MATLAB格式的电池测试数据文件"
        messagebox.showinfo("关于", about_text)
    
    def _on_help(self):
        """
        帮助对话框
        """
        help_text = "使用说明:\n1. 点击'文件'->'打开文件'选择MAT文件\n2. 在左侧数据树中查看数据结构\n3. 在控制面板中选择循环和变量\n4. 点击'绘制图表'生成可视化\n5. 使用鼠标滚轮缩放图表\n6. 点击'导出图表'保存结果"
        messagebox.showinfo("帮助", help_text)
    
    def _update_data_tree(self):
        """
        更新数据树状结构
        """
        try:
            # 清除现有树状结构
            for item in self.treeview.get_children():
                self.treeview.delete(item)
            
            # 获取数据结构
            data_structure = self.data_model.get_data_structure()
            
            if data_structure:
                # 添加根节点
                root_node = self.treeview.insert('', 'end', text=data_structure.get('file', '数据'))
                
                # 添加循环节点
                cycles = data_structure.get('cycles', [])
                for cycle in cycles:
                    cycle_node = self.treeview.insert(
                        root_node, 
                        'end', 
                        text=f"循环 {cycle.get('number')}"
                    )
                    
                    # 添加字段节点
                    fields = cycle.get('fields', [])
                    for field in fields:
                        self.treeview.insert(cycle_node, 'end', text=field)
            
        except Exception as e:
            self.logger.error(f"更新数据树失败: {str(e)}")
    
    def _on_plot(self, cycle=1, x_axis='time', y_axis='voltage', y2_axis=None, use_double_y=False, clear=False):
        """
        绘制图表
        
        Args:
            cycle: 循环编号，0表示全部循环
            x_axis: X轴字段
            y_axis: Y轴字段
            y2_axis: 第二个Y轴字段
            use_double_y: 是否使用双Y轴
            clear: 是否清除图表
        """
        try:
            if clear:
                # 清除图表
                self.plot_canvas.clear_plot()
                self._update_status_bar("图表已清除")
                return
            
            if not self.data_model.is_data_loaded():
                messagebox.showerror("错误", ERROR_MESSAGES['no_data_loaded'])
                return
            
            self._update_status_bar("正在绘制图表...")
            
            if cycle == 0:
                # 绘制全部循环
                cycles = self.data_model.get_all_cycles()
                if cycles:
                    self.plot_canvas.plot_multiple_cycles(cycles, x_axis, y_axis, y2_axis)
                    self._update_status_bar(f"已绘制 {len(cycles)} 个循环")
                else:
                    self._update_status_bar("没有循环数据")
                    messagebox.showwarning("警告", ERROR_MESSAGES['no_data_found'])
            else:
                # 绘制单个循环
                cycle_data = self.data_model.get_cycle(cycle)
                if cycle_data:
                    self.plot_canvas.plot_cycle_data(cycle_data, x_axis, y_axis, y2_axis)
                    self._update_status_bar(f"已绘制循环 {cycle}")
                else:
                    self._update_status_bar("循环数据不存在")
                    messagebox.showwarning("警告", ERROR_MESSAGES['invalid_cycle_number'])
                    
        except Exception as e:
            self.logger.error(f"绘制图表失败: {str(e)}")
            self._update_status_bar(f"错误: {str(e)}")
            messagebox.showerror("错误", str(e))
    
    def run(self):
        """
        运行应用
        """
        self.mainloop()