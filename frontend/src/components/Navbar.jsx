import { NavLink } from "react-router-dom";

const linkBase =
  "px-3 py-1.5 rounded-full text-sm font-medium transition-colors";

export default function Navbar() {
  return (
    <header className="border-b border-line">
      <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
        <NavLink to="/" className="flex items-center gap-2 group">
          <span className="w-2.5 h-2.5 rounded-full bg-glow group-hover:scale-125 transition-transform" />
          <span className="font-display font-700 text-lg tracking-tight">
            Matchlight
          </span>
        </NavLink>
        <nav className="flex items-center gap-2">
          <NavLink
            to="/"
            end
            className={({ isActive }) =>
              `${linkBase} ${isActive ? "bg-glow text-ink" : "text-ash hover:text-white"}`
            }
          >
            New Analysis
          </NavLink>
          <NavLink
            to="/history"
            className={({ isActive }) =>
              `${linkBase} ${isActive ? "bg-glow text-ink" : "text-ash hover:text-white"}`
            }
          >
            History
          </NavLink>
        </nav>
      </div>
    </header>
  );
}
