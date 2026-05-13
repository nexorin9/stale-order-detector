"""进度指示器模块。

支持分析过程中的进度百分比显示和预估时间。
"""
import time
from typing import Optional


class ProgressTracker:
    """进度跟踪器。"""

    def __init__(self, total: int, description: str = "处理中"):
        """初始化进度跟踪器。

        Args:
            total: 总数
            description: 描述信息
        """
        self.total = total
        self.current = 0
        self.description = description
        self.start_time = time.time()
        self.last_update_time = self.start_time

    def update(self, current: Optional[int] = None) -> None:
        """更新进度。

        Args:
            current: 当前进度（可选，默认自动+1）
        """
        if current is not None:
            self.current = current
        else:
            self.current += 1
        self.last_update_time = time.time()

    def get_percent(self) -> float:
        """获取进度百分比。

        Returns:
            百分比（0-100）
        """
        if self.total == 0:
            return 0.0
        return self.current / self.total * 100

    def get_eta(self) -> Optional[float]:
        """预估剩余时间（秒）。

        Returns:
            预估秒数，无法预估时返回 None
        """
        if self.current == 0:
            return None

        elapsed = time.time() - self.start_time
        rate = self.current / elapsed
        remaining = self.total - self.current

        if rate == 0:
            return None

        return remaining / rate

    def format_eta(self) -> str:
        """格式化预估剩余时间为可读字符串。

        Returns:
            如 "5m 30s" 或 "1h 2m"
        """
        eta = self.get_eta()
        if eta is None:
            return "计算中..."

        if eta < 60:
            return f"{int(eta)}s"
        elif eta < 3600:
            minutes = int(eta // 60)
            seconds = int(eta % 60)
            return f"{minutes}m {seconds}s"
        else:
            hours = int(eta // 3600)
            minutes = int((eta % 3600) // 60)
            return f"{hours}h {minutes}m"

    def show_progress_bar(self, width: int = 50) -> str:
        """生成进度条字符串。

        Args:
            width: 进度条宽度（字符数）

        Returns:
            进度条字符串
        """
        percent = self.get_percent()
        filled = int(width * percent / 100)
        bar = "=" * filled + "-" * (width - filled)
        return f"[{bar}] {percent:.1f}% {self.format_eta()}"


def update_progress(current: int, total: int, message: str = "") -> None:
    """打印进度信息。

    Args:
        current: 当前进度
        total: 总数
        message: 附加消息
    """
    if total == 0:
        percent = 0
    else:
        percent = current / total * 100

    bar_width = 40
    filled = int(bar_width * percent / 100)
    bar = "=" * filled + "-" * (bar_width - filled)

    msg = f"\r[{bar}] {percent:.1f}% ({current}/{total})"
    if message:
        msg += f" - {message}"

    print(msg, end="", flushable=True)

    if current >= total:
        print()  # 换行


def show_progress_bar(current: int, total: int, width: int = 50) -> str:
    """生成进度条字符串。

    Args:
        current: 当前进度
        total: 总数
        width: 进度条宽度

    Returns:
        进度条字符串
    """
    if total == 0:
        percent = 0
    else:
        percent = current / total * 100

    filled = int(width * percent / 100)
    bar = "=" * filled + "-" * (width - filled)
    return f"[{bar}] {percent:.1f}%"


def estimate_remaining_time(current: int, total: int, elapsed: float) -> Optional[float]:
    """预估剩余时间。

    Args:
        current: 当前进度
        total: 总数
        elapsed: 已用时间（秒）

    Returns:
        预估剩余秒数
    """
    if current == 0:
        return None

    rate = current / elapsed
    if rate == 0:
        return None

    return (total - current) / rate


def log_progress(
    logger,
    current: int,
    total: int,
    message: str = "",
    interval: int = 10,
) -> None:
    """按间隔记录进度日志。

    Args:
        logger: logger 实例
        current: 当前进度
        total: 总数
        message: 附加消息
        interval: 记录间隔（如每10%记录一次）
    """
    if total == 0:
        percent = 0
    else:
        percent = current / total * 100

    # 只在达到间隔点时记录
    if int(percent) % interval == 0 and percent > 0:
        msg = f"进度: {current}/{total} ({percent:.1f}%)"
        if message:
            msg += f" - {message}"
        logger.info(msg)