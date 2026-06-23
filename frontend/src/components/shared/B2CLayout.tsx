import { Outlet, NavLink } from "react-router-dom";
import { Home, Activity, FileText, Lightbulb, Settings } from "lucide-react";

const NAV_ITEMS = [
  { to: "/", label: "Home", icon: Home, end: true },
  { to: "/sessioni", label: "Sessioni", icon: Activity },
  { to: "/noleggio", label: "Noleggio", icon: FileText },
  { to: "/consigli", label: "Consigli", icon: Lightbulb },
  { to: "/impostazioni", label: "Impostazioni", icon: Settings },
];

export function B2CLayout() {
  return (
    <div className="flex h-screen flex-col overflow-hidden bg-gray-50">
      {/* Page content — leaves space for bottom nav */}
      <main className="flex-1 overflow-y-auto pb-16">
        <Outlet />
      </main>

      {/* Bottom navigation */}
      <nav className="fixed inset-x-0 bottom-0 z-10 flex h-16 items-center justify-around border-t border-gray-200 bg-white">
        {NAV_ITEMS.map(({ to, label, icon: Icon, end }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            className={({ isActive }) =>
              `flex min-w-0 flex-1 flex-col items-center gap-0.5 py-2 text-center ${
                isActive ? "text-primary" : "text-gray-400"
              }`
            }
          >
            <Icon size={22} />
            <span className="text-[10px] font-medium leading-none">{label}</span>
          </NavLink>
        ))}
      </nav>
    </div>
  );
}
