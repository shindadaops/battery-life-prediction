import os
import logging
from core.mat_reader import MatReader
from core.data_processor import DataProcessor

class BatteryDataModel:
    """
    电池数据模型类，用于管理电池数据和提供数据访问接口
    """
    
    def __init__(self):
        """
        初始化BatteryDataModel
        """
        self.logger = logging.getLogger(__name__)
        self.mat_reader = MatReader()
        self.data_processor = DataProcessor()
        
        # 数据存储
        self.raw_data = None
        self.parsed_data = None
        self.current_file = None
        
        # 数据状态
        self.is_loaded = False
        self.cycle_count = 0
    
    def load_mat_file(self, filepath):
        """
        加载MAT文件
        
        Args:
            filepath: MAT文件路径
            
        Returns:
            bool: 加载是否成功
        """
        try:
            self.logger.info(f"开始加载文件: {filepath}")
            
            # 检查文件是否存在
            if not os.path.exists(filepath):
                self.logger.error(f"文件不存在: {filepath}")
                return False
            
            # 读取MAT文件
            self.raw_data = self.mat_reader.read_mat_file(filepath)
            
            # 解析电池数据
            self.parsed_data = self.mat_reader.parse_battery_data(self.raw_data)
            
            if not self.parsed_data:
                self.logger.error("数据解析失败")
                return False
            
            # 处理数据
            self.parsed_data = self.data_processor.process_data(self.parsed_data)
            
            # 更新状态
            self.current_file = filepath
            self.is_loaded = True
            self.cycle_count = len(self.parsed_data.get('cycles', []))
            
            self.logger.info(f"文件加载成功，包含 {self.cycle_count} 个循环")
            return True
            
        except Exception as e:
            self.logger.error(f"文件加载失败: {str(e)}")
            self.is_loaded = False
            return False
    
    def get_cycle(self, cycle_num):
        """
        获取指定循环的数据
        
        Args:
            cycle_num: 循环编号（从1开始）
            
        Returns:
            dict: 循环数据
        """
        if not self.is_loaded or not self.parsed_data:
            self.logger.warning("数据未加载")
            return None
        
        cycles = self.parsed_data.get('cycles', [])
        
        if cycle_num < 1 or cycle_num > len(cycles):
            self.logger.warning(f"循环编号超出范围: {cycle_num}")
            return None
        
        return cycles[cycle_num - 1]
    
    def get_all_cycles(self):
        """
        获取所有循环的数据
        
        Returns:
            list: 所有循环数据
        """
        if not self.is_loaded or not self.parsed_data:
            self.logger.warning("数据未加载")
            return []
        
        return self.parsed_data.get('cycles', [])
    
    def get_cycle_numbers(self):
        """
        获取所有循环编号
        
        Returns:
            list: 循环编号列表
        """
        if not self.is_loaded:
            return []
        
        return list(range(1, self.cycle_count + 1))
    
    def get_data_structure(self):
        """
        获取数据结构，用于树状浏览器
        
        Returns:
            dict: 数据结构
        """
        if not self.is_loaded or not self.parsed_data:
            return {}
        
        structure = {
            'file': os.path.basename(self.current_file),
            'cycles': []
        }
        
        cycles = self.parsed_data.get('cycles', [])
        for i, cycle in enumerate(cycles, 1):
            cycle_info = {
                'number': i,
                'fields': []
            }
            
            # 检查循环包含的字段
            if cycle.get('voltage') is not None:
                cycle_info['fields'].append('voltage')
            if cycle.get('current') is not None:
                cycle_info['fields'].append('current')
            if cycle.get('temperature') is not None:
                cycle_info['fields'].append('temperature')
            if cycle.get('time') is not None:
                cycle_info['fields'].append('time')
            if cycle.get('capacity') is not None:
                cycle_info['fields'].append('capacity')
            if cycle.get('resistance') is not None:
                cycle_info['fields'].append('resistance')
            
            structure['cycles'].append(cycle_info)
        
        return structure
    
    def get_field_data(self, cycle_num, field_name):
        """
        获取指定循环的指定字段数据
        
        Args:
            cycle_num: 循环编号
            field_name: 字段名
            
        Returns:
            numpy.ndarray: 字段数据
        """
        cycle = self.get_cycle(cycle_num)
        if not cycle:
            return None
        
        return cycle.get(field_name)
    
    def clear_data(self):
        """
        清除数据
        """
        self.raw_data = None
        self.parsed_data = None
        self.current_file = None
        self.is_loaded = False
        self.cycle_count = 0
        self.logger.info("数据已清除")
    
    def is_data_loaded(self):
        """
        检查数据是否已加载
        
        Returns:
            bool: 数据是否已加载
        """
        return self.is_loaded
    
    def get_current_file(self):
        """
        获取当前加载的文件路径
        
        Returns:
            str: 文件路径
        """
        return self.current_file
    
    def get_cycle_count(self):
        """
        获取循环数量
        
        Returns:
            int: 循环数量
        """
        return self.cycle_count