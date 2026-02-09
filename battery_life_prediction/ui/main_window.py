import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import logging
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from data_manager.data_handler import DataHandler
from model.life_predictor import LifePredictor
from visualization.plotter import Plotter
from utils.constants import APP_CONFIG, SUPPORTED_FILE_TYPES, ERROR_MESSAGES, SUCCESS_MESSAGES

class MainWindow(tk.Tk):
    """
    主窗口类，电池寿命预测软件的主界面
    """
    
    def __init__(self):
        """
        初始化主窗口
        """
        super().__init__()
        
        # 初始化日志
        self.logger = logging.getLogger(__name__)
        
        # 初始化组件
        self.data_handler = DataHandler()
        self.life_predictor = LifePredictor()
        self.plotter = Plotter()
        
        # 设置窗口
        self.title(APP_CONFIG["app_name"])
        self.geometry(f"{APP_CONFIG['default_window_size'][0]}x{APP_CONFIG['default_window_size'][1]}")
        self.minsize(APP_CONFIG["min_window_size"][0], APP_CONFIG["min_window_size"][1])
        
        # 创建主布局
        self._create_main_layout()
        
        # 创建状态栏
        self._create_status_bar()
        
        # 初始化状态
        self.reset_state()
        
        # 更新状态栏
        self._update_status_bar("就绪")
    
    def _create_main_layout(self):
        """
        创建主布局
        """
        # 创建主框架
        self.main_frame = ttk.Frame(self, padding="10")
        self.main_frame.pack(fill="both", expand=True)
        
        # 创建可调整大小的分割器
        self.paned_window = ttk.PanedWindow(self.main_frame, orient="horizontal")
        self.paned_window.pack(fill="both", expand=True)
        
        # 创建左侧框架（数据上传和功能操作）
        self.left_frame = ttk.Frame(self.paned_window)
        self.paned_window.add(self.left_frame, weight=1)
        
        # 创建右侧框架（结果展示）
        self.right_frame = ttk.Frame(self.paned_window)
        self.paned_window.add(self.right_frame, weight=1)
        
        # 创建数据上传区域（左侧）
        self.upload_frame = ttk.LabelFrame(self.left_frame, text="数据上传", padding="10")
        self.upload_frame.pack(fill="x", pady=5)
        
        # 训练数据上传
        self.training_upload_frame = ttk.LabelFrame(self.upload_frame, text="训练数据（支持多个文件）")
        self.training_upload_frame.pack(fill="x", pady=5)
        
        # 文件选择区域
        self.training_file_frame = ttk.Frame(self.training_upload_frame)
        self.training_file_frame.pack(fill="x", pady=5, padx=10)
        
        self.training_file_var = tk.StringVar()
        self.training_file_entry = ttk.Entry(self.training_file_frame, textvariable=self.training_file_var)
        self.training_file_entry.pack(side="left", padx=5, fill="x", expand=True)
        
        self.training_browse_button = ttk.Button(self.training_file_frame, text="浏览", command=self._browse_training_file)
        self.training_browse_button.pack(side="left", padx=5)
        
        self.training_add_button = ttk.Button(self.training_file_frame, text="添加文件", command=self._add_training_file)
        self.training_add_button.pack(side="left", padx=5)
        
        # 文件列表区域
        self.training_list_frame = ttk.Frame(self.training_upload_frame)
        self.training_list_frame.pack(fill="x", pady=5, padx=10)
        
        self.training_list_label = ttk.Label(self.training_list_frame, text="已添加的训练文件:")
        self.training_list_label.pack(side="top", anchor="w", padx=5, pady=2)
        
        self.training_listbox = tk.Listbox(self.training_list_frame, height=5)
        self.training_listbox.pack(side="left", fill="both", expand=True, padx=5)
        
        self.training_scrollbar = ttk.Scrollbar(self.training_list_frame, orient="vertical", command=self.training_listbox.yview)
        self.training_scrollbar.pack(side="right", fill="y")
        self.training_listbox.config(yscrollcommand=self.training_scrollbar.set)
        
        # 按钮区域
        self.training_buttons_frame = ttk.Frame(self.training_upload_frame)
        self.training_buttons_frame.pack(fill="x", pady=5, padx=10)
        
        self.training_remove_button = ttk.Button(self.training_buttons_frame, text="移除选中文件", command=self._remove_training_file)
        self.training_remove_button.pack(side="left", padx=5)
        
        self.training_clear_button = ttk.Button(self.training_buttons_frame, text="清空文件列表", command=self._clear_training_files)
        self.training_clear_button.pack(side="left", padx=5)
        
        # 预测数据上传
        self.prediction_upload_frame = ttk.Frame(self.upload_frame)
        self.prediction_upload_frame.pack(fill="x", pady=5)
        
        self.prediction_label = ttk.Label(self.prediction_upload_frame, text="预测数据:", width=15)
        self.prediction_label.pack(side="left", padx=5)
        
        self.prediction_file_var = tk.StringVar()
        self.prediction_file_entry = ttk.Entry(self.prediction_upload_frame, textvariable=self.prediction_file_var)
        self.prediction_file_entry.pack(side="left", padx=5, fill="x", expand=True)
        
        self.prediction_browse_button = ttk.Button(self.prediction_upload_frame, text="浏览", command=self._browse_prediction_file)
        self.prediction_browse_button.pack(side="left", padx=5)
        

        
        # 文件拖拽提示
        self.drag_label = ttk.Label(self.upload_frame, text="或直接拖拽文件到窗口", font=("Arial", 10, "italic"))
        self.drag_label.pack(pady=5)
        
        # 启用文件拖拽
        self._enable_drag_and_drop()
        
        # 创建功能操作区域（左侧）
        self.action_frame = ttk.LabelFrame(self.left_frame, text="功能操作", padding="10")
        self.action_frame.pack(fill="x", pady=5)
        
        # 机器学习方法选择区域
        self.model_selection_frame = ttk.LabelFrame(self.action_frame, text="机器学习方法选择")
        self.model_selection_frame.pack(fill="x", pady=5, padx=5)
        
        # 获取支持的机器学习方法
        supported_methods = self.life_predictor.get_supported_methods()
        self.selected_methods = {}
        self.method_vars = {}
        
        # 创建复选框
        row = 0
        col = 0
        # 机器学习方法解释
        method_explanations = {
            "random_forest": "随机森林回归\n优点：\n- 集成学习方法，预测准确性高\n- 能处理非线性关系和高维特征\n- 对噪声和异常值不敏感\n- 不需要数据归一化\n缺点：\n- 计算复杂度较高，训练时间长\n- 模型解释性较差\n- 可能会过拟合复杂数据集\n适合的电池数据：\n- 包含多个特征的复杂电池数据\n- 有噪声或异常值的电池循环数据\n- 容量衰减非线性明显的电池数据",
            "linear_regression": "线性回归\n优点：\n- 模型简单，计算速度快\n- 解释性强，易于理解\n- 对内存要求低\n- 适合特征与目标变量线性相关的场景\n缺点：\n- 假设特征与目标变量线性相关，无法捕捉非线性关系\n- 对异常值敏感\n- 当特征之间存在多重共线性时性能下降\n适合的电池数据：\n- 容量衰减近似线性的电池数据\n- 特征与寿命线性相关的电池数据\n- 数据量较小的电池数据集",
            "decision_tree": "决策树回归\n优点：\n- 模型结构直观，易于理解和解释\n- 能捕捉非线性关系\n- 不需要数据预处理\n- 训练速度快\n缺点：\n- 容易过拟合，泛化能力差\n- 对输入数据的微小变化敏感\n- 可能会产生不平衡的树结构\n适合的电池数据：\n- 特征与寿命关系明确的电池数据\n- 需要模型可解释性的场景\n- 中小型电池数据集",
            "gradient_boosting": "梯度提升回归\n优点：\n- 预测准确性高\n- 能处理非线性关系\n- 对特征空间的适应性强\n- 支持各种损失函数\n缺点：\n- 计算复杂度高，训练时间长\n- 对参数调整敏感\n- 可能会过拟合训练数据\n- 内存消耗较大\n适合的电池数据：\n- 复杂的电池循环数据\n- 容量衰减模式多样的电池数据\n- 对预测精度要求高的场景",
            "svr": "支持向量回归\n优点：\n- 能处理高维特征空间\n- 对噪声数据不敏感\n- 泛化能力强\n- 适合小样本数据集\n缺点：\n- 计算复杂度高，训练时间长\n- 对参数调整敏感\n- 模型解释性较差\n- 内存消耗较大\n适合的电池数据：\n- 高维特征的电池数据\n- 小样本但特征丰富的电池数据\n- 容量衰减模式复杂的电池数据"
        }
        for method_key, method_name in supported_methods.items():
            var = tk.BooleanVar(value=(method_key == "random_forest"))  # 默认选中随机森林
            self.method_vars[method_key] = var
            
            checkbox = ttk.Checkbutton(self.model_selection_frame, 
                                      text=method_name, 
                                      variable=var)
            # 添加工具提示
            checkbox.bind("<Enter>", lambda e, mk=method_key: self._show_tooltip(e.widget, method_explanations.get(mk, "")))
            checkbox.bind("<Leave>", lambda e: self._hide_tooltip())
            checkbox.grid(row=row, column=col, sticky="w", padx=10, pady=5)
            
            col += 1
            if col >= 3:  # 每行显示3个复选框
                col = 0
                row += 1
        
        # 创建按钮框架
        self.button_frame = ttk.Frame(self.action_frame)
        self.button_frame.pack(fill="x", pady=5)
        
        # 训练模型按钮
        self.train_button = ttk.Button(self.button_frame, text="训练模型", command=self._train_model)
        self.train_button.pack(side="left", padx=5, pady=5)
        
        # 预测寿命按钮
        self.predict_button = ttk.Button(self.button_frame, text="预测寿命", command=self._predict_life)
        self.predict_button.pack(side="left", padx=5, pady=5)


        
        # 导出结果按钮
        self.export_button = ttk.Button(self.button_frame, text="导出结果", command=self._export_results)
        self.export_button.pack(side="left", padx=5, pady=5)
        
        # 重置按钮
        self.reset_button = ttk.Button(self.button_frame, text="重置", command=self.reset_state)
        self.reset_button.pack(side="left", padx=5, pady=5)
        
        # 创建结果展示区域（右侧）
        self.result_frame = ttk.LabelFrame(self.right_frame, text="结果展示", padding="10")
        self.result_frame.pack(fill="both", expand=True, pady=5)
        
        # 创建结果标签页
        self.notebook = ttk.Notebook(self.result_frame)
        self.notebook.pack(fill="both", expand=True)
        
        # 文本结果标签页
        self.text_result_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.text_result_frame, text="文本结果")
        
        # 创建文本框
        self.result_text = tk.Text(self.text_result_frame, wrap="word", height=10)
        self.result_text.pack(fill="both", expand=True, padx=5, pady=5)
        
        # 添加滚动条
        self.scrollbar = ttk.Scrollbar(self.result_text, command=self.result_text.yview)
        self.scrollbar.pack(side="right", fill="y")
        self.result_text.config(yscrollcommand=self.scrollbar.set)
        
        # 图表结果标签页
        self.plot_result_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.plot_result_frame, text="图表结果")
        
        # 创建图表结果布局
        self.plot_control_frame = ttk.LabelFrame(self.plot_result_frame, text="训练集电芯选择")
        self.plot_control_frame.pack(fill="x", pady=5, padx=5)
        
        # 创建电芯选择区域
        self.cell_selection_frame = ttk.Frame(self.plot_control_frame)
        self.cell_selection_frame.pack(fill="x", pady=5, padx=5)
        
        # 电芯选择变量
        self.cell_vars = {}
        
        # 刷新图表按钮
        self.refresh_plot_button = ttk.Button(self.plot_control_frame, text="刷新图表", command=self._refresh_plot)
        self.refresh_plot_button.pack(side="right", padx=5, pady=5)
        
        # 创建图表显示区域
        self.plot_display_frame = ttk.Frame(self.plot_result_frame)
        self.plot_display_frame.pack(fill="both", expand=True, pady=5, padx=5)
        
        # 训练说明标签页
        self.training_info_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.training_info_frame, text="训练说明")
        
        # 创建训练说明文本框
        self.training_info_text = tk.Text(self.training_info_frame, wrap="word", height=10)
        self.training_info_text.pack(fill="both", expand=True, padx=5, pady=5)
        
        # 添加滚动条
        self.training_info_scrollbar = ttk.Scrollbar(self.training_info_text, command=self.training_info_text.yview)
        self.training_info_scrollbar.pack(side="right", fill="y")
        self.training_info_text.config(yscrollcommand=self.training_info_scrollbar.set)
        
        # 填充训练说明内容
        self._fill_training_info()
    
    def _create_status_bar(self):
        """
        创建状态栏
        """
        # 创建状态栏容器
        status_container = ttk.Frame(self)
        status_container.pack(side="bottom", fill="x")
        
        # 创建左侧状态栏
        self.status_var = tk.StringVar()
        self.status_bar = ttk.Label(status_container, textvariable=self.status_var, relief="sunken", anchor="w")
        self.status_bar.pack(side="left", fill="x", expand=True)
        
        # 创建右侧版权信息（斜体）
        self.copyright_label = ttk.Label(status_container, text="---Powered by Balance Song", relief="sunken", anchor="e", font=('', 10, 'italic'))
        self.copyright_label.pack(side="right", fill="x")
    
    def _update_status_bar(self, message):
        """
        更新状态栏
        
        Args:
            message: 状态栏消息
        """
        self.status_var.set(f" {message}")
    
    def _fill_training_info(self):
        """
        填充训练说明内容
        """
        training_info = """
训练过程说明
===================

1. 数据预处理
--------------
- 数据校验：检查数据完整性，确保包含必要字段（cell_id, cycle, capacity）
- 数据合并：合并多个训练文件的数据，自动去重
- 数据排序：按电芯ID和循环圈数排序

2. 特征提取
--------------
- 循环圈数 (cycle)：直接使用数据中的循环圈数
- 当前容量 (capacity)：直接使用数据中的容量值
- 滚动衰减率 (rolling_decay_rate)：
  公式：(当前容量 - 10圈前的容量) / 10
  用途：反映近期容量衰减速度
- 相对容量 (relative_capacity)：
  公式：当前容量 / 初始容量
  用途：反映容量相对于初始值的衰减程度

3. 模型训练
--------------
- 模型类型：随机森林回归模型
- 模型参数：
  - 决策树数量：100
  - 最大深度：10
  - 随机种子：42
- 训练过程：
  1. 将数据集分为训练集（80%）和验证集（20%）
  2. 使用训练集训练模型
  3. 使用验证集评估模型性能
  4. 计算评估指标：平均绝对误差（MAE）和R²评分

4. 寿命预测
--------------
- 寿命定义：容量衰减至初始容量80%时的循环圈数
- 预测方法：
  1. 提取预测数据的前50圈特征
  2. 使用训练好的模型预测全寿命
  3. 绘制预测衰减曲线

5. 模型优化
--------------
- 方法：将新的电芯数据添加到训练集中，重新训练模型
- 目的：提高模型对不同类型电芯的预测能力

6. 技术特点
--------------
- 多维度特征：综合考虑循环圈数、当前容量、衰减速度和相对衰减程度
- 集成学习：使用随机森林算法，提高预测准确性和稳定性
- 实时反馈：训练过程中提供详细的性能指标
- 可视化：绘制容量衰减曲线和预测结果，直观展示预测效果

7. 注意事项
--------------
- 训练数据：建议使用至少10个电芯的完整循环数据
- 预测数据：需要提供前50圈的容量数据
- 数据质量：确保数据中没有缺失值或异常值
- 模型适用范围：基于训练数据的特性，适用于类似类型的电芯

8. 性能评估
--------------
- 平均绝对误差（MAE）：衡量预测值与实际值的平均偏差
- R²评分：衡量模型解释数据变异的能力，值越接近1越好

通过以上训练过程，系统能够准确预测电池的全寿命，为电池管理和维护提供参考。
        """
        
        # 插入训练说明内容
        self.training_info_text.insert(tk.END, training_info)
    
    def _enable_drag_and_drop(self):
        """
        启用文件拖拽
        """
        # 暂时禁用拖拽功能，避免事件绑定错误
        pass
    
    def _on_drag_enter(self, event):
        """
        拖拽进入事件
        
        Args:
            event: 事件
        """
        pass
    
    def _on_drag_leave(self, event):
        """
        拖拽离开事件
        
        Args:
            event: 事件
        """
        pass
    
    def _on_drop(self, event):
        """
        拖拽释放事件
        
        Args:
            event: 事件
        """
        pass
    
    def _show_tooltip(self, widget, text):
        """
        显示工具提示
        
        Args:
            widget: 触发工具提示的部件
            text: 工具提示文本
        """
        if not text:
            return
        
        # 创建工具提示窗口
        self.tooltip = tk.Toplevel(widget)
        self.tooltip.wm_overrideredirect(True)
        self.tooltip.wm_geometry("+%d+%d" % (widget.winfo_rootx() + 20, widget.winfo_rooty() + 20))
        
        # 创建标签
        label = ttk.Label(self.tooltip, text=text, background="#ffffe0", relief="solid", borderwidth=1, padding=5)
        label.pack()
    
    def _hide_tooltip(self):
        """
        隐藏工具提示
        """
        if hasattr(self, 'tooltip'):
            self.tooltip.destroy()
            delattr(self, 'tooltip')
    
    def _browse_training_file(self):
        """
        浏览训练文件
        """
        filepath = filedialog.askopenfilename(filetypes=SUPPORTED_FILE_TYPES)
        if filepath:
            self.training_file_var.set(filepath)
    
    def _add_training_file(self):
        """
        添加训练文件
        """
        try:
            # 获取文件路径
            filepath = self.training_file_var.get()
            if not filepath:
                messagebox.showerror("错误", "请选择训练文件")
                return
            
            # 更新状态栏
            self._update_status_bar(f"正在添加训练文件: {os.path.basename(filepath)}")
            
            # 添加训练文件
            success, error = self.data_handler.add_training_file(filepath)
            if not success:
                messagebox.showerror("错误", error)
                self._update_status_bar("添加训练文件失败")
                return
            
            # 更新文件列表
            self._update_training_listbox()
            
            # 更新状态栏
            self._update_status_bar(f"训练文件添加成功: {os.path.basename(filepath)}")
            
        except Exception as e:
            self.logger.error(f"添加训练文件失败: {str(e)}")
            self._update_status_bar(f"错误: {str(e)}")
            messagebox.showerror("错误", str(e))
    
    def _remove_training_file(self):
        """
        移除选中的训练文件
        """
        try:
            # 获取选中的文件索引
            selected_indices = self.training_listbox.curselection()
            if not selected_indices:
                messagebox.showinfo("提示", "请选择要移除的文件")
                return
            
            # 获取选中的文件路径
            selected_index = selected_indices[0]
            selected_file = self.training_listbox.get(selected_index)
            
            # 更新状态栏
            self._update_status_bar(f"正在移除训练文件: {os.path.basename(selected_file)}")
            
            # 移除训练文件
            success, error = self.data_handler.remove_training_file(selected_file)
            if not success:
                messagebox.showerror("错误", error)
                self._update_status_bar("移除训练文件失败")
                return
            
            # 更新文件列表
            self._update_training_listbox()
            
            # 更新状态栏
            self._update_status_bar(f"训练文件移除成功: {os.path.basename(selected_file)}")
            
        except Exception as e:
            self.logger.error(f"移除训练文件失败: {str(e)}")
            self._update_status_bar(f"错误: {str(e)}")
            messagebox.showerror("错误", str(e))
    
    def _clear_training_files(self):
        """
        清空训练文件列表
        """
        try:
            # 清空训练文件列表
            self.data_handler.clear_data()
            
            # 更新文件列表
            self._update_training_listbox()
            
            # 更新状态栏
            self._update_status_bar("训练文件列表已清空")
            
        except Exception as e:
            self.logger.error(f"清空训练文件列表失败: {str(e)}")
            self._update_status_bar(f"错误: {str(e)}")
            messagebox.showerror("错误", str(e))
    
    def _update_training_listbox(self):
        """
        更新训练文件列表框
        """
        # 清空列表框
        self.training_listbox.delete(0, tk.END)
        
        # 获取训练文件列表
        training_files = self.data_handler.get_training_files()
        
        # 添加文件到列表框
        for file in training_files:
            self.training_listbox.insert(tk.END, file)
    
    def _browse_prediction_file(self):
        """
        浏览预测文件
        """
        filepath = filedialog.askopenfilename(filetypes=SUPPORTED_FILE_TYPES)
        if filepath:
            self.prediction_file_var.set(filepath)
    

    
    def _train_model(self):
        """
        训练模型
        """
        try:
            # 检查是否有训练数据
            if self.data_handler.get_training_data() is None:
                # 检查是否有训练文件路径
                training_file = self.training_file_var.get()
                if not training_file:
                    messagebox.showerror("错误", "请选择训练文件")
                    return
                
                # 更新状态栏
                self._update_status_bar("正在加载训练数据...")
                
                # 添加训练文件（而不是处理训练数据，这样会保留已添加的训练文件）
                success, error = self.data_handler.add_training_file(training_file)
                if not success:
                    messagebox.showerror("错误", error)
                    self._update_status_bar("训练数据加载失败")
                    return
                
                # 更新训练文件列表
                self._update_training_listbox()
            else:
                # 更新状态栏
                self._update_status_bar("正在准备训练数据...")
            
            # 获取选中的机器学习方法
            selected_methods = [method_key for method_key, var in self.method_vars.items() if var.get()]
            if not selected_methods:
                messagebox.showerror("错误", "请至少选择一种机器学习方法")
                return
            
            # 训练每种选中的模型
            performances = {}
            for method_key in selected_methods:
                # 更新状态栏
                self._update_status_bar(f"正在训练 {self.life_predictor.get_supported_methods()[method_key]} 模型...")
                
                # 训练模型
                performance = self.life_predictor.train_model(self.data_handler.get_training_data(), method_key)
                performances[method_key] = performance
            
            # 更新状态栏
            self._update_status_bar("模型训练完成")
            
            # 构建文本结果
            result_text = "模型训练结果:\n"
            for method_key, performance in performances.items():
                method_name = self.life_predictor.get_supported_methods()[method_key]
                result_text += f"\n{method_name}:\n"
                result_text += f"  训练集 MAE: {performance['train_mae']:.2f}\n"
                result_text += f"  训练集 R²: {performance['train_r2']:.2f}\n"
                result_text += f"  验证集 MAE: {performance['test_mae']:.2f}\n"
                result_text += f"  验证集 R²: {performance['test_r2']:.2f}\n"
            
            self.result_text.delete("1.0", tk.END)
            self.result_text.insert(tk.END, result_text)
            
            # 绘制训练数据图表
            self._plot_training_data()
            
            # 启用预测按钮
            self.predict_button.config(state="normal")
            
            # 显示成功消息
            success_message = "模型训练成功:\n"
            for method_key, performance in performances.items():
                method_name = self.life_predictor.get_supported_methods()[method_key]
                success_message += f"{method_name}: MAE={performance['test_mae']:.2f}, R²={performance['test_r2']:.2f}\n"
            messagebox.showinfo("成功", success_message)
            
        except Exception as e:
            self.logger.error(f"训练模型失败: {str(e)}")
            self._update_status_bar(f"错误: {str(e)}")
            messagebox.showerror("错误", str(e))
    
    def _predict_life(self):
        """
        预测寿命
        """
        try:
            # 获取预测文件路径
            prediction_file = self.prediction_file_var.get()
            if not prediction_file:
                messagebox.showerror("错误", "请选择预测文件")
                return
            
            # 更新状态栏
            self._update_status_bar("正在加载预测数据...")
            
            # 处理预测数据
            success, error = self.data_handler.process_prediction_data(prediction_file)
            if not success:
                messagebox.showerror("错误", error)
                self._update_status_bar("预测数据加载失败")
                return
            
            # 获取选中的机器学习方法
            selected_methods = [method_key for method_key, var in self.method_vars.items() if var.get()]
            if not selected_methods:
                messagebox.showerror("错误", "请至少选择一种机器学习方法")
                return
            
            # 预测每种选中的模型
            multiple_predictions = {}
            for method_key in selected_methods:
                # 更新状态栏
                self._update_status_bar(f"正在使用 {self.life_predictor.get_supported_methods()[method_key]} 模型预测寿命...")
                
                # 预测寿命
                predictions = self.life_predictor.predict_life(self.data_handler.get_prediction_data(), method_key)
                multiple_predictions[method_key] = predictions
            
            # 更新状态栏
            self._update_status_bar("寿命预测完成")
            
            # 构建文本结果
            result_text = "寿命预测结果:\n"
            for method_key, predictions in multiple_predictions.items():
                method_name = self.life_predictor.get_supported_methods()[method_key]
                result_text += f"\n{method_name}:\n"
                for cell_id, result in predictions.items():
                    result_text += f"  电芯 {cell_id}:\n"
                    result_text += f"    预测寿命: {result['predicted_life']} 圈\n"
                    result_text += f"    当前循环: {result['current_cycle']} 圈\n"
                    result_text += f"    初始容量: {result['initial_capacity']:.2f}\n"
                    result_text += f"    当前容量: {result['current_capacity']:.2f}\n"
                    result_text += f"    容量阈值: {result['capacity_threshold']:.2f}\n"
            
            self.result_text.delete("1.0", tk.END)
            self.result_text.insert(tk.END, result_text)
            
            # 绘制多个预测结果图表
            fig = self.plotter.plot_multiple_predictions(
                self.data_handler.get_prediction_data(),
                multiple_predictions,
                self.life_predictor.get_initial_capacities()
            )
            
            # 保存当前图表
            self.current_figure = fig
            
            # 尝试显示图表
            try:
                # 清除现有图表
                for widget in self.plot_display_frame.winfo_children():
                    widget.destroy()
                
                # 显示图表
                canvas = FigureCanvasTkAgg(fig, master=self.plot_display_frame)
                canvas.draw()
                canvas.get_tk_widget().pack(fill="both", expand=True)
                
            except Exception as e:
                self.logger.error(f"显示图表失败: {str(e)}")
                # 如果图表显示失败，尝试使用原始的绘图方式
                try:
                    # 清除现有图表
                    for widget in self.plot_result_frame.winfo_children():
                        widget.destroy()
                    
                    # 显示图表
                    canvas = FigureCanvasTkAgg(fig, master=self.plot_result_frame)
                    canvas.draw()
                    canvas.get_tk_widget().pack(fill="both", expand=True)
                    
                except Exception as e2:
                    self.logger.error(f"备用图表显示方式也失败: {str(e2)}")
            
            # 启用导出按钮
            self.export_button.config(state="normal")
            
            # 询问是否将预测数据作为训练数据
            answer = messagebox.askyesno("询问", "是否将预测数据作为训练数据加入到训练集中？")
            if answer:
                # 将预测数据转换为训练数据
                success, error = self.data_handler.convert_prediction_to_training()
                if success:
                    # 更新训练文件列表
                    self._update_training_listbox()
                    # 显示成功消息
                    messagebox.showinfo("成功", "预测数据已成功加入到训练集中")
                    
                    # 询问是否立即训练新模型
                    train_answer = messagebox.askyesno("询问", "是否使用新加入的数据开始训练模型？")
                    if train_answer:
                        # 开始训练模型
                        self._train_model()
                else:
                    # 显示错误消息
                    messagebox.showerror("错误", f"无法将预测数据加入到训练集中: {error}")
            
            # 显示成功消息
            messagebox.showinfo("成功", SUCCESS_MESSAGES["prediction_completed"])
            
        except Exception as e:
            self.logger.error(f"预测寿命失败: {str(e)}")
            self._update_status_bar(f"错误: {str(e)}")
            messagebox.showerror("错误", str(e))
    

    
    def _export_results(self):
        """
        导出结果
        """
        try:
            # 导出图表
            chart_file = filedialog.asksaveasfilename(
                title="导出图表",
                defaultextension=".png",
                filetypes=[("PNG文件", "*.png")]
            )
            
            if chart_file:
                # 获取当前图表
                if hasattr(self, "current_figure") and self.current_figure:
                    self.plotter.save_plot(self.current_figure, chart_file, dpi=300)
                    
            # 导出预测结果
            data_file = filedialog.asksaveasfilename(
                title="导出预测结果",
                defaultextension=".csv",
                filetypes=[("CSV文件", "*.csv")]
            )
            
            if data_file:
                # 获取预测结果
                if hasattr(self, "predictions") and self.predictions:
                    self.plotter.export_prediction_results(self.predictions, data_file)
            
            # 显示成功消息
            messagebox.showinfo("成功", SUCCESS_MESSAGES["export_successful"])
            
        except Exception as e:
            self.logger.error(f"导出结果失败: {str(e)}")
            self._update_status_bar(f"错误: {str(e)}")
            messagebox.showerror("错误", str(e))
    
    def _update_cell_selection(self):
        """
        更新电芯选择框
        """
        try:
            # 获取训练数据
            training_data = self.data_handler.get_training_data()
            if training_data is None:
                return
            
            # 清除现有选择框
            for widget in self.cell_selection_frame.winfo_children():
                widget.destroy()
            
            # 清空电芯选择变量
            self.cell_vars = {}
            
            # 获取所有电芯ID
            cell_ids = sorted(training_data["cell_id"].unique())
            
            # 创建复选框
            row = 0
            col = 0
            for cell_id in cell_ids:
                var = tk.BooleanVar(value=True)  # 默认选中所有电芯
                self.cell_vars[cell_id] = var
                
                chk = ttk.Checkbutton(self.cell_selection_frame, text=f"{cell_id}", variable=var)
                chk.grid(row=row, column=col, sticky="w", padx=10, pady=5)
                
                col += 1
                if col >= 5:  # 每行显示5个复选框
                    col = 0
                    row += 1
                    
        except Exception as e:
            self.logger.error(f"更新电芯选择框失败: {str(e)}")
    
    def _plot_training_data(self):
        """
        绘制训练数据
        """
        try:
            # 清除现有图表
            for widget in self.plot_display_frame.winfo_children():
                widget.destroy()
            
            # 获取训练数据
            training_data = self.data_handler.get_training_data()
            if training_data is None:
                return
            
            # 尝试更新电芯选择框
            try:
                self._update_cell_selection()
            except Exception as e:
                self.logger.warning(f"更新电芯选择框失败: {str(e)}")
            
            # 获取选中的电芯ID
            selected_cells = [cell_id for cell_id, var in self.cell_vars.items() if var.get()]
            if not selected_cells:
                # 如果没有选中的电芯，使用所有电芯
                selected_cells = training_data["cell_id"].unique()
            
            # 过滤选中的电芯数据
            filtered_data = training_data[training_data["cell_id"].isin(selected_cells)]
            
            # 绘制图表
            fig = self.plotter.plot_training_data(filtered_data, self.life_predictor.get_initial_capacities())
            
            # 保存当前图表
            self.current_figure = fig
            
            # 显示图表
            canvas = FigureCanvasTkAgg(fig, master=self.plot_display_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)
            
        except Exception as e:
            self.logger.error(f"绘制训练数据失败: {str(e)}")
            # 如果图表显示失败，尝试使用原始的绘图方式
            try:
                # 清除现有图表
                for widget in self.plot_result_frame.winfo_children():
                    widget.destroy()
                
                # 绘制图表
                fig = self.plotter.plot_training_data(self.data_handler.get_training_data(), self.life_predictor.get_initial_capacities())
                
                # 保存当前图表
                self.current_figure = fig
                
                # 显示图表
                canvas = FigureCanvasTkAgg(fig, master=self.plot_result_frame)
                canvas.draw()
                canvas.get_tk_widget().pack(fill="both", expand=True)
                
            except Exception as e2:
                self.logger.error(f"备用绘图方式也失败: {str(e2)}")
    
    def _refresh_plot(self):
        """
        刷新图表
        """
        try:
            # 绘制训练数据图表
            self._plot_training_data()
            
        except Exception as e:
            self.logger.error(f"刷新图表失败: {str(e)}")
            messagebox.showerror("错误", str(e))
    
    def _plot_prediction_result(self, predictions):
        """
        绘制预测结果
        
        Args:
            predictions: 预测结果
        """
        try:
            # 清除现有图表
            for widget in self.plot_display_frame.winfo_children():
                widget.destroy()
            
            # 获取预测数据
            prediction_data = self.data_handler.get_prediction_data()
            if prediction_data is None:
                return
            
            # 保存预测结果
            self.predictions = predictions
            
            # 绘制图表
            fig = self.plotter.plot_prediction_result(prediction_data, predictions, self.life_predictor.get_initial_capacities())
            
            # 保存当前图表
            self.current_figure = fig
            
            # 显示图表
            canvas = FigureCanvasTkAgg(fig, master=self.plot_display_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)
            
        except Exception as e:
            self.logger.error(f"绘制预测结果失败: {str(e)}")
    
    def reset_state(self):
        """
        重置状态
        """
        # 清除数据
        self.data_handler.clear_data()
        
        # 重置模型
        self.life_predictor.reset()
        
        # 清空文本结果
        self.result_text.delete("1.0", tk.END)
        
        # 清除图表
        for widget in self.plot_result_frame.winfo_children():
            widget.destroy()
        
        # 清空文件路径
        self.training_file_var.set("")
        self.prediction_file_var.set("")
        
        # 更新训练文件列表
        self._update_training_listbox()
        
        # 禁用按钮
        self.train_button.config(state="normal")
        self.predict_button.config(state="disabled")
        self.export_button.config(state="disabled")
        
        # 清除状态变量
        if hasattr(self, "current_figure"):
            delattr(self, "current_figure")
        if hasattr(self, "predictions"):
            delattr(self, "predictions")
        
        # 更新状态栏
        self._update_status_bar("就绪")
    
    def run(self):
        """
        运行应用
        """
        self.mainloop()