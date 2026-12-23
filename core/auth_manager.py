"""PBKDF2-HMAC-SHA256 password hashing, RBAC and audit logging. No plaintext passwords ever."""
import hashlib, hmac, os, secrets

ITERATIONS = 240_000
ROLES = ["Admin", "Manager", "Employee"]
# What each role may do (coarse permissions; fine checks live in the managers)
PERMISSIONS = {
    "Admin":    {"billing", "inventory", "users", "reports", "backup", "delete"},
    "Manager":  {"billing", "inventory", "reports", "backup"},
    "Employee": {"billing"},
}

def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return f"pbkdf2${ITERATIONS}${salt.hex()}${dk.hex()}"

def verify_password(password: str, stored: str) -> bool:
    try:
        _, iters, salt_hex, dk_hex = stored.split("$")
        dk = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), int(iters))
        return hmac.compare_digest(dk.hex(), dk_hex)
    except (ValueError, TypeError):
        return False

class AuthManager:
    """Login, role checks and audit trail. Writes every security-relevant action to audit_logs."""

    def __init__(self, session, audit_user="system"):
        self.session = session
        self.current_user = None
        self.audit_user = audit_user

    def create_user(self, username: str, password: str, role: str):
        if role not in ROLES:
            raise ValueError("Invalid role")
        from core.db_manager import User, AuditLog
        if self.session.query(User).filter_by(username=username).first():
            raise ValueError("Username already exists")
        u = User(username=username, password_hash=hash_password(password), role=role)
        self.session.add(u)
        self.log("create_user", f"{username} ({role})")
        self.session.commit()
        return u

    def login(self, username: str, password: str) -> bool:
        from core.db_manager import User, AuditLog
        u = self.session.query(User).filter_by(username=username, active=True).first()
        ok = bool(u and verify_password(password, u.password_hash))
        self.session.add(AuditLog(user=username, action="login_ok" if ok else "login_fail"))
        self.session.commit()
        if ok:
            self.current_user = u
            self.audit_user = username
        return ok

    def can(self, permission: str) -> bool:
        if not self.current_user:
            return False
        return permission in PERMISSIONS.get(self.current_user.role, set())

    def log(self, action: str, detail: str = ""):
        from core.db_manager import AuditLog
        self.session.add(AuditLog(user=self.audit_user, action=action, detail=detail))