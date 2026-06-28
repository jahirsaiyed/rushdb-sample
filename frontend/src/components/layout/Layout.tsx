import { useState } from "react";
import { Outlet } from "react-router-dom";
import { Sidebar } from "./Sidebar";

export function Layout() {
  const [sidebarOpen, setSidebarOpen] = useState(false);

  return (
    <div className="flex h-screen bg-bg">
      <Sidebar open={sidebarOpen} onClose={() => setSidebarOpen(false)} />
      <div className="flex-1 flex flex-col min-w-0">
        <header className="md:hidden flex items-center p-md border-b border-border bg-surface">
          <button
            onClick={() => setSidebarOpen(true)}
            className="text-navy text-xl cursor-pointer"
            aria-label="Open menu"
          >
            ☰
          </button>
          <span className="ml-md font-heading font-semibold text-navy">Support Chat</span>
        </header>
        <main className="flex-1 overflow-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
