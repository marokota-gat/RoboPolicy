import { Outlet, NavLink } from "react-router-dom";
import {
  Bot,
  Users,
  FileText,
  BarChart3,
  Settings,
  Bell,
  Search,
  ShieldCheck,
} from "lucide-react";

const NAV_ITEMS = [
  { to: "/b2b/fleet", label: "Parco Robot", icon: Bot },
  { to: "/b2b/pazienti", label: "Pazienti", icon: Users },
  { to: "/b2b/polizze", label: "Polizze", icon: FileText },
  { to: "/b2b/report", label: "Report", icon: BarChart3 },
  { to: "/b2b/audit", label: "Audit DPO", icon: ShieldCheck },
  { to: "/b2b/admin", label: "Admin", icon: Settings },
];

export function B2BLayout() {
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
        <div className="border-t border-gray-200 p-3">
          <p className="text-xs text-gray-400">Operatore B2B</p>
        </div>
      </aside>

      {/* Main area */}
      <div className="flex flex-1 flex-col overflow-hidden">
        {/* Header */}
        <header className="flex h-14 shrink-0 items-center gap-3 border-b border-gray-200 bg-white px-4">
          <div className="relative flex-1 max-w-sm">
            <Search
              size={15}
              className="absolute left-2.5 top-1/2 -translate-y-1/2 text-gray-400"
            />
            <input
              type="search"
              placeholder="Cerca paziente, robot..."
              className="w-full rounded-md border border-gray-200 bg-gray-50 py-1.5 pl-8 pr-3 text-sm placeholder:text-gray-400 focus:border-primary focus:bg-white focus:outline-none focus:ring-1 focus:ring-primary"
            />
          </div>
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
