"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import Icon from "@/components/ui/Icon";

type SidebarNavProps = {
  collapsed: boolean;
  onNavigate: () => void;
};

export default function SidebarNav({ collapsed, onNavigate }: SidebarNavProps) {
  const pathname = usePathname();

  const isChatActive = pathname === "/chat";
  const isDocumentsActive = pathname.startsWith("/documents");

  return (
    <nav className="app-sidebar-nav" aria-label="Primary navigation">
      <Link
        href="/chat"
        className={`app-sidebar-nav-item ${
          isChatActive ? "app-sidebar-nav-item-active" : ""
        }`}
        aria-current={isChatActive ? "page" : undefined}
        onClick={onNavigate}
      >
        <span className="app-sidebar-nav-icon" aria-hidden="true">
          <Icon name="chat" width={18} height={18} />
        </span>
        {!collapsed && <span>Chat</span>}
      </Link>

      <Link
        href="/documents"
        className={`app-sidebar-nav-item ${
          isDocumentsActive ? "app-sidebar-nav-item-active" : ""
        }`}
        aria-current={isDocumentsActive ? "page" : undefined}
        onClick={onNavigate}
      >
        <span className="app-sidebar-nav-icon" aria-hidden="true">
          <Icon name="documents" width={18} height={18} />
        </span>
        {!collapsed && <span>Documents</span>}
      </Link>
    </nav>
  );
}
