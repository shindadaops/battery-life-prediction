import numpy as np
import logging

class DataProcessor:
    """
    数据处理器，用于预处理电池数据
    """
    
    def __init__(self):
        """
        初始化DataProcessor
        """
        self.logger = logging.getLogger(__name__)
    
    def process_data(self, data):
        """
        处理电池数据
        
        Args:
            data: 解析后的电池数据
            
        Returns:
            dict: 处理后的数据
        """
        try:
            self.logger.info("开始处理电池数据")
            
            if not data:
                self.logger.warning("输入数据为空")
                return data
            
            # 处理每个循环的数据
            cycles = data.get('cycles', [])
            processed_cycles = []
            
            for i, cycle in enumerate(cycles, 1):
                self.logger.info(f"处理循环 {i}")
                processed_cycle = self._process_single_cycle(cycle)
                if processed_cycle:
                    processed_cycles.append(processed_cycle)
            
            data['cycles'] = processed_cycles
            self.logger.info("数据处理完成")
            return data
            
        except Exception as e:
            self.logger.error(f"数据处理失败: {str(e)}")
            return data
    
    def _process_single_cycle(self, cycle):
        """
        处理单个循环的数据
        
        Args:
            cycle: 单个循环的数据
            
        Returns:
            dict: 处理后的循环数据
        """
        try:
            # 复制循环数据
            processed_cycle = cycle.copy()
            
            # 处理缺失值
            processed_cycle = self._handle_missing_values(processed_cycle)
            
            # 单位统一
            processed_cycle = self._unify_units(processed_cycle)
            
            # 时间序列对齐
            processed_cycle = self._align_time_series(processed_cycle)
            
            # 计算额外数据
            processed_cycle = self._calculate_additional_data(processed_cycle)
            
            return processed_cycle
            
        except Exception as e:
            self.logger.warning(f"处理循环失败: {str(e)}")
            return cycle
    
    def _handle_missing_values(self, cycle):
        """
        处理缺失值
        
        Args:
            cycle: 循环数据
            
        Returns:
            dict: 处理后的循环数据
        """
        try:
            # 检查并处理每个字段的缺失值
            for field in ['voltage', 'current', 'temperature', 'time', 'capacity', 'resistance']:
                if field in cycle and cycle[field] is not None:
                    # 替换NaN值
                    data = cycle[field]
                    if np.issubdtype(data.dtype, np.floating):
                        # 将NaN值替换为前一个有效值
                        mask = np.isnan(data)
                        if np.any(mask):
                            self.logger.info(f"字段 {field} 包含 {np.sum(mask)} 个NaN值，正在处理")
                            # 向前填充
                            data = self._forward_fill(data)
                            cycle[field] = data
            
            return cycle
            
        except Exception as e:
            self.logger.warning(f"处理缺失值失败: {str(e)}")
            return cycle
    
    def _forward_fill(self, data):
        """
        向前填充缺失值
        
        Args:
            data: 包含NaN值的数据
            
        Returns:
            numpy.ndarray: 填充后的数据
        """
        data = data.copy()
        for i in range(1, len(data)):
            if np.isnan(data[i]) and not np.isnan(data[i-1]):
                data[i] = data[i-1]
        return data
    
    def _unify_units(self, cycle):
        """
        单位统一
        
        Args:
            cycle: 循环数据
            
        Returns:
            dict: 处理后的循环数据
        """
        try:
            # 电压: 确保单位为V
            if 'voltage' in cycle and cycle['voltage'] is not None:
                voltage = cycle['voltage']
                # 检查电压范围，进行单位转换
                if np.max(np.abs(voltage)) > 100:
                    # 可能是mV，转换为V
                    cycle['voltage'] = voltage / 1000.0
                    self.logger.info("电压单位从mV转换为V")
            
            # 电流: 确保单位为A
            if 'current' in cycle and cycle['current'] is not None:
                current = cycle['current']
                # 检查电流范围，进行单位转换
                if np.max(np.abs(current)) > 100:
                    # 可能是mA，转换为A
                    cycle['current'] = current / 1000.0
                    self.logger.info("电流单位从mA转换为A")
            
            # 温度: 确保单位为°C
            if 'temperature' in cycle and cycle['temperature'] is not None:
                temperature = cycle['temperature']
                # 检查温度范围，进行单位转换
                if np.max(temperature) > 300:
                    # 可能是K，转换为°C
                    cycle['temperature'] = temperature - 273.15
                    self.logger.info("温度单位从K转换为°C")
            
            # 时间: 确保单位为s
            if 'time' in cycle and cycle['time'] is not None:
                time = cycle['time']
                # 检查时间范围，进行单位转换
                if np.max(time) < 100 and len(time) > 10:
                    # 可能是ms，转换为s
                    cycle['time'] = time / 1000.0
                    self.logger.info("时间单位从ms转换为s")
            
            return cycle
            
        except Exception as e:
            self.logger.warning(f"单位统一失败: {str(e)}")
            return cycle
    
    def _align_time_series(self, cycle):
        """
        时间序列对齐
        
        Args:
            cycle: 循环数据
            
        Returns:
            dict: 处理后的循环数据
        """
        try:
            # 检查是否有时间数据
            if 'time' not in cycle or cycle['time'] is None:
                # 如果没有时间数据，生成默认时间序列
                max_length = 0
                for field in ['voltage', 'current', 'temperature', 'capacity', 'resistance']:
                    if field in cycle and cycle[field] is not None:
                        max_length = max(max_length, len(cycle[field]))
                
                if max_length > 0:
                    cycle['time'] = np.linspace(0, max_length - 1, max_length)
                    self.logger.info("生成默认时间序列")
            
            # 对齐其他数据到时间序列长度
            time_length = len(cycle.get('time', []))
            if time_length > 0:
                for field in ['voltage', 'current', 'temperature', 'capacity', 'resistance']:
                    if field in cycle and cycle[field] is not None:
                        field_length = len(cycle[field])
                        if field_length != time_length:
                            # 调整长度
                            if field_length > time_length:
                                # 截断
                                cycle[field] = cycle[field][:time_length]
                            else:
                                # 填充
                                cycle[field] = np.pad(cycle[field], (0, time_length - field_length), 'edge')
                            self.logger.info(f"调整字段 {field} 长度为 {time_length}")
            
            return cycle
            
        except Exception as e:
            self.logger.warning(f"时间序列对齐失败: {str(e)}")
            return cycle
    
    def _calculate_additional_data(self, cycle):
        """
        计算额外数据
        
        Args:
            cycle: 循环数据
            
        Returns:
            dict: 处理后的循环数据
        """
        try:
            # 计算容量（如果不存在）
            if 'capacity' not in cycle or cycle['capacity'] is None:
                if 'current' in cycle and 'time' in cycle and cycle['current'] is not None and cycle['time'] is not None:
                    current = cycle['current']
                    time = cycle['time']
                    # 计算容量（电流积分）
                    capacity = np.cumsum(np.abs(current) * np.diff(np.concatenate([[0], time])))
                    cycle['capacity'] = capacity
                    self.logger.info("计算容量数据")
            
            # 计算能量（如果不存在）
            if 'energy' not in cycle:
                if 'voltage' in cycle and 'current' in cycle and 'time' in cycle:
                    voltage = cycle['voltage']
                    current = cycle['current']
                    time = cycle['time']
                    if voltage is not None and current is not None and time is not None:
                        # 计算能量（功率积分）
                        power = voltage * current
                        energy = np.cumsum(np.abs(power) * np.diff(np.concatenate([[0], time])))
                        cycle['energy'] = energy
                        self.logger.info("计算能量数据")
            
            # 计算库仑效率（如果可能）
            if 'coulombic_efficiency' not in cycle:
                if 'capacity' in cycle and cycle['capacity'] is not None:
                    capacity = cycle['capacity']
                    if len(capacity) > 0:
                        # 简单计算库仑效率
                        max_capacity = np.max(capacity)
                        if max_capacity > 0:
                            cycle['coulombic_efficiency'] = capacity / max_capacity
                            self.logger.info("计算库仑效率数据")
            
            return cycle
            
        except Exception as e:
            self.logger.warning(f"计算额外数据失败: {str(e)}")
            return cycle