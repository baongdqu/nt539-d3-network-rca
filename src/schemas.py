from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class AgentRunResult:
    case_id: str
    category: str
    subcategory: str
    gt_device: str
    system: str  # "oneshot" | "single_agent" | "multi_agent"
    model: str
    prediction: Dict[str, Any] = field(default_factory=dict)
    raw_output: str = ""
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    cost_usd: float = 0.0
    latency_s: float = 0.0
    tool_calls_count: int = 0
    tool_trace: List[Dict[str, Any]] = field(default_factory=list)
    dialogue_log: List[Dict[str, Any]] = field(default_factory=list)
    verifier_rounds: int = 0
    hit_cutoff: bool = False
    failure_modes: List[str] = field(default_factory=list)
    error: Optional[str] = None
    top1_device_correct: bool = False
    root_cause_correct: bool = False
    strict_joint_correct: bool = False
    evidence_backed_correct: bool = False
