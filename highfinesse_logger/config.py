"""Load config.yaml for the wavemeter logger."""
import yaml


def load_config(path="config.yaml"):
    with open(path) as f:
        return yaml.safe_load(f)
