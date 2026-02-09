import tkinter as tk
from tkinter import ttk
import logging
from utils.constants import X_AXIS_OPTIONS, Y_AXIS_OPTIONS

class ControlPanel:
    """
    控制面板，用于控制数据可视化选项
    """
    
    def __init__(self, parent, on_plot_callback):
        """
        初始化ControlPanel
        
        Args:
            parent: 父窗口组件
            on_plot_callback: 绘图回调函数
        """
        self.logger = logging.getLogger(__name__)
        self.parent = parent
        self.on_plot_callback = on_plot_callback
        
        # 创建面板框架
        self.panel_frame = ttk.LabelFrame(parent, text="控制面板", padding="10")
        self.panel_frame.pack(fill='x', pady=5)
        
        # 创建控件
        self._create_widgets()
        
        # 存储当前选择
        self.current_selection = {
            'cycle': 1,
            'x_axis': 'time',
            'y_axis': 'voltage',
            'y2_axis': None,
            'use_double_y': False
        }
    
    def _create_widgets(self):
        """
        创建控制面板控件
        """
        # 循环选择
        self.cycle_frame = ttk.Frame(self.panel_frame)
        self.cycle_frame.pack(fill='x', pady=5)
        
        self.cycle_label = ttk.Label(self.cycle_frame, text="循环选择:", width=12)
        self.cycle_label.pack(side='left', padx=5)
        
        self.cycle_var = tk.StringVar(value="1")
        self.cycle_combobox = ttk.Combobox(
            self.cycle_frame, 
            textvariable=self.cycle_var, 
            width=20,
            state='readonly'
        )
        self.cycle_combobox.pack(side='left', padx=5, fill='x', expand=True)
        
        # X轴选择
        self.x_axis_frame = ttk.Frame(self.panel_frame)
        self.x_axis_frame.pack(fill='x', pady=5)
        
        self.x_axis_label = ttk.Label(self.x_axis_frame, text="X轴变量:", width=12)
        self.x_axis_label.pack(side='left', padx=5)
        
        self.x_axis_var = tk.StringVar(value="time")
        self.x_axis_combobox = ttk.Combobox(
            self.x_axis_frame, 
            textvariable=self.x_axis_var, 
            width=20,
            state='readonly'
        )
        # 设置X轴选项
        x_options = [option[1] for option in X_AXIS_OPTIONS]
        self.x_axis_combobox['values'] = x_options
        self.x_axis_combobox.pack(side='left', padx=5, fill='x', expand=True)
        
        # Y轴选择
        self.y_axis_frame = ttk.Frame(self.panel_frame)
        self.y_axis_frame.pack(fill='x', pady=5)
        
        self.y_axis_label = ttk.Label(self.y_axis_frame, text="Y轴变量:", width=12)
        self.y_axis_label.pack(side='left', padx=5)
        
        self.y_axis_var = tk.StringVar(value="voltage")
        self.y_axis_combobox = ttk.Combobox(
            self.y_axis_frame, 
            textvariable=self.y_axis_var, 
            width=20,
            state='readonly'
        )
        # 设置Y轴选项
        y_options = [option[1] for option in Y_AXIS_OPTIONS]
        self.y_axis_combobox['values'] = y_options
        self.y_axis_combobox.pack(side='left', padx=5, fill='x', expand=True)
        
        # 双Y轴选项
        self.double_y_frame = ttk.Frame(self.panel_frame)
        self.double_y_frame.pack(fill='x', pady=5)
        
        self.double_y_var = tk.BooleanVar(value=False)
        self.double_y_checkbox = ttk.Checkbutton(
            self.double_y_frame, 
            text="使用双Y轴", 
            variable=self.double_y_var, 
            command=self._toggle_double_y
        )
        self.double_y_checkbox.pack(side='left', padx=5)
        
        self.y2_axis_var = tk.StringVar(value="current")
        self.y2_axis_combobox = ttk.Combobox(
            self.double_y_frame, 
            textvariable=self.y2_axis_var, 
            width=20,
            state='disabled'
        )
        # 设置第二个Y轴选项
        self.y2_axis_combobox['values'] = y_options
        self.y2_axis_combobox.pack(side='left', padx=5, fill='x', expand=True)
        
        # 按钮框架
        self.button_frame = ttk.Frame(self.panel_frame)
        self.button_frame.pack(fill='x', pady=10)
        
        # 绘图按钮
        self.plot_button = ttk.Button(
            self.button_frame, 
            text="绘制图表", 
            command=self._on_plot_button_click,
            style='TButton'
        )
        self.plot_button.pack(side='left', padx=5)
        
        # 清除按钮
        self.clear_button = ttk.Button(
            self.button_frame, 
            text="清除图表", 
            command=self._on_clear_button_click,
            style='TButton'
        )
        self.clear_button.pack(side='left', padx=5)
    
    def _toggle_double_y(self):
        """
        切换双Y轴选项
        """
        if self.double_y_var.get():
            self.y2_axis_combobox['state'] = 'readonly'
        else:
            self.y2_axis_combobox['state'] = 'disabled'
    
    def _on_plot_button_click(self):
        """
        绘图按钮点击事件
        """
        try:
            # 获取当前选择
            cycle_str = self.cycle_var.get()
            
            # 处理循环选择
            if cycle_str == "全部循环":
                cycle = 0  # 0表示全部循环
            else:
                cycle = int(cycle_str)
            
            # 获取X轴选择
            x_axis_display = self.x_axis_var.get()
            x_axis = self._get_field_from_display(x_axis_display, X_AXIS_OPTIONS)
            
            # 获取Y轴选择
            y_axis_display = self.y_axis_var.get()
            y_axis = self._get_field_from_display(y_axis_display, Y_AXIS_OPTIONS)
            
            # 获取第二个Y轴选择
            y2_axis = None
            if self.double_y_var.get():
                y2_axis_display = self.y2_axis_var.get()
                y2_axis = self._get_field_from_display(y2_axis_display, Y_AXIS_OPTIONS)
            
            # 更新当前选择
            self.current_selection.update({
                'cycle': cycle,
                'x_axis': x_axis,
                'y_axis': y_axis,
                'y2_axis': y2_axis,
                'use_double_y': self.double_y_var.get()
            })
            
            # 调用回调函数
            if self.on_plot_callback:
                self.on_plot_callback(**self.current_selection)
                
        except Exception as e:
            self.logger.error(f"绘图按钮点击处理失败: {str(e)}")
    
    def _on_clear_button_click(self):
        """
        清除按钮点击事件
        """
        try:
            if self.on_plot_callback:
                # 传递特殊参数表示清除图表
                self.on_plot_callback(clear=True)
        except Exception as e:
            self.logger.error(f"清除按钮点击处理失败: {str(e)}")
    
    def _get_field_from_display(self, display_name, options):
        """
        根据显示名称获取字段名
        
        Args:
            display_name: 显示名称
            options: 选项列表
            
        Returns:
            str: 字段名
        """
        for field, name in options:
            if name == display_name:
                return field
        return options[0][0]  # 默认返回第一个选项
    
    def update_cycle_options(self, cycle_count):
        """
        更新循环选项
        
        Args:
            cycle_count: 循环数量
        """
        try:
            # 生成循环选项
            cycle_options = [str(i) for i in range(1, cycle_count + 1)]
            cycle_options.insert(0, "全部循环")
            
            # 更新下拉菜单
            self.cycle_combobox['values'] = cycle_options
            
            # 设置默认值
            if cycle_count > 0:
                self.cycle_var.set("1")
            else:
                self.cycle_var.set("")
                
        except Exception as e:
            self.logger.error(f"更新循环选项失败: {str(e)}")
    
    def get_current_selection(self):
        """
        获取当前选择
        
        Returns:
            dict: 当前选择
        """
        return self.current_selection
    
    def set_selection(self, cycle=None, x_axis=None, y_axis=None, y2_axis=None, use_double_y=None):
        """
        设置选择
        
        Args:
            cycle: 循环编号
            x_axis: X轴字段
            y_axis: Y轴字段
            y2_axis: 第二个Y轴字段
            use_double_y: 是否使用双Y轴
        """
        try:
            if cycle is not None:
                self.cycle_var.set(str(cycle))
                self.current_selection['cycle'] = cycle
            
            if x_axis is not None:
                # 找到对应的显示名称
                for field, name in X_AXIS_OPTIONS:
                    if field == x_axis:
                        self.x_axis_var.set(name)
                        self.current_selection['x_axis'] = x_axis
                        break
            
            if y_axis is not None:
                # 找到对应的显示名称
                for field, name in Y_AXIS_OPTIONS:
                    if field == y_axis:
                        self.y_axis_var.set(name)
                        self.current_selection['y_axis'] = y_axis
                        break
            
            if y2_axis is not None:
                # 找到对应的显示名称
                for field, name in Y_AXIS_OPTIONS:
                    if field == y2_axis:
                        self.y2_axis_var.set(name)
                        self.current_selection['y2_axis'] = y2_axis
                        break
            
            if use_double_y is not None:
                self.double_y_var.set(use_double_y)
                self._toggle_double_y()
                self.current_selection['use_double_y'] = use_double_y
                
        except Exception as e:
            self.logger.error(f"设置选择失败: {str(e)}")
    
    def enable_controls(self, enable=True):
        """
        启用或禁用控制面板控件
        
        Args:
            enable: 是否启用
        """
        state = 'normal' if enable else 'disabled'
        
        if enable:
            self.cycle_combobox['state'] = 'readonly'
            self.x_axis_combobox['state'] = 'readonly'
            self.y_axis_combobox['state'] = 'readonly'
            self.double_y_checkbox['state'] = 'normal'
            
            if self.double_y_var.get():
                self.y2_axis_combobox['state'] = 'readonly'
            else:
                self.y2_axis_combobox['state'] = 'disabled'
        else:
            self.cycle_combobox['state'] = 'disabled'
            self.x_axis_combobox['state'] = 'disabled'
            self.y_axis_combobox['state'] = 'disabled'
            self.double_y_checkbox['state'] = 'disabled'
            self.y2_axis_combobox['state'] = 'disabled'
        
        self.plot_button['state'] = state
        self.clear_button['state'] = state