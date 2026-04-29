

class ConfigManager:
    """Minimal config manager placeholder."""
    def __init__(self, config_path: str | None = None):
        self.config_path = config_path
        self.config = {}

    def get(self, key: str, default=None):
        return self.config.get(key, default)

    def set(self, key: str, value):
        self.config[key] = value


