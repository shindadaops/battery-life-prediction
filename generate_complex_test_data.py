import pandas as pd
import numpy as np
import os

# 设置随机种子，确保结果可重现
np.random.seed(42)

# 生成复杂的电池测试数据
def generate_complex_battery_data(num_cells=10, max_cycles=300):
    """
    生成包含多个特征的电池测试数据
    
    Args:
        num_cells: 电芯数量
        max_cycles: 每个电芯的最大循环圈数
        
    Returns:
        pd.DataFrame: 生成的电池测试数据
    """
    data = []
    
    for cell_id in range(1, num_cells + 1):
        # 为每个电芯生成基础参数
        initial_capacity = np.random.uniform(2.8, 3.2)  # 初始容量
        initial_energy = initial_capacity * np.random.uniform(3.7, 3.8)  # 初始能量
        initial_coulombic_efficiency = np.random.uniform(0.98, 0.995)  # 初始库伦效率
        initial_pressure = np.random.uniform(1.0, 1.2)  # 初始压强
        initial_max_temp = np.random.uniform(25, 30)  # 初始最高温度
        initial_min_temp = np.random.uniform(20, 25)  # 初始最低温度
        
        # 容量衰减参数
        capacity_decay_rate = np.random.uniform(0.0005, 0.001)  # 容量衰减率
        
        for cycle in range(1, max_cycles + 1):
            # 计算容量衰减
            capacity = initial_capacity * (1 - capacity_decay_rate * cycle)
            
            # 确保容量不会衰减到0以下
            capacity = max(0.8 * initial_capacity, capacity)
            
            # 计算其他参数
            energy = capacity * np.random.uniform(3.6, 3.8)  # 能量
            coulombic_efficiency = initial_coulombic_efficiency * (1 - 0.0001 * cycle)  # 库伦效率
            pressure = initial_pressure * (1 + 0.0002 * cycle)  # 压强
            max_temp = initial_max_temp + 0.01 * cycle  # 最高温度
            min_temp = initial_min_temp + 0.005 * cycle  # 最低温度
            
            # 添加更多特征
            internal_resistance = 0.01 + 0.00005 * cycle  # 内阻
            charge_time = 1.0 + 0.001 * cycle  # 充电时间
            discharge_time = 0.9 + 0.0015 * cycle  # 放电时间
            charge_current = 1.0 - 0.0001 * cycle  # 充电电流
            discharge_current = 1.0 - 0.0001 * cycle  # 放电电流
            
            # 添加一些噪声
            capacity += np.random.normal(0, 0.01)
            energy += np.random.normal(0, 0.05)
            coulombic_efficiency += np.random.normal(0, 0.001)
            pressure += np.random.normal(0, 0.01)
            max_temp += np.random.normal(0, 0.2)
            min_temp += np.random.normal(0, 0.2)
            internal_resistance += np.random.normal(0, 0.0001)
            charge_time += np.random.normal(0, 0.01)
            discharge_time += np.random.normal(0, 0.01)
            charge_current += np.random.normal(0, 0.01)
            discharge_current += np.random.normal(0, 0.01)
            
            # 确保参数在合理范围内
            coulombic_efficiency = max(0.9, min(1.0, coulombic_efficiency))
            max_temp = max(20, max_temp)
            min_temp = max(15, min(max_temp - 2, min_temp))
            
            # 添加到数据列表
            data.append({
                "cell_id": cell_id,
                "cycle": cycle,
                "capacity": round(capacity, 4),
                "energy": round(energy, 4),
                "coulombic_efficiency": round(coulombic_efficiency, 4),
                "pressure": round(pressure, 4),
                "max_temp": round(max_temp, 2),
                "min_temp": round(min_temp, 2),
                "internal_resistance": round(internal_resistance, 4),
                "charge_time": round(charge_time, 4),
                "discharge_time": round(discharge_time, 4),
                "charge_current": round(charge_current, 4),
                "discharge_current": round(discharge_current, 4),
                # 添加更多特征
                "average_voltage": round(np.random.uniform(3.6, 3.8), 4),
                "peak_voltage": round(np.random.uniform(4.1, 4.2), 4),
                "low_voltage": round(np.random.uniform(3.0, 3.2), 4),
                "charge_energy": round(energy * 1.05, 4),
                "discharge_energy": round(energy * 0.95, 4),
                "thermal_resistance": round(np.random.uniform(0.5, 0.8), 4),
                "entropy_change": round(np.random.uniform(-0.1, 0.1), 4),
                "ac_impedance": round(np.random.uniform(0.01, 0.03), 4),
                "dc_impedance": round(np.random.uniform(0.02, 0.04), 4),
                "state_of_health": round(100 * (capacity / initial_capacity), 2),
                "state_of_charge": round(np.random.uniform(95, 100), 2),
                "depth_of_discharge": round(np.random.uniform(80, 90), 2),
                "charging_efficiency": round(np.random.uniform(0.9, 0.95), 4),
                "discharging_efficiency": round(np.random.uniform(0.85, 0.9), 4),
                "self_discharge_rate": round(np.random.uniform(0.001, 0.005), 4),
                "cycle_efficiency": round(np.random.uniform(0.8, 0.9), 4)
            })
    
    # 创建DataFrame
    df = pd.DataFrame(data)
    return df

# 生成预测数据（前50圈）
def generate_prediction_data(cell_id=11, max_cycles=50):
    """
    生成预测数据（前50圈）
    
    Args:
        cell_id: 电芯ID
        max_cycles: 最大循环圈数
        
    Returns:
        pd.DataFrame: 生成的预测数据
    """
    data = []
    
    # 为预测电芯生成基础参数
    initial_capacity = np.random.uniform(2.9, 3.1)  # 初始容量
    initial_energy = initial_capacity * np.random.uniform(3.7, 3.8)  # 初始能量
    initial_coulombic_efficiency = np.random.uniform(0.985, 0.995)  # 初始库伦效率
    initial_pressure = np.random.uniform(1.05, 1.15)  # 初始压强
    initial_max_temp = np.random.uniform(26, 29)  # 初始最高温度
    initial_min_temp = np.random.uniform(21, 24)  # 初始最低温度
    
    # 容量衰减参数
    capacity_decay_rate = np.random.uniform(0.0006, 0.0009)  # 容量衰减率
    
    for cycle in range(1, max_cycles + 1):
        # 计算容量衰减
        capacity = initial_capacity * (1 - capacity_decay_rate * cycle)
        
        # 计算其他参数
        energy = capacity * np.random.uniform(3.6, 3.8)  # 能量
        coulombic_efficiency = initial_coulombic_efficiency * (1 - 0.0001 * cycle)  # 库伦效率
        pressure = initial_pressure * (1 + 0.0002 * cycle)  # 压强
        max_temp = initial_max_temp + 0.01 * cycle  # 最高温度
        min_temp = initial_min_temp + 0.005 * cycle  # 最低温度
        
        # 添加更多特征
        internal_resistance = 0.01 + 0.00005 * cycle  # 内阻
        charge_time = 1.0 + 0.001 * cycle  # 充电时间
        discharge_time = 0.9 + 0.0015 * cycle  # 放电时间
        charge_current = 1.0 - 0.0001 * cycle  # 充电电流
        discharge_current = 1.0 - 0.0001 * cycle  # 放电电流
        
        # 添加一些噪声
        capacity += np.random.normal(0, 0.01)
        energy += np.random.normal(0, 0.05)
        coulombic_efficiency += np.random.normal(0, 0.001)
        pressure += np.random.normal(0, 0.01)
        max_temp += np.random.normal(0, 0.2)
        min_temp += np.random.normal(0, 0.2)
        internal_resistance += np.random.normal(0, 0.0001)
        charge_time += np.random.normal(0, 0.01)
        discharge_time += np.random.normal(0, 0.01)
        charge_current += np.random.normal(0, 0.01)
        discharge_current += np.random.normal(0, 0.01)
        
        # 确保参数在合理范围内
        coulombic_efficiency = max(0.9, min(1.0, coulombic_efficiency))
        max_temp = max(20, max_temp)
        min_temp = max(15, min(max_temp - 2, min_temp))
        
        # 添加到数据列表
        data.append({
            "cell_id": cell_id,
            "cycle": cycle,
            "capacity": round(capacity, 4),
            "energy": round(energy, 4),
            "coulombic_efficiency": round(coulombic_efficiency, 4),
            "pressure": round(pressure, 4),
            "max_temp": round(max_temp, 2),
            "min_temp": round(min_temp, 2),
            "internal_resistance": round(internal_resistance, 4),
            "charge_time": round(charge_time, 4),
            "discharge_time": round(discharge_time, 4),
            "charge_current": round(charge_current, 4),
            "discharge_current": round(discharge_current, 4),
            # 添加更多特征
            "average_voltage": round(np.random.uniform(3.6, 3.8), 4),
            "peak_voltage": round(np.random.uniform(4.1, 4.2), 4),
            "low_voltage": round(np.random.uniform(3.0, 3.2), 4),
            "charge_energy": round(energy * 1.05, 4),
            "discharge_energy": round(energy * 0.95, 4),
            "thermal_resistance": round(np.random.uniform(0.5, 0.8), 4),
            "entropy_change": round(np.random.uniform(-0.1, 0.1), 4),
            "ac_impedance": round(np.random.uniform(0.01, 0.03), 4),
            "dc_impedance": round(np.random.uniform(0.02, 0.04), 4),
            "state_of_health": round(100 * (capacity / initial_capacity), 2),
            "state_of_charge": round(np.random.uniform(95, 100), 2),
            "depth_of_discharge": round(np.random.uniform(80, 90), 2),
            "charging_efficiency": round(np.random.uniform(0.9, 0.95), 4),
            "discharging_efficiency": round(np.random.uniform(0.85, 0.9), 4),
            "self_discharge_rate": round(np.random.uniform(0.001, 0.005), 4),
            "cycle_efficiency": round(np.random.uniform(0.8, 0.9), 4)
        })
    
    # 创建DataFrame
    df = pd.DataFrame(data)
    return df

# 生成包含300圈和50圈数据的预测文件
def generate_combined_prediction_file(file_id):
    """
    生成包含300圈和50圈数据的预测文件
    
    Args:
        file_id: 文件ID
    """
    # 创建输出目录
    output_dir = "battery_life_prediction"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # 生成300圈数据（完整生命周期）
    full_data = generate_complex_battery_data(num_cells=1, max_cycles=300)
    full_data['cell_id'] = 100 + file_id  # 设置唯一的电芯ID
    
    # 生成50圈数据（用于预测）
    prediction_data = generate_prediction_data(cell_id=200 + file_id, max_cycles=50)
    
    # 合并数据
    combined_data = pd.concat([full_data, prediction_data], ignore_index=True)
    
    # 保存文件
    output_path = os.path.join(output_dir, f"complex_prediction_file_{file_id}.csv")
    combined_data.to_csv(output_path, index=False)
    
    print(f"预测文件 {file_id} 已保存到: {output_path}")
    print(f"文件包含: {len(full_data)} 条300圈数据, {len(prediction_data)} 条50圈数据")
    print(f"总数据量: {len(combined_data)} 条记录")
    print(f"数据字段: {list(combined_data.columns)}")
    print()

if __name__ == "__main__":
    # 创建输出目录
    output_dir = "battery_life_prediction"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # 生成训练数据
    print("生成训练数据...")
    training_data = generate_complex_battery_data()
    training_data.to_csv(os.path.join(output_dir, "complex_training_data.csv"), index=False)
    print(f"训练数据生成完成，保存到: {os.path.join(output_dir, 'complex_training_data.csv')}")
    print(f"训练数据形状: {training_data.shape}")
    print(f"训练数据字段数: {len(training_data.columns)}")
    print(f"训练数据字段: {list(training_data.columns)}")
    print()
    
    # 生成预测数据
    print("生成预测数据...")
    prediction_data = generate_prediction_data()
    prediction_data.to_csv(os.path.join(output_dir, "complex_prediction_data.csv"), index=False)
    print(f"预测数据生成完成，保存到: {os.path.join(output_dir, 'complex_prediction_data.csv')}")
    print(f"预测数据形状: {prediction_data.shape}")
    print(f"预测数据字段数: {len(prediction_data.columns)}")
    print()
    
    # 生成3个预测文件，每个文件包含300圈和50圈数据
    print("生成3个预测文件（每个包含300圈和50圈数据）...")
    print("=" * 60)
    
    for i in range(1, 4):
        print(f"生成预测文件 {i}...")
        generate_combined_prediction_file(i)
    
    print("数据生成完成！")
