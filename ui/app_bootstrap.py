"""Bootstrap helper: creates engine, session, seed admin user, returns (window, auth)."""
import os
from core.db_manager import make_engine, make_session
from core.auth_manager import AuthManager

def bootstrap(db_path: str, business_name: str, language: str = "English"):
    os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)
    engine = make_engine(db_path)
    session = make_session(engine)
    auth = AuthManager(session)

    # First-run: seed a default admin (password changeable after first login)
    from core.db_manager import User
    if not session.query(User).first():
        auth.create_user("admin", "admin123", "Admin")

    from ui.base_app_window import BaseAppWindow
    window = BaseAppWindow(business_name, session, auth, language)
    return window, auth, session