# 项目配置
APP_CONFIG = {
    "app_name": "MulP多物理场电池寿命预测平台V1.0",
    "app_version": "1.0",
    "default_window_size": (1000, 700),
    "min_window_size": (800, 500)
}

# 数据配置
DATA_CONFIG = {
    "required_columns": ["cell_id", "cycle", "capacity"],
    "min_training_cells": 10,
    "max_prediction_cycles": 50,
    "capacity_threshold": 0.8  # 80% 初始容量为寿命终点
}

# 支持的文件类型
SUPPORTED_FILE_TYPES = [
    ("CSV文件", "*.csv"),
    ("Excel文件", "*.xlsx"),
    ("Excel文件", "*.xls")
]

# 模型配置
MODEL_CONFIG = {
    "test_size": 0.2,
    "random_state": 42,
    "n_estimators": 100,
    "max_depth": 10
}

# 图表配置
PLOT_CONFIG = {
    "figure_size": (10, 6),
    "dpi": 100,
    "title_fontsize": 14,
    "label_fontsize": 12,
    "legend_fontsize": 10,
    "grid_alpha": 0.3,
    "line_width": 2,
    "marker_size": 4
}

# 错误消息
ERROR_MESSAGES = {
    "file_read_error": "文件读取失败，请检查文件格式是否正确。",
    "missing_columns": "文件缺少必要的字段，请确保包含cell_id、cycle和capacity字段。",
    "insufficient_training_data": "训练数据不足，建议使用至少10个电芯的数据。",
    "invalid_prediction_data": "预测数据无效，请确保包含前50圈的容量数据。",
    "missing_values": "数据中存在缺失值，请检查并处理。",
    "no_data_loaded": "请先加载数据。"
}

# 成功消息
SUCCESS_MESSAGES = {
    "file_loaded": "文件加载成功。",
    "model_trained": "模型训练成功。",
    "prediction_completed": "预测完成。",
    "model_updated": "模型更新成功。",
    "export_successful": "导出成功。"
}

# 日志配置
LOG_CONFIG = {
    "log_file": "battery_life_prediction.log",
    "log_level": "INFO",
    "log_format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
}