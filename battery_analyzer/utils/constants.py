# 支持的文件类型
SUPPORTED_FILE_TYPES = [
    ("MAT文件", "*.mat"),
    ("所有文件", "*.*")
]

# 数据字段名称
DATA_FIELDS = {
    'voltage': {
        'name': '电压',
        'unit': 'V',
        'color': 'blue'
    },
    'current': {
        'name': '电流',
        'unit': 'A',
        'color': 'red'
    },
    'temperature': {
        'name': '温度',
        'unit': '°C',
        'color': 'green'
    },
    'time': {
        'name': '时间',
        'unit': 's',
        'color': 'black'
    },
    'capacity': {
        'name': '容量',
        'unit': 'Ah',
        'color': 'purple'
    },
    'energy': {
        'name': '能量',
        'unit': 'Wh',
        'color': 'orange'
    },
    'resistance': {
        'name': '内阻',
        'unit': 'Ω',
        'color': 'brown'
    },
    'coulombic_efficiency': {
        'name': '库仑效率',
        'unit': '%',
        'color': 'pink'
    }
}

# X轴变量选项
X_AXIS_OPTIONS = [
    ('time', '时间'),
    ('voltage', '电压'),
    ('current', '电流'),
    ('capacity', '容量'),
    ('cycle_number', '循环次数')
]

# Y轴变量选项
Y_AXIS_OPTIONS = [
    ('voltage', '电压'),
    ('current', '电流'),
    ('temperature', '温度'),
    ('capacity', '容量'),
    ('energy', '能量'),
    ('resistance', '内阻')
]

# 图表配置
PLOT_CONFIG = {
    'figure_size': (10, 6),
    'dpi': 100,
    'title_fontsize': 14,
    'label_fontsize': 12,
    'legend_fontsize': 10,
    'line_width': 1.5,
    'marker_size': 3,
    'grid_alpha': 0.3
}

# 单位换算系数
UNIT_CONVERSION = {
    'voltage': {
        'mV_to_V': 0.001
    },
    'current': {
        'mA_to_A': 0.001
    },
    'temperature': {
        'K_to_C': -273.15
    },
    'time': {
        'ms_to_s': 0.001,
        'min_to_s': 60,
        'hour_to_s': 3600
    },
    'capacity': {
        'mAh_to_Ah': 0.001
    },
    'energy': {
        'mWh_to_Wh': 0.001
    }
}

# 错误消息
ERROR_MESSAGES = {
    'file_not_found': '文件不存在',
    'file_read_error': '文件读取失败',
    'data_parse_error': '数据解析失败',
    'no_data_found': '未找到数据',
    'invalid_cycle_number': '无效的循环编号',
    'plot_error': '图表绘制失败',
    'no_data_loaded': '未加载数据'
}

# 成功消息
SUCCESS_MESSAGES = {
    'file_loaded': '文件加载成功',
    'data_processed': '数据处理完成',
    'plot_created': '图表创建成功',
    'export_successful': '导出成功'
}

# 应用配置
APP_CONFIG = {
    'app_name': '电池数据分析可视化工具',
    'app_version': '1.0.0',
    'default_window_size': (1000, 700),
    'min_window_size': (800, 600),
    'icon_path': None  # 可选：应用图标路径
}

# 日志配置
LOG_CONFIG = {
    'log_file': 'battery_analyzer.log',
    'log_level': 'INFO',
    'log_format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
}

# 数据处理配置
DATA_PROCESSING_CONFIG = {
    'max_cycles_to_process': 1000,
    'default_sampling_rate': 1,  # 默认采样率（1=不采样）
    'time_series_alignment_tolerance': 0.1  # 时间序列对齐容差
}