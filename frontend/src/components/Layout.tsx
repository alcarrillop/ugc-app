import { Link, Outlet, useNavigate } from "react-router-dom";
import { LogOut, Sparkles, Layers, FileText, Image, User as UserIcon } from "lucide-react";
import type { User } from "../lib/types";

export default function Layout({ user, onLogout }: { user: User; onLogout: () => void }) {
  const navigate = useNavigate();

  const handleLogout = () => {
    onLogout();
    navigate("/login");
  };

  return (
    <div className="flex h-screen">
      {/* Sidebar */}
      <aside className="w-64 bg-gray-900 border-r border-gray-800 flex flex-col">
        <div className="p-6 border-b border-gray-800">
          <h1 className="text-xl font-bold flex items-center gap-2">
            <Sparkles className="w-5 h-5 text-purple-400" />
            UGC AI
          </h1>
        </div>

        <nav className="flex-1 p-4 space-y-1">
          <NavLink to="/dashboard" icon={<Layers className="w-4 h-4" />} label="Dashboard" />
          <NavLink to="/brands" icon={<FileText className="w-4 h-4" />} label="Brands" />
          <NavLink to="/generate" icon={<Sparkles className="w-4 h-4" />} label="Create" />
          <NavLink to="/campaigns" icon={<Image className="w-4 h-4" />} label="Campaigns" />
          <NavLink to="/content" icon={<FileText className="w-4 h-4" />} label="Content" />
          <NavLink to="/avatar" icon={<UserIcon className="w-4 h-4" />} label="My Avatar" />
        </nav>

        <div className="p-4 border-t border-gray-800">
          <div className="flex items-center justify-between text-sm">
            <div>
              <p className="text-gray-400">{user.full_name}</p>
              <p className="text-purple-400 font-medium">{user.credits} credits</p>
            </div>
            <button onClick={handleLogout} className="text-gray-500 hover:text-white">
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        </div>
      </aside>

      {/* Main */}
      <main className="flex-1 overflow-y-auto bg-gray-950">
        <div className="max-w-5xl mx-auto p-8">
          <Outlet />
        </div>
      </main>
    </div>
  );
}

function NavLink({ to, icon, label }: { to: string; icon: React.ReactNode; label: string }) {
  return (
    <Link
      to={to}
      className="flex items-center gap-3 px-3 py-2 rounded-lg text-gray-400 hover:text-white hover:bg-gray-800 transition-colors"
    >
      {icon}
      {label}
    </Link>
  );
}
