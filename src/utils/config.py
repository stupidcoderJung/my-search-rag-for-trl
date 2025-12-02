"""
Configuration management system.

Provides hierarchical configuration loading with environment variable substitution.
"""

import yaml
import os
from pathlib import Path
from typing import Dict, Any, Optional


class ConfigManager:
    """Manages hierarchical configuration with environment variable substitution."""

    def __init__(self, config_dir: str = "config", environment: str = "development"):
        self.config_dir = Path(config_dir)
        self.environment = environment
        self._config = {}
        self._load_config()

    def _load_config(self):
        """Load configuration in hierarchical order."""
        # 1. Base configuration
        base_config = self._load_yaml("base.yaml")

        # 2. Module-specific configurations
        modules = ["models", "training", "evaluation", "api"]
        for module in modules:
            module_config = self._load_yaml(f"{module}.yaml")
            if module_config:
                base_config.update(module_config)

        # 3. Environment-specific overrides
        env_config = self._load_yaml(f"environments/{self.environment}.yaml")
        if env_config:
            self._deep_update(base_config, env_config)

        # 4. Environment variable substitution
        self._config = self._substitute_env_vars(base_config)

    def _load_yaml(self, filename: str) -> Dict[str, Any]:
        """Load YAML file if it exists."""
        filepath = self.config_dir / filename
        if filepath.exists():
            with open(filepath, "r", encoding="utf-8") as f:
                return yaml.safe_load(f) or {}
        return {}

    def _deep_update(self, base: Dict, update: Dict):
        """Deep update dictionary."""
        for key, value in update.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_update(base[key], value)
            else:
                base[key] = value

    def _substitute_env_vars(self, config: Any) -> Any:
        """Substitute environment variables in configuration."""
        if isinstance(config, dict):
            return {k: self._substitute_env_vars(v) for k, v in config.items()}
        elif isinstance(config, list):
            return [self._substitute_env_vars(item) for item in config]
        elif (
            isinstance(config, str) and config.startswith("${") and config.endswith("}")
        ):
            env_var = config[2:-1]
            return os.getenv(env_var, config)
        else:
            return config

    def get(self, key: str, default=None):
        """Get configuration value using dot notation."""
        keys = key.split(".")
        value = self._config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    @property
    def config(self) -> Dict[str, Any]:
        """Get full configuration dictionary."""
        return self._config.copy()


# Global configuration instance
_config_manager = None


def get_config() -> ConfigManager:
    """Get global configuration manager instance."""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager


def reload_config(environment: Optional[str] = None):
    """Reload configuration with optional environment override."""
    global _config_manager
    env = environment or os.getenv("ENVIRONMENT", "development")
    _config_manager = ConfigManager(environment=env)
    return _config_manager
