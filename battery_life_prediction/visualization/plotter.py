import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import logging
from matplotlib.backend_bases import MouseButton

from utils.constants import PLOT_CONFIG, DATA_CONFIG

class Plotter:
    """
    图表绘制器，用于绘制容量衰减曲线和预测结果
    """
    
    def __init__(self):
        """
        初始化Plotter
        """
        self.logger = logging.getLogger(__name__)
        self.fig = None
        self.ax = None
        self.vline = None
        self.hline = None
        self.annotation = None
    
    def _add_mouse_hover(self, fig, ax):
        """
        添加鼠标悬停十字坐标线和数值显示功能
        
        Args:
            fig: matplotlib Figure对象
            ax: matplotlib Axes对象
        """
        # 创建十字坐标线
        vline = ax.axvline(color='gray', linestyle='--', linewidth=0.5, alpha=0.5)
        hline = ax.axhline(color='gray', linestyle='--', linewidth=0.5, alpha=0.5)
        vline.set_visible(False)
        hline.set_visible(False)
        
        # 创建注释
        annotation = ax.annotate('', xy=(0, 0), xytext=(10, 10),
                               textcoords='offset points',
                               bbox=dict(boxstyle='round', fc='w', alpha=0.7),
                               arrowprops=dict(arrowstyle='->', lw=0.5))
        annotation.set_visible(False)
        
        # 鼠标移动事件处理函数
        def on_mouse_move(event):
            if not event.inaxes:
                vline.set_visible(False)
                hline.set_visible(False)
                annotation.set_visible(False)
                fig.canvas.draw_idle()
                return
            
            # 更新十字坐标线位置
            vline.set_xdata(event.xdata)
            hline.set_ydata(event.ydata)
            
            # 更新注释
            annotation.xy = (event.xdata, event.ydata)
            annotation.set_text(f'x: {event.xdata:.2f}, y: {event.ydata:.2f}')
            
            # 显示十字坐标线和注释
            vline.set_visible(True)
            hline.set_visible(True)
            annotation.set_visible(True)
            
            # 重绘
            fig.canvas.draw_idle()
        
        # 鼠标离开事件处理函数
        def on_mouse_leave(event):
            vline.set_visible(False)
            hline.set_visible(False)
            annotation.set_visible(False)
            fig.canvas.draw_idle()
        
        # 绑定事件
        fig.canvas.mpl_connect('motion_notify_event', on_mouse_move)
        fig.canvas.mpl_connect('axes_leave_event', on_mouse_leave)
    
    def plot_training_data(self, df, initial_capacities=None):
        """
        绘制训练集电芯平均容量衰减曲线
        
        Args:
            df: 训练数据
            initial_capacities: 初始容量字典
            
        Returns:
            plt.Figure: 图表
        """
        try:
            self.logger.info("开始绘制训练集数据")
            
            # 创建图表
            fig, ax = plt.subplots(figsize=PLOT_CONFIG["figure_size"])
            
            # 计算每个循环圈数的平均容量
            avg_capacity = df.groupby("cycle")["capacity"].mean().reset_index()
            
            # 计算平均初始容量
            if initial_capacities:
                avg_initial_capacity = np.mean(list(initial_capacities.values()))
            else:
                # 从数据中计算初始容量
                initial_capacities = {}
                for cell_id, cell_data in df.groupby("cell_id"):
                    initial_capacity = cell_data[cell_data["cycle"] == 1]["capacity"].values[0]
                    initial_capacities[cell_id] = initial_capacity
                avg_initial_capacity = np.mean(list(initial_capacities.values()))
            
            # 计算80%初始容量阈值
            threshold = avg_initial_capacity * DATA_CONFIG["capacity_threshold"]
            
            # 绘制平均容量衰减曲线
            ax.plot(avg_capacity["cycle"], avg_capacity["capacity"], 
                    label="Average Capacity", 
                    linewidth=PLOT_CONFIG["line_width"])
            
            # 绘制80%初始容量阈值线
            max_cycle = avg_capacity["cycle"].max()
            ax.axhline(y=threshold, 
                      color="r", 
                      linestyle="--", 
                      label=f"80% Initial Capacity ({threshold:.2f})")
            
            # 配置图表
            ax.set_title("Training Set Average Capacity Degradation", fontsize=PLOT_CONFIG["title_fontsize"])
            ax.set_xlabel("Cycle", fontsize=PLOT_CONFIG["label_fontsize"])
            ax.set_ylabel("Capacity", fontsize=PLOT_CONFIG["label_fontsize"])
            ax.grid(alpha=PLOT_CONFIG["grid_alpha"])
            ax.legend(fontsize=PLOT_CONFIG["legend_fontsize"])
            
            # 调整布局
            plt.tight_layout()
            
            # 添加鼠标悬停功能
            self._add_mouse_hover(fig, ax)
            
            self.logger.info("训练集数据绘制完成")
            return fig
            
        except Exception as e:
            self.logger.error(f"绘制训练集数据失败: {str(e)}")
            raise
    
    def plot_prediction_result(self, df, predictions, initial_capacities=None):
        """
        绘制预测结果
        
        Args:
            df: 预测数据
            predictions: 预测结果
            initial_capacities: 初始容量字典
            
        Returns:
            plt.Figure: 图表
        """
        try:
            self.logger.info("开始绘制预测结果")
            
            # 创建图表
            fig, ax = plt.subplots(figsize=PLOT_CONFIG["figure_size"])
            
            # 按电芯分组绘制
            for cell_id, cell_data in df.groupby("cell_id"):
                # 按循环圈数排序
                cell_data = cell_data.sort_values("cycle").reset_index(drop=True)
                
                # 获取初始容量
                if initial_capacities and cell_id in initial_capacities:
                    initial_capacity = initial_capacities[cell_id]
                else:
                    initial_capacity = cell_data.loc[0, "capacity"]
                
                # 计算80%初始容量阈值
                threshold = initial_capacity * DATA_CONFIG["capacity_threshold"]
                
                # 获取预测结果
                prediction = predictions.get(cell_id, {})
                predicted_life = prediction.get("predicted_life", 500)
                
                # 绘制实测前50圈容量曲线
                ax.plot(cell_data["cycle"], cell_data["capacity"], 
                        label=f"Measured Capacity (First {DATA_CONFIG['max_prediction_cycles']} Cycles)", 
                        linewidth=PLOT_CONFIG["line_width"])
                
                # 绘制预测衰减曲线（简单线性预测）
                # 基于最后一个实测点和预测寿命终点绘制直线
                last_cycle = cell_data.iloc[-1]["cycle"]
                last_capacity = cell_data.iloc[-1]["capacity"]
                
                # 生成预测数据点
                pred_cycles = np.arange(last_cycle, predicted_life + 1)
                # 线性预测容量
                pred_capacities = np.linspace(last_capacity, threshold, len(pred_cycles))
                
                # 绘制预测衰减曲线
                ax.plot(pred_cycles, pred_capacities, 
                        label="Predicted Capacity Degradation", 
                        linestyle="--", 
                        linewidth=PLOT_CONFIG["line_width"])
                
                # 绘制预测寿命标记线
                ax.axvline(x=predicted_life, 
                          color="g", 
                          linestyle="--", 
                          label=f"Predicted Life ({predicted_life} Cycles)")
                
                # 绘制80%初始容量阈值线
                ax.axhline(y=threshold, 
                          color="r", 
                          linestyle="--", 
                          label=f"80% Initial Capacity ({threshold:.2f})")
            
            # 配置图表
            ax.set_title("Prediction Result - Capacity Degradation", fontsize=PLOT_CONFIG["title_fontsize"])
            ax.set_xlabel("Cycle", fontsize=PLOT_CONFIG["label_fontsize"])
            ax.set_ylabel("Capacity", fontsize=PLOT_CONFIG["label_fontsize"])
            ax.grid(alpha=PLOT_CONFIG["grid_alpha"])
            ax.legend(fontsize=PLOT_CONFIG["legend_fontsize"])
            
            # 调整布局
            plt.tight_layout()
            
            # 添加鼠标悬停功能
            self._add_mouse_hover(fig, ax)
            
            self.logger.info("预测结果绘制完成")
            return fig
            
        except Exception as e:
            self.logger.error(f"绘制预测结果失败: {str(e)}")
            raise
    
    def save_plot(self, fig, filepath, dpi=300):
        """
        保存图表
        
        Args:
            fig: 图表
            filepath: 保存路径
            dpi: 分辨率
            
        Returns:
            bool: 是否成功
        """
        try:
            self.logger.info(f"保存图表到: {filepath}")
            fig.savefig(filepath, dpi=dpi, bbox_inches="tight")
            plt.close(fig)
            self.logger.info("图表保存成功")
            return True
            
        except Exception as e:
            self.logger.error(f"保存图表失败: {str(e)}")
            return False
    
    def export_prediction_results(self, predictions, filepath):
        """
        导出预测结果
        
        Args:
            predictions: 预测结果
            filepath: 保存路径
            
        Returns:
            bool: 是否成功
        """
        try:
            self.logger.info(f"导出预测结果到: {filepath}")
            
            # 转换预测结果为DataFrame
            data = []
            for cell_id, result in predictions.items():
                data.append({
                    "cell_id": cell_id,
                    "predicted_life": result["predicted_life"],
                    "current_cycle": result["current_cycle"],
                    "initial_capacity": result["initial_capacity"],
                    "current_capacity": result["current_capacity"],
                    "capacity_threshold": result["capacity_threshold"]
                })
            
            df = pd.DataFrame(data)
            
            # 保存为CSV文件
            df.to_csv(filepath, index=False)
            
            self.logger.info("预测结果导出成功")
            return True
            
        except Exception as e:
            self.logger.error(f"导出预测结果失败: {str(e)}")
            return False
    
    def plot_comparison(self, training_df, prediction_df, predictions, initial_capacities=None):
        """
        绘制训练数据和预测结果的对比图
        
        Args:
            training_df: 训练数据
            prediction_df: 预测数据
            predictions: 预测结果
            initial_capacities: 初始容量字典
            
        Returns:
            plt.Figure: 图表
        """
        try:
            self.logger.info("开始绘制对比图")
            
            # 创建图表
            fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(PLOT_CONFIG["figure_size"][0], 10))
            
            # 绘制训练集数据
            # 计算每个循环圈数的平均容量
            avg_capacity = training_df.groupby("cycle")["capacity"].mean().reset_index()
            
            # 计算平均初始容量
            if initial_capacities:
                avg_initial_capacity = np.mean(list(initial_capacities.values()))
            else:
                # 从数据中计算初始容量
                initial_capacities = {}
                for cell_id, cell_data in training_df.groupby("cell_id"):
                    initial_capacity = cell_data[cell_data["cycle"] == 1]["capacity"].values[0]
                    initial_capacities[cell_id] = initial_capacity
                avg_initial_capacity = np.mean(list(initial_capacities.values()))
            
            # 计算80%初始容量阈值
            threshold = avg_initial_capacity * DATA_CONFIG["capacity_threshold"]
            
            # 绘制平均容量衰减曲线
            ax1.plot(avg_capacity["cycle"], avg_capacity["capacity"], 
                     label="平均容量", 
                     linewidth=PLOT_CONFIG["line_width"])
            
            # 绘制80%初始容量阈值线
            max_cycle = avg_capacity["cycle"].max()
            ax1.axhline(y=threshold, 
                       color="r", 
                       linestyle="--", 
                       label=f"80%初始容量 ({threshold:.2f})")
            
            # 配置训练集图表
            ax1.set_title("Training Set Average Capacity Degradation", fontsize=PLOT_CONFIG["title_fontsize"])
            ax1.set_xlabel("Cycle", fontsize=PLOT_CONFIG["label_fontsize"])
            ax1.set_ylabel("Capacity", fontsize=PLOT_CONFIG["label_fontsize"])
            ax1.grid(alpha=PLOT_CONFIG["grid_alpha"])
            ax1.legend(fontsize=PLOT_CONFIG["legend_fontsize"])
            
            # 绘制预测结果
            for cell_id, cell_data in prediction_df.groupby("cell_id"):
                # 按循环圈数排序
                cell_data = cell_data.sort_values("cycle").reset_index(drop=True)
                
                # 获取初始容量
                if initial_capacities and cell_id in initial_capacities:
                    initial_capacity = initial_capacities[cell_id]
                else:
                    initial_capacity = cell_data.loc[0, "capacity"]
                
                # 计算80%初始容量阈值
                threshold = initial_capacity * DATA_CONFIG["capacity_threshold"]
                
                # 获取预测结果
                prediction = predictions.get(cell_id, {})
                predicted_life = prediction.get("predicted_life", 500)
                
                # 绘制实测前50圈容量曲线
                ax2.plot(cell_data["cycle"], cell_data["capacity"], 
                         label=f"Measured Capacity (First {DATA_CONFIG['max_prediction_cycles']} Cycles)", 
                         linewidth=PLOT_CONFIG["line_width"])
                
                # 绘制预测衰减曲线（简单线性预测）
                last_cycle = cell_data.iloc[-1]["cycle"]
                last_capacity = cell_data.iloc[-1]["capacity"]
                
                # 生成预测数据点
                pred_cycles = np.arange(last_cycle, predicted_life + 1)
                # 线性预测容量
                pred_capacities = np.linspace(last_capacity, threshold, len(pred_cycles))
                
                # 绘制预测衰减曲线
                ax2.plot(pred_cycles, pred_capacities, 
                         label="Predicted Capacity Degradation", 
                         linestyle="--", 
                         linewidth=PLOT_CONFIG["line_width"])
                
                # 绘制预测寿命标记线
                ax2.axvline(x=predicted_life, 
                           color="g", 
                           linestyle="--", 
                           label=f"Predicted Life ({predicted_life} Cycles)")
                
                # 绘制80%初始容量阈值线
                ax2.axhline(y=threshold, 
                           color="r", 
                           linestyle="--", 
                           label=f"80% Initial Capacity ({threshold:.2f})")
            
            # 配置预测结果图表
            ax2.set_title("Prediction Result - Capacity Degradation", fontsize=PLOT_CONFIG["title_fontsize"])
            ax2.set_xlabel("Cycle", fontsize=PLOT_CONFIG["label_fontsize"])
            ax2.set_ylabel("Capacity", fontsize=PLOT_CONFIG["label_fontsize"])
            ax2.grid(alpha=PLOT_CONFIG["grid_alpha"])
            ax2.legend(fontsize=PLOT_CONFIG["legend_fontsize"])
            
            # 调整布局
            plt.tight_layout()
            
            self.logger.info("对比图绘制完成")
            return fig
            
        except Exception as e:
            self.logger.error(f"绘制对比图失败: {str(e)}")
            raise
    
    def plot_multiple_predictions(self, df, multiple_predictions, initial_capacities=None):
        """
        在同一图像中显示不同机器学习方法的预测结果
        
        Args:
            df: 预测数据
            multiple_predictions: 多个预测结果，格式为 {model_type: predictions}
            initial_capacities: 初始容量字典
            
        Returns:
            plt.Figure: 图表
        """
        try:
            self.logger.info("开始绘制多个预测结果")
            
            # 创建图表
            fig, ax = plt.subplots(figsize=PLOT_CONFIG["figure_size"])
            
            # 定义不同模型的颜色和线型
            model_styles = {
                "random_forest": {"color": "b", "linestyle": "-", "label": "Random Forest"},
                "linear_regression": {"color": "g", "linestyle": "--", "label": "Linear Regression"},
                "decision_tree": {"color": "r", "linestyle": ":", "label": "Decision Tree"},
                "gradient_boosting": {"color": "purple", "linestyle": "-.", "label": "Gradient Boosting"},
                "svr": {"color": "orange", "linestyle": "-", "label": "SVR"}
            }
            
            # 绘制实测数据
            for cell_id, cell_data in df.groupby("cell_id"):
                # 按循环圈数排序
                cell_data = cell_data.sort_values("cycle").reset_index(drop=True)
                
                # 绘制实测前50圈容量曲线
                ax.plot(cell_data["cycle"], cell_data["capacity"], 
                         label=f"Measured Capacity (Cell {cell_id})", 
                         linewidth=PLOT_CONFIG["line_width"])
                
                # 获取初始容量
                if initial_capacities and cell_id in initial_capacities:
                    initial_capacity = initial_capacities[cell_id]
                else:
                    initial_capacity = cell_data.loc[0, "capacity"]
                
                # 计算80%初始容量阈值
                threshold = initial_capacity * DATA_CONFIG["capacity_threshold"]
                
                # 绘制80%初始容量阈值线
                ax.axhline(y=threshold, 
                           color="r", 
                           linestyle="--", 
                           label=f"80% Initial Capacity ({threshold:.2f})")
                
                # 为每种模型绘制预测结果
                for model_type, predictions in multiple_predictions.items():
                    if cell_id not in predictions:
                        continue
                    
                    # 获取预测结果
                    prediction = predictions[cell_id]
                    predicted_life = prediction.get("predicted_life", 500)
                    
                    # 获取模型样式
                    style = model_styles.get(model_type, {"color": "gray", "linestyle": "-", "label": model_type})
                    
                    # 绘制预测衰减曲线（简单线性预测）
                    last_cycle = cell_data.iloc[-1]["cycle"]
                    last_capacity = cell_data.iloc[-1]["capacity"]
                    
                    # 生成预测数据点
                    pred_cycles = np.arange(last_cycle, predicted_life + 1)
                    # 线性预测容量
                    pred_capacities = np.linspace(last_capacity, threshold, len(pred_cycles))
                    
                    # 绘制预测衰减曲线
                    ax.plot(pred_cycles, pred_capacities, 
                             label=f"{style['label']} Prediction", 
                             color=style["color"],
                             linestyle=style["linestyle"],
                             linewidth=PLOT_CONFIG["line_width"])
                    
                    # 绘制预测寿命标记线
                    ax.axvline(x=predicted_life, 
                               color=style["color"], 
                               linestyle=style["linestyle"], 
                               label=f"{style['label']} Life ({predicted_life} Cycles)")
            
            # 配置图表
            ax.set_title("Multiple Model Prediction Results", fontsize=PLOT_CONFIG["title_fontsize"])
            ax.set_xlabel("Cycle", fontsize=PLOT_CONFIG["label_fontsize"])
            ax.set_ylabel("Capacity", fontsize=PLOT_CONFIG["label_fontsize"])
            ax.grid(alpha=PLOT_CONFIG["grid_alpha"])
            ax.legend(fontsize=PLOT_CONFIG["legend_fontsize"])
            
            # 调整布局
            plt.tight_layout()
            
            # 添加鼠标悬停功能
            self._add_mouse_hover(fig, ax)
            
            self.logger.info("多个预测结果绘制完成")
            return fig
            
        except Exception as e:
            self.logger.error(f"绘制多个预测结果失败: {str(e)}")
            raise