import logging
import sys
import os
from ui.main_window import MainWindow
from utils.constants import LOG_CONFIG, APP_CONFIG

def setup_logging():
    """
    配置日志
    """
    # 创建日志目录
    log_dir = os.path.dirname(LOG_CONFIG['log_file'])
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # 配置日志
    logging.basicConfig(
        filename=LOG_CONFIG['log_file'],
        level=getattr(logging, LOG_CONFIG['log_level']),
        format=LOG_CONFIG['log_format']
    )
    
    # 添加控制台输出
    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    formatter = logging.Formatter('%(levelname)s: %(message)s')
    console.setFormatter(formatter)
    logging.getLogger('').addHandler(console)

def main():
    """
    主函数
    """
    try:
        # 配置日志
        setup_logging()
        
        logger = logging.getLogger(__name__)
        logger.info(f"启动 {APP_CONFIG['app_name']} v{APP_CONFIG['app_version']}")
        
        # 添加当前目录到Python路径
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        
        # 创建主窗口
        app = MainWindow()
        
        # 运行应用
        app.run()
        
        logger.info("应用程序退出")
        
    except Exception as e:
        logger.error(f"应用程序启动失败: {str(e)}")
        print(f"错误: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()