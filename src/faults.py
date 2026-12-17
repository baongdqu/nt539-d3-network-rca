from dataclasses import dataclass
from typing import Callable, List, Tuple
from src.lab_exec import docker_exec


@dataclass
class FaultCase:
    case_id: str
    category: str
    subcategory: str
    symptom: str
    faulty_device: str
    ground_truth_explanation: str
    evidence_commands: List[str]
    recommended_fix: str
    inject_fn: Callable[[], None]
    revert_fn: Callable[[], None]
    verify_cmd: Tuple[str, List[str], int]
    verify_mode: str = "ping_fail"  # ping_fail | http_fail | loss_high


def _vtysh_cfg(node: str, cmds: List[str]) -> None:
    full_args = ["vtysh", "-c", "configure terminal"]
    for c in cmds:
        full_args.extend(["-c", c])
    docker_exec(node, full_args)


def _maint_backup(down: bool) -> None:
    docker_exec("R3", ["ip", "link", "set", "eth3", "down" if down else "up"])


def _maint_primary(down: bool) -> None:
    docker_exec("R2", ["ip", "link", "set", "eth3", "down" if down else "up"])


def _maint_r1_r3(down: bool) -> None:
    docker_exec("R1", ["ip", "link", "set", "eth3", "down" if down else "up"])


def _maint_r5_r6(down: bool) -> None:
    docker_exec("R5", ["ip", "link", "set", "eth3", "down" if down else "up"])


def _maint_r1_r2(down: bool) -> None:
    docker_exec("R1", ["ip", "link", "set", "eth2", "down" if down else "up"])


def get_all_fault_cases() -> List[FaultCase]:
    cases: List[FaultCase] = []

    # ==================== 1. PHYSICAL / LINK (8 cases) ====================
    cases.append(FaultCase(
        case_id="PHY-01",
        category="Physical_Link",
        subcategory="Link_Down",
        symptom="Incident Alert: Host H1 (10.1.1.10) cannot reach Server H2 (10.2.2.20) via ICMP ping or HTTP port 80.",
        faulty_device="R1",
        ground_truth_explanation="Interface eth1 on R1 (link to H1) is physically/administratively DOWN.",
        evidence_commands=["R1: check_interface_status(eth1)"],
        recommended_fix="Bring interface eth1 on R1 up: ip link set eth1 up.",
        inject_fn=lambda: docker_exec("R1", ["ip", "link", "set", "eth1", "down"]),
        revert_fn=lambda: docker_exec("R1", ["ip", "link", "set", "eth1", "up"]),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="PHY-02",
        category="Physical_Link",
        subcategory="Link_Down",
        symptom="Incident Alert: End-to-end connectivity from H1 (10.1.1.10) to Server H2 (10.2.2.20) is completely down (ping & HTTP fail).",
        faulty_device="R6",
        ground_truth_explanation="Interface eth3 on R6 (link to H2) is DOWN.",
        evidence_commands=["R6: check_interface_status(eth3)"],
        recommended_fix="Bring interface eth3 on R6 up: ip link set eth3 up.",
        inject_fn=lambda: docker_exec("R6", ["ip", "link", "set", "eth3", "down"]),
        revert_fn=lambda: docker_exec("R6", ["ip", "link", "set", "eth3", "up"]),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="PHY-03",
        category="Physical_Link",
        subcategory="Packet_Loss",
        symptom="Incident Alert: Monitoring reports severe (~60%) packet loss between H1 (10.1.1.10) and H2 (10.2.2.20), causing intermittent HTTP timeouts.",
        faulty_device="R2",
        ground_truth_explanation="Interface eth1 on R2 has tc netem 60% packet loss configured.",
        evidence_commands=["R2: check_interface_status(eth1)"],
        recommended_fix="Remove tc netem qdisc on R2 eth1: tc qdisc del dev eth1 root.",
        inject_fn=lambda: docker_exec("R2", ["tc", "qdisc", "replace", "dev", "eth1", "root", "netem", "loss", "60%"]),
        revert_fn=lambda: docker_exec("R2", ["tc", "qdisc", "del", "dev", "eth1", "root"]),
        verify_cmd=("H1", ["ping", "-c", "10", "-i", "0.1", "-W", "1", "10.2.2.20"], 0),
        verify_mode="loss_high",
    ))
    cases.append(FaultCase(
        case_id="PHY-04",
        category="Physical_Link",
        subcategory="Packet_Loss",
        symptom="Incident Alert: Users on H1 (10.1.1.10) experience ~70% packet loss and sluggish HTTP responses to H2 (10.2.2.20).",
        faulty_device="R4",
        ground_truth_explanation="Interface eth3 on R4 (link to R6) has tc netem 70% packet loss.",
        evidence_commands=["R4: check_interface_status(eth3)"],
        recommended_fix="Remove tc netem qdisc on R4 eth3: tc qdisc del dev eth3 root.",
        inject_fn=lambda: docker_exec("R4", ["tc", "qdisc", "replace", "dev", "eth3", "root", "netem", "loss", "70%"]),
        revert_fn=lambda: docker_exec("R4", ["tc", "qdisc", "del", "dev", "eth3", "root"]),
        verify_cmd=("H1", ["ping", "-c", "10", "-i", "0.1", "-W", "1", "10.2.2.20"], 0),
        verify_mode="loss_high",
    ))
    cases.append(FaultCase(
        case_id="PHY-05",
        category="Physical_Link",
        subcategory="Packet_Loss",
        symptom="Incident Alert: High packet loss (~60%) detected on traffic from H1 (10.1.1.10) to Server H2 (10.2.2.20).",
        faulty_device="R2",
        ground_truth_explanation="Interface eth3 on R2 (eBGP link to R4) has tc netem 60% packet loss.",
        evidence_commands=["R2: check_interface_status(eth3)"],
        recommended_fix="Remove tc netem qdisc on R2 eth3: tc qdisc del dev eth3 root.",
        inject_fn=lambda: docker_exec("R2", ["tc", "qdisc", "replace", "dev", "eth3", "root", "netem", "loss", "60%"]),
        revert_fn=lambda: docker_exec("R2", ["tc", "qdisc", "del", "dev", "eth3", "root"]),
        verify_cmd=("H1", ["ping", "-c", "10", "-i", "0.1", "-W", "1", "10.2.2.20"], 0),
        verify_mode="loss_high",
    ))
    cases.append(FaultCase(
        case_id="PHY-06",
        category="Physical_Link",
        subcategory="Packet_Loss",
        symptom="Incident Alert: H1 (10.1.1.10) experiences ~60% packet loss when communicating with H2 (10.2.2.20).",
        faulty_device="R1",
        ground_truth_explanation="Interface eth2 on R1 (primary link to R2) has tc netem 60% packet loss.",
        evidence_commands=["R1: check_interface_status(eth2)"],
        recommended_fix="Remove tc netem qdisc on R1 eth2: tc qdisc del dev eth2 root.",
        inject_fn=lambda: docker_exec("R1", ["tc", "qdisc", "replace", "dev", "eth2", "root", "netem", "loss", "60%"]),
        revert_fn=lambda: docker_exec("R1", ["tc", "qdisc", "del", "dev", "eth2", "root"]),
        verify_cmd=("H1", ["ping", "-c", "10", "-i", "0.1", "-W", "1", "10.2.2.20"], 0),
        verify_mode="loss_high",
    ))
    cases.append(FaultCase(
        case_id="PHY-07",
        category="Physical_Link",
        subcategory="Packet_Loss",
        symptom="Incident Alert: Packet loss (~65%) observed on end-to-end probes from H1 (10.1.1.10) to H2 (10.2.2.20).",
        faulty_device="R6",
        ground_truth_explanation="Interface eth1 on R6 (link to R4) has tc netem 65% packet loss.",
        evidence_commands=["R6: check_interface_status(eth1)"],
        recommended_fix="Remove tc netem qdisc on R6 eth1: tc qdisc del dev eth1 root.",
        inject_fn=lambda: docker_exec("R6", ["tc", "qdisc", "replace", "dev", "eth1", "root", "netem", "loss", "65%"]),
        revert_fn=lambda: docker_exec("R6", ["tc", "qdisc", "del", "dev", "eth1", "root"]),
        verify_cmd=("H1", ["ping", "-c", "10", "-i", "0.1", "-W", "1", "10.2.2.20"], 0),
        verify_mode="loss_high",
    ))
    cases.append(FaultCase(
        case_id="PHY-08",
        category="Physical_Link",
        subcategory="Link_Down",
        symptom="Incident Alert: H1 (10.1.1.10) cannot reach H2 (10.2.2.20). Note: Primary border link R2-R4 is in scheduled maintenance (down).",
        faulty_device="R3",
        ground_truth_explanation="Interface eth3 on R3 (backup eBGP link to R5) is DOWN while primary R2-R4 is in maintenance.",
        evidence_commands=["R3: check_interface_status(eth3)"],
        recommended_fix="Bring interface eth3 on R3 up: ip link set eth3 up.",
        inject_fn=lambda: (_maint_primary(True), docker_exec("R3", ["ip", "link", "set", "eth3", "down"])),
        revert_fn=lambda: (docker_exec("R3", ["ip", "link", "set", "eth3", "up"]), _maint_primary(False)),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))

    # ==================== 2. OSPF ERROR (8 cases) ====================
    cases.append(FaultCase(
        case_id="OSPF-01",
        category="OSPF_Error",
        subcategory="Missing_Network",
        symptom="Incident Alert: Host H1 (10.1.1.10) cannot reach Server H2 (10.2.2.20) via ping or HTTP.",
        faulty_device="R1",
        ground_truth_explanation="Network 10.1.1.0/24 was removed from OSPF on R1 so Site A border routers do not learn H1's subnet.",
        evidence_commands=["R1: show running-config ospf"],
        recommended_fix="Add 'network 10.1.1.0/24 area 0' under router ospf on R1.",
        inject_fn=lambda: _vtysh_cfg("R1", ["router ospf", "no network 10.1.1.0/24 area 0"]),
        revert_fn=lambda: _vtysh_cfg("R1", ["router ospf", "network 10.1.1.0/24 area 0"]),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="OSPF-02",
        category="OSPF_Error",
        subcategory="Missing_Network",
        symptom="Incident Alert: Host H1 (10.1.1.10) lost all connectivity to Server H2 (10.2.2.20).",
        faulty_device="R6",
        ground_truth_explanation="Network 10.2.2.0/24 was removed from OSPF on R6 so Site B border routers do not learn H2's subnet.",
        evidence_commands=["R6: show running-config ospf"],
        recommended_fix="Add 'network 10.2.2.0/24 area 0' under router ospf on R6.",
        inject_fn=lambda: _vtysh_cfg("R6", ["router ospf", "no network 10.2.2.0/24 area 0"]),
        revert_fn=lambda: _vtysh_cfg("R6", ["router ospf", "network 10.2.2.0/24 area 0"]),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="OSPF-03",
        category="OSPF_Error",
        subcategory="Passive_Interface",
        symptom="Incident Alert: Host H1 (10.1.1.10) cannot reach Server H2 (10.2.2.20) (both ping and HTTP fail).",
        faulty_device="R1",
        ground_truth_explanation="R1 has passive-interface enabled on both eth2 and eth3, preventing OSPF adjacencies with R2 and R3.",
        evidence_commands=["R1: show ip ospf neighbor", "R1: show running-config ospf"],
        recommended_fix="Remove 'passive-interface eth2' and 'passive-interface eth3' under router ospf on R1.",
        inject_fn=lambda: (
            _vtysh_cfg("R1", ["router ospf", "passive-interface eth2", "passive-interface eth3"]),
            docker_exec("R1", ["sh", "-c", "ip link set eth2 down && ip link set eth3 down && ip link set eth2 up && ip link set eth3 up"]),
        ),
        revert_fn=lambda: _vtysh_cfg("R1", ["router ospf", "no passive-interface eth2", "no passive-interface eth3"]),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="OSPF-04",
        category="OSPF_Error",
        subcategory="Passive_Interface",
        symptom="Incident Alert: End-to-end traffic from H1 (10.1.1.10) to Server H2 (10.2.2.20) is unreachable.",
        faulty_device="R6",
        ground_truth_explanation="R6 has passive-interface enabled on both eth1 and eth2, blocking OSPF adjacencies with R4 and R5.",
        evidence_commands=["R6: show ip ospf neighbor", "R6: show running-config ospf"],
        recommended_fix="Remove 'passive-interface eth1' and 'passive-interface eth2' under router ospf on R6.",
        inject_fn=lambda: (
            _vtysh_cfg("R6", ["router ospf", "passive-interface eth1", "passive-interface eth2"]),
            docker_exec("R6", ["sh", "-c", "ip link set eth1 down && ip link set eth2 down && ip link set eth1 up && ip link set eth2 up"]),
        ),
        revert_fn=lambda: _vtysh_cfg("R6", ["router ospf", "no passive-interface eth1", "no passive-interface eth2"]),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="OSPF-05",
        category="OSPF_Error",
        subcategory="MTU_Mismatch",
        symptom="Incident Alert: H1 (10.1.1.10) cannot reach H2 (10.2.2.20). Note: Backup link R1-R3 is in scheduled maintenance (down).",
        faulty_device="R2",
        ground_truth_explanation="Interface eth1 on R2 has MTU 1400, mismatching R1 eth2 MTU 1500 and causing OSPF adjacency to stall in EXSTART.",
        evidence_commands=["R2: show ip ospf neighbor", "R2: check_interface_status(eth1)"],
        recommended_fix="Set R2 eth1 MTU back to 1500 (ip link set dev eth1 mtu 1500).",
        inject_fn=lambda: (_maint_r1_r3(True), docker_exec("R2", ["ip", "link", "set", "dev", "eth1", "mtu", "1400"]), _vtysh_cfg("R2", ["router ospf", "no network 10.12.0.0/30 area 0", "network 10.12.0.0/30 area 0"])),
        revert_fn=lambda: (docker_exec("R2", ["ip", "link", "set", "dev", "eth1", "mtu", "1500"]), _maint_r1_r3(False)),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="OSPF-06",
        category="OSPF_Error",
        subcategory="Wrong_Area",
        symptom="Incident Alert: H1 (10.1.1.10) cannot reach H2 (10.2.2.20). Note: Backup link R5-R6 is in scheduled maintenance (down).",
        faulty_device="R4",
        ground_truth_explanation="R4 configured network 10.46.0.0/30 in OSPF area 1 instead of area 0, mismatching R6.",
        evidence_commands=["R4: show ip ospf neighbor", "R4: show running-config ospf"],
        recommended_fix="Change network 10.46.0.0/30 on R4 from area 1 back to area 0.",
        inject_fn=lambda: (_maint_r5_r6(True), _vtysh_cfg("R4", ["router ospf", "no network 10.46.0.0/30 area 0", "network 10.46.0.0/30 area 1"])),
        revert_fn=lambda: (_vtysh_cfg("R4", ["router ospf", "no network 10.46.0.0/30 area 1", "network 10.46.0.0/30 area 0"]), _maint_r5_r6(False)),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="OSPF-07",
        category="OSPF_Error",
        subcategory="Timer_Mismatch",
        symptom="Incident Alert: H1 (10.1.1.10) cannot reach H2 (10.2.2.20). Note: Primary link R1-R2 is in scheduled maintenance (down).",
        faulty_device="R3",
        ground_truth_explanation="R3 eth1 has ip ospf hello-interval 25, mismatching R1 eth3 default hello-interval 10.",
        evidence_commands=["R3: show ip ospf neighbor", "R3: show running-config interface"],
        recommended_fix="Restore default OSPF hello-interval on R3 eth1: no ip ospf hello-interval.",
        inject_fn=lambda: (
            _maint_r1_r2(True),
            _vtysh_cfg("R3", ["interface eth1", "ip ospf hello-interval 25"]),
            docker_exec("R3", ["sh", "-c", "ip link set eth1 down && ip link set eth1 up"]),
        ),
        revert_fn=lambda: (_vtysh_cfg("R3", ["interface eth1", "no ip ospf hello-interval"]), _maint_r1_r2(False)),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="OSPF-08",
        category="OSPF_Error",
        subcategory="Missing_Redistribute",
        symptom="Incident Alert: H1 (10.1.1.10) cannot reach H2 (10.2.2.20). Note: Backup border link R3-R5 is in scheduled maintenance (down).",
        faulty_device="R2",
        ground_truth_explanation="R2 is missing 'redistribute bgp' inside router ospf, so BGP routes from R4 are not injected into Site A OSPF.",
        evidence_commands=["R2: show running-config ospf", "R1: show ip route"],
        recommended_fix="Add 'redistribute bgp metric 10' under router ospf on R2.",
        inject_fn=lambda: (_maint_backup(True), _vtysh_cfg("R2", ["router ospf", "no redistribute bgp"])),
        revert_fn=lambda: (_vtysh_cfg("R2", ["router ospf", "redistribute bgp metric 10"]), _maint_backup(False)),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))

    # ==================== 3. BGP ERROR (8 cases) ====================
    cases.append(FaultCase(
        case_id="BGP-01",
        category="BGP_Error",
        subcategory="Wrong_Remote_AS",
        symptom="Incident Alert: H1 (10.1.1.10) cannot reach H2 (10.2.2.20). Note: Backup border link R3-R5 is in scheduled maintenance (down).",
        faulty_device="R2",
        ground_truth_explanation="R2 configured neighbor 10.24.0.2 with wrong remote-as 65099 instead of 65002.",
        evidence_commands=["R2: show ip bgp summary", "R2: show running-config bgp"],
        recommended_fix="Set neighbor 10.24.0.2 remote-as 65002 on R2.",
        inject_fn=lambda: (_maint_backup(True), _vtysh_cfg("R2", ["router bgp 65001", "no neighbor 10.24.0.2", "neighbor 10.24.0.2 remote-as 65099"])),
        revert_fn=lambda: (_vtysh_cfg("R2", ["router bgp 65001", "no neighbor 10.24.0.2", "neighbor 10.24.0.2 remote-as 65002"]), _maint_backup(False)),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="BGP-02",
        category="BGP_Error",
        subcategory="Wrong_Remote_AS",
        symptom="Incident Alert: H1 (10.1.1.10) cannot ping or access HTTP on H2 (10.2.2.20). Note: Backup border link R3-R5 is in scheduled maintenance (down).",
        faulty_device="R4",
        ground_truth_explanation="R4 configured neighbor 10.24.0.1 with wrong remote-as 65099 instead of 65001.",
        evidence_commands=["R4: show ip bgp summary", "R4: show running-config bgp"],
        recommended_fix="Set neighbor 10.24.0.1 remote-as 65001 on R4.",
        inject_fn=lambda: (_maint_backup(True), _vtysh_cfg("R4", ["router bgp 65002", "no neighbor 10.24.0.1", "neighbor 10.24.0.1 remote-as 65099"])),
        revert_fn=lambda: (_vtysh_cfg("R4", ["router bgp 65002", "no neighbor 10.24.0.1", "neighbor 10.24.0.1 remote-as 65001"]), _maint_backup(False)),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="BGP-03",
        category="BGP_Error",
        subcategory="Wrong_Remote_AS",
        symptom="Incident Alert: H1 (10.1.1.10) cannot reach H2 (10.2.2.20). Note: Primary border link R2-R4 is in scheduled maintenance (down).",
        faulty_device="R3",
        ground_truth_explanation="R3 configured neighbor 10.35.0.2 with wrong remote-as 65099 instead of 65002.",
        evidence_commands=["R3: show ip bgp summary", "R3: show running-config bgp"],
        recommended_fix="Set neighbor 10.35.0.2 remote-as 65002 on R3.",
        inject_fn=lambda: (_maint_primary(True), _vtysh_cfg("R3", ["router bgp 65001", "no neighbor 10.35.0.2", "neighbor 10.35.0.2 remote-as 65099"])),
        revert_fn=lambda: (_vtysh_cfg("R3", ["router bgp 65001", "no neighbor 10.35.0.2", "neighbor 10.35.0.2 remote-as 65002"]), _maint_primary(False)),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="BGP-04",
        category="BGP_Error",
        subcategory="Wrong_Remote_AS",
        symptom="Incident Alert: H1 (10.1.1.10) lost connectivity to H2 (10.2.2.20). Note: Primary border link R2-R4 is in scheduled maintenance (down).",
        faulty_device="R5",
        ground_truth_explanation="R5 configured neighbor 10.35.0.1 with wrong remote-as 65099 instead of 65001.",
        evidence_commands=["R5: show ip bgp summary", "R5: show running-config bgp"],
        recommended_fix="Set neighbor 10.35.0.1 remote-as 65001 on R5.",
        inject_fn=lambda: (_maint_primary(True), _vtysh_cfg("R5", ["router bgp 65002", "no neighbor 10.35.0.1", "neighbor 10.35.0.1 remote-as 65099"])),
        revert_fn=lambda: (_vtysh_cfg("R5", ["router bgp 65002", "no neighbor 10.35.0.1", "neighbor 10.35.0.1 remote-as 65001"]), _maint_primary(False)),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="BGP-05",
        category="BGP_Error",
        subcategory="Neighbor_Shutdown",
        symptom="Incident Alert: H1 (10.1.1.10) cannot reach Server H2 (10.2.2.20). Note: Backup border link R3-R5 is in scheduled maintenance (down).",
        faulty_device="R2",
        ground_truth_explanation="BGP neighbor 10.24.0.2 on R2 is administratively shut down.",
        evidence_commands=["R2: show ip bgp summary", "R2: show running-config bgp"],
        recommended_fix="Run 'no neighbor 10.24.0.2 shutdown' under router bgp 65001 on R2.",
        inject_fn=lambda: (_maint_backup(True), _vtysh_cfg("R2", ["router bgp 65001", "neighbor 10.24.0.2 shutdown"])),
        revert_fn=lambda: (_vtysh_cfg("R2", ["router bgp 65001", "no neighbor 10.24.0.2 shutdown"]), _maint_backup(False)),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="BGP-06",
        category="BGP_Error",
        subcategory="TCP_179_Blocked",
        symptom="Incident Alert: H1 (10.1.1.10) cannot reach H2 (10.2.2.20). Note: Backup border link R3-R5 is in scheduled maintenance (down).",
        faulty_device="R4",
        ground_truth_explanation="R4 iptables INPUT chain drops TCP port 179, blocking eBGP session establishment with R2.",
        evidence_commands=["R4: show ip bgp summary", "R4: show running-config acl"],
        recommended_fix="Remove the iptables INPUT rules dropping TCP port 179 on R4.",
        inject_fn=lambda: (
            _maint_backup(True),
            docker_exec("R4", ["iptables", "-I", "INPUT", "1", "-p", "tcp", "--dport", "179", "-j", "DROP"]),
            docker_exec("R4", ["iptables", "-I", "INPUT", "1", "-p", "tcp", "--sport", "179", "-j", "DROP"]),
            _vtysh_cfg("R4", ["router bgp 65002", "neighbor 10.24.0.1 shutdown", "no neighbor 10.24.0.1 shutdown"]),
        ),
        revert_fn=lambda: (
            docker_exec("R4", ["iptables", "-D", "INPUT", "-p", "tcp", "--dport", "179", "-j", "DROP"]),
            docker_exec("R4", ["iptables", "-D", "INPUT", "-p", "tcp", "--sport", "179", "-j", "DROP"]),
            _maint_backup(False),
        ),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="BGP-07",
        category="BGP_Error",
        subcategory="Missing_Advertisement",
        symptom="Incident Alert: H1 (10.1.1.10) cannot ping or access HTTP on H2 (10.2.2.20). Note: Backup border link R3-R5 is in scheduled maintenance (down).",
        faulty_device="R2",
        ground_truth_explanation="R2 is missing 'network 10.1.1.0/24' under BGP IPv4 unicast.",
        evidence_commands=["R2: show ip bgp summary", "R2: show running-config bgp"],
        recommended_fix="Restore 'network 10.1.1.0/24' in R2 BGP address-family ipv4 unicast.",
        inject_fn=lambda: (_maint_backup(True), _vtysh_cfg("R2", ["router bgp 65001", "address-family ipv4 unicast", "no network 10.1.1.0/24"])),
        revert_fn=lambda: (_vtysh_cfg("R2", ["router bgp 65001", "address-family ipv4 unicast", "network 10.1.1.0/24"]), _maint_backup(False)),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="BGP-08",
        category="BGP_Error",
        subcategory="Wrong_Neighbor_IP",
        symptom="Incident Alert: H1 (10.1.1.10) cannot reach H2 (10.2.2.20). Note: Backup border link R3-R5 is in scheduled maintenance (down).",
        faulty_device="R4",
        ground_truth_explanation="R4 has BGP neighbor IP 10.24.0.99 instead of 10.24.0.1.",
        evidence_commands=["R4: show ip bgp summary", "R4: show running-config bgp"],
        recommended_fix="Replace neighbor 10.24.0.99 with neighbor 10.24.0.1 remote-as 65001 on R4.",
        inject_fn=lambda: (_maint_backup(True), _vtysh_cfg("R4", ["router bgp 65002", "no neighbor 10.24.0.1", "neighbor 10.24.0.99 remote-as 65001"])),
        revert_fn=lambda: (_vtysh_cfg("R4", ["router bgp 65002", "no neighbor 10.24.0.99", "neighbor 10.24.0.1 remote-as 65001"]), _maint_backup(False)),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))

    # ==================== 4. ACL ERROR (8 cases) ====================
    cases.append(FaultCase(
        case_id="ACL-01",
        category="ACL_Error",
        subcategory="ACL_Deny_ICMP",
        symptom="Incident Alert: Host H1 (10.1.1.10) cannot ping Server H2 (10.2.2.20), even though HTTP port 80 works normally.",
        faulty_device="R1",
        ground_truth_explanation="R1 iptables FORWARD chain has a rule dropping ICMP packets.",
        evidence_commands=["R1: show running-config acl"],
        recommended_fix="Delete the iptables FORWARD rule dropping ICMP on R1.",
        inject_fn=lambda: docker_exec("R1", ["iptables", "-I", "FORWARD", "1", "-p", "icmp", "-j", "DROP"]),
        revert_fn=lambda: docker_exec("R1", ["iptables", "-D", "FORWARD", "-p", "icmp", "-j", "DROP"]),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="ACL-02",
        category="ACL_Error",
        subcategory="ACL_Deny_HTTP",
        symptom="Incident Alert: Host H1 (10.1.1.10) can ping Server H2 (10.2.2.20), but HTTP requests to http://10.2.2.20:80 time out.",
        faulty_device="R6",
        ground_truth_explanation="R6 iptables FORWARD chain drops TCP destination port 80 traffic.",
        evidence_commands=["R6: show running-config acl"],
        recommended_fix="Delete the iptables FORWARD rule dropping TCP port 80 on R6.",
        inject_fn=lambda: docker_exec("R6", ["iptables", "-I", "FORWARD", "1", "-p", "tcp", "--dport", "80", "-j", "DROP"]),
        revert_fn=lambda: docker_exec("R6", ["iptables", "-D", "FORWARD", "-p", "tcp", "--dport", "80", "-j", "DROP"]),
        verify_cmd=("H1", ["wget", "-qO-", "-T", "2", "http://10.2.2.20:80"], 1),
        verify_mode="http_fail",
    ))
    cases.append(FaultCase(
        case_id="ACL-03",
        category="ACL_Error",
        subcategory="ACL_Rule_Shadowing",
        symptom="Incident Alert: Host H1 (10.1.1.10) cannot ping or access HTTP on Server H2 (10.2.2.20).",
        faulty_device="R2",
        ground_truth_explanation="R2 iptables FORWARD chain has a DROP rule for 10.1.1.0/24 -> 10.2.2.0/24 at line 1 shadowing the ACCEPT rule at line 2.",
        evidence_commands=["R2: show running-config acl"],
        recommended_fix="Delete the shadowing DROP rule at line 1 in R2 iptables FORWARD chain.",
        inject_fn=lambda: (
            docker_exec("R2", ["iptables", "-I", "FORWARD", "1", "-s", "10.1.1.0/24", "-d", "10.2.2.0/24", "-j", "ACCEPT"]),
            docker_exec("R2", ["iptables", "-I", "FORWARD", "1", "-s", "10.1.1.0/24", "-d", "10.2.2.0/24", "-j", "DROP"]),
        ),
        revert_fn=lambda: (
            docker_exec("R2", ["iptables", "-D", "FORWARD", "-s", "10.1.1.0/24", "-d", "10.2.2.0/24", "-j", "DROP"]),
            docker_exec("R2", ["iptables", "-D", "FORWARD", "-s", "10.1.1.0/24", "-d", "10.2.2.0/24", "-j", "ACCEPT"]),
        ),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="ACL-04",
        category="ACL_Error",
        subcategory="ACL_Rule_Shadowing",
        symptom="Incident Alert: Host H1 (10.1.1.10) can ping H2 (10.2.2.20), but HTTP port 80 connections time out.",
        faulty_device="R4",
        ground_truth_explanation="R4 iptables FORWARD chain has a DROP rule for TCP port 80 to 10.2.2.20 at line 1 shadowing the ACCEPT rule at line 2.",
        evidence_commands=["R4: show running-config acl"],
        recommended_fix="Delete the shadowing DROP rule for TCP port 80 at line 1 in R4 iptables FORWARD chain.",
        inject_fn=lambda: (
            docker_exec("R4", ["iptables", "-I", "FORWARD", "1", "-d", "10.2.2.20", "-p", "tcp", "--dport", "80", "-j", "ACCEPT"]),
            docker_exec("R4", ["iptables", "-I", "FORWARD", "1", "-d", "10.2.2.20", "-p", "tcp", "--dport", "80", "-j", "DROP"]),
        ),
        revert_fn=lambda: (
            docker_exec("R4", ["iptables", "-D", "FORWARD", "-d", "10.2.2.20", "-p", "tcp", "--dport", "80", "-j", "DROP"]),
            docker_exec("R4", ["iptables", "-D", "FORWARD", "-d", "10.2.2.20", "-p", "tcp", "--dport", "80", "-j", "ACCEPT"]),
        ),
        verify_cmd=("H1", ["wget", "-qO-", "-T", "2", "http://10.2.2.20:80"], 1),
        verify_mode="http_fail",
    ))
    cases.append(FaultCase(
        case_id="ACL-05",
        category="ACL_Error",
        subcategory="ACL_Deny_Host",
        symptom="Incident Alert: Host H1 (10.1.1.10) cannot reach Server H2 (10.2.2.20) via ICMP or HTTP.",
        faulty_device="R1",
        ground_truth_explanation="R1 iptables FORWARD chain drops all traffic sourced from 10.1.1.10.",
        evidence_commands=["R1: show running-config acl"],
        recommended_fix="Delete the iptables FORWARD DROP rule for source 10.1.1.10 on R1.",
        inject_fn=lambda: docker_exec("R1", ["iptables", "-I", "FORWARD", "1", "-s", "10.1.1.10", "-j", "DROP"]),
        revert_fn=lambda: docker_exec("R1", ["iptables", "-D", "FORWARD", "-s", "10.1.1.10", "-j", "DROP"]),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="ACL-06",
        category="ACL_Error",
        subcategory="ACL_Deny_Host",
        symptom="Incident Alert: Host H1 (10.1.1.10) fails to ping or open HTTP connections to Server H2 (10.2.2.20).",
        faulty_device="R6",
        ground_truth_explanation="R6 iptables FORWARD chain drops all traffic destined to 10.2.2.20.",
        evidence_commands=["R6: show running-config acl"],
        recommended_fix="Delete the iptables FORWARD DROP rule for destination 10.2.2.20 on R6.",
        inject_fn=lambda: docker_exec("R6", ["iptables", "-I", "FORWARD", "1", "-d", "10.2.2.20", "-j", "DROP"]),
        revert_fn=lambda: docker_exec("R6", ["iptables", "-D", "FORWARD", "-d", "10.2.2.20", "-j", "DROP"]),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="ACL-07",
        category="ACL_Error",
        subcategory="ACL_Deny_ICMP",
        symptom="Incident Alert: H1 can reach HTTP on H2, but ICMP ping fails. Note: Primary border link R2-R4 is in scheduled maintenance (down).",
        faulty_device="R3",
        ground_truth_explanation="R3 iptables FORWARD chain drops ICMP packets on the active backup path.",
        evidence_commands=["R3: show running-config acl"],
        recommended_fix="Delete the iptables FORWARD ICMP DROP rule on R3.",
        inject_fn=lambda: (_maint_primary(True), docker_exec("R3", ["iptables", "-I", "FORWARD", "1", "-p", "icmp", "-j", "DROP"])),
        revert_fn=lambda: (docker_exec("R3", ["iptables", "-D", "FORWARD", "-p", "icmp", "-j", "DROP"]), _maint_primary(False)),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="ACL-08",
        category="ACL_Error",
        subcategory="ACL_Deny_HTTP",
        symptom="Incident Alert: H1 can ping H2, but HTTP port 80 times out. Note: Primary border link R2-R4 is in scheduled maintenance (down).",
        faulty_device="R5",
        ground_truth_explanation="R5 iptables FORWARD chain drops TCP port 80 traffic on the active backup path.",
        evidence_commands=["R5: show running-config acl"],
        recommended_fix="Delete the iptables FORWARD TCP port 80 DROP rule on R5.",
        inject_fn=lambda: (_maint_primary(True), docker_exec("R5", ["iptables", "-I", "FORWARD", "1", "-p", "tcp", "--dport", "80", "-j", "DROP"])),
        revert_fn=lambda: (docker_exec("R5", ["iptables", "-D", "FORWARD", "-p", "tcp", "--dport", "80", "-j", "DROP"]), _maint_primary(False)),
        verify_cmd=("H1", ["wget", "-qO-", "-T", "2", "http://10.2.2.20:80"], 1),
        verify_mode="http_fail",
    ))

    # ==================== 5. INTERFACE / IP ERROR (8 cases) ====================
    cases.append(FaultCase(
        case_id="IFACE-01",
        category="Interface_IP_Error",
        subcategory="Wrong_IP",
        symptom="Incident Alert: Host H1 (10.1.1.10) has lost connectivity to Server H2 (10.2.2.20) (both ping and HTTP fail).",
        faulty_device="R1",
        ground_truth_explanation="R1 interface eth1 IP was misconfigured to 10.1.1.254/24 instead of 10.1.1.1/24.",
        evidence_commands=["R1: check_interface_status(eth1)"],
        recommended_fix="Reconfigure R1 eth1 IP address to 10.1.1.1/24.",
        inject_fn=lambda: _vtysh_cfg("R1", ["interface eth1", "no ip address 10.1.1.1/24", "ip address 10.1.1.254/24"]),
        revert_fn=lambda: _vtysh_cfg("R1", ["interface eth1", "no ip address 10.1.1.254/24", "ip address 10.1.1.1/24"]),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="IFACE-02",
        category="Interface_IP_Error",
        subcategory="Wrong_IP",
        symptom="Incident Alert: Host H1 (10.1.1.10) cannot ping or access HTTP on Server H2 (10.2.2.20).",
        faulty_device="R6",
        ground_truth_explanation="R6 interface eth3 IP was misconfigured to 10.2.2.254/24 instead of 10.2.2.1/24.",
        evidence_commands=["R6: check_interface_status(eth3)"],
        recommended_fix="Reconfigure R6 eth3 IP address to 10.2.2.1/24.",
        inject_fn=lambda: _vtysh_cfg("R6", ["interface eth3", "no ip address 10.2.2.1/24", "ip address 10.2.2.254/24"]),
        revert_fn=lambda: _vtysh_cfg("R6", ["interface eth3", "no ip address 10.2.2.254/24", "ip address 10.2.2.1/24"]),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="IFACE-03",
        category="Interface_IP_Error",
        subcategory="Admin_Shutdown",
        symptom="Incident Alert: Host H1 (10.1.1.10) cannot reach Server H2 (10.2.2.20) (ICMP and HTTP unreachable).",
        faulty_device="R1",
        ground_truth_explanation="R1 interface eth1 has 'shutdown' configured in FRR.",
        evidence_commands=["R1: check_interface_status(eth1)", "R1: show running-config interface"],
        recommended_fix="Run 'no shutdown' on R1 interface eth1.",
        inject_fn=lambda: _vtysh_cfg("R1", ["interface eth1", "shutdown"]),
        revert_fn=lambda: _vtysh_cfg("R1", ["interface eth1", "no shutdown"]),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="IFACE-04",
        category="Interface_IP_Error",
        subcategory="Admin_Shutdown",
        symptom="Incident Alert: Host H1 (10.1.1.10) cannot ping or reach HTTP port 80 on Server H2 (10.2.2.20).",
        faulty_device="R6",
        ground_truth_explanation="R6 interface eth3 has 'shutdown' configured in FRR.",
        evidence_commands=["R6: check_interface_status(eth3)", "R6: show running-config interface"],
        recommended_fix="Run 'no shutdown' on R6 interface eth3.",
        inject_fn=lambda: _vtysh_cfg("R6", ["interface eth3", "shutdown"]),
        revert_fn=lambda: _vtysh_cfg("R6", ["interface eth3", "no shutdown"]),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="IFACE-05",
        category="Interface_IP_Error",
        subcategory="Wrong_IP",
        symptom="Incident Alert: H1 (10.1.1.10) cannot reach H2 (10.2.2.20). Note: Backup border link R3-R5 is in scheduled maintenance (down).",
        faulty_device="R2",
        ground_truth_explanation="R2 interface eth3 IP was misconfigured to 10.24.0.5/30 instead of 10.24.0.1/30.",
        evidence_commands=["R2: check_interface_status(eth3)", "R2: show ip bgp summary"],
        recommended_fix="Restore R2 eth3 IP address to 10.24.0.1/30.",
        inject_fn=lambda: (_maint_backup(True), _vtysh_cfg("R2", ["interface eth3", "no ip address 10.24.0.1/30", "ip address 10.24.0.5/30"])),
        revert_fn=lambda: (_vtysh_cfg("R2", ["interface eth3", "no ip address 10.24.0.5/30", "ip address 10.24.0.1/30"]), _maint_backup(False)),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="IFACE-06",
        category="Interface_IP_Error",
        subcategory="Duplicate_IP",
        symptom="Incident Alert: H1 (10.1.1.10) cannot reach H2 (10.2.2.20). Note: Backup border link R3-R5 is in scheduled maintenance (down).",
        faulty_device="R4",
        ground_truth_explanation="R4 interface eth1 was configured with duplicate IP 10.24.0.1/30 (same as R2 eth3) instead of 10.24.0.2/30.",
        evidence_commands=["R4: check_interface_status(eth1)", "R2: check_interface_status(eth3)"],
        recommended_fix="Restore R4 eth1 IP address to 10.24.0.2/30.",
        inject_fn=lambda: (_maint_backup(True), _vtysh_cfg("R4", ["interface eth1", "no ip address 10.24.0.2/30", "ip address 10.24.0.1/30"])),
        revert_fn=lambda: (_vtysh_cfg("R4", ["interface eth1", "no ip address 10.24.0.1/30", "ip address 10.24.0.2/30"]), _maint_backup(False)),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="IFACE-07",
        category="Interface_IP_Error",
        subcategory="Wrong_Subnet_Mask",
        symptom="Incident Alert: H1 (10.1.1.10) cannot ping H2 (10.2.2.20). Note: Primary border link R2-R4 is in scheduled maintenance (down).",
        faulty_device="R3",
        ground_truth_explanation="R3 interface eth3 subnet mask was misconfigured as 10.35.0.1/32 instead of 10.35.0.1/30.",
        evidence_commands=["R3: check_interface_status(eth3)"],
        recommended_fix="Restore R3 eth3 IP address and subnet mask to 10.35.0.1/30.",
        inject_fn=lambda: (_maint_primary(True), _vtysh_cfg("R3", ["interface eth3", "no ip address 10.35.0.1/30", "ip address 10.35.0.1/32"])),
        revert_fn=lambda: (_vtysh_cfg("R3", ["interface eth3", "no ip address 10.35.0.1/32", "ip address 10.35.0.1/30"]), _maint_primary(False)),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))
    cases.append(FaultCase(
        case_id="IFACE-08",
        category="Interface_IP_Error",
        subcategory="Admin_Shutdown",
        symptom="Incident Alert: H1 (10.1.1.10) cannot reach H2 (10.2.2.20). Note: Primary border link R2-R4 is in scheduled maintenance (down).",
        faulty_device="R5",
        ground_truth_explanation="R5 interface eth1 (eBGP link to R3) has 'shutdown' configured in FRR.",
        evidence_commands=["R5: check_interface_status(eth1)", "R5: show running-config interface"],
        recommended_fix="Run 'no shutdown' on R5 interface eth1.",
        inject_fn=lambda: (_maint_primary(True), _vtysh_cfg("R5", ["interface eth1", "shutdown"])),
        revert_fn=lambda: (_vtysh_cfg("R5", ["interface eth1", "no shutdown"]), _maint_primary(False)),
        verify_cmd=("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"], 1),
    ))

    return cases
