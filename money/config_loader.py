import logging
import yaml
from pathlib import Path

def load_config(config_path: str = "config.yaml") -> dict:
    config_file = Path(config_path)
    if not config_file.exists():
        config_file = Path("config.example.yaml")
    
    with open(config_file, "r") as f:
        return yaml.safe_load(f)

def setup_logging(config: dict) -> logging.Logger:
    logger = logging.getLogger("grid_bot")
    logger.setLevel(getattr(logging, config.get("logging", {}).get("level", "INFO")))
    
    handler = logging.StreamHandler()
    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    
    return logger
