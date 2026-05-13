"""配置模块测试"""

import pytest
from pathlib import Path
import tempfile
import yaml

from src.config import (
    Config,
    DEFAULT_CONFIG,
    load_config,
    save_config,
    validate_config,
)
from src.exceptions import ValidationError


class TestConfig:
    """Config 类测试"""

    def test_init_with_defaults(self):
        """测试默认初始化"""
        config = Config()
        assert config.get("time_window_days") == 7
        assert config.get("alert_threshold") == 1
        assert config.get("log_level") == "INFO"

    def test_init_with_custom_values(self):
        """测试自定义值初始化"""
        config = Config({"time_window_days": 14, "log_level": "DEBUG"})
        assert config.get("time_window_days") == 14
        assert config.get("log_level") == "DEBUG"
        assert config.get("alert_threshold") == 1  # 保留默认值

    def test_get_nested_key(self):
        """测试获取嵌套键"""
        config = Config()
        assert config.get("html.title") == "医嘱老嘱未停告警报表"
        assert config.get("html.theme") == "light"

    def test_get_with_default(self):
        """测试默认值获取"""
        config = Config()
        assert config.get("nonexistent", "default") == "default"
        assert config.get("html.nonexistent", "default") == "default"

    def test_set_nested_key(self):
        """测试设置嵌套键"""
        config = Config()
        config.set("html.title", "新标题")
        assert config.get("html.title") == "新标题"

    def test_set_new_nested_key(self):
        """测试设置新的嵌套键"""
        config = Config()
        config.set("new_section.key", "value")
        assert config.get("new_section.key") == "value"

    def test_to_dict(self):
        """测试转换为字典"""
        config = Config({"time_window_days": 14})
        d = config.to_dict()
        assert d["time_window_days"] == 14
        assert isinstance(d, dict)

    def test_merge(self):
        """测试配置合并"""
        config = Config()
        config.merge({"time_window_days": 30, "html": {"theme": "dark"}})
        assert config.get("time_window_days") == 30
        assert config.get("html.theme") == "dark"
        assert config.get("html.title") == "医嘱老嘱未停告警报表"  # 保留原有值

    def test_merge_overwrites_leaf(self):
        """测试合并覆盖叶子节点"""
        config = Config({"html": {"title": "原标题", "theme": "light"}})
        config.merge({"html": {"title": "新标题"}})
        assert config.get("html.title") == "新标题"
        assert config.get("html.theme") == "light"  # 保留原有值


class TestDefaultConfig:
    """默认配置测试"""

    def test_default_config_structure(self):
        """测试默认配置结构"""
        assert "time_window_days" in DEFAULT_CONFIG
        assert "alert_threshold" in DEFAULT_CONFIG
        assert "output_format" in DEFAULT_CONFIG
        assert "log_level" in DEFAULT_CONFIG
        assert "html" in DEFAULT_CONFIG
        assert "csv" in DEFAULT_CONFIG
        assert "rule" in DEFAULT_CONFIG

    def test_default_output_formats(self):
        """测试默认输出格式"""
        assert "csv" in DEFAULT_CONFIG["output_format"]
        assert "html" in DEFAULT_CONFIG["output_format"]


class TestLoadSaveConfig:
    """配置加载和保存测试"""

    def test_save_and_load_config(self):
        """测试保存和加载配置"""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "test_config.yaml"

            config = Config({"time_window_days": 20})
            save_config(config, str(config_path))

            loaded_config = load_config(str(config_path))
            assert loaded_config.get("time_window_days") == 20

    def test_load_nonexistent_file(self):
        """测试加载不存在的文件"""
        with pytest.raises(ValidationError, match="配置文件不存在"):
            load_config("/nonexistent/path/config.yaml")

    def test_load_invalid_yaml(self):
        """测试加载无效 YAML"""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "invalid.yaml"
            config_path.write_text("invalid: yaml: content:")

            with pytest.raises(ValidationError, match="配置文件解析失败"):
                load_config(str(config_path))

    def test_load_non_dict_yaml(self):
        """测试加载非字典 YAML"""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "non_dict.yaml"
            config_path.write_text("- item1\n- item2")

            with pytest.raises(ValidationError, match="配置文件格式错误"):
                load_config(str(config_path))


class TestValidateConfig:
    """配置验证测试"""

    def test_valid_config(self):
        """测试有效配置"""
        config = Config({
            "time_window_days": 7,
            "alert_threshold": 1,
            "output_format": ["csv", "html"],
            "log_level": "INFO",
        })
        # 不应抛出异常
        validate_config(config)

    def test_invalid_time_window(self):
        """测试无效时间窗口"""
        config = Config({"time_window_days": -1})
        with pytest.raises(ValidationError, match="time_window_days 必须是大于0的整数"):
            validate_config(config)

    def test_invalid_time_window_zero(self):
        """测试零值时间窗口"""
        config = Config({"time_window_days": 0})
        with pytest.raises(ValidationError, match="time_window_days 必须是大于0的整数"):
            validate_config(config)

    def test_invalid_threshold(self):
        """测试无效告警阈值"""
        config = Config({"alert_threshold": -5})
        with pytest.raises(ValidationError, match="alert_threshold 必须是非负数"):
            validate_config(config)

    def test_invalid_output_format(self):
        """测试无效输出格式"""
        config = Config({"output_format": ["invalid"]})
        with pytest.raises(ValidationError, match="不支持的输出格式"):
            validate_config(config)

    def test_invalid_log_level(self):
        """测试无效日志级别"""
        config = Config({"log_level": "INVALID"})
        with pytest.raises(ValidationError, match="log_level 必须是以下之一"):
            validate_config(config)

    def test_multiple_errors(self):
        """测试多个验证错误"""
        config = Config({
            "time_window_days": -1,
            "alert_threshold": -1,
            "output_format": ["invalid"],
            "log_level": "INVALID",
        })
        with pytest.raises(ValidationError) as exc_info:
            validate_config(config)
        error_msg = str(exc_info.value)
        assert "time_window_days" in error_msg
        assert "alert_threshold" in error_msg
        assert "不支持的输出格式" in error_msg


class TestConfigEdgeCases:
    """边界情况测试"""

    def test_empty_config(self):
        """测试空配置"""
        config = Config({})
        # 使用默认值，不应抛出异常
        validate_config(config)

    def test_partial_config(self):
        """测试部分配置"""
        config = Config({"time_window_days": 30})
        validate_config(config)
        assert config.get("log_level") == "INFO"  # 使用默认值

    def test_deep_nested_set(self):
        """测试深层嵌套设置"""
        config = Config()
        config.set("a.b.c.d", "value")
        assert config.get("a.b.c.d") == "value"

    def test_merge_overwrites_nested(self):
        """测试合并覆盖嵌套值（深度合并）"""
        config = Config({
            "html": {"title": "原标题", "theme": "light"}
        })
        config.merge({"html": {"theme": "dark"}})
        # 深度合并：html.theme 被覆盖，html.title 保留
        assert config.get("html.title") == "原标题"
        assert config.get("html.theme") == "dark"