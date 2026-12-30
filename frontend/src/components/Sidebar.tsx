import { NavLink } from "react-router-dom";
import { useCurrentSession } from "../hooks/useCurrentSession";

interface SidebarProps {
  isCollapsed: boolean;
  isMobileOpen: boolean;
  onCollapse: () => void;
  onNavigate: () => void;
}

const mainNavigation = [
  { to: "/dashboard", label: "Dashboard", icon: "dashboard" },
  { to: "/learning", label: "My Learning", icon: "play_lesson" },
  { to: "/pathways", label: "Learning Pathways", icon: "route" },
  { to: "/courses", label: "Courses", icon: "menu_book" },
  { to: "/programmes", label: "Academic Programmes", icon: "school" },
  { to: "/resources", label: "Resources", icon: "folder_open" },
  { to: "/notes", label: "Notes", icon: "edit_note" },
  { to: "/planner", label: "Learning Planner", icon: "calendar_month" },
  { to: "/search", label: "Search", icon: "search" },
  { to: "/assistant", label: "AI Assistant", icon: "smart_toy" },
  { to: "/analytics", label: "Progress & Analytics", icon: "insights" },
  { to: "/admin", label: "Administration", icon: "admin_panel_settings", staffOnly: true },
];

export function Sidebar({
  isCollapsed,
  isMobileOpen,
  onCollapse,
  onNavigate,
}: SidebarProps) {
  const { session } = useCurrentSession();
  return (
    <aside
      id="app-sidebar"
      aria-label="Primary"
      className={`fixed bottom-0 left-0 top-0 z-50 flex flex-col justify-between border-r border-outline-variant bg-surface transition-all duration-200 ${
        isCollapsed ? "w-[72px]" : "w-64"
      } ${isMobileOpen ? "translate-x-0" : "-translate-x-full"} lg:sticky lg:top-0 lg:h-screen lg:translate-x-0`}
    >
      <div>
        <div className="flex h-16 items-center justify-between border-b border-surface-container-high px-4">
          <NavLink
            to="/dashboard"
            className="flex min-w-0 items-center gap-2.5"
            aria-label="MyLearning dashboard"
            onClick={onNavigate}
          >
            <span className="flex size-8 shrink-0 items-center justify-center rounded bg-primary-container text-on-primary-container">
              <span
                className="material-symbols-outlined text-[20px]"
                aria-hidden="true"
              >
                local_library
              </span>
            </span>
            {!isCollapsed && (
              <span className="truncate font-headline text-headline-sm font-bold text-on-surface">
                MyLearning
              </span>
            )}
          </NavLink>
          <button
            type="button"
            onClick={onCollapse}
            aria-label={isCollapsed ? "Expand sidebar" : "Collapse sidebar"}
            className="hidden size-8 items-center justify-center rounded text-on-surface-variant hover:bg-surface-container lg:inline-flex"
          >
            <span
              className="material-symbols-outlined text-[20px]"
              aria-hidden="true"
            >
              {isCollapsed ? "left_panel_open" : "left_panel_close"}
            </span>
          </button>
        </div>

        <nav aria-label="Main navigation" className="flex flex-col gap-1 p-3">
          {mainNavigation
            .filter((item) => !("staffOnly" in item) || session?.is_staff)
            .map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              title={isCollapsed ? item.label : undefined}
              onClick={onNavigate}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded px-3 py-2.5 text-label-lg transition-colors duration-120 ${
                  isActive
                    ? "bg-primary-tint font-medium text-primary"
                    : "text-on-surface-variant hover:bg-surface-container-low hover:text-on-surface"
                }`
              }
            >
              <span
                className="material-symbols-outlined shrink-0 text-[20px]"
                aria-hidden="true"
              >
                {item.icon}
              </span>
              {!isCollapsed && <span className="truncate">{item.label}</span>}
            </NavLink>
          ))}
        </nav>
      </div>

      <div className="flex flex-col gap-1 border-t border-surface-container-high p-3">
        <NavLink
          to="/settings"
          title={isCollapsed ? "Settings" : undefined}
          onClick={onNavigate}
          className={({ isActive }) =>
            `flex items-center gap-3 rounded px-3 py-2.5 text-label-lg transition-colors duration-120 ${
              isActive
                ? "bg-primary-tint text-primary"
                : "text-on-surface-variant hover:bg-surface-container-low"
            }`
          }
        >
          <span
            className="material-symbols-outlined shrink-0 text-[20px]"
            aria-hidden="true"
          >
            settings
          </span>
          {!isCollapsed && <span>Settings</span>}
        </NavLink>
      </div>
    </aside>
  );
}
