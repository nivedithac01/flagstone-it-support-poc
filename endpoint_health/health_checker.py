"""
Windows Endpoint Health Checker
Simulates monitoring of Windows 10/11 endpoints at Flagstone.
Checks disk space, critical service status, and patch compliance.
"""
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import random


@dataclass
class EndpointRecord:
    hostname: str
    os_version: str = "Windows 11 Pro 23H2"
    disk_free_pct: float = 45.0        # % free on C: drive
    last_patch_days_ago: int = 5       # days since last Windows Update
    services_running: List[str] = field(default_factory=list)
    services_stopped: List[str] = field(default_factory=list)
    ram_usage_pct: float = 60.0
    last_seen: str = ""

    def __post_init__(self):
        if not self.last_seen:
            self.last_seen = datetime.now().isoformat()
        if not self.services_running:
            self.services_running = [
                "Windows Defender Antivirus Service",
                "Print Spooler",
                "DHCP Client",
                "DNS Client",
                "Windows Update",
            ]


# Thresholds
DISK_WARN_PCT = 20.0
DISK_CRIT_PCT = 10.0
PATCH_WARN_DAYS = 14
PATCH_CRIT_DAYS = 30
RAM_WARN_PCT = 85.0
RAM_CRIT_PCT = 95.0

CRITICAL_SERVICES = [
    "Windows Defender Antivirus Service",
    "Print Spooler",
    "DHCP Client",
    "DNS Client",
]


class EndpointHealthChecker:
    """Monitor Windows endpoint health for Flagstone IT fleet."""

    def __init__(self):
        # Pre-populate with simulated endpoint data
        self._endpoints: Dict[str, EndpointRecord] = {}
        self._seed_endpoints()

    def _seed_endpoints(self):
        """Seed with realistic endpoint scenarios."""
        scenarios = [
            # Hostname, disk_free_pct, patch_days, stopped_services, ram_pct
            ("FLAGSTONE-LP001", 52.0, 3, [], 55.0),
            ("FLAGSTONE-LP002", 12.0, 8, [], 70.0),          # low disk
            ("FLAGSTONE-DT003", 38.0, 35, [], 65.0),          # overdue patches
            ("FLAGSTONE-LP004", 25.0, 5, ["Print Spooler"], 60.0),  # stopped service
            ("FLAGSTONE-DT005", 7.0, 42, ["DHCP Client"], 90.0),   # multiple issues
        ]
        for hostname, disk, patch, stopped, ram in scenarios:
            running = [s for s in CRITICAL_SERVICES if s not in stopped]
            record = EndpointRecord(
                hostname=hostname,
                disk_free_pct=disk,
                last_patch_days_ago=patch,
                services_running=running,
                services_stopped=stopped,
                ram_usage_pct=ram,
            )
            self._endpoints[hostname] = record

    def register_endpoint(self, hostname: str, **kwargs) -> EndpointRecord:
        """Register or update an endpoint record."""
        record = EndpointRecord(hostname=hostname, **kwargs)
        self._endpoints[hostname] = record
        return record

    def check_endpoint(self, hostname: str) -> dict:
        """Run health checks on a single Windows endpoint."""
        if hostname not in self._endpoints:
            return {"hostname": hostname, "overall_status": "UNKNOWN", "issues": ["Endpoint not registered"]}

        ep = self._endpoints[hostname]
        issues = []
        status_levels = []

        # Disk check
        if ep.disk_free_pct <= DISK_CRIT_PCT:
            issues.append(f"C: drive critically low ({ep.disk_free_pct:.1f}% free) — immediate action required")
            status_levels.append("CRITICAL")
        elif ep.disk_free_pct <= DISK_WARN_PCT:
            issues.append(f"C: drive low ({ep.disk_free_pct:.1f}% free) — cleanup recommended")
            status_levels.append("WARNING")

        # Patch compliance check
        if ep.last_patch_days_ago >= PATCH_CRIT_DAYS:
            issues.append(f"Patch overdue — last applied {ep.last_patch_days_ago} days ago (>{PATCH_CRIT_DAYS} day threshold)")
            status_levels.append("CRITICAL")
        elif ep.last_patch_days_ago >= PATCH_WARN_DAYS:
            issues.append(f"Patch check recommended — last applied {ep.last_patch_days_ago} days ago")
            status_levels.append("WARNING")

        # Critical service check
        for svc in ep.services_stopped:
            if svc in CRITICAL_SERVICES:
                issues.append(f"Critical service stopped: '{svc}'")
                status_levels.append("CRITICAL")

        # RAM check
        if ep.ram_usage_pct >= RAM_CRIT_PCT:
            issues.append(f"RAM critically high ({ep.ram_usage_pct:.1f}% used)")
            status_levels.append("CRITICAL")
        elif ep.ram_usage_pct >= RAM_WARN_PCT:
            issues.append(f"RAM usage elevated ({ep.ram_usage_pct:.1f}% used)")
            status_levels.append("WARNING")

        # Determine overall status
        if "CRITICAL" in status_levels:
            overall = "CRITICAL"
        elif "WARNING" in status_levels:
            overall = "WARNING"
        else:
            overall = "OK"

        return {
            "hostname": hostname,
            "os_version": ep.os_version,
            "disk_free_pct": ep.disk_free_pct,
            "last_patch_days_ago": ep.last_patch_days_ago,
            "ram_usage_pct": ep.ram_usage_pct,
            "services_stopped": ep.services_stopped,
            "overall_status": overall,
            "issues": issues,
            "checked_at": datetime.now().isoformat(),
        }

    def summary_report(self, hostnames: Optional[List[str]] = None) -> dict:
        """Generate a fleet health summary report."""
        if hostnames is None:
            hostnames = list(self._endpoints.keys())

        results = [self.check_endpoint(h) for h in hostnames]
        ok = sum(1 for r in results if r["overall_status"] == "OK")
        warning = sum(1 for r in results if r["overall_status"] == "WARNING")
        critical = sum(1 for r in results if r["overall_status"] == "CRITICAL")
        unknown = sum(1 for r in results if r["overall_status"] == "UNKNOWN")

        return {
            "total": len(results),
            "ok": ok,
            "warning": warning,
            "critical": critical,
            "unknown": unknown,
            "endpoints": results,
            "generated_at": datetime.now().isoformat(),
        }

    def get_all_hostnames(self) -> List[str]:
        return list(self._endpoints.keys())
