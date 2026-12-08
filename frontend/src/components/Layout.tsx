import { Link, NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";

const linkClass = ({ isActive }: { isActive: boolean }) =>
  isActive ? "nav-link active" : "nav-link";

export function Layout() {
  const { user, logout } = useAuth();
  const isCoordinator = user?.role === "coordinator" || user?.role === "admin";

  return (
    <div className="app-shell">
      <header className="topbar">
        <Link to="/" className="brand">
          <span className="brand-mark">GM</span>
          <span>
            Graduate Matrimony
            <small>Verified degrees · Mentor-led</small>
          </span>
        </Link>
        {user && (
          <nav className="nav">
            <NavLink to="/dashboard" className={linkClass}>
              Dashboard
            </NavLink>
            <NavLink to="/profile" className={linkClass}>
              My profile
            </NavLink>
            <NavLink to="/education" className={linkClass}>
              Education
            </NavLink>
            {user.role === "member" && (
              <>
                <NavLink to="/browse" className={linkClass}>
                  Browse
                </NavLink>
                <NavLink to="/matches" className={linkClass}>
                  Matches
                </NavLink>
              </>
            )}
            {isCoordinator && (
              <NavLink to="/coordinator" className={linkClass}>
                Coordinator
              </NavLink>
            )}
          </nav>
        )}
        <div className="topbar-actions">
          {user ? (
            <>
              <span className="user-pill">{user.phone}</span>
              <button type="button" className="btn btn-ghost" onClick={logout}>
                Sign out
              </button>
            </>
          ) : (
            <NavLink to="/login" className="btn btn-primary">
              Sign in
            </NavLink>
          )}
        </div>
      </header>
      <main className="main">
        <Outlet />
      </main>
      <footer className="footer">
        For degree holders in a trusted mentor network · profiles verified by coordinators
      </footer>
    </div>
  );
}