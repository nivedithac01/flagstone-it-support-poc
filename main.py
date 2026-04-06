"""
Flagstone IT Support Automation Toolkit
Entry point for running all or individual modules.
"""
import argparse
import sys

from ad_lifecycle.ad_manager import ADManager
from endpoint_health.health_checker import EndpointHealthChecker
from ticket_triage.ticket_queue import TicketQueue
from m365_provisioning.m365_manager import M365Manager


def run_ad_lifecycle():
    print("\n" + "=" * 60)
    print("MODULE: Active Directory User Lifecycle (JML)")
    print("=" * 60)
    mgr = ADManager()

    # Provision a new joiner
    user = mgr.provision_joiner(
        username="jsmith",
        full_name="James Smith",
        department="Finance",
        role="Finance Analyst",
        manager="hpatel"
    )
    print(f"Provisioned joiner: {user}")

    # Mover workflow
    mgr.process_mover("jsmith", new_department="Compliance", new_role="Compliance Analyst")
    print(f"Processed mover for jsmith -> Compliance")

    # Compliance audit
    report = mgr.audit_report()
    print(f"Audit report: {len(report['active'])} active users, {len(report['disabled'])} disabled")

    # Leaver offboarding
    audit_log = mgr.process_leaver("jsmith", reason="Resignation")
    print(f"Leaver offboarding complete. Audit log: {audit_log}")


def run_endpoint_health():
    print("\n" + "=" * 60)
    print("MODULE: Windows Endpoint Health Monitor")
    print("=" * 60)
    checker = EndpointHealthChecker()

    endpoints = ["FLAGSTONE-LP001", "FLAGSTONE-LP002", "FLAGSTONE-DT003"]
    for ep in endpoints:
        result = checker.check_endpoint(ep)
        status = result["overall_status"]
        print(f"  {ep}: {status}")
        for issue in result.get("issues", []):
            print(f"    WARNING: {issue}")

    summary = checker.summary_report(endpoints)
    print(f"\nSummary: {summary['ok']} OK, {summary['warning']} WARNING, {summary['critical']} CRITICAL")


def run_ticket_triage():
    print("\n" + "=" * 60)
    print("MODULE: Jira Service Management Ticket Triage")
    print("=" * 60)
    queue = TicketQueue()

    # Ingest sample tickets
    tickets = [
        ("Trading platform access failure — cannot log in", "P1", "Trading"),
        ("VPN disconnecting every 30 minutes when working from home", "P2", "VPN/Remote Access"),
        ("Outlook not syncing emails since this morning", "P2", "M365 Issues"),
        ("New laptop setup needed for new starter joining Monday", "P3", "Hardware"),
        ("Request access to Finance SharePoint site", "P4", "M365 Issues"),
        ("Printer on 3rd floor not responding", "P3", "Hardware"),
        ("Password reset required — locked out of AD account", "P2", "Access Management"),
    ]

    for summary, priority, category in tickets:
        ticket_id = queue.create_ticket(summary=summary, priority=priority, category=category)
        print(f"  Created {ticket_id} [{priority}] {category}")

    # Show queue dashboard
    dashboard = queue.dashboard()
    print(f"\nQueue dashboard: {dashboard}")

    # Resolve a couple
    queue.resolve_ticket("FLG-001", resolution="Credentials reset and platform access restored")
    queue.resolve_ticket("FLG-004", resolution="Laptop configured with AD account and M365 access")

    # Show SLA breaches
    breached = queue.get_sla_breached()
    print(f"SLA-breached tickets: {len(breached)}")


def run_m365_provisioning():
    print("\n" + "=" * 60)
    print("MODULE: Microsoft 365 Account Provisioning")
    print("=" * 60)
    mgr = M365Manager()

    # Provision new account
    account = mgr.provision_account(
        username="aobrien",
        full_name="Aoife O'Brien",
        department="Partnerships",
        licence_tier="E3"
    )
    print(f"Provisioned M365 account: {account}")

    # Check licence pool
    pool = mgr.licence_pool_status()
    print(f"Licence pool: {pool}")

    # Shared mailbox for compliance team
    shared = mgr.create_shared_mailbox(
        name="compliance-team",
        display_name="Compliance Team",
        members=["aobrien", "jones", "patel"]
    )
    print(f"Created shared mailbox: {shared}")

    # Leaver workflow
    leaver_log = mgr.process_leaver("aobrien", archive_days=90)
    print(f"M365 leaver workflow: {leaver_log}")


def main():
    parser = argparse.ArgumentParser(
        description="Flagstone IT Support Automation Toolkit"
    )
    parser.add_argument(
        "--module",
        choices=["ad_lifecycle", "endpoint_health", "ticket_triage", "m365_provisioning"],
        help="Run a specific module"
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Run all modules"
    )
    args = parser.parse_args()

    if args.all or args.module == "ad_lifecycle":
        run_ad_lifecycle()
    if args.all or args.module == "endpoint_health":
        run_endpoint_health()
    if args.all or args.module == "ticket_triage":
        run_ticket_triage()
    if args.all or args.module == "m365_provisioning":
        run_m365_provisioning()

    if not args.all and not args.module:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
