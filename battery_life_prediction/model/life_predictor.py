import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.tree import DecisionTreeRegressor
from sklearn.linear_model import LinearRegression
from sklearn.svm import SVR
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
import logging
from utils.constants import DATA_CONFIG, MODEL_CONFIG

class LifePredictor:
    """
    电池寿命预测器，用于训练模型和预测电池寿命
    """
    
    def __init__(self):
        """
        初始化LifePredictor
        """
        self.logger = logging.getLogger(__name__)
        self.models = {}
        self.initial_capacities = {}
        self.feature_columns = ["cycle", "capacity", "rolling_decay_rate", "relative_capacity"]
        # 支持的机器学习方法
        self.supported_methods = {
            "random_forest": "随机森林回归",
            "linear_regression": "线性回归",
            "decision_tree": "决策树回归",
            "gradient_boosting": "梯度提升回归",
            "svr": "支持向量回归"
        }
    
    def extract_features(self, df):
        """
        提取特征
        
        Args:
            df: 数据
            
        Returns:
            pd.DataFrame: 提取特征后的数据
        """
        try:
            self.logger.info("开始提取特征")
            
            # 按电芯分组处理
            processed_cells = []
            
            for cell_id, cell_data in df.groupby("cell_id"):
                # 按循环圈数排序
                cell_data = cell_data.sort_values("cycle").reset_index(drop=True)
                
                # 计算初始容量
                initial_capacity = cell_data.loc[0, "capacity"]
                self.initial_capacities[cell_id] = initial_capacity
                
                # 计算相对容量
                cell_data["relative_capacity"] = cell_data["capacity"] / initial_capacity
                
                # 计算10圈滚动衰减率
                # 滚动衰减率 = (当前容量 - 10圈前的容量) / 10
                cell_data["rolling_decay_rate"] = cell_data["capacity"].rolling(window=10, min_periods=1).apply(
                    lambda x: (x.iloc[0] - x.iloc[-1]) / len(x) if len(x) > 1 else 0
                )
                
                # 为其他数值特征计算相对值（相对于初始值）
                numeric_columns = cell_data.select_dtypes(include=['float64', 'int64']).columns
                for col in numeric_columns:
                    if col not in ["cell_id", "cycle", "capacity", "relative_capacity", "rolling_decay_rate"]:
                        # 计算初始值
                        initial_value = cell_data.loc[0, col]
                        if initial_value != 0:
                            # 计算相对值
                            cell_data[f"relative_{col}"] = cell_data[col] / initial_value
                        # 计算滚动平均值
                        cell_data[f"rolling_avg_{col}"] = cell_data[col].rolling(window=10, min_periods=1).mean()
                
                processed_cells.append(cell_data)
            
            # 合并处理后的数据
            processed_df = pd.concat(processed_cells, ignore_index=True)
            
            # 更新特征列列表，包含所有数值特征
            numeric_columns = processed_df.select_dtypes(include=['float64', 'int64']).columns
            self.feature_columns = [col for col in numeric_columns if col not in ["cell_id", "life"]]
            
            self.logger.info(f"特征提取完成，共提取 {len(self.feature_columns)} 个特征")
            return processed_df
            
        except Exception as e:
            self.logger.error(f"特征提取失败: {str(e)}")
            raise
    
    def calculate_life(self, df):
        """
        计算电池寿命（容量衰减至初始80%时的循环圈数）
        
        Args:
            df: 数据
            
        Returns:
            dict: 每个电芯的寿命
        """
        try:
            self.logger.info("开始计算电池寿命")
            
            life_cycles = {}
            
            for cell_id, cell_data in df.groupby("cell_id"):
                # 按循环圈数排序
                cell_data = cell_data.sort_values("cycle").reset_index(drop=True)
                
                if cell_data.empty:
                    continue
                
                # 获取初始容量
                initial_capacity = self.initial_capacities.get(cell_id, cell_data.iloc[0]["capacity"])
                
                # 计算80%初始容量阈值
                threshold = initial_capacity * DATA_CONFIG["capacity_threshold"]
                
                # 找到首次低于阈值的循环圈数
                below_threshold = cell_data[cell_data["capacity"] <= threshold]
                
                if not below_threshold.empty:
                    # 寿命为首次低于阈值的循环圈数
                    life_cycle = below_threshold.iloc[0]["cycle"]
                else:
                    # 如果所有循环都未低于阈值，取最大循环圈数
                    life_cycle = cell_data["cycle"].max()
                
                life_cycles[cell_id] = life_cycle
            
            self.logger.info("电池寿命计算完成")
            return life_cycles
            
        except Exception as e:
            self.logger.error(f"计算电池寿命失败: {str(e)}")
            raise
    
    def train_model(self, df, model_type="random_forest"):
        """
        训练模型
        
        Args:
            df: 训练数据
            model_type: 模型类型
            
        Returns:
            dict: 模型性能指标
        """
        try:
            self.logger.info(f"开始训练模型: {self.supported_methods.get(model_type, model_type)}")
            
            # 提取特征
            processed_df = self.extract_features(df)
            
            # 计算每个电芯的寿命
            life_cycles = self.calculate_life(df)
            
            # 添加寿命标签
            processed_df["life"] = processed_df["cell_id"].map(life_cycles)
            
            # 准备特征和标签
            X = processed_df[self.feature_columns]
            y = processed_df["life"]
            
            # 划分训练集和验证集
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, 
                test_size=MODEL_CONFIG["test_size"], 
                random_state=MODEL_CONFIG["random_state"]
            )
            
            # 根据模型类型创建模型
            if model_type == "random_forest":
                model = RandomForestRegressor(
                    n_estimators=MODEL_CONFIG["n_estimators"],
                    max_depth=MODEL_CONFIG["max_depth"],
                    random_state=MODEL_CONFIG["random_state"]
                )
            elif model_type == "linear_regression":
                model = LinearRegression()
            elif model_type == "decision_tree":
                model = DecisionTreeRegressor(
                    max_depth=MODEL_CONFIG["max_depth"],
                    random_state=MODEL_CONFIG["random_state"]
                )
            elif model_type == "gradient_boosting":
                model = GradientBoostingRegressor(
                    n_estimators=MODEL_CONFIG["n_estimators"],
                    max_depth=MODEL_CONFIG["max_depth"],
                    random_state=MODEL_CONFIG["random_state"]
                )
            elif model_type == "svr":
                model = SVR(kernel="rbf")
            else:
                self.logger.error(f"不支持的模型类型: {model_type}")
                raise ValueError(f"不支持的模型类型: {model_type}")
            
            # 训练模型
            model.fit(X_train, y_train)
            
            # 存储模型
            self.models[model_type] = model
            
            # 评估模型
            y_pred = model.predict(X_test)
            mae = mean_absolute_error(y_test, y_pred)
            r2 = r2_score(y_test, y_pred)
            
            # 计算训练集性能
            y_train_pred = model.predict(X_train)
            train_mae = mean_absolute_error(y_train, y_train_pred)
            train_r2 = r2_score(y_train, y_train_pred)
            
            performance = {
                "train_mae": train_mae,
                "train_r2": train_r2,
                "test_mae": mae,
                "test_r2": r2
            }
            
            self.logger.info(f"模型训练完成，性能指标: MAE={mae:.2f}, R²={r2:.2f}")
            return performance
            
        except Exception as e:
            self.logger.error(f"模型训练失败: {str(e)}")
            raise
    
    def predict_life(self, df, model_type="random_forest"):
        """
        预测电池寿命
        
        Args:
            df: 预测数据
            model_type: 模型类型
            
        Returns:
            dict: 预测结果
        """
        try:
            if model_type not in self.models:
                raise ValueError(f"模型 {model_type} 未训练")
            
            self.logger.info(f"开始预测电池寿命，使用模型: {self.supported_methods.get(model_type, model_type)}")
            
            # 提取特征
            processed_df = self.extract_features(df)
            
            # 按电芯分组预测
            predictions = {}
            
            for cell_id, cell_data in processed_df.groupby("cell_id"):
                # 使用最后一圈的数据进行预测
                last_cycle_data = cell_data.iloc[-1]
                
                # 准备特征
                features = last_cycle_data[self.feature_columns].values.reshape(1, -1)
                
                # 获取模型并预测寿命
                model = self.models[model_type]
                predicted_life = model.predict(features)[0]
                
                # 获取初始容量和当前容量
                initial_capacity = self.initial_capacities.get(cell_id, cell_data.loc[0, "capacity"])
                current_capacity = last_cycle_data["capacity"]
                
                predictions[cell_id] = {
                    "predicted_life": int(round(predicted_life)),
                    "current_cycle": int(last_cycle_data["cycle"]),
                    "initial_capacity": initial_capacity,
                    "current_capacity": current_capacity,
                    "capacity_threshold": initial_capacity * DATA_CONFIG["capacity_threshold"]
                }
            
            self.logger.info("电池寿命预测完成")
            return predictions
            
        except Exception as e:
            self.logger.error(f"预测电池寿命失败: {str(e)}")
            raise
    
    def update_model(self, df):
        """
        更新模型
        
        Args:
            df: 新的训练数据
            
        Returns:
            dict: 模型性能指标
        """
        try:
            self.logger.info("开始更新模型")
            
            # 重新训练模型
            performance = self.train_model(df)
            
            self.logger.info("模型更新完成")
            return performance
            
        except Exception as e:
            self.logger.error(f"更新模型失败: {str(e)}")
            raise
    
    def get_model(self):
        """
        获取模型
        
        Returns:
            RandomForestRegressor: 训练好的模型
        """
        return self.model
    
    def get_initial_capacities(self):
        """
        获取初始容量
        
        Returns:
            dict: 每个电芯的初始容量
        """
        return self.initial_capacities
    
    def reset(self):
        """
        重置模型
        """
        self.models = {}
        self.initial_capacities = {}
        self.logger.info("模型已重置")
    
    def get_supported_methods(self):
        """
        获取支持的机器学习方法
        
        Returns:
            dict: 支持的机器学习方法
        """
        return self.supported_methods