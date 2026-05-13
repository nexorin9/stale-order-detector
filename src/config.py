"""配置管理模块。

支持 YAML 格式的配置（阈值、日志级别、输出格式）。
"""
import copy
import yaml
from pathlib import Path
from typing import Any, Dict, Optional

from src.exceptions import ValidationError


# 默认配置
DEFAULT_CONFIG = {
    "time_window_days": 7,
    "alert_threshold": 1,
    "output_format": ["csv", "html"],
    "log_level": "INFO",
    "date_format": "%Y-%m-%d %H:%M:%S",
    "encoding": "utf-8",
    "html": {
        "title": "医嘱老嘱未停告警报表",
        "theme": "light",
    },
    "csv": {
        "encoding": "utf-8-sig",
        "include_header": True,
    },
    "rule": {
        "check_time_overlap": True,
        "check_status": True,
        "auto_fix": False,
    },
}


class Config:
    """配置管理类。"""

    def __init__(self, config_dict: Optional[Dict[str, Any]] = None):
        """初始化配置。

        Args:
            config_dict: 配置字典（默认使用默认配置）
        """
        self._config = copy.deepcopy(DEFAULT_CONFIG)
        if config_dict:
            self._config.update(config_dict)

    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值。

        Args:
            key: 配置键（支持点号分隔的嵌套键，如 "html.title"）
            default: 默认值

        Returns:
            配置值
        """
        keys = key.split(".")
        value = self._config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        return value if value is not None else default

    def set(self, key: str, value: Any) -> None:
        """设置配置值。

        Args:
            key: 配置键（支持点号分隔的嵌套键）
            value: 配置值
        """
        keys = key.split(".")
        config = self._config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value

    def to_dict(self) -> Dict[str, Any]:
        """返回配置字典。

        Returns:
            配置字典
        """
        return self._config.copy()

    def merge(self, other_config: Dict[str, Any]) -> None:
        """合并其他配置。

        Args:
            other_config: 要合并的配置字典
        """
        self._deep_merge(self._config, other_config)

    def _deep_merge(self, base: dict, update: dict) -> None:
        """深度合并字典。

        Args:
            base: 基础字典
            update: 更新字典
        """
        for key, value in update.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_merge(base[key], value)
            else:
                base[key] = value


def load_config(config_path: str) -> Config:
    """从文件加载配置。

    Args:
        config_path: 配置文件路径

    Returns:
        Config 对象

    Raises:
        ValidationError: 配置加载或验证失败
    """
    config_path = Path(config_path)
    if not config_path.exists():
        raise ValidationError(f"配置文件不存在: {config_path}")

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            config_dict = yaml.safe_load(f)

        if not isinstance(config_dict, dict):
            raise ValidationError("配置文件格式错误：根对象必须是字典")

        config = Config(config_dict)
        validate_config(config)
        return config

    except yaml.YAMLError as e:
        raise ValidationError(f"配置文件解析失败: {e}")
    except Exception as e:
        raise ValidationError(f"加载配置文件失败: {e}")


def save_config(config: Config, config_path: str) -> None:
    """保存配置到文件。

    Args:
        config: Config 对象
        config_path: 配置文件路径
    """
    config_path = Path(config_path)
    config_path.parent.mkdir(parents=True, exist_ok=True)

    with open(config_path, "w", encoding="utf-8") as f:
        yaml.dump(config.to_dict(), f, allow_unicode=True, default_flow_style=False)


def validate_config(config: Config) -> None:
    """验证配置合法性。

    Args:
        config: Config 对象

    Raises:
        ValidationError: 配置无效
    """
    errors = []

    # 验证 time_window_days
    time_window = config.get("time_window_days")
    if not isinstance(time_window, int) or time_window < 1:
        errors.append("time_window_days 必须是大于0的整数")

    # 验证 alert_threshold
    threshold = config.get("alert_threshold")
    if not isinstance(threshold, (int, float)) or threshold < 0:
        errors.append("alert_threshold 必须是非负数")

    # 验证 output_format
    output_format = config.get("output_format")
    if not isinstance(output_format, list):
        errors.append("output_format 必须是列表")
    else:
        valid_formats = {"csv", "json", "html", "excel"}
        for fmt in output_format:
            if fmt not in valid_formats:
                errors.append(f"不支持的输出格式: {fmt}")

    # 验证 log_level
    log_level = config.get("log_level")
    valid_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
    if log_level not in valid_levels:
        errors.append(f"log_level 必须是以下之一: {', '.join(valid_levels)}")

    if errors:
        raise ValidationError("配置验证失败:\n" + "\n".join(errors))