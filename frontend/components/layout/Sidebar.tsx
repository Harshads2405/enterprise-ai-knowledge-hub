"use client";

import SidebarNav from "@/components/layout/SidebarNav";
import { useRouter } from "next/navigation";
import Icon from "@/components/ui/Icon";

type SidebarProps = {
  collapsed: boolean;
  onCollapse: () => void;
  onNavigate: () => void;
};

export default function Sidebar({
  collapsed,
  onCollapse,
  onNavigate,
}: SidebarProps) {
  const router = useRouter();

  function handleLogout() {
    window.sessionStorage.removeItem("access_token");
    document.cookie = "access_token=; Max-Age=0; path=/";
    router.push("/login");
  }

  return (
    <aside className={`app-sidebar ${collapsed ? "app-sidebar-collapsed" : ""}`}>
      <div className="app-sidebar-brand">
        <div className="app-brand-mark" aria-hidden="true">E</div>
        {!collapsed && (
          <div>
            <span className="app-sidebar-eyebrow">Enterprise AI Platform</span>

            <h1>Enterprise AI Copilot</h1>

            <p>Knowledge &amp; Operations</p>
          </div>
        )}
      </div>

      <SidebarNav collapsed={collapsed} onNavigate={onNavigate} />

      <div className="app-sidebar-footer">
        {!collapsed && <span className="app-sidebar-footer-label">Workspace</span>}

        <span className="app-sidebar-footer-status">
          <span className="app-sidebar-footer-dot" aria-hidden="true" />
          {!collapsed && "System ready"}
        </span>

        {!collapsed && (
          <div className="app-sidebar-user">
            <div className="app-sidebar-avatar">U</div>
            <div className="app-sidebar-user-copy">
              <strong>Signed-in user</strong>
              <span>Organization workspace</span>
            </div>
            <button
              className="app-sidebar-logout"
              type="button"
              aria-label="Log out"
              onClick={handleLogout}
            >
              <Icon name="logout" width={17} height={17} />
            </button>
          </div>
        )}

        <button
          className="app-sidebar-collapse"
          type="button"
          aria-label={collapsed ? "Expand navigation" : "Collapse navigation"}
          onClick={onCollapse}
        >
          <Icon
            name={collapsed ? "chevron-right" : "chevron-left"}
            width={16}
            height={16}
          />
          {!collapsed && "Collapse sidebar"}
        </button>
      </div>
    </aside>
  );
}
