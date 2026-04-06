# Flagstone IT Support Automation Toolkit

A Python toolkit simulating real-world IT support operations for a fintech environment, demonstrating core competencies for the **IT Support Analyst** role at **Flagstone Investment Management**.

## Overview

Flagstone operates the UK's leading cash deposit platform, connecting savers and businesses with a curated panel of banks. This toolkit showcases the automated IT support workflows needed to keep a regulated fintech environment running efficiently — covering Active Directory user lifecycle, Windows endpoint monitoring, helpdesk ticket triage, and Microsoft 365 provisioning.

## Modules

### 1. `ad_lifecycle/` — Active Directory User Lifecycle (JML)
Simulates the complete **Joiners / Movers / Leavers** workflow:
- New joiner provisioning: create AD user, assign OU, set group memberships
- Mover workflow: update OU assignment, revise access groups on role change
- Leaver offboarding: disable account, revoke group memberships, generate audit log
- Compliance audit: list all active/disabled accounts with last-login metadata

### 2. `endpoint_health/` — Windows Endpoint Health Monitor
Simulates Windows 10/11 endpoint diagnostics:
- Disk space threshold checks (C: drive alert at <15% free)
- Service status monitor (critical services: Windows Defender, Spooler, DHCP Client)
- Patch compliance check (days since last update applied)
- Endpoint health summary report with risk categorisation (OK / WARNING / CRITICAL)

### 3. `ticket_triage/` — Jira Service Management Ticket Triage
Simulates IT helpdesk queue management with SLA enforcement:
- Ticket ingestion with category, priority (P1–P4), and requester details
- SLA timer tracking: P1 (1hr), P2 (4hr), P3 (8hr), P4 (24hr)
- Auto-escalation flag for SLA-breached tickets
- Queue summary dashboard: open/breached/resolved counts by priority
- Fintech-specific categories: Trading System Access, VPN/Remote Access, M365 Issues, Hardware

### 4. `m365_provisioning/` — Microsoft 365 Account Provisioning
Simulates M365 account lifecycle for fintech staff:
- New account provisioning: mailbox creation, licence assignment, Teams/SharePoint access
- Licence management: assign/revoke E3/E5 licences, track licence pool consumption
- Mailbox delegation: shared mailbox setup for finance/compliance teams
- Leaver workflow: disable mailbox, set out-of-office, export data for compliance archive

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
# Run all modules
python main.py --all

# Run specific module
python main.py --module ad_lifecycle
python main.py --module endpoint_health
python main.py --module ticket_triage
python main.py --module m365_provisioning

# Run tests
pytest tests/ -v
```

## Test Coverage

```
tests/test_ad_lifecycle.py        — 12 tests
tests/test_endpoint_health.py     — 10 tests
tests/test_ticket_triage.py       — 12 tests
tests/test_m365_provisioning.py   — 10 tests
Total: 44 tests
```

## Tech Stack

- Python 3.10+
- pytest (testing)
- dataclasses, datetime, csv (stdlib — no external dependencies beyond pytest)

## Relevance to Flagstone IT Support Analyst Role

| Module | JD Requirement |
|--------|---------------|
| `ad_lifecycle` | Active Directory user management, JML lifecycle, OU/group management |
| `endpoint_health` | Windows 10/11 endpoint monitoring, patch compliance, WSUS awareness |
| `ticket_triage` | Jira Service Management, SLA tracking, P1-P4 incident prioritisation |
| `m365_provisioning` | Microsoft 365 administration, Exchange Online, Teams, licencing |

---

*POC project for Niveditha Cherukuri — IT Support Analyst application at Flagstone Investment Management*
