"use client";

import { useEffect, useState, type ReactNode } from "react";
import { usePathname, useRouter } from "next/navigation";

import Sidebar from "@/components/layout/Sidebar";
import Icon from "@/components/ui/Icon";
import { hasValidSession } from "@/lib/api/auth";

type AppShellProps = {
  children: ReactNode;
};

export default function AppShell({ children }: AppShellProps) {
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [sessionChecked, setSessionChecked] = useState(false);
  const router = useRouter();
  const pathname = usePathname();

  useEffect(() => {
    if (!hasValidSession()) {
      router.replace(`/login?next=${encodeURIComponent(pathname)}`);
      return;
    }

    setSessionChecked(true);
  }, [pathname, router]);

  if (!sessionChecked) {
    return (
      <main className="auth-loading-screen" aria-live="polite">
        <div className="auth-loading-mark">E</div>
        <p>Verifying your workspace session...</p>
      </main>
    );
  }

  return (
    <div
      className={`app-shell ${collapsed ? "app-shell-collapsed" : ""} ${
        mobileOpen ? "app-shell-mobile-open" : ""
      }`.trim()}
    >
      <button
        className="app-mobile-toggle"
        type="button"
        aria-label="Open navigation"
        aria-expanded={mobileOpen}
        onClick={() => setMobileOpen((current) => !current)}
      >
        <Icon name={mobileOpen ? "close" : "menu"} width={20} height={20} />
      </button>

      {mobileOpen && (
        <button
          className="app-mobile-backdrop"
          type="button"
          aria-label="Close navigation"
          onClick={() => setMobileOpen(false)}
        />
      )}

      <Sidebar
        collapsed={collapsed}
        onCollapse={() => setCollapsed((current) => !current)}
        onNavigate={() => setMobileOpen(false)}
      />

      <main className="app-shell-content">
        <header className="app-topbar">
          <div>
            <span className="app-topbar-context">Enterprise workspace</span>
            <span className="app-topbar-status">
              <span aria-hidden="true" />
              Services operational
            </span>
          </div>
          <span className="app-topbar-environment">Development</span>
        </header>
        {children}
      </main>
    </div>
  );
}
