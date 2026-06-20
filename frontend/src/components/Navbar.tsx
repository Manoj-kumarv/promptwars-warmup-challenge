import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "@/context/AuthContext";

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  function handleLogout() {
    logout();
    navigate("/login");
  }

  return (
    <header className="navbar" role="banner">
      <div className="navbar-inner">
        <Link to="/" className="navbar-brand" aria-label="CookingPlanner home">
          🍳 CookingPlanner
        </Link>
        <nav aria-label="Main navigation">
          {user ? (
            <ul className="nav-links" role="list">
              <li>
                <Link to="/dashboard">Dashboard</Link>
              </li>
              <li>
                <Link to="/meal-plan">Meal Planner</Link>
              </li>
              <li>
                <Link to="/grocery">Grocery List</Link>
              </li>
              <li>
                <button
                  onClick={handleLogout}
                  className="btn btn-ghost"
                  aria-label="Log out of your account"
                >
                  Logout
                </button>
              </li>
            </ul>
          ) : (
            <ul className="nav-links" role="list">
              <li>
                <Link to="/login">Login</Link>
              </li>
              <li>
                <Link to="/signup" className="btn btn-primary">
                  Sign Up
                </Link>
              </li>
            </ul>
          )}
        </nav>
      </div>
    </header>
  );
}
