"""Parametric Containerlab topology generator for NT539.R11 - D3.

The original 6-router core (R1..R6) is preserved byte-for-byte, including all
interfaces, OSPF costs, eBGP sessions and the primary/backup paths used by the
40 fault-injection cases. For larger scales, OSPF-only aggregation/access
routers are attached to the core routers in two independent trees:

* AS 65001 (Site A): extra sites hang off R2 / R3, the ASBRs of AS 65001.
* AS 65002 (Site B): extra sites hang off R4 / R5, the ASBRs of AS 65002.

Extra routers never run eBGP and never bridge the two ASes, so they cannot
create an alternate cross-AS path around the core fault cases. A site has one
aggregation router and up to 8 access routers. With this fan-out:

* 10 routers  -> 2 extra per AS  -> 1 site per AS (1 aggregation + 1 access)
* 70 routers  -> 32 extra per AS -> 4 sites per AS (1 aggregation + 7 access)
* 150 routers -> 72 extra per AS -> 8 sites per AS (1 aggregation + 8 access)

Addressing plan for extra routers:
* Loopback / router-id of Rk: k.k.k.k/32 (k = 7..254).
* Extra point-to-point links: /30 subnets taken sequentially from
  10.128.1.0/30, 10.128.2.0/30, ... (10.129.x.0/30 after 256 links).
  Anchors get .1, aggregation/access child gets .2; aggregation side gets .1
  on aggregation-to-access links.
"""

from __future__ import annotations

import json
import math
from typing import Any, Dict, List

LAB_NAME = "nt539-d3-lab"
FRR_IMAGE = "nt539-frr:10.3.1"
HOST1_IMAGE = "alpine:3.20"
HOST2_IMAGE = "nginx:alpine"
MIN_ROUTERS = 6
MAX_ROUTERS = 254

DAEMONS_CONF = """zebra=yes
bgpd=yes
ospfd=yes
ospf6d=no
ripd=no
ripngd=no
isisd=no
pimd=no
ldpd=no
nhrpd=no
eigrpd=no
babeld=no
sharpd=no
pbrd=no
bfdd=no
fabricd=no
vrrpd=no
pathd=no
staticd=yes

vtysh_enable=yes
zebra_options="  -A 127.0.0.1 -s 90000000"
bgpd_options="   -A 127.0.0.1"
ospfd_options="  -A 127.0.0.1"
staticd_options="-A 127.0.0.1"
"""


def _iface(ip: str, peer: str, description: str, cost: int | None = None,
           protocol: str | None = None) -> Dict[str, Any]:
    rec: Dict[str, Any] = {"ip": ip, "peer": peer, "_description": description}
    if cost is not None:
        rec["ospf_cost"] = cost
    if protocol is not None:
        rec["protocol"] = protocol
    return rec


def _network_of(ip: str) -> str:
    address, _prefix = ip.split("/")
    octets = [int(x) for x in address.split(".")]
    if "/" + ip.split("/")[1] == "/32":
        return ip
    if ip.endswith("/30"):
        # /30 links always start at .0 in this addressing plan (.1/.2 used).
        return f"{octets[0]}.{octets[1]}.{octets[2]}.0/30"
    if ip.endswith("/24"):
        return f"{octets[0]}.{octets[1]}.{octets[2]}.0/24"
    raise ValueError(f"Unsupported prefix length in {ip}")


def _core_routers() -> Dict[str, Dict[str, Any]]:
    """Literal transcription of the original six-router lab."""
    return {
        "R1": {
            "as": 65001, "ospf_area": "0", "router_id": "1.1.1.1",
            "role": "Access Router (Site A)",
            "interfaces": {
                "eth1": _iface("10.1.1.1/24", "H1:eth1", "Link-to-H1"),
                "eth2": _iface("10.12.0.1/30", "R2:eth1", "Link-to-R2-Primary", cost=10),
                "eth3": _iface("10.13.0.1/30", "R3:eth1", "Link-to-R3-Backup", cost=100),
            },
            "_passive": ["eth1"],
        },
        "R2": {
            "as": 65001, "ospf_area": "0", "router_id": "2.2.2.2",
            "role": "Border/Core Router Primary (Site A)",
            "interfaces": {
                "eth1": _iface("10.12.0.2/30", "R1:eth2", "Link-to-R1", cost=10),
                "eth2": _iface("10.23.0.1/30", "R3:eth2", "Link-to-R3", cost=20),
                "eth3": _iface("10.24.0.1/30", "R4:eth1", "eBGP-to-R4", protocol="eBGP (peer AS 65002)"),
            },
            "_redistribute": "redistribute bgp metric 10",
            "_bgp": {"neighbor": "10.24.0.2", "remote_as": 65002, "networks": ["10.1.1.0/24"]},
        },
        "R3": {
            "as": 65001, "ospf_area": "0", "router_id": "3.3.3.3",
            "role": "Border/Core Router Backup (Site A)",
            "interfaces": {
                "eth1": _iface("10.13.0.2/30", "R1:eth3", "Link-to-R1", cost=100),
                "eth2": _iface("10.23.0.2/30", "R2:eth2", "Link-to-R2", cost=20),
                "eth3": _iface("10.35.0.1/30", "R5:eth1", "eBGP-to-R5", protocol="eBGP (peer AS 65002)"),
            },
            "_redistribute": "redistribute bgp metric 100",
            "_bgp": {"neighbor": "10.35.0.2", "remote_as": 65002, "networks": ["10.1.1.0/24"]},
        },
        "R4": {
            "as": 65002, "ospf_area": "0", "router_id": "4.4.4.4",
            "role": "Border/Core Router Primary (Site B)",
            "interfaces": {
                "eth1": _iface("10.24.0.2/30", "R2:eth3", "eBGP-to-R2", protocol="eBGP (peer AS 65001)"),
                "eth2": _iface("10.45.0.1/30", "R5:eth2", "Link-to-R5", cost=20),
                "eth3": _iface("10.46.0.1/30", "R6:eth1", "Link-to-R6-Primary", cost=10),
            },
            "_redistribute": "redistribute bgp metric 10",
            "_bgp": {"neighbor": "10.24.0.1", "remote_as": 65001, "networks": ["10.2.2.0/24"]},
        },
        "R5": {
            "as": 65002, "ospf_area": "0", "router_id": "5.5.5.5",
            "role": "Border/Core Router Backup (Site B)",
            "interfaces": {
                "eth1": _iface("10.35.0.2/30", "R3:eth3", "eBGP-to-R3", protocol="eBGP (peer AS 65001)"),
                "eth2": _iface("10.45.0.2/30", "R4:eth2", "Link-to-R4", cost=20),
                "eth3": _iface("10.56.0.1/30", "R6:eth2", "Link-to-R6-Backup", cost=100),
            },
            "_redistribute": "redistribute bgp metric 100",
            "_bgp": {"neighbor": "10.35.0.1", "remote_as": 65001, "networks": ["10.2.2.0/24"]},
        },
        "R6": {
            "as": 65002, "ospf_area": "0", "router_id": "6.6.6.6",
            "role": "Access/Server Edge Router (Site B)",
            "interfaces": {
                "eth1": _iface("10.46.0.2/30", "R4:eth3", "Link-to-R4-Primary", cost=10),
                "eth2": _iface("10.56.0.2/30", "R5:eth3", "Link-to-R5-Backup", cost=100),
                "eth3": _iface("10.2.2.1/24", "H2:eth1", "Link-to-H2"),
            },
            "_passive": ["eth3"],
        },
    }


CORE_LINKS = [
    ["H1:eth1", "R1:eth1"],
    ["R1:eth2", "R2:eth1"],
    ["R1:eth3", "R3:eth1"],
    ["R2:eth2", "R3:eth2"],
    ["R2:eth3", "R4:eth1"],
    ["R3:eth3", "R5:eth1"],
    ["R4:eth2", "R5:eth2"],
    ["R4:eth3", "R6:eth1"],
    ["R5:eth3", "R6:eth2"],
    ["R6:eth3", "H2:eth1"],
]


def link_subnet(index: int) -> str:
    """Return the /30 subnet for a 1-based extra link index."""
    if index < 1:
        raise ValueError("link index starts at 1")
    second = 128 + (index - 1) // 256
    third = (index - 1) % 256 + 1
    if second > 254:
        raise ValueError("extra link address space exhausted")
    return f"10.{second}.{third}.0/30"


def _extra_router(k: int) -> Dict[str, Any]:
    return {
        "as": 0, "ospf_area": "0", "router_id": f"{k}.{k}.{k}.{k}",
        "role": "", "interfaces": {},
    }


def build_topology(router_count: int) -> Dict[str, Any]:
    """Build configs, Containerlab YAML and metadata for N routers (6..254)."""
    n = int(router_count)
    if n < MIN_ROUTERS or n > MAX_ROUTERS:
        raise ValueError(f"router_count must be in [{MIN_ROUTERS}, {MAX_ROUTERS}], got {n}")

    routers = _core_routers()
    links: List[List[str]] = [list(x) for x in CORE_LINKS]
    extra_sites: List[Dict[str, Any]] = []
    link_counter = 0
    extra_numbers = list(range(7, n + 1))
    half = len(extra_numbers) // 2
    groups = [
        ("A", 65001, extra_numbers[:half], ["R2", "R3"]),
        ("B", 65002, extra_numbers[half:], ["R4", "R5"]),
    ]

    def next_link() -> int:
        nonlocal link_counter
        link_counter += 1
        return link_counter

    def next_iface(router: Dict[str, Any]) -> str:
        return f"eth{len(router['interfaces']) + 1}"

    for site_letter, asn, members, anchors in groups:
        if not members:
            continue
        site_count = math.ceil(len(members) / 9)
        base, rem = divmod(len(members), site_count)
        cursor = 0
        for site_index in range(site_count):
            size = base + (1 if site_index < rem else 0)
            chunk = members[cursor:cursor + size]
            cursor += size
            agg_id = chunk[0]
            access_ids = chunk[1:]
            anchor_id = anchors[site_index % len(anchors)]
            agg = _extra_router(agg_id)
            agg["as"] = asn
            agg["role"] = f"Aggregation Router (Site {site_letter}{site_index + 1})"

            # Anchor <-> aggregation uplink
            idx = next_link()
            subnet = link_subnet(idx)
            base_ip = subnet.rsplit(".", 1)[0]
            anchor = routers[anchor_id]
            anchor_if = next_iface(anchor)
            anchor["interfaces"][anchor_if] = _iface(
                f"{base_ip}.1/30", f"R{agg_id}:eth1", f"Link-to-R{agg_id}", cost=10
            )
            agg["interfaces"]["eth1"] = _iface(
                f"{base_ip}.2/30", f"{anchor_id}:{anchor_if}", f"Link-to-R{anchor_id}", cost=10
            )
            links.append([f"{anchor_id}:{anchor_if}", f"R{agg_id}:eth1"])

            # Aggregation <-> access leaves
            for access_id in access_ids:
                idx = next_link()
                subnet = link_subnet(idx)
                base_ip = subnet.rsplit(".", 1)[0]
                agg_if = next_iface(agg)
                agg["interfaces"][agg_if] = _iface(
                    f"{base_ip}.1/30", f"R{access_id}:eth1", f"Link-to-R{access_id}", cost=20
                )
                access = _extra_router(access_id)
                access["as"] = asn
                access["role"] = f"Access Router (Site {site_letter}{site_index + 1})"
                access["interfaces"]["eth1"] = _iface(
                    f"{base_ip}.2/30", f"R{agg_id}:{agg_if}", f"Link-to-R{agg_id}", cost=20
                )
                links.append([f"R{agg_id}:{agg_if}", f"R{access_id}:eth1"])
                routers[f"R{access_id}"] = access

            routers[f"R{agg_id}"] = agg
            extra_sites.append({
                "site": f"{site_letter}{site_index + 1}",
                "as": asn,
                "aggregation_router": f"R{agg_id}",
                "anchor": f"{anchor_id}:{anchor_if}",
                "access_routers": [f"R{x}" for x in access_ids],
            })

    # Ensure router ordering R1..RN in output structures.
    ordered_routers = {f"R{k}": routers[f"R{k}"] for k in range(1, n + 1)}

    configs: Dict[str, str] = {}
    for name, rec in ordered_routers.items():
        configs[f"configs/{name}.conf"] = render_frr_config(name, rec)

    metadata = build_metadata(n, ordered_routers, extra_sites)
    yaml_text = render_clab_yaml_with_links(n, links)
    return {
        "router_count": n,
        "configs": configs,
        "daemons": DAEMONS_CONF,
        "metadata": metadata,
        "yaml": yaml_text,
        "links": links,
        "extra_links": link_counter,
        "extra_sites": extra_sites,
    }


def render_frr_config(name: str, rec: Dict[str, Any]) -> str:
    lines: List[str] = [
        "frr version 10.3.1",
        "frr defaults traditional",
        f"hostname {name}",
        "log syslog informational",
        "service integrated-vtysh-config",
        "!",
        "ip forwarding",
        "!",
        "interface lo",
        f" ip address {rec['router_id']}/32",
        "!",
    ]
    for iface_name, iface in rec["interfaces"].items():
        lines.append(f"interface {iface_name}")
        if iface.get("_description"):
            lines.append(f" description {iface['_description']}")
        lines.append(f" ip address {iface['ip']}")
        if "ospf_cost" in iface:
            lines.append(" ip ospf network point-to-point")
            lines.append(f" ip ospf cost {iface['ospf_cost']}")
        lines.append("!")

    area = rec.get("ospf_area", "0")
    lines.append("router ospf")
    lines.append(f" ospf router-id {rec['router_id']}")
    for passive in rec.get("_passive", []):
        lines.append(f" passive-interface {passive}")
    network_lines = [f" network {rec['router_id']}/32 area {area}"]
    for iface in rec["interfaces"].values():
        if str(iface.get("protocol", "")).startswith("eBGP"):
            continue
        network_lines.append(f" network {_network_of(iface['ip'])} area {area}")
    lines.extend(network_lines)
    if rec.get("_redistribute"):
        lines.append(f" {rec['_redistribute']}")
    lines.append("!")

    bgp = rec.get("_bgp")
    if bgp:
        lines.append(f"router bgp {rec['as']}")
        lines.append(f" bgp router-id {rec['router_id']}")
        lines.append(" no bgp ebgp-requires-policy")
        lines.append(f" neighbor {bgp['neighbor']} remote-as {bgp['remote_as']}")
        lines.append(" !")
        lines.append(" address-family ipv4 unicast")
        for prefix in bgp["networks"]:
            lines.append(f"  network {prefix}")
        lines.append(" exit-address-family")
        lines.append("!")

    lines.extend(["line vty", "!", ""])
    return "\n".join(lines)


def _public_router(rec: Dict[str, Any]) -> Dict[str, Any]:
    out: Dict[str, Any] = {
        "as": rec["as"],
        "ospf_area": rec.get("ospf_area", "0"),
        "router_id": rec["router_id"],
        "role": rec.get("role", ""),
        "interfaces": {},
    }
    for iface_name, iface in rec["interfaces"].items():
        pub: Dict[str, Any] = {"ip": iface["ip"], "peer": iface["peer"]}
        if "ospf_cost" in iface:
            pub["ospf_cost"] = iface["ospf_cost"]
        if "protocol" in iface:
            pub["protocol"] = iface["protocol"]
        out["interfaces"][iface_name] = pub
    return out


def build_metadata(n: int, ordered_routers: Dict[str, Dict[str, Any]],
                   extra_sites: List[Dict[str, Any]]) -> Dict[str, Any]:
    hosts = {
        "H1": {"ip": "10.1.1.10/24", "gateway": "10.1.1.1", "connected_to": "R1:eth1", "role": "Client Host"},
        "H2": {"ip": "10.2.2.20/24", "gateway": "10.2.2.1", "connected_to": "R6:eth3", "role": "HTTP Server (port 80)"},
    }
    return {
        "lab_name": LAB_NAME,
        "router_count": n,
        "topology_style": "Core R1-R6 (two ASes, OSPF + eBGP) + OSPF-only aggregation/access trees attached to ASBRs",
        "hosts": hosts,
        "routers": {name: _public_router(rec) for name, rec in ordered_routers.items()},
        "extra_sites": extra_sites,
        "addressing": {
            "extra_loopbacks": "Rk loopback / router-id = k.k.k.k/32",
            "extra_links": "sequential /30 from 10.128.1.0/30; anchors/aggregation side = .1, child = .2",
            "extra_routing": "OSPF area 0 only; no eBGP on R7..RN; anchor-to-aggregation OSPF cost 10, aggregation-to-access cost 20",
        },
        "primary_path": "H1 -> R1 -> R2 -> R4 -> R6 -> H2",
        "backup_path": "H1 -> R1 -> R3 -> R5 -> R6 -> H2",
    }


def render_clab_yaml_with_links(n: int, links: List[List[str]]) -> str:
    lines: List[str] = [f"name: {LAB_NAME}", "", "topology:", "  nodes:"]
    for k in range(1, n + 1):
        name = f"R{k}"
        lines.extend([
            f"    {name}:",
            "      kind: linux",
            f"      image: {FRR_IMAGE}",
            "      binds:",
            "        - configs/daemons:/etc/frr/daemons",
            f"        - configs/{name}.conf:/etc/frr/frr.conf",
        ])
    lines.extend([
        "    H1:",
        "      kind: linux",
        f"      image: {HOST1_IMAGE}",
        "      exec:",
        "        - ip addr add 10.1.1.10/24 dev eth1",
        "        - ip route del default",
        "        - ip route add default via 10.1.1.1",
        "    H2:",
        "      kind: linux",
        f"      image: {HOST2_IMAGE}",
        "      exec:",
        "        - ip addr add 10.2.2.20/24 dev eth1",
        "        - ip route del default",
        "        - ip route add default via 10.2.2.1",
        "",
        "  links:",
    ])
    for a, b in links:
        lines.append(f'    - endpoints: ["{a}", "{b}"]')
    lines.append("")
    return "\n".join(lines)


def render_topology_digest(meta: Dict[str, Any]) -> str:
    """Compact text prompt (~2-4 KB) preserving every device name."""
    n = int(meta.get("router_count") or len(meta.get("routers", {})))
    routers: Dict[str, Any] = meta["routers"]
    lines: List[str] = [
        f"Network topology (Containerlab + FRRouting): {n} routers R1-R{n} plus 2 hosts H1-H2, two ASes.",
        "Hosts: H1 10.1.1.10/24 gw 10.1.1.1 (Client Host, link H1:eth1-R1:eth1); "
        "H2 10.2.2.20/24 gw 10.2.2.1 (HTTP Server port 80, link R6:eth3-H2:eth1).",
        f"Active path: {meta.get('primary_path')} | Backup path: {meta.get('backup_path')}.",
        "Core routers (OSPF area 0; R2/R3 redistribute BGP into OSPF metric 10/100; R4/R5 metric 10/100):",
    ]
    for k in range(1, min(7, n + 1)):
        rec = routers[f"R{k}"]
        if_parts = []
        for iface_name, iface in rec["interfaces"].items():
            part = f"{iface_name}={iface['ip']}->{iface['peer']}"
            if "ospf_cost" in iface:
                part += f"(cost {iface['ospf_cost']})"
            if iface.get("protocol"):
                part += f"[{iface['protocol']}]"
            if_parts.append(part)
        bgp_txt = ""
        if rec["as"] in (65001, 65002) and k in (2, 3, 4, 5):
            bgp_txt = "; eBGP neighbor across AS"
        lines.append(f"- R{k}: AS{rec['as']}, lo {rec['router_id']}/32, {rec['role']}; "
                     + "; ".join(if_parts) + bgp_txt)
    if n > 6:
        lines.append(
            "Additional OSPF-only routers (area 0, no eBGP; loopback/router-id Rk = k.k.k.k/32). "
            "Sites attach only inside one AS, so they do not create an alternate cross-AS path:"
        )
        for site in meta.get("extra_sites", []):
            agg = site["aggregation_router"]
            agg_rec = routers[agg]
            agg_uplink = agg_rec["interfaces"].get("eth1", {})
            access = site["access_routers"]
            access_txt = (f"access {access[0]}..{access[-1]} ({len(access)} routers, each eth1 uplink to {agg})"
                          if access else "no access leaves")
            lines.append(
                f"- Site {site['site']} (AS{site['as']}): aggregation {agg} uplink eth1={agg_uplink.get('ip')} -> "
                f"{site['anchor']}; {access_txt}."
            )
    lines.append(
        "All extra links are /30 in 10.128.0.0/16 (10.128.1.0/30, 10.128.2.0/30, ...). "
        "Extra routers only run OSPF; they are not ASBRs and do not advertise BGP."
    )
    return "\n".join(lines)


def write_lab(output_dir: str, router_count: int) -> Dict[str, Any]:
    from pathlib import Path

    root = Path(output_dir)
    topo = build_topology(router_count)
    configs_dir = root / "configs"
    configs_dir.mkdir(parents=True, exist_ok=True)
    # Remove stale generated router configs (never touch unrelated files).
    for old in configs_dir.glob("R*.conf"):
        old.unlink()
    yaml_text = topo["yaml"]
    for rel, content in topo["configs"].items():
        (root / rel).write_text(content, encoding="utf-8", newline="\n")
    (configs_dir / "daemons").write_text(DAEMONS_CONF, encoding="utf-8", newline="\n")
    (configs_dir / "topology_metadata.json").write_text(
        json.dumps(topo["metadata"], indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
    )
    (root / "topology.clab.yml").write_text(yaml_text, encoding="utf-8", newline="\n")
    return topo
