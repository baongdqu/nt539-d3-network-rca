import json
import re
import time
import uuid
from typing import Any, Dict, List, Optional, Tuple
from openai import OpenAI
from src.config import KAGGLE_PROXY_API_KEY, KAGGLE_PROXY_BASE_URL, TOPOLOGY_META_FILE
from src.topology_gen import render_topology_digest

_CLIENT: Optional[OpenAI] = None


def get_client() -> OpenAI:
    global _CLIENT
    if _CLIENT is None:
        _CLIENT = OpenAI(
            base_url=KAGGLE_PROXY_BASE_URL,
            api_key=KAGGLE_PROXY_API_KEY,
            timeout=90.0,
            max_retries=2,
        )
    return _CLIENT


def load_topology_meta_str() -> str:
    """Compact topology digest for prompts (keeps every device name, cuts JSON noise)."""
    raw = TOPOLOGY_META_FILE.read_text(encoding="utf-8")
    try:
        meta = json.loads(raw)
        if isinstance(meta, dict) and "routers" in meta and "router_count" in meta:
            return render_topology_digest(meta)
    except Exception:
        pass
    return raw


def _extract_harmony_tool_calls(content: str, valid_tool_names: set[str]) -> List[Dict[str, Any]]:
    """Fallback parser for gpt-oss-120b Harmony <|call|> leaks when tools are enabled."""
    calls: List[Dict[str, Any]] = []
    if "<|call|>" not in content and "<|message|>" not in content:
        return calls
    pattern = r"to=([a-zA-Z0-9_]+)\s*(?:<\|constrain\|>json)?\s*<\|message\|>\s*(\{.*?\})(?:<\|call\|>|$)"
    for m in re.finditer(pattern, content, re.DOTALL):
        tname = m.group(1).strip()
        if tname not in valid_tool_names:
            continue
        try:
            args = json.loads(m.group(2))
            if isinstance(args, dict):
                calls.append({"id": f"harmony_{uuid.uuid4().hex[:8]}", "name": tname, "args": args})
        except Exception:
            continue
    return calls


def chat_completion(
    model_name: str,
    messages: List[Dict[str, Any]],
    tools: Optional[List[Dict[str, Any]]] = None,
    temperature: float = 0.0,
    max_tokens: int = 2048,
) -> Tuple[str, List[Dict[str, Any]], int, int, int]:
    """Call OpenAI-compatible Proxy with max_tokens cap, 429 cooldown wait, and Harmony fallback."""
    client = get_client()
    kwargs: Dict[str, Any] = {
        "model": model_name,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if tools:
        kwargs["tools"] = tools
        kwargs["tool_choice"] = "auto"

    resp = None
    for attempt in range(4):
        try:
            resp = client.chat.completions.create(**kwargs)
            break
        except Exception as e:
            err_str = str(e)
            if attempt == 3:
                raise
            if "429 cooldown" in err_str or "502" in err_str:
                m = re.search(r"(\d+)s left", err_str)
                wait_s = (int(m.group(1)) + 5) if m else 30
                wait_s = min(max(wait_s, 10), 330)
                print(f"    [Proxy cooldown/502] sleeping {wait_s}s before retry ({attempt + 1}/3)...", flush=True)
                time.sleep(wait_s)
            elif "500" in err_str or "timed out" in err_str.lower():
                time.sleep(3)
            else:
                raise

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
    elif tools and content:
        valid_names = {t["function"]["name"] for t in tools if "function" in t}
        tool_calls = _extract_harmony_tool_calls(content, valid_names)
        if tool_calls:
            content = ""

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
