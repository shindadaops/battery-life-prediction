import scipy.io
import numpy as np
import logging

class MatReader:
    """
    MAT文件读取器，用于读取和解析电池测试数据文件
    """
    
    def __init__(self):
        """
        初始化MatReader
        """
        self.logger = logging.getLogger(__name__)
    
    def read_mat_file(self, filepath):
        """
        读取MAT文件
        
        Args:
            filepath: MAT文件路径
            
        Returns:
            dict: 读取的数据
            
        Raises:
            Exception: 文件读取失败
        """
        try:
            self.logger.info(f"开始读取文件: {filepath}")
            data = scipy.io.loadmat(filepath)
            self.logger.info(f"文件读取成功，包含 {len(data)} 个键")
            return data
        except Exception as e:
            self.logger.error(f"文件读取失败: {str(e)}")
            raise
    
    def parse_battery_data(self, mat_data):
        """
        解析电池数据结构
        
        Args:
            mat_data: 从MAT文件读取的数据
            
        Returns:
            dict: 解析后的电池数据，包含cycles列表
        """
        try:
            self.logger.info("开始解析电池数据结构")
            
            # 找出实际的数据键（排除__header__, __version__, __globals__）
            data_keys = [key for key in mat_data.keys() if not key.startswith('__')]
            
            if not data_keys:
                self.logger.error("未找到数据键")
                return None
            
            self.logger.info(f"找到数据键: {data_keys}")
            
            # 处理第一个数据键
            main_key = data_keys[0]
            main_data = mat_data[main_key]
            
            self.logger.info(f"处理数据: {main_key}, 形状: {main_data.shape}")
            
            # 检查是否包含cycle字段
            if hasattr(main_data.dtype, 'names') and 'cycle' in main_data.dtype.names:
                self.logger.info("检测到包含cycle字段的数据结构")
                return self._parse_cycle_based_data(main_data)
            else:
                self.logger.info("尝试处理常规数据结构")
                return self._parse_regular_data(main_data)
                
        except Exception as e:
            self.logger.error(f"数据解析失败: {str(e)}")
            raise
    
    def _parse_cycle_based_data(self, data):
        """
        解析基于cycle的数据结构
        
        Args:
            data: 包含cycle字段的数据
            
        Returns:
            dict: 解析后的数据
        """
        parsed_data = {
            'cycles': [],
            'metadata': {}
        }
        
        # 提取cycle数据
        cycle_data = data['cycle']
        self.logger.info(f"cycle数据形状: {cycle_data.shape}")
        
        # 遍历所有循环
        num_cycles = cycle_data.shape[0]
        self.logger.info(f"找到 {num_cycles} 个循环")
        
        for i in range(num_cycles):
            try:
                cycle_item = cycle_data[i, 0]
                cycle_info = self._parse_single_cycle(cycle_item, i+1)
                
                if cycle_info:
                    parsed_data['cycles'].append(cycle_info)
                    self.logger.info(f"成功解析循环 {i+1}")
                
            except Exception as e:
                self.logger.error(f"解析循环 {i+1} 失败: {str(e)}")
                continue
        
        return parsed_data
    
    def _parse_single_cycle(self, cycle_item, cycle_number):
        """
        解析单个循环数据
        
        Args:
            cycle_item: 单个循环的数据
            cycle_number: 循环编号
            
        Returns:
            dict: 解析后的循环数据
        """
        cycle_info = {
            'cycle_number': cycle_number,
            'voltage': None,
            'current': None,
            'temperature': None,
            'time': None,
            'capacity': None,
            'resistance': None
        }
        
        # 检查cycle_item是否有字段
        if not hasattr(cycle_item.dtype, 'names'):
            self.logger.warning(f"循环 {cycle_number} 没有字段名")
            return None
        
        # 遍历所有字段
        for field_name in cycle_item.dtype.names:
            try:
                field_data = cycle_item[field_name]
                
                # 处理嵌套数据
                if field_data.ndim > 1:
                    nested_data = field_data[0, 0]
                    
                    # 检查nested_data是否有字段
                    if hasattr(nested_data.dtype, 'names'):
                        # 处理嵌套结构体
                        for nested_field in nested_data.dtype.names:
                            try:
                                nested_field_data = nested_data[nested_field]
                                self._extract_field_data(cycle_info, nested_field, nested_field_data)
                            except Exception as e:
                                self.logger.warning(f"处理嵌套字段 {nested_field} 失败: {str(e)}")
                    else:
                        # 直接处理数据
                        self._extract_field_data(cycle_info, field_name, nested_data)
                else:
                    # 直接处理字段数据
                    self._extract_field_data(cycle_info, field_name, field_data)
                    
            except Exception as e:
                self.logger.warning(f"处理字段 {field_name} 失败: {str(e)}")
                continue
        
        return cycle_info
    
    def _extract_field_data(self, cycle_info, field_name, field_data):
        """
        提取字段数据
        
        Args:
            cycle_info: 循环信息字典
            field_name: 字段名
            field_data: 字段数据
        """
        # 标准化字段名
        normalized_field = field_name.lower()
        
        # 提取电压数据
        if 'voltage' in normalized_field:
            cycle_info['voltage'] = self._flatten_array(field_data)
        # 提取电流数据
        elif 'current' in normalized_field:
            cycle_info['current'] = self._flatten_array(field_data)
        # 提取温度数据
        elif 'temperature' in normalized_field:
            cycle_info['temperature'] = self._flatten_array(field_data)
        # 提取时间数据
        elif 'time' in normalized_field:
            cycle_info['time'] = self._flatten_array(field_data)
        # 提取容量数据
        elif 'capacity' in normalized_field:
            cycle_info['capacity'] = self._flatten_array(field_data)
        # 提取内阻数据
        elif 'resistance' in normalized_field or 'impedance' in normalized_field:
            cycle_info['resistance'] = self._flatten_array(field_data)
    
    def _parse_regular_data(self, data):
        """
        解析常规数据结构
        
        Args:
            data: 常规数据
            
        Returns:
            dict: 解析后的数据
        """
        parsed_data = {
            'cycles': [],
            'metadata': {}
        }
        
        # 尝试直接提取数据
        cycle_info = {
            'cycle_number': 1,
            'voltage': None,
            'current': None,
            'temperature': None,
            'time': None,
            'capacity': None,
            'resistance': None
        }
        
        # 检查是否有字段名
        if hasattr(data.dtype, 'names'):
            for field_name in data.dtype.names:
                try:
                    field_data = data[field_name]
                    self._extract_field_data(cycle_info, field_name, field_data)
                except Exception as e:
                    self.logger.warning(f"处理字段 {field_name} 失败: {str(e)}")
        else:
            # 尝试作为普通数组处理
            if data.ndim == 2:
                cycle_info['voltage'] = self._flatten_array(data[:, 0])
                if data.shape[1] > 1:
                    cycle_info['current'] = self._flatten_array(data[:, 1])
                if data.shape[1] > 2:
                    cycle_info['temperature'] = self._flatten_array(data[:, 2])
        
        parsed_data['cycles'].append(cycle_info)
        return parsed_data
    
    def _flatten_array(self, array):
        """
        展平数组
        
        Args:
            array: 输入数组
            
        Returns:
            numpy.ndarray: 展平后的数组
        """
        try:
            # 展平为1D数组
            flattened = array.flatten()
            # 移除NaN值
            flattened = flattened[~np.isnan(flattened)]
            return flattened
        except Exception as e:
            self.logger.warning(f"数组展平失败: {str(e)}")
            return None