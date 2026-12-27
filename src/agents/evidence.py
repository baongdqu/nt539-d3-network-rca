"""Evidence Ledger for the evidence-grounded Multi-Agent V2.

The ledger is the single source of truth shared by all roles. A record stores
the *unmodified* output returned by a read-only laboratory tool together with a
deterministic hash. Agent-written summaries may help navigation, but they never
replace these records.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional, Sequence


def normalize_evidence_ids(value: Any) -> List[str]:
    """Return unique, upper-cased evidence IDs preserving the caller's order."""
    if value is None:
        return []
    if isinstance(value, str):
        raw_items = [part.strip() for part in value.replace(";", ",").split(",")]
    elif isinstance(value, (list, tuple, set)):
        raw_items = []
        for item in value:
            if isinstance(item, str):
                raw_items.append(item.strip())
    else:
        return []
    result: List[str] = []
    seen = set()
    for item in raw_items:
        if not item:
            continue
        eid = item.upper()
        if eid not in seen:
            seen.add(eid)
            result.append(eid)
    return result


def _compact_preview(text: str, limit: int) -> str:
    flat = " ".join(str(text).split())
    if len(flat) <= limit:
        return flat
    return flat[:limit] + " …"


@dataclass(frozen=True)
class EvidenceRecord:
    evidence_id: str
    actor: str
    round_no: int
    tool: str
    args: Dict[str, Any]
    output: str
    output_sha256: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "evidence_id": self.evidence_id,
            "actor": self.actor,
            "round": self.round_no,
            "tool": self.tool,
            "args": self.args,
            "output": self.output,
            "output_sha256": self.output_sha256,
        }

    @classmethod
    def from_dict(cls, row: Dict[str, Any]) -> "EvidenceRecord":
        return cls(
            evidence_id=str(row["evidence_id"]),
            actor=str(row.get("actor", "")),
            round_no=int(row.get("round", 0)),
            tool=str(row.get("tool", "")),
            args=dict(row.get("args") or {}),
            output=str(row.get("output", "")),
            output_sha256=str(row.get("output_sha256", "")),
        )


class EvidenceLedger:
    """Append-only collection of raw tool observations with stable IDs."""

    def __init__(self, records: Optional[Iterable[EvidenceRecord]] = None) -> None:
        self._records: List[EvidenceRecord] = list(records or [])

    @classmethod
    def from_dicts(cls, rows: Sequence[Dict[str, Any]]) -> "EvidenceLedger":
        return cls(EvidenceRecord.from_dict(row) for row in rows)

    def __len__(self) -> int:
        return len(self._records)

    @property
    def records(self) -> List[EvidenceRecord]:
        return list(self._records)

    def ids(self) -> List[str]:
        return [record.evidence_id for record in self._records]

    def get(self, evidence_id: str) -> Optional[EvidenceRecord]:
        eid = str(evidence_id).strip().upper()
        for record in self._records:
            if record.evidence_id == eid:
                return record
        return None

    def append(self, actor: str, round_no: int, tool: str, args: Dict[str, Any], output: str) -> EvidenceRecord:
        output_text = str(output)
        safe_args = dict(args or {})
        record = EvidenceRecord(
            evidence_id=f"E{len(self._records) + 1}",
            actor=str(actor),
            round_no=int(round_no),
            tool=str(tool),
            args=safe_args,
            output=output_text,
            output_sha256=hashlib.sha256(output_text.encode("utf-8")).hexdigest(),
        )
        self._records.append(record)
        return record

    def to_dicts(self) -> List[Dict[str, Any]]:
        return [record.to_dict() for record in self._records]

    def render_record(self, record: EvidenceRecord, max_chars: Optional[int] = None) -> str:
        args_json = json.dumps(record.args, ensure_ascii=False, sort_keys=True)
        header = (
            f"[{record.evidence_id}] actor={record.actor} round={record.round_no} "
            f"tool={record.tool} args={args_json} chars={len(record.output)} "
            f"sha256={record.output_sha256[:16]}"
        )
        output = record.output
        if max_chars is not None and len(output) > max_chars:
            if max_chars <= 0:
                return ""
            marker = f"\n... [evidence excerpt cut: {len(output) - max_chars} chars remain in ledger]"
            keep = max(0, max_chars - len(marker))
            output = output[:keep] + marker
        return f"{header}\n{output}"

    def render_records(self, evidence_ids: Sequence[str], max_total_chars: Optional[int] = None) -> str:
        """Render full records in requested order; unknown IDs are ignored here."""
        blocks: List[str] = []
        used = 0
        for eid in evidence_ids:
            record = self.get(eid)
            if record is None:
                continue
            if max_total_chars is not None:
                remaining = max_total_chars - used
                if remaining <= 0:
                    break
                rendered = self.render_record(record, max_chars=remaining)
            else:
                rendered = self.render_record(record)
            blocks.append(rendered)
            used += len(rendered) + 2
        return "\n\n".join(blocks)

    def index(self, preview_chars: int = 260) -> str:
        """Compact, deterministic navigation index. Never model-generated."""
        if not self._records:
            return "(ledger is empty)"
        lines: List[str] = []
        for record in self._records:
            args_json = json.dumps(record.args, ensure_ascii=False, sort_keys=True)
            preview = _compact_preview(record.output, preview_chars)
            lines.append(
                f"[{record.evidence_id}] actor={record.actor} round={record.round_no} "
                f"tool={record.tool} args={args_json} chars={len(record.output)} "
                f"sha256={record.output_sha256[:10]} | excerpt: {preview}"
            )
        return "\n".join(lines)
