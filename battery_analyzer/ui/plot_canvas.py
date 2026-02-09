import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np
import logging
from utils.constants import DATA_FIELDS, PLOT_CONFIG

class PlotCanvas:
    """
    图表绘制画布，用于显示电池数据的可视化图表
    """
    
    def __init__(self, parent):
        """
        初始化PlotCanvas
        
        Args:
            parent: 父窗口组件
        """
        self.logger = logging.getLogger(__name__)
        self.parent = parent
        
        # 创建图表
        self.figure = Figure(figsize=PLOT_CONFIG['figure_size'], dpi=PLOT_CONFIG['dpi'])
        self.axes = self.figure.add_subplot(111)
        self.axes2 = None  # 第二个Y轴
        
        # 创建画布
        self.canvas = FigureCanvasTkAgg(self.figure, master=parent)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill='both', expand=True)
        
        # 添加工具栏
        self.toolbar = self.canvas.get_tk_widget()
        
        # 配置图表
        self._configure_plot()
        
        # 存储当前数据
        self.current_data = {}
        self.current_config = {}
    
    def _configure_plot(self):
        """
        配置图表样式
        """
        # 设置标题
        self.axes.set_title('电池数据分析', fontsize=PLOT_CONFIG['title_fontsize'])
        
        # 设置轴标签
        self.axes.set_xlabel('X轴', fontsize=PLOT_CONFIG['label_fontsize'])
        self.axes.set_ylabel('Y轴', fontsize=PLOT_CONFIG['label_fontsize'])
        
        # 设置网格
        self.axes.grid(alpha=PLOT_CONFIG['grid_alpha'])
        
        # 设置图例
        self.axes.legend(fontsize=PLOT_CONFIG['legend_fontsize'])
        
        # 启用交互模式
        self.figure.canvas.mpl_connect('motion_notify_event', self._on_mouse_move)
    
    def plot_data(self, x_data, y_data, x_field, y_field, y2_data=None, y2_field=None):
        """
        绘制数据
        
        Args:
            x_data: X轴数据
            y_data: Y轴数据
            x_field: X轴字段名
            y_field: Y轴字段名
            y2_data: 第二个Y轴数据（可选）
            y2_field: 第二个Y轴字段名（可选）
        """
        try:
            self.logger.info(f"开始绘制数据: X={x_field}, Y={y_field}, Y2={y2_field}")
            
            # 清除现有图表
            self.axes.clear()
            if self.axes2:
                self.axes2.remove()
                self.axes2 = None
            
            # 配置图表
            self._configure_plot()
            
            # 存储当前配置
            self.current_config = {
                'x_field': x_field,
                'y_field': y_field,
                'y2_field': y2_field
            }
            
            # 绘制主数据
            if x_data is not None and y_data is not None and len(x_data) > 0 and len(y_data) > 0:
                # 获取字段配置
                x_config = DATA_FIELDS.get(x_field, {'name': x_field, 'unit': '', 'color': 'black'})
                y_config = DATA_FIELDS.get(y_field, {'name': y_field, 'unit': '', 'color': 'blue'})
                
                # 设置轴标签
                self.axes.set_xlabel(f"{x_config['name']} ({x_config['unit']})", 
                                    fontsize=PLOT_CONFIG['label_fontsize'])
                self.axes.set_ylabel(f"{y_config['name']} ({y_config['unit']})", 
                                    fontsize=PLOT_CONFIG['label_fontsize'],
                                    color=y_config['color'])
                
                # 绘制折线
                line, = self.axes.plot(x_data, y_data, 
                                     label=f"{y_config['name']}",
                                     color=y_config['color'],
                                     linewidth=PLOT_CONFIG['line_width'],
                                     marker='o',
                                     markersize=PLOT_CONFIG['marker_size'])
                
                # 添加图例
                self.axes.legend(fontsize=PLOT_CONFIG['legend_fontsize'])
                
                # 绘制第二个Y轴数据
                if y2_data is not None and y2_field is not None and len(y2_data) > 0:
                    # 创建第二个Y轴
                    self.axes2 = self.axes.twinx()
                    
                    # 获取第二个字段配置
                    y2_config = DATA_FIELDS.get(y2_field, {'name': y2_field, 'unit': '', 'color': 'red'})
                    
                    # 设置第二个Y轴标签
                    self.axes2.set_ylabel(f"{y2_config['name']} ({y2_config['unit']})", 
                                        fontsize=PLOT_CONFIG['label_fontsize'],
                                        color=y2_config['color'])
                    
                    # 绘制第二条折线
                    line2, = self.axes2.plot(x_data, y2_data, 
                                           label=f"{y2_config['name']}",
                                           color=y2_config['color'],
                                           linewidth=PLOT_CONFIG['line_width'],
                                           marker='s',
                                           markersize=PLOT_CONFIG['marker_size'])
                    
                    # 合并图例
                    lines = [line, line2]
                    labels = [line.get_label(), line2.get_label()]
                    self.axes.legend(lines, labels, fontsize=PLOT_CONFIG['legend_fontsize'])
            
            # 调整布局
            self.figure.tight_layout()
            
            # 重绘画布
            self.canvas.draw()
            
            self.logger.info("数据绘制完成")
            
        except Exception as e:
            self.logger.error(f"数据绘制失败: {str(e)}")
    
    def plot_cycle_data(self, cycle_data, x_field, y_field, y2_field=None):
        """
        绘制循环数据
        
        Args:
            cycle_data: 循环数据
            x_field: X轴字段名
            y_field: Y轴字段名
            y2_field: 第二个Y轴字段名（可选）
        """
        try:
            if not cycle_data:
                self.logger.warning("循环数据为空")
                return
            
            # 获取X轴数据
            x_data = cycle_data.get(x_field)
            
            # 获取Y轴数据
            y_data = cycle_data.get(y_field)
            
            # 获取第二个Y轴数据
            y2_data = cycle_data.get(y2_field) if y2_field else None
            
            # 绘制数据
            self.plot_data(x_data, y_data, x_field, y_field, y2_data, y2_field)
            
        except Exception as e:
            self.logger.error(f"绘制循环数据失败: {str(e)}")
    
    def plot_multiple_cycles(self, cycles_data, x_field, y_field, y2_field=None):
        """
        绘制多个循环的数据
        
        Args:
            cycles_data: 多个循环的数据列表
            x_field: X轴字段名
            y_field: Y轴字段名
            y2_field: 第二个Y轴字段名（可选）
        """
        try:
            self.logger.info(f"开始绘制 {len(cycles_data)} 个循环的数据")
            
            # 清除现有图表
            self.axes.clear()
            if self.axes2:
                self.axes2.remove()
                self.axes2 = None
            
            # 配置图表
            self._configure_plot()
            
            # 存储当前配置
            self.current_config = {
                'x_field': x_field,
                'y_field': y_field,
                'y2_field': y2_field
            }
            
            # 获取字段配置
            x_config = DATA_FIELDS.get(x_field, {'name': x_field, 'unit': '', 'color': 'black'})
            y_config = DATA_FIELDS.get(y_field, {'name': y_field, 'unit': '', 'color': 'blue'})
            
            # 设置轴标签
            self.axes.set_xlabel(f"{x_config['name']} ({x_config['unit']})", 
                                fontsize=PLOT_CONFIG['label_fontsize'])
            self.axes.set_ylabel(f"{y_config['name']} ({y_config['unit']})", 
                                fontsize=PLOT_CONFIG['label_fontsize'],
                                color=y_config['color'])
            
            # 生成颜色列表
            colors = plt.cm.jet(np.linspace(0, 1, len(cycles_data)))
            
            # 绘制每个循环的数据
            for i, cycle_data in enumerate(cycles_data):
                # 获取X轴数据
                x_data = cycle_data.get(x_field)
                
                # 获取Y轴数据
                y_data = cycle_data.get(y_field)
                
                if x_data is not None and y_data is not None and len(x_data) > 0 and len(y_data) > 0:
                    # 绘制折线
                    self.axes.plot(x_data, y_data, 
                                  label=f"循环 {cycle_data.get('cycle_number', i+1)}",
                                  color=colors[i],
                                  linewidth=PLOT_CONFIG['line_width'],
                                  alpha=0.7)
            
            # 添加图例
            self.axes.legend(fontsize=PLOT_CONFIG['legend_fontsize'])
            
            # 调整布局
            self.figure.tight_layout()
            
            # 重绘画布
            self.canvas.draw()
            
            self.logger.info("多循环数据绘制完成")
            
        except Exception as e:
            self.logger.error(f"绘制多循环数据失败: {str(e)}")
    
    def clear_plot(self):
        """
        清除图表
        """
        try:
            # 清除现有图表
            self.axes.clear()
            if self.axes2:
                self.axes2.remove()
                self.axes2 = None
            
            # 配置图表
            self._configure_plot()
            
            # 重绘画布
            self.canvas.draw()
            
            # 清空当前数据
            self.current_data = {}
            self.current_config = {}
            
            self.logger.info("图表已清除")
            
        except Exception as e:
            self.logger.error(f"清除图表失败: {str(e)}")
    
    def save_figure(self, filepath, dpi=100):
        """
        保存图表为图片
        
        Args:
            filepath: 保存路径
            dpi: 图片DPI
            
        Returns:
            bool: 保存是否成功
        """
        try:
            self.figure.savefig(filepath, dpi=dpi, bbox_inches='tight')
            self.logger.info(f"图表保存成功: {filepath}")
            return True
        except Exception as e:
            self.logger.error(f"图表保存失败: {str(e)}")
            return False
    
    def _on_mouse_move(self, event):
        """
        鼠标移动事件处理，用于显示数据点提示
        
        Args:
            event: 鼠标事件
        """
        try:
            # 检查鼠标是否在轴内
            if event.inaxes == self.axes:
                # 获取鼠标位置的数据坐标
                x = event.xdata
                y = event.ydata
                
                # 显示数据点信息
                if x is not None and y is not None:
                    # 这里可以添加更复杂的数据点提示逻辑
                    pass
        except Exception as e:
            self.logger.warning(f"鼠标事件处理失败: {str(e)}")
    
    def get_figure(self):
        """
        获取Figure对象
        
        Returns:
            Figure: matplotlib Figure对象
        """
        return self.figure
    
    def get_canvas(self):
        """
        获取Canvas对象
        
        Returns:
            FigureCanvasTkAgg: matplotlib Canvas对象
        """
        return self.canvas