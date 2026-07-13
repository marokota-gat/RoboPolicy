import { Outlet, NavLink, useNavigate } from "react-router-dom";
import {
  Bot,
  Users,
  FileText,
  BarChart3,
  Settings,
  Bell,
  ShieldCheck,
  LogOut,
} from "lucide-react";
import { SearchDropdown } from "../b2b/SearchDropdown";

const NAV_ITEMS = [
  { to: "/b2b/fleet", label: "Parco Robot", icon: Bot },
  { to: "/b2b/pazienti", label: "Pazienti", icon: Users },
  { to: "/b2b/polizze", label: "Polizze", icon: FileText },
  { to: "/b2b/report", label: "Report", icon: BarChart3 },
  { to: "/b2b/audit", label: "Audit DPO", icon: ShieldCheck },
  { to: "/b2b/admin", label: "Admin", icon: Settings },
];

export function B2BLayout() {
  const navigate = useNavigate();

  function handleLogout() {
    localStorage.removeItem("access_token");
    localStorage.removeItem("role");
    navigate("/login", { replace: true });
  }

  return (
    <div className="flex h-screen overflow-hidden bg-gray-50">
      {/* Sidebar */}
      <aside className="flex w-56 shrink-0 flex-col border-r border-gray-200 bg-white">
        <div className="flex h-14 items-center border-b border-gray-200 px-4">
          <span className="text-lg font-bold text-primary">RoboPolicy</span>
        </div>
        <nav className="flex-1 space-y-0.5 overflow-y-auto p-2 pt-3">
          {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                `flex items-center gap-2.5 rounded-lg px-3 py-2 text-sm font-medium transition-colors ${
                  isActive
                    ? "bg-primary/10 text-primary"
                    : "text-gray-600 hover:bg-gray-100 hover:text-gray-900"
                }`
              }
            >
              <Icon size={16} />
              {label}
            </NavLink>
          ))}
        </nav>
        <div className="border-t border-gray-200 p-3 space-y-2">
          <p className="text-xs text-gray-400">Operatore B2B</p>
          <button
            onClick={handleLogout}
            className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm text-gray-500 hover:bg-gray-100 hover:text-gray-800 transition-colors"
          >
            <LogOut size={14} />
            Esci
          </button>
        </div>
      </aside>

      {/* Main area */}
      <div className="flex flex-1 flex-col overflow-hidden">
        {/* Header */}
        <header className="flex h-14 shrink-0 items-center gap-3 border-b border-gray-200 bg-white px-4">
          <SearchDropdown />
          <button
            aria-label="Notifiche"
            className="relative rounded-lg p-1.5 text-gray-500 hover:bg-gray-100"
          >
            <Bell size={18} />
          </button>
        </header>

        {/* Page content */}
        <main className="flex-1 overflow-y-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
