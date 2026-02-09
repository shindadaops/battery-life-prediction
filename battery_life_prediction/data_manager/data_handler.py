import pandas as pd
import numpy as np
import logging
from utils.constants import DATA_CONFIG, ERROR_MESSAGES

class DataHandler:
    """
    数据处理器，用于处理数据上传、校验和存储
    """
    
    def __init__(self):
        """
        初始化数据处理器
        """
        self.logger = logging.getLogger(__name__)
        self.training_data = None
        self.prediction_data = None
        self.optimization_data = None
        self.training_files = []  # 存储训练数据文件路径
        self.prediction_file = None  # 存储预测数据文件路径
    
    def load_file(self, filepath):
        """
        加载文件
        
        Args:
            filepath: 文件路径
            
        Returns:
            pd.DataFrame: 加载的数据
            str: 错误信息，如果有
        """
        try:
            self.logger.info(f"开始加载文件: {filepath}")
            
            # 根据文件扩展名选择读取方式
            if filepath.endswith('.csv'):
                df = pd.read_csv(filepath)
            elif filepath.endswith(('.xlsx', '.xls')):
                df = pd.read_excel(filepath)
            else:
                return None, "不支持的文件格式"
            
            self.logger.info(f"文件加载成功，形状: {df.shape}")
            return df, None
            
        except Exception as e:
            self.logger.error(f"文件加载失败: {str(e)}")
            return None, str(e)
    
    def validate_data(self, df, data_type="training"):
        """
        验证数据
        
        Args:
            df: 数据
            data_type: 数据类型，"training"或"prediction"
            
        Returns:
            bool: 是否有效
            str: 错误信息，如果有
        """
        try:
            # 校验字段完整性 - 只检查必要字段
            missing_columns = [col for col in DATA_CONFIG["required_columns"] if col not in df.columns]
            if missing_columns:
                return False, f"缺少必要字段: {', '.join(missing_columns)}"
            
            # 校验缺失值 - 只检查必要字段的缺失值
            required_columns_missing = {col: df[col].isnull().sum() for col in DATA_CONFIG["required_columns"] if df[col].isnull().sum() > 0}
            if required_columns_missing:
                missing_fields = [k for k, v in required_columns_missing.items() if v > 0]
                return False, f"必要字段中存在缺失值: {', '.join(missing_fields)}"
            
            # 校验数据类型
            if not pd.api.types.is_integer_dtype(df["cell_id"]):
                df["cell_id"] = df["cell_id"].astype(int)
            
            if not pd.api.types.is_integer_dtype(df["cycle"]):
                df["cycle"] = df["cycle"].astype(int)
            
            if not pd.api.types.is_float_dtype(df["capacity"]):
                df["capacity"] = df["capacity"].astype(float)
            
            # 对于其他数值字段，尝试转换为float类型
            numeric_columns = df.select_dtypes(include=['object']).columns
            for col in numeric_columns:
                if col not in DATA_CONFIG["required_columns"]:
                    try:
                        df[col] = pd.to_numeric(df[col])
                    except:
                        pass  # 非数值字段保留原样
            
            # 根据数据类型进行特定校验
            if data_type == "training":
                # 校验电芯数量
                cell_count = df["cell_id"].nunique()
                if cell_count < DATA_CONFIG["min_training_cells"]:
                    return False, f"训练数据电芯数量不足，建议使用至少{DATA_CONFIG['min_training_cells']}个电芯的数据"
                
            elif data_type == "prediction":
                # 校验循环圈数，仅保留前50圈
                df = df[df["cycle"] <= DATA_CONFIG["max_prediction_cycles"]]
                if df.empty:
                    return False, "预测数据中没有符合要求的循环圈数（前50圈）"
            
            self.logger.info(f"数据验证完成，包含 {len(df.columns)} 个字段")
            return True, None
            
        except Exception as e:
            self.logger.error(f"数据验证失败: {str(e)}")
            return False, str(e)
    
    def add_training_file(self, filepath):
        """
        添加训练文件
        
        Args:
            filepath: 文件路径
            
        Returns:
            bool: 是否成功
            str: 错误信息，如果有
        """
        try:
            # 加载文件
            df, error = self.load_file(filepath)
            if error:
                return False, error
            
            # 验证数据
            is_valid, error = self.validate_data(df, "training")
            if not is_valid:
                return False, error
            
            # 添加文件路径到列表
            if filepath not in self.training_files:
                self.training_files.append(filepath)
            
            # 合并数据
            if self.training_data is None:
                self.training_data = df
            else:
                # 合并数据
                combined_data = pd.concat([self.training_data, df], ignore_index=True)
                # 去重
                combined_data = combined_data.drop_duplicates(subset=["cell_id", "cycle"])
                self.training_data = combined_data
            
            self.logger.info(f"训练文件添加完成: {filepath}")
            self.logger.info(f"当前训练数据包含{self.training_data['cell_id'].nunique()}个电芯，{len(self.training_data)}条记录")
            return True, None
            
        except Exception as e:
            self.logger.error(f"添加训练文件失败: {str(e)}")
            return False, str(e)
    
    def remove_training_file(self, filepath):
        """
        移除训练文件
        
        Args:
            filepath: 文件路径
            
        Returns:
            bool: 是否成功
            str: 错误信息，如果有
        """
        try:
            if filepath in self.training_files:
                # 移除文件路径
                self.training_files.remove(filepath)
                
                # 重新加载所有训练文件
                self.training_data = None
                for file in self.training_files:
                    df, error = self.load_file(file)
                    if not error:
                        if self.training_data is None:
                            self.training_data = df
                        else:
                            combined_data = pd.concat([self.training_data, df], ignore_index=True)
                            combined_data = combined_data.drop_duplicates(subset=["cell_id", "cycle"])
                            self.training_data = combined_data
                
                self.logger.info(f"训练文件移除完成: {filepath}")
                if self.training_data is not None:
                    self.logger.info(f"当前训练数据包含{self.training_data['cell_id'].nunique()}个电芯，{len(self.training_data)}条记录")
                return True, None
            else:
                return False, "文件不在训练文件列表中"
                
        except Exception as e:
            self.logger.error(f"移除训练文件失败: {str(e)}")
            return False, str(e)
    
    def process_training_data(self, filepath):
        """
        处理训练数据
        
        Args:
            filepath: 文件路径
            
        Returns:
            bool: 是否成功
            str: 错误信息，如果有
        """
        try:
            # 加载文件
            df, error = self.load_file(filepath)
            if error:
                return False, error
            
            # 验证数据
            is_valid, error = self.validate_data(df, "training")
            if not is_valid:
                return False, error
            
            # 存储数据
            self.training_data = df
            # 清空训练文件列表并添加当前文件
            self.training_files = [filepath]
            self.logger.info(f"训练数据处理完成，包含{df['cell_id'].nunique()}个电芯，{len(df)}条记录")
            return True, None
            
        except Exception as e:
            self.logger.error(f"处理训练数据失败: {str(e)}")
            return False, str(e)
    
    def process_prediction_data(self, filepath):
        """
        处理预测数据
        
        Args:
            filepath: 文件路径
            
        Returns:
            bool: 是否成功
            str: 错误信息，如果有
        """
        try:
            # 加载文件
            df, error = self.load_file(filepath)
            if error:
                return False, error
            
            # 验证数据
            is_valid, error = self.validate_data(df, "prediction")
            if not is_valid:
                return False, error
            
            # 仅保留前50圈
            df = df[df["cycle"] <= DATA_CONFIG["max_prediction_cycles"]]
            
            # 存储数据
            self.prediction_data = df
            self.prediction_file = filepath
            self.logger.info(f"预测数据处理完成，包含{df['cell_id'].nunique()}个电芯，{len(df)}条记录")
            return True, None
            
        except Exception as e:
            self.logger.error(f"处理预测数据失败: {str(e)}")
            return False, str(e)
    
    def process_optimization_data(self, filepath):
        """
        处理优化数据
        
        Args:
            filepath: 文件路径
            
        Returns:
            bool: 是否成功
            str: 错误信息，如果有
        """
        try:
            # 加载文件
            df, error = self.load_file(filepath)
            if error:
                return False, error
            
            # 验证数据
            is_valid, error = self.validate_data(df, "training")
            if not is_valid:
                return False, error
            
            # 存储数据
            self.optimization_data = df
            self.logger.info(f"优化数据处理完成，包含{df['cell_id'].nunique()}个电芯，{len(df)}条记录")
            return True, None
            
        except Exception as e:
            self.logger.error(f"处理优化数据失败: {str(e)}")
            return False, str(e)
    
    def update_training_data(self):
        """
        更新训练数据，将优化数据合并到训练数据中
        
        Returns:
            bool: 是否成功
            str: 错误信息，如果有
        """
        try:
            if self.training_data is None:
                return False, "训练数据未加载"
            
            if self.optimization_data is None:
                return False, "优化数据未加载"
            
            # 合并数据
            combined_data = pd.concat([self.training_data, self.optimization_data], ignore_index=True)
            
            # 去重
            combined_data = combined_data.drop_duplicates(subset=["cell_id", "cycle"])
            
            # 存储更新后的数据
            self.training_data = combined_data
            self.logger.info(f"训练数据更新完成，现在包含{combined_data['cell_id'].nunique()}个电芯，{len(combined_data)}条记录")
            return True, None
            
        except Exception as e:
            self.logger.error(f"更新训练数据失败: {str(e)}")
            return False, str(e)
    
    def get_training_data(self):
        """
        获取训练数据
        
        Returns:
            pd.DataFrame: 训练数据
        """
        return self.training_data
    
    def get_prediction_data(self):
        """
        获取预测数据
        
        Returns:
            pd.DataFrame: 预测数据
        """
        return self.prediction_data
    
    def get_optimization_data(self):
        """
        获取优化数据
        
        Returns:
            pd.DataFrame: 优化数据
        """
        return self.optimization_data
    
    def get_training_files(self):
        """
        获取训练文件列表
        
        Returns:
            list: 训练文件路径列表
        """
        return self.training_files
    
    def clear_data(self):
        """
        清除数据
        """
        self.training_data = None
        self.prediction_data = None
        self.optimization_data = None
        self.training_files = []
        self.logger.info("数据已清除")
    
    def convert_prediction_to_training(self):
        """
        将预测数据转换为训练数据
        
        Returns:
            bool: 是否成功
            str: 错误信息，如果有
        """
        try:
            if self.prediction_data is None:
                return False, "没有预测数据"
            
            # 验证预测数据
            if "cell_id" not in self.prediction_data.columns:
                return False, "预测数据中缺少cell_id字段"
            if "cycle" not in self.prediction_data.columns:
                return False, "预测数据中缺少cycle字段"
            if "capacity" not in self.prediction_data.columns:
                return False, "预测数据中缺少capacity字段"
            
            # 合并预测数据到训练数据
            if self.training_data is None:
                self.training_data = self.prediction_data
            else:
                # 合并数据
                combined_data = pd.concat([self.training_data, self.prediction_data], ignore_index=True)
                # 去重
                combined_data = combined_data.drop_duplicates(subset=["cell_id", "cycle"])
                self.training_data = combined_data
            
            # 将预测文件添加到训练文件列表
            if self.prediction_file and self.prediction_file not in self.training_files:
                self.training_files.append(self.prediction_file)
            
            self.logger.info(f"预测数据已转换为训练数据，当前训练数据包含{self.training_data['cell_id'].nunique()}个电芯，{len(self.training_data)}条记录")
            return True, None
            
        except Exception as e:
            self.logger.error(f"转换预测数据失败: {str(e)}")
            return False, str(e)