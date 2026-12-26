import json
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Select a scale lab with NT539_LAB_DIR (absolute, or relative to PROJECT_ROOT):
#   lab (default, 10-router upgraded baseline), lab/scales/n70, lab/scales/n150
_lab_override = os.getenv("NT539_LAB_DIR", "").strip()
LAB_DIR = (PROJECT_ROOT / _lab_override).resolve() if _lab_override else (PROJECT_ROOT / "lab")
TOPOLOGY_FILE = LAB_DIR / "topology.clab.yml"
TOPOLOGY_META_FILE = LAB_DIR / "configs" / "topology_metadata.json"
RESULTS_DIR = PROJECT_ROOT / "results"
CHARTS_DIR = RESULTS_DIR / "charts"

WSL_DISTRO = os.getenv("NT539_WSL_DISTRO", "Ubuntu-24.04")
CLAB_PREFIX = os.getenv("NT539_CLAB_PREFIX", "clab-nt539-d3-lab-")

def _active_router_count() -> int:
    """Router count follows the selected lab's metadata (fallback: env or 10)."""
    env = os.getenv("NT539_ROUTER_COUNT", "").strip()
    if env:
        return int(env)
    if TOPOLOGY_META_FILE.exists():
        try:
            meta = json.loads(TOPOLOGY_META_FILE.read_text(encoding="utf-8"))
            count = meta.get("router_count") or len(meta.get("routers") or {})
            if count and int(count) >= 6:
                return int(count)
        except Exception:
            pass
    return 10


ROUTER_COUNT = _active_router_count()
VALID_ROUTERS = [f"R{i}" for i in range(1, ROUTER_COUNT + 1)]
ROUTER_RANGE = f"R1-R{ROUTER_COUNT}"
VALID_HOSTS = ["H1", "H2"]
VALID_NODES = VALID_ROUTERS + VALID_HOSTS

KAGGLE_PROXY_BASE_URL = os.getenv("OPENAI_BASE_URL", "http://127.0.0.1:8789/v1")
KAGGLE_PROXY_API_KEY = os.getenv("OPENAI_API_KEY", "local-auto-refresh")

MODELS = [
    "openai/gpt-5.4-nano-2026-03-17",
    "google/gemini-3.5-flash-lite",
]

# Pricing per 1M tokens (input, output) in USD
MODEL_PRICING_PER_1M = {
    "openai/gpt-5.4-nano-2026-03-17": (0.20, 1.25),
    "openai/gpt-oss-120b": (0.09, 0.36),
    "google/gemini-3.5-flash-lite": (0.30, 2.50),
}

DEFAULT_TIMEOUT_SEC = 15
MAX_TOOL_CALLS = 12
SINGLE_AGENT_MAX_STEPS = 12
MULTI_AGENT_MAX_VERIFIER_ROUNDS = 3
MULTI_AGENT_MAX_PLANNER_TURNS = 5
