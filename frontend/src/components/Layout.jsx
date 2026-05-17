import React from "react";
import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  House,
  UploadSimple,
  ClockCounterClockwise,
  SignOut,
  Pulse,
} from "@phosphor-icons/react";
import { useAuth } from "@/lib/auth";

const navItems = [
  { to: "/app", icon: House, label: "Workspace", end: true, tid: "nav-workspace" },
  { to: "/app/upload", icon: UploadSimple, label: "Upload", tid: "nav-upload" },
  { to: "/app/history", icon: ClockCounterClockwise, label: "History", tid: "nav-history" },
];

export default function Layout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  return (
    <div className="min-h-screen flex bg-[#0A0A0A] text-white">
      {/* Sidebar */}
      <aside className="w-[72px] md:w-[220px] shrink-0 border-r border-[#262626] flex flex-col">
        <Link to="/app" className="px-4 md:px-5 py-5 border-b border-[#262626] flex items-center gap-2" data-testid="brand-link">
          <Pulse size={22} weight="bold" className="text-[#FF4500]" />
          <span className="hidden md:inline font-display font-black tracking-tighter text-lg">DataSage</span>
        </Link>
        <nav className="flex-1 py-3">
          {navItems.map(({ to, icon: Icon, label, end, tid }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              data-testid={tid}
              className={({ isActive }) =>
                `flex items-center gap-3 px-4 md:px-5 py-3 text-sm font-medium border-l-2 transition-colors ${
                  isActive
                    ? "border-[#FF4500] bg-[#121212] text-white"
                    : "border-transparent text-[#888] hover:text-white hover:bg-[#0f0f0f]"
                }`
              }
            >
              <Icon size={18} weight="bold" />
              <span className="hidden md:inline">{label}</span>
            </NavLink>
          ))}
        </nav>
        <div className="border-t border-[#262626] p-3 md:p-4">
          <div className="hidden md:block text-[10px] font-mono uppercase tracking-[0.2em] text-[#666] mb-1">User</div>
          <div className="hidden md:block text-xs truncate" data-testid="user-email">{user?.email}</div>
          <button
            onClick={() => { logout(); navigate("/login"); }}
            data-testid="logout-btn"
            className="mt-3 w-full flex items-center justify-center md:justify-start gap-2 px-2 py-2 border border-[#262626] hover:border-[#FF4500] hover:text-[#FF4500] text-xs uppercase tracking-[0.2em] font-mono transition-colors"
          >
            <SignOut size={14} weight="bold" />
            <span className="hidden md:inline">Logout</span>
          </button>
        </div>
      </aside>

      {/* Content */}
      <main className="flex-1 min-w-0 flex flex-col">
        <Outlet />
      </main>
    </div>
  );
}
