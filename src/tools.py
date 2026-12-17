import re
from typing import Callable, Dict
from src.config import VALID_NODES, VALID_ROUTERS
from src.lab_exec import docker_exec, vtysh_exec


def _truncate(text: str, max_chars: int = 3500) -> str:
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + f"\n... [truncated {len(text) - max_chars} chars]"


def tool_ping(src: str, dst: str) -> str:
    if src not in VALID_NODES:
        return f"Invalid source node '{src}'. Valid: {VALID_NODES}"
    if not re.match(r"^\d{1,3}(\.\d{1,3}){3}$", dst.strip()):
        return f"Invalid IPv4 address '{dst}'."
    rc, out = docker_exec(src, ["ping", "-c", "3", "-W", "2", dst.strip()], timeout=12)
    return f"[ping {src} -> {dst} | rc={rc}]\n{_truncate(out)}"


def tool_traceroute(src: str, dst: str) -> str:
    if src not in VALID_NODES:
        return f"Invalid source node '{src}'. Valid: {VALID_NODES}"
    if not re.match(r"^\d{1,3}(\.\d{1,3}){3}$", dst.strip()):
        return f"Invalid IPv4 address '{dst}'."
    rc, out = docker_exec(src, ["traceroute", "-n", "-m", "10", "-w", "1", "-q", "1", dst.strip()], timeout=15)
    return f"[traceroute {src} -> {dst} | rc={rc}]\n{_truncate(out)}"


def tool_show_ip_route(node: str) -> str:
    if node not in VALID_NODES:
        return f"Invalid node '{node}'. Valid: {VALID_NODES}"
    if node in VALID_ROUTERS:
        rc, out = vtysh_exec(node, "show ip route")
    else:
        rc, out = docker_exec(node, ["ip", "route", "show"])
    return f"[show ip route on {node} | rc={rc}]\n{_truncate(out)}"


def tool_show_ip_ospf_neighbor(node: str) -> str:
    if node not in VALID_ROUTERS:
        return f"Invalid router '{node}'. Valid routers: {VALID_ROUTERS}"
    rc, out = vtysh_exec(node, "show ip ospf neighbor")
    return f"[show ip ospf neighbor on {node} | rc={rc}]\n{_truncate(out)}"


def tool_show_ip_bgp_summary(node: str) -> str:
    if node not in VALID_ROUTERS:
        return f"Invalid router '{node}'. Valid routers: {VALID_ROUTERS}"
    rc, out = vtysh_exec(node, "show ip bgp summary")
    return f"[show ip bgp summary on {node} | rc={rc}]\n{_truncate(out)}"


def tool_show_running_config(node: str, section: str = "all") -> str:
    if node not in VALID_ROUTERS:
        return f"Invalid router '{node}'. Valid routers: {VALID_ROUTERS}"
    sec = section.strip().lower()
    if sec == "acl":
        rc, out = docker_exec(node, ["iptables", "-L", "-n", "-v", "--line-numbers"])
        return f"[iptables on {node} | rc={rc}]\n{_truncate(out)}"
    rc, out = vtysh_exec(node, "show running-config")
    if sec == "all":
        _, out_ipt = docker_exec(node, ["iptables", "-L", "-n", "-v", "--line-numbers"])
        return f"[running-config + iptables on {node}]\n{_truncate(out, 2500)}\n\n[iptables]\n{_truncate(out_ipt, 1000)}"
    if sec in ("ospf", "bgp", "interface"):
        lines = out.splitlines()
        filtered = []
        keep = False
        for line in lines:
            if line.startswith(f"router {sec}") or (sec == "interface" and line.startswith("interface ")):
                keep = True
            elif keep and line and not line.startswith(" "):
                if line.startswith("!"):
                    filtered.append(line)
                keep = False
            if keep:
                filtered.append(line)
        return f"[running-config ({sec}) on {node}]\n" + _truncate("\n".join(filtered) or "(none)")
    return f"[running-config on {node}]\n{_truncate(out)}"


def tool_check_interface_status(node: str, iface: str = "all") -> str:
    if node not in VALID_NODES:
        return f"Invalid node '{node}'. Valid: {VALID_NODES}"
    if iface != "all" and not re.match(r"^(eth\d+|lo)$", iface.strip()):
        return f"Invalid interface '{iface}'. Example: 'eth1', 'eth2', 'all'."
    cmd = ["ip", "-s", "link", "show"] if iface == "all" else ["ip", "-s", "link", "show", "dev", iface.strip()]
    _, out_link = docker_exec(node, cmd)
    _, out_addr = docker_exec(node, ["ip", "-o", "addr", "show"])
    _, out_tc = docker_exec(node, ["tc", "qdisc", "show"])
    return (
        f"[interface status on {node} ({iface})]\n"
        f"-- ip -o addr --\n{_truncate(out_addr, 1000)}\n"
        f"-- ip -s link --\n{_truncate(out_link, 1600)}\n"
        f"-- tc qdisc --\n{_truncate(out_tc, 600)}"
    )


TOOL_MAP: Dict[str, Callable[..., str]] = {
    "tool_ping": tool_ping,
    "tool_traceroute": tool_traceroute,
    "tool_show_ip_route": tool_show_ip_route,
    "tool_show_ip_ospf_neighbor": tool_show_ip_ospf_neighbor,
    "tool_show_ip_bgp_summary": tool_show_ip_bgp_summary,
    "tool_show_running_config": tool_show_running_config,
    "tool_check_interface_status": tool_check_interface_status,
}


OPENAI_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "tool_ping",
            "description": "Run ICMP ping (3 packets) from a source node (H1, H2, R1-R6) to a destination IPv4 address.",
            "parameters": {
                "type": "object",
                "properties": {
                    "src": {"type": "string", "description": "Source node (H1, H2, R1-R6)"},
                    "dst": {"type": "string", "description": "Destination IPv4 address"},
                },
                "required": ["src", "dst"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "tool_traceroute",
            "description": "Run traceroute (-n, max 10 hops) from a source node (H1, H2, R1-R6) to a destination IPv4 address.",
            "parameters": {
                "type": "object",
                "properties": {
                    "src": {"type": "string", "description": "Source node (H1, H2, R1-R6)"},
                    "dst": {"type": "string", "description": "Destination IPv4 address"},
                },
                "required": ["src", "dst"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "tool_show_ip_route",
            "description": "Show the IPv4 routing table on a router (R1-R6) or host (H1, H2).",
            "parameters": {
                "type": "object",
                "properties": {"node": {"type": "string", "description": "Node name (R1-R6, H1, H2)"}},
                "required": ["node"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "tool_show_ip_ospf_neighbor",
            "description": "Show OSPF neighbor adjacencies and states on a router (R1-R6).",
            "parameters": {
                "type": "object",
                "properties": {"node": {"type": "string", "description": "Router name (R1-R6)"}},
                "required": ["node"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "tool_show_ip_bgp_summary",
            "description": "Show BGP neighbor summary and prefixes received/sent on a router (R1-R6).",
            "parameters": {
                "type": "object",
                "properties": {"node": {"type": "string", "description": "Router name (R1-R6)"}},
                "required": ["node"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "tool_show_running_config",
            "description": "Show FRR running configuration and iptables rules on a router (R1-R6).",
            "parameters": {
                "type": "object",
                "properties": {
                    "node": {"type": "string", "description": "Router name (R1-R6)"},
                    "section": {"type": "string", "description": "Section: all, ospf, bgp, interface, or acl", "default": "all"},
                },
                "required": ["node"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "tool_check_interface_status",
            "description": "Check interface link state (UP/DOWN), IP addresses, MTU, and tc netem / packet stats on a node.",
            "parameters": {
                "type": "object",
                "properties": {
                    "node": {"type": "string", "description": "Node name (R1-R6, H1, H2)"},
                    "iface": {"type": "string", "description": "Interface name (eth1, eth2, eth3, lo, or all)", "default": "all"},
                },
                "required": ["node"],
            },
        },
    },
]
