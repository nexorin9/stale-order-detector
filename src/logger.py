"""日志管理模块。

支持文件日志和控制台输出，按日期滚动。
"""
import logging
import logging.handlers
from pathlib import Path
from typing import Optional

from src.logging_config import LOGGING_CONFIG


# 全局 logger 实例
_logger: Optional[logging.Logger] = None


def setup_logger(
    name: str = "stale_order_detector",
    log_file: Optional[str] = None,
    level: str = "INFO",
    console: bool = True,
) -> logging.Logger:
    """配置日志记录器。

    Args:
        name: logger 名称
        log_file: 日志文件路径（可选，按日期滚动）
        level: 日志级别
        console: 是否输出到控制台

    Returns:
        配置好的 logger 实例
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))

    # 清除已有 handler
    logger.handlers.clear()

    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # 控制台 handler
    if console:
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    # 文件 handler（按日期滚动）
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.handlers.TimedRotatingFileHandler(
            log_path,
            when="midnight",
            interval=1,
            backupCount=30,
            encoding="utf-8",
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


def get_logger(name: str = "stale_order_detector") -> logging.Logger:
    """获取 logger 实例。

    Args:
        name: logger 名称

    Returns:
        logger 实例
    """
    global _logger

    if _logger is None:
        _logger = setup_logger(name)

    return logging.getLogger(name)


def log_analyze_start(logger: logging.Logger, file_path: str) -> None:
    """记录分析开始。

    Args:
        logger: logger 实例
        file_path: 输入文件路径
    """
    logger.info(f"开始分析医嘱数据: {file_path}")


def log_analyze_complete(logger: logging.Logger, alert_count: int, duration: float) -> None:
    """记录分析完成。

    Args:
        logger: logger 实例
        alert_count: 告警数量
        duration: 耗时（秒）
    """
    logger.info(f"分析完成: 发现 {alert_count} 条告警，耗时 {duration:.2f} 秒")


def log_error(logger: logging.Logger, error: Exception, context: str = "") -> None:
    """记录错误信息。

    Args:
        logger: logger 实例
        error: 异常对象
        context: 上下文信息
    """
    msg = f"错误"
    if context:
        msg += f" [{context}]"
    msg += f": {type(error).__name__}: {error}"
    logger.error(msg)


def log_progress(logger: logging.Logger, current: int, total: int, message: str = "") -> None:
    """记录进度。

    Args:
        logger: logger 实例
        current: 当前进度
        total: 总数
        message: 附加消息
    """
    percent = current / total * 100 if total > 0 else 0
    msg = f"进度: {current}/{total} ({percent:.1f}%)"
    if message:
        msg += f" - {message}"
    logger.info(msg)