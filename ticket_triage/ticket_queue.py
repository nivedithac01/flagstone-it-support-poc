"""
Jira Service Management Ticket Queue
Simulates IT helpdesk ticket triage with SLA enforcement for Flagstone fintech environment.
"""
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Optional


# SLA targets in hours by priority
SLA_HOURS = {
    "P1": 1,    # Critical — e.g. trading platform down
    "P2": 4,    # High — e.g. VPN failure
    "P3": 8,    # Medium — e.g. hardware request
    "P4": 24,   # Low — e.g. access request
}

VALID_PRIORITIES = list(SLA_HOURS.keys())

VALID_CATEGORIES = [
    "Trading System Access",
    "VPN/Remote Access",
    "M365 Issues",
    "Hardware",
    "Access Management",
    "Network Connectivity",
    "Software Installation",
    "Onboarding/Offboarding",
    "AV/Video Conferencing",
    "General IT Query",
]


@dataclass
class Ticket:
    ticket_id: str
    summary: str
    priority: str
    category: str
    status: str = "OPEN"
    assignee: Optional[str] = None
    created_at: str = ""
    sla_deadline: str = ""
    resolved_at: str = ""
    resolution: str = ""

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()
        if not self.sla_deadline:
            hours = SLA_HOURS.get(self.priority, 8)
            deadline_dt = datetime.now() + timedelta(hours=hours)
            self.sla_deadline = deadline_dt.isoformat()

    @property
    def is_sla_breached(self) -> bool:
        if self.status == "RESOLVED":
            return False
        deadline = datetime.fromisoformat(self.sla_deadline)
        return datetime.now() > deadline

    @property
    def sla_remaining_hours(self) -> float:
        deadline = datetime.fromisoformat(self.sla_deadline)
        remaining = (deadline - datetime.now()).total_seconds() / 3600
        return round(remaining, 2)


class TicketQueue:
    """IT helpdesk ticket queue with SLA tracking."""

    def __init__(self):
        self._tickets: Dict[str, Ticket] = {}
        self._counter = 0

    def _next_id(self) -> str:
        self._counter += 1
        return f"FLG-{self._counter:03d}"

    def create_ticket(
        self,
        summary: str,
        priority: str,
        category: str,
        assignee: Optional[str] = None,
    ) -> str:
        """Create a new helpdesk ticket. Returns ticket ID."""
        if priority not in VALID_PRIORITIES:
            raise ValueError(f"Invalid priority '{priority}'. Must be one of {VALID_PRIORITIES}")
        if category not in VALID_CATEGORIES:
            raise ValueError(f"Invalid category '{category}'. Must be one of {VALID_CATEGORIES}")

        ticket_id = self._next_id()
        ticket = Ticket(
            ticket_id=ticket_id,
            summary=summary,
            priority=priority,
            category=category,
            assignee=assignee,
        )
        self._tickets[ticket_id] = ticket
        return ticket_id

    def assign_ticket(self, ticket_id: str, assignee: str) -> Ticket:
        """Assign a ticket to an IT analyst."""
        ticket = self._get_ticket(ticket_id)
        ticket.assignee = assignee
        ticket.status = "IN_PROGRESS"
        return ticket

    def resolve_ticket(self, ticket_id: str, resolution: str) -> Ticket:
        """Mark a ticket as resolved with a resolution note."""
        ticket = self._get_ticket(ticket_id)
        if ticket.status == "RESOLVED":
            raise ValueError(f"Ticket {ticket_id} is already resolved")
        ticket.status = "RESOLVED"
        ticket.resolution = resolution
        ticket.resolved_at = datetime.now().isoformat()
        return ticket

    def get_ticket(self, ticket_id: str) -> Optional[Ticket]:
        return self._tickets.get(ticket_id)

    def _get_ticket(self, ticket_id: str) -> Ticket:
        if ticket_id not in self._tickets:
            raise KeyError(f"Ticket '{ticket_id}' not found")
        return self._tickets[ticket_id]

    def get_open_tickets(self) -> List[Ticket]:
        return [t for t in self._tickets.values() if t.status != "RESOLVED"]

    def get_sla_breached(self) -> List[Ticket]:
        """Return all open tickets that have breached their SLA."""
        return [t for t in self.get_open_tickets() if t.is_sla_breached]

    def get_by_priority(self, priority: str) -> List[Ticket]:
        return [t for t in self._tickets.values() if t.priority == priority]

    def get_by_category(self, category: str) -> List[Ticket]:
        return [t for t in self._tickets.values() if t.category == category]

    def dashboard(self) -> dict:
        """Return queue dashboard metrics."""
        open_tickets = self.get_open_tickets()
        by_priority = {p: len(self.get_by_priority(p)) for p in VALID_PRIORITIES}
        breached = self.get_sla_breached()

        return {
            "total_tickets": len(self._tickets),
            "open": len(open_tickets),
            "resolved": len(self._tickets) - len(open_tickets),
            "sla_breached": len(breached),
            "by_priority": by_priority,
            "p1_open": len([t for t in open_tickets if t.priority == "P1"]),
        }

    def escalation_report(self) -> List[dict]:
        """Return escalation-ready report for P1/P2 and SLA-breached tickets."""
        urgent = [t for t in self.get_open_tickets() if t.priority in ("P1", "P2") or t.is_sla_breached]
        return [
            {
                "ticket_id": t.ticket_id,
                "summary": t.summary,
                "priority": t.priority,
                "category": t.category,
                "sla_breached": t.is_sla_breached,
                "assignee": t.assignee or "UNASSIGNED",
            }
            for t in sorted(urgent, key=lambda x: x.priority)
        ]
