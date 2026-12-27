import re
from typing import Callable, Dict
from src.config import ROUTER_RANGE, VALID_NODES, VALID_ROUTERS
from src.lab_exec import docker_exec, vtysh_exec


def _truncate(text: str, max_chars: int = 3500) -> str:
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + f"\n... [truncated {len(text) - max_chars} chars]"


def tool_ping(src: str, dst: str) -> str:
    if src not in VALID_NODES:
        return f"Invalid source node '{src}'. Valid: H1, H2, {ROUTER_RANGE}"
    if not re.match(r"^\d{1,3}(\.\d{1,3}){3}$", dst.strip()):
        return f"Invalid IPv4 address '{dst}'."
    rc, out = docker_exec(src, ["ping", "-c", "3", "-W", "2", dst.strip()], timeout=12)
    return f"[ping {src} -> {dst} | rc={rc}]\n{_truncate(out)}"


def tool_traceroute(src: str, dst: str) -> str:
    if src not in VALID_NODES:
        return f"Invalid source node '{src}'. Valid: H1, H2, {ROUTER_RANGE}"
    if not re.match(r"^\d{1,3}(\.\d{1,3}){3}$", dst.strip()):
        return f"Invalid IPv4 address '{dst}'."
    rc, out = docker_exec(src, ["traceroute", "-n", "-m", "10", "-w", "1", "-q", "1", dst.strip()], timeout=15)
    return f"[traceroute {src} -> {dst} | rc={rc}]\n{_truncate(out)}"


def tool_show_ip_route(node: str) -> str:
    if node not in VALID_NODES:
        return f"Invalid node '{node}'. Valid: H1, H2, {ROUTER_RANGE}"
    if node in VALID_ROUTERS:
        rc, out = vtysh_exec(node, "show ip route")
    else:
        rc, out = docker_exec(node, ["ip", "route", "show"])
    return f"[show ip route on {node} | rc={rc}]\n{_truncate(out)}"


def tool_show_ip_ospf_neighbor(node: str) -> str:
    if node not in VALID_ROUTERS:
        return f"Invalid router '{node}'. Valid routers: {ROUTER_RANGE}"
    rc, out = vtysh_exec(node, "show ip ospf neighbor")
    return f"[show ip ospf neighbor on {node} | rc={rc}]\n{_truncate(out)}"


def tool_show_ip_bgp_summary(node: str) -> str:
    if node not in VALID_ROUTERS:
        return f"Invalid router '{node}'. Valid routers: {ROUTER_RANGE}"
    rc, out = vtysh_exec(node, "show ip bgp summary")
    return f"[show ip bgp summary on {node} | rc={rc}]\n{_truncate(out)}"


def tool_show_running_config(node: str, section: str = "all") -> str:
    if node not in VALID_ROUTERS:
        return f"Invalid router '{node}'. Valid routers: {ROUTER_RANGE}"
    sec = section.strip().lower()
    if sec in ("acl", "iptables", "firewall"):
        rc, out = docker_exec(node, ["iptables", "-L", "-n", "-v", "--line-numbers"])
        return f"[iptables on {node} | rc={rc}]\n{_truncate(out)}"
    if sec == "all":
        rc, out = docker_exec(
            node,
            ["sh", "-c", 'echo "[running-config]"; vtysh -c "show running-config"; echo ""; echo "[iptables]"; iptables -L -n -v --line-numbers'],
        )
        return f"[running-config + iptables on {node} | rc={rc}]\n{_truncate(out, 12000)}"
    rc, out = vtysh_exec(node, "show running-config")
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
        return f"Invalid node '{node}'. Valid: H1, H2, {ROUTER_RANGE}"
    if iface != "all" and not re.match(r"^(eth\d+|lo)$", iface.strip()):
        return f"Invalid interface '{iface}'. Example: 'eth1', 'eth2', 'all'."
    link_cmd = "ip -s link show" if iface == "all" else f"ip -s link show dev {iface.strip()}"
    rc, out = docker_exec(
        node,
        [
            "sh",
            "-c",
            # Hosts do not ship tc; keep their data-plane report useful instead
            # of turning the missing optional utility into a tool-level rc=127.
            f'echo "-- ip -o addr --"; ip -o addr show; echo "-- ip -s link --"; {link_cmd}; '
            'echo "-- tc qdisc --"; if command -v tc >/dev/null 2>&1; then tc qdisc show; '
            'else echo "tc not installed on this node"; fi',
        ],
    )
    # Keep the complete data-plane report. The old 3400-char cap cut off
    # eth1's link state on R1 in the healthy 10-router lab.
    return f"[interface status on {node} ({iface}) | rc={rc}]\n{_truncate(out, 12000)}"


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
            "description": f"Run ICMP ping (3 packets) from a source node (H1, H2, {ROUTER_RANGE}) to a destination IPv4 address.",
            "parameters": {
                "type": "object",
                "properties": {
                    "src": {"type": "string", "description": f"Source node (H1, H2, {ROUTER_RANGE})"},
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
            "description": f"Run traceroute (-n, max 10 hops) from a source node (H1, H2, {ROUTER_RANGE}) to a destination IPv4 address.",
            "parameters": {
                "type": "object",
                "properties": {
                    "src": {"type": "string", "description": f"Source node (H1, H2, {ROUTER_RANGE})"},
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
            "description": f"Show the IPv4 routing table on a router ({ROUTER_RANGE}) or host (H1, H2).",
            "parameters": {
                "type": "object",
                "properties": {"node": {"type": "string", "description": f"Node name ({ROUTER_RANGE}, H1, H2)"}},
                "required": ["node"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "tool_show_ip_ospf_neighbor",
            "description": f"Show OSPF neighbor adjacencies and states on a router ({ROUTER_RANGE}).",
            "parameters": {
                "type": "object",
                "properties": {"node": {"type": "string", "description": f"Router name ({ROUTER_RANGE})"}},
                "required": ["node"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "tool_show_ip_bgp_summary",
            "description": f"Show BGP neighbor summary and prefixes received/sent on a router ({ROUTER_RANGE}).",
            "parameters": {
                "type": "object",
                "properties": {"node": {"type": "string", "description": f"Router name ({ROUTER_RANGE})"}},
                "required": ["node"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "tool_show_running_config",
            "description": f"Show FRR running configuration and iptables rules on a router ({ROUTER_RANGE}).",
            "parameters": {
                "type": "object",
                "properties": {
                    "node": {"type": "string", "description": f"Router name ({ROUTER_RANGE})"},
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
                    "node": {"type": "string", "description": f"Node name ({ROUTER_RANGE}, H1, H2)"},
                    "iface": {"type": "string", "description": "Interface name (eth1, eth2, eth3, lo, or all)", "default": "all"},
                },
                "required": ["node"],
            },
        },
    },
]
