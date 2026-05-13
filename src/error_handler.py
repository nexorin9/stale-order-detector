"""错误处理模块。

统一的异常类和处理函数，提升 CLI 的健壮性。
"""
import functools
import logging
import traceback
from typing import Callable, TypeVar, Any

from src.exceptions import (
    ValidationError,
    DataLoadError,
    AnalysisError,
    ExportError,
    format_error_message,
    handle_exception,
)

# 类型变量用于泛型返回类型
T = TypeVar("T")


def retry_on_error(
    max_retries: int = 3,
    delay: float = 1.0,
    exceptions: tuple = (Exception,),
) -> Callable:
    """失败重试装饰器。

    Args:
        max_retries: 最大重试次数
        delay: 重试延迟（秒）
        exceptions: 要捕获的异常类型元组

    Returns:
        装饰器函数
    """
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> T:
            last_exception = None
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt < max_retries - 1:
                        import time
                        time.sleep(delay * (attempt + 1))
            raise last_exception
        return wrapper
    return decorator


class ErrorHandler:
    """统一错误处理器。"""

    def __init__(self, logger: logging.Logger = None):
        """初始化错误处理器。

        Args:
            logger: 日志记录器
        """
        self.logger = logger or logging.getLogger("stale_order_detector")

    def handle_data_error(self, error: DataLoadError, context: str = "") -> None:
        """处理数据加载错误。

        Args:
            error: 异常对象
            context: 上下文信息
        """
        handle_exception(error, self.logger)
        if context:
            self.logger.error(f"数据加载上下文: {context}")

    def handle_validation_error(self, error: ValidationError) -> None:
        """处理验证错误。

        Args:
            error: 异常对象
        """
        self.logger.warning(f"数据验证警告: {error}")

    def handle_analysis_error(self, error: AnalysisError, context: str = "") -> None:
        """处理分析错误。

        Args:
            error: 异常对象
            context: 上下文信息
        """
        self.logger.error(f"分析错误: {error}")
        if context:
            self.logger.error(f"分析上下文: {context}")
        self.logger.debug(traceback.format_exc())

    def handle_export_error(self, error: ExportError, output_path: str = "") -> None:
        """处理导出错误。

        Args:
            error: 异常对象
            output_path: 输出文件路径
        """
        self.logger.error(f"导出失败: {error}")
        if output_path:
            self.logger.error(f"目标文件: {output_path}")

    def safe_execute(
        self,
        func: Callable[..., T],
        *args: Any,
        fallback: T = None,
        **kwargs: Any,
    ) -> T:
        """安全执行函数，失败时返回默认值。

        Args:
            func: 要执行的函数
            *args: 位置参数
            fallback: 失败时的默认值
            **kwargs: 关键字参数

        Returns:
            函数返回值或默认值
        """
        try:
            return func(*args, **kwargs)
        except Exception as e:
            handle_exception(e, self.logger)
            return fallback