import { NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";

export default function Layout() {
  const { user, logout } = useAuth();

  return (
    <div className="app-shell">
      <header className="topbar">
        <span className="brand">نظام تطوير الهياكل التنظيمية</span>
        <nav>
          <NavLink to="/">لوحة العامة</NavLink>
          <NavLink to="/structure">إدخال الهيكل</NavLink>
          <NavLink to="/actions">الإجراءات</NavLink>
          <NavLink to="/chart">المخطط التفاعلي</NavLink>
          {user?.role === "admin" && <NavLink to="/admin">إدارة النظام</NavLink>}
        </nav>
        <div className="user-info">
          <span>{user?.name} ({user?.role})</span>
          <button onClick={logout}>تسجيل الخروج</button>
        </div>
      </header>
      <main className="content">
        <Outlet />
      </main>
    </div>
  );
}
