"""
Active Directory User Lifecycle Manager
Simulates JML (Joiners/Movers/Leavers) workflows for a fintech IT environment.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional


@dataclass
class ADUser:
    username: str
    full_name: str
    department: str
    role: str
    manager: str
    ou: str
    groups: List[str]
    enabled: bool = True
    created_at: str = ""
    disabled_at: str = ""
    last_modified: str = ""

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()
        if not self.last_modified:
            self.last_modified = self.created_at


# Department -> OU mapping (mirrors typical fintech AD structure)
DEPARTMENT_OU_MAP = {
    "Finance": "OU=Finance,OU=Users,DC=flagstone,DC=internal",
    "Compliance": "OU=Compliance,OU=Users,DC=flagstone,DC=internal",
    "Technology": "OU=Technology,OU=Users,DC=flagstone,DC=internal",
    "Partnerships": "OU=Partnerships,OU=Users,DC=flagstone,DC=internal",
    "Operations": "OU=Operations,OU=Users,DC=flagstone,DC=internal",
    "Product": "OU=Product,OU=Users,DC=flagstone,DC=internal",
    "HR": "OU=HR,OU=Users,DC=flagstone,DC=internal",
}

# Department -> default security groups
DEPARTMENT_GROUPS_MAP = {
    "Finance": ["GRP-Finance-All", "GRP-M365-E3", "GRP-VPN-Standard"],
    "Compliance": ["GRP-Compliance-All", "GRP-M365-E3", "GRP-VPN-Standard", "GRP-Compliance-Restricted"],
    "Technology": ["GRP-Technology-All", "GRP-M365-E5", "GRP-VPN-Full", "GRP-Admin-Tier2"],
    "Partnerships": ["GRP-Partnerships-All", "GRP-M365-E3", "GRP-VPN-Standard"],
    "Operations": ["GRP-Operations-All", "GRP-M365-E3", "GRP-VPN-Standard"],
    "Product": ["GRP-Product-All", "GRP-M365-E3", "GRP-VPN-Standard"],
    "HR": ["GRP-HR-All", "GRP-M365-E3", "GRP-VPN-Standard", "GRP-HR-Restricted"],
}


class ADManager:
    """Manages Active Directory user lifecycle for Flagstone fintech environment."""

    def __init__(self):
        self._users: Dict[str, ADUser] = {}
        self._audit_log: List[dict] = []

    def _log(self, action: str, username: str, details: str) -> dict:
        entry = {
            "timestamp": datetime.now().isoformat(),
            "action": action,
            "username": username,
            "details": details,
        }
        self._audit_log.append(entry)
        return entry

    def provision_joiner(
        self,
        username: str,
        full_name: str,
        department: str,
        role: str,
        manager: str,
    ) -> ADUser:
        """Provision a new joiner account in Active Directory."""
        if username in self._users:
            raise ValueError(f"User '{username}' already exists in AD")

        ou = DEPARTMENT_OU_MAP.get(department, "OU=General,OU=Users,DC=flagstone,DC=internal")
        groups = DEPARTMENT_GROUPS_MAP.get(department, ["GRP-M365-E3", "GRP-VPN-Standard"])

        user = ADUser(
            username=username,
            full_name=full_name,
            department=department,
            role=role,
            manager=manager,
            ou=ou,
            groups=groups.copy(),
            enabled=True,
        )
        self._users[username] = user
        self._log("PROVISION_JOINER", username, f"Created in {ou} with {len(groups)} groups")
        return user

    def process_mover(
        self,
        username: str,
        new_department: str,
        new_role: str,
    ) -> ADUser:
        """Process a mover — update OU and group memberships on department/role change."""
        if username not in self._users:
            raise KeyError(f"User '{username}' not found in AD")

        user = self._users[username]
        old_dept = user.department

        # Update OU
        new_ou = DEPARTMENT_OU_MAP.get(new_department, user.ou)
        new_groups = DEPARTMENT_GROUPS_MAP.get(new_department, user.groups)

        user.department = new_department
        user.role = new_role
        user.ou = new_ou
        user.groups = new_groups.copy()
        user.last_modified = datetime.now().isoformat()

        self._log(
            "PROCESS_MOVER",
            username,
            f"Moved from {old_dept} to {new_department}. OU updated. Groups updated to {new_groups}"
        )
        return user

    def process_leaver(self, username: str, reason: str = "Resignation") -> dict:
        """Process a leaver — disable account, revoke groups, generate offboarding audit log."""
        if username not in self._users:
            raise KeyError(f"User '{username}' not found in AD")

        user = self._users[username]
        revoked_groups = user.groups.copy()

        user.enabled = False
        user.groups = []
        user.disabled_at = datetime.now().isoformat()
        user.last_modified = user.disabled_at
        user.ou = "OU=Disabled,OU=Users,DC=flagstone,DC=internal"

        audit_log = {
            "username": username,
            "full_name": user.full_name,
            "offboarding_reason": reason,
            "account_disabled": True,
            "groups_revoked": revoked_groups,
            "groups_revoked_count": len(revoked_groups),
            "ou_moved_to": user.ou,
            "disabled_at": user.disabled_at,
        }

        self._log("PROCESS_LEAVER", username, f"Disabled. {len(revoked_groups)} groups revoked. Reason: {reason}")
        return audit_log

    def get_user(self, username: str) -> Optional[ADUser]:
        """Retrieve a user record."""
        return self._users.get(username)

    def reset_password(self, username: str) -> dict:
        """Simulate a password reset for a user."""
        if username not in self._users:
            raise KeyError(f"User '{username}' not found in AD")
        user = self._users[username]
        if not user.enabled:
            raise ValueError(f"Cannot reset password for disabled account '{username}'")
        self._log("PASSWORD_RESET", username, "Password reset completed")
        return {"username": username, "status": "reset_complete", "timestamp": datetime.now().isoformat()}

    def audit_report(self) -> dict:
        """Generate an AD audit report of all users."""
        active = [u for u in self._users.values() if u.enabled]
        disabled = [u for u in self._users.values() if not u.enabled]
        return {
            "active": [{"username": u.username, "department": u.department, "role": u.role} for u in active],
            "disabled": [{"username": u.username, "disabled_at": u.disabled_at} for u in disabled],
            "total": len(self._users),
            "audit_log_entries": len(self._audit_log),
        }

    def get_audit_log(self) -> List[dict]:
        """Return the full audit log."""
        return list(self._audit_log)
