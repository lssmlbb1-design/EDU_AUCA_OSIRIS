from pathlib import Path
import yaml

def enabled_stages(path: Path) -> set[str]:
    if not path.exists():
        raise FileNotFoundError(f"pipeline config not found: {path}")
    raw=yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    stages=raw.get("pipeline",{})
    if not isinstance(stages,dict): raise ValueError("pipeline config must contain a mapping")
    return {name for name,options in stages.items() if isinstance(options,dict) and options.get("enabled",False)}
