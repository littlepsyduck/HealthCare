"""
auth-service/domain/entities.py - Aggregate Root and Entities for Identity Context
"""
import hashlib
from domain.value_objects import Email, CredentialHash
from domain.events import UserRegistered, UserLoggedIn, AccountLocked, RoleAssigned


# ── Import DDD base (shared_ddd is copied as a volume into /app/shared_ddd) ──
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
try:
    from shared_ddd.base import Aggregate, Entity
except ImportError:
    # Fallback: minimal base classes if shared_ddd not available
    class Entity:
        def __init__(self, id=None):
            import uuid
            self.id = id or str(uuid.uuid4())
    class Aggregate(Entity):
        def __init__(self, id=None):
            super().__init__(id)
            self._events = []
        def add_event(self, event):
            self._events.append(event)
        def get_events(self):
            return self._events.copy()
        def clear_events(self):
            self._events.clear()


class Role(Entity):
    """Role entity — admin, staff, customer"""

    def __init__(self, id=None, name: str = "", description: str = ""):
        super().__init__(id)
        self.name = name
        self.description = description

    def __repr__(self):
        return f"Role({self.name})"


class User(Aggregate):
    """
    User Aggregate Root — Identity Context.
    Manages authentication, role assignment, account locking.
    Invariants:
      - username must be unique (enforced in repository)
      - email must be valid (enforced by Email VO)
      - account auto-locks after 5 failed login attempts
    """

    MAX_FAILED_LOGINS = 5

    def __init__(self, id=None, username: str = "", email: str = "",
                 password_hash: str = "", fullname: str = "",
                 phone: str = "", role: str = "customer",
                 is_active: bool = True, failed_login_count: int = 0):
        super().__init__(id)
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.fullname = fullname
        self.phone = phone
        self.role = role
        self.is_active = is_active
        self.failed_login_count = failed_login_count
        self.created_at = None
        self.last_login = None

    # ── Factory Method ──────────────────────────────────────────
    @classmethod
    def register(cls, username: str, email: str, password: str,
                 fullname: str, phone: str = "", role: str = "customer"):
        """Factory: create new user + raise UserRegistered domain event"""
        email_vo = Email(email)
        hashed = cls._hash_password(password)

        user = cls(
            username=username,
            email=email_vo.address,
            password_hash=hashed,
            fullname=fullname,
            phone=phone,
            role=role
        )
        user.add_event(UserRegistered(
            aggregate_id=user.id,
            username=username,
            email=email_vo.address,
            fullname=fullname,
            role=role
        ))
        return user

    # ── Commands ────────────────────────────────────────────────
    def verify_password(self, password: str) -> bool:
        """Verify password and track failed attempts"""
        if not self.is_active:
            return False
        hashed = self._hash_password(password)
        if hashed == self.password_hash:
            self.failed_login_count = 0
            self.add_event(UserLoggedIn(
                aggregate_id=self.id, username=self.username
            ))
            return True
        else:
            self.failed_login_count += 1
            if self.failed_login_count >= self.MAX_FAILED_LOGINS:
                self.lock_account("Too many failed login attempts")
            return False

    def lock_account(self, reason: str = ""):
        self.is_active = False
        self.add_event(AccountLocked(
            aggregate_id=self.id, reason=reason
        ))

    def unlock_account(self):
        self.is_active = True
        self.failed_login_count = 0

    def assign_role(self, role_name: str, assigned_by: str = "system"):
        self.role = role_name
        self.add_event(RoleAssigned(
            aggregate_id=self.id, role_name=role_name, assigned_by=assigned_by
        ))

    def update_profile(self, fullname: str = None, phone: str = None):
        if fullname:
            self.fullname = fullname
        if phone:
            self.phone = phone

    # ── Private ─────────────────────────────────────────────────
    @staticmethod
    def _hash_password(password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()

    def __repr__(self):
        return f"User({self.username}, role={self.role})"
