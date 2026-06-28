import { NavLink } from "react-router-dom";
import { useAuth } from "../../hooks/useAuth";
import { Avatar } from "../ui";

const navItems = [
  { to: "/", label: "Chat", icon: "💬" },
  { to: "/history", label: "History", icon: "📋" },
  { to: "/profile", label: "Profile", icon: "👤" },
];

export function Sidebar({ open, onClose }: { open: boolean; onClose: () => void }) {
  const { customerId, logout } = useAuth();

  return (
    <>
      {open && (
        <div
          className="fixed inset-0 bg-navy/30 z-40 md:hidden"
          onClick={onClose}
        />
      )}
      <aside
        className={`fixed md:static z-50 top-0 left-0 h-full w-64 bg-surface border-r border-border
          flex flex-col transition-transform duration-200
          ${open ? "translate-x-0" : "-translate-x-full md:translate-x-0"}`}
      >
        <div className="p-lg border-b border-border">
          <h2 className="font-heading text-lg font-bold text-navy">Support Chat</h2>
        </div>

        <nav className="flex-1 p-sm">
          {navItems.map(({ to, label, icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === "/"}
              onClick={onClose}
              className={({ isActive }) =>
                `flex items-center gap-sm px-md py-sm rounded-DEFAULT text-sm transition-colors
                ${isActive ? "bg-bg text-navy font-medium" : "text-slate hover:bg-bg"}`
              }
            >
              <span>{icon}</span>
              {label}
            </NavLink>
          ))}
        </nav>

        <div className="p-lg border-t border-border">
          <div className="flex items-center gap-sm mb-md">
            <Avatar name={customerId ?? "User"} size={32} />
            <span className="text-sm text-navy truncate">{customerId}</span>
          </div>
          <button
            onClick={logout}
            className="text-sm text-slate hover:text-navy transition-colors cursor-pointer"
          >
            Sign out
          </button>
        </div>
      </aside>
    </>
  );
}
