from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class AgentRunResult:
    case_id: str
    category: str
    subcategory: str
    gt_device: str
    system: str  # "oneshot" | "single_agent" | "multi_agent" | "multi_agent_v2"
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
    # Multi-Agent V2 audit trail. All fields are optional/defaulted so existing
    # JSONL rows and callers of AgentRunResult remain valid without migration.
    architecture_version: str = ""
    verification_status: str = ""  # "APPROVED" | "REJECTED" | "INCONCLUSIVE" (V2)
    terminal_reason: str = ""
    discovery_tool_calls: int = 0
    verifier_tool_calls: int = 0
    verifier_local_reads: int = 0
    evidence_count: int = 0
    evidence_ledger: List[Dict[str, Any]] = field(default_factory=list)
    # Completion audit (2026-12-28). These fields are additive and optional so
    # the locked full40 rows remain valid without rewriting their JSONL.
    prediction_contract_valid: bool = False
    prediction_contract_issues: List[str] = field(default_factory=list)
    subcategory_exact_correct: bool = False
    failure_signals: List[str] = field(default_factory=list)
