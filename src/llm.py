import json
import re
from typing import Any, Dict, List, Optional, Tuple
from openai import OpenAI
from src.config import KAGGLE_PROXY_API_KEY, KAGGLE_PROXY_BASE_URL, TOPOLOGY_META_FILE

_CLIENT: Optional[OpenAI] = None


def get_client() -> OpenAI:
    global _CLIENT
    if _CLIENT is None:
        _CLIENT = OpenAI(
            base_url=KAGGLE_PROXY_BASE_URL,
            api_key=KAGGLE_PROXY_API_KEY,
            timeout=90.0,
            max_retries=3,
        )
    return _CLIENT


def load_topology_meta_str() -> str:
    return TOPOLOGY_META_FILE.read_text(encoding="utf-8")


def chat_completion(
    model_name: str,
    messages: List[Dict[str, Any]],
    tools: Optional[List[Dict[str, Any]]] = None,
    temperature: float = 0.0,
) -> Tuple[str, List[Dict[str, Any]], int, int, int]:
    """Call OpenAI-compatible Proxy and return (content, tool_calls, pt, ct, tt)."""
    client = get_client()
    kwargs: Dict[str, Any] = {
        "model": model_name,
        "messages": messages,
        "temperature": temperature,
    }
    if tools:
        kwargs["tools"] = tools
        kwargs["tool_choice"] = "auto"

    resp = client.chat.completions.create(**kwargs)
    msg = resp.choices[0].message
    content = msg.content or ""
    tool_calls = []
    if msg.tool_calls:
        for tc in msg.tool_calls:
            try:
                args = json.loads(tc.function.arguments or "{}")
            except Exception:
                args = {}
            tool_calls.append({
                "id": tc.id,
                "name": tc.function.name,
                "args": args,
            })

    u = resp.usage
    pt = int(getattr(u, "prompt_tokens", 0) or 0)
    ct = int(getattr(u, "completion_tokens", 0) or 0)
    tt = int(getattr(u, "total_tokens", pt + ct) or (pt + ct))
    return content, tool_calls, pt, ct, tt


def parse_json_object(text: str, required_keys: Optional[Tuple[str, ...]] = None) -> Dict[str, Any]:
    """Extract JSON object from text, optionally requiring specific keys to avoid matching tool-arg snippets."""
    if not text:
        return {}
    candidates: List[str] = []
    for m in re.finditer(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL):
        candidates.append(m.group(1))
    first = text.find("{")
    last = text.rfind("}")
    if first != -1 and last != -1 and last > first:
        candidates.append(text[first:last + 1])

    for cand in candidates:
        try:
            obj = json.loads(cand)
            if isinstance(obj, dict):
                if required_keys and not all(k in obj for k in required_keys):
                    continue
                return obj
        except Exception:
            continue
    return {}


def parse_diagnosis_json(text: str) -> Dict[str, Any]:
    """Extract structured diagnosis JSON requiring 'faulty_device' and 'fault_category'."""
    return parse_json_object(text, required_keys=("faulty_device", "fault_category"))
