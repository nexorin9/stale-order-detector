"""异常类模块。

定义项目所需的异常类型。
"""


class ValidationError(Exception):
    """数据验证错误。"""

    pass


class DataLoadError(Exception):
    """数据加载错误。"""

    pass


class AnalysisError(Exception):
    """分析过程错误。"""

    pass


class ExportError(Exception):
    """导出错误。"""

    pass


# 异常处理函数
def format_error_message(error: Exception) -> str:
    """格式化错误信息给用户。

    Args:
        error: 异常对象

    Returns:
        格式化的错误字符串
    """
    error_type = type(error).__name__
    return f"[{error_type}] {str(error)}"


def handle_exception(error: Exception, logger=None) -> None:
    """统一异常处理和日志记录。

    Args:
        error: 异常对象
        logger: 日志记录器（可选）
    """
    message = format_error_message(error)
    if logger:
        logger.error(message)
    else:
        print(f"错误: {message}")