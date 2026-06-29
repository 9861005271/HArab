import { BrowserRouter, Route, Routes } from "react-router-dom";
import { AuthProvider } from "./auth/AuthContext";
import { StructureProvider } from "./context/StructureContext";
import ProtectedRoute from "./components/ProtectedRoute";
import Layout from "./components/Layout";
import LoginPage from "./pages/LoginPage";
import DashboardPage from "./pages/DashboardPage";
import StructureInputPage from "./pages/StructureInputPage";
import ActionsPage from "./pages/ActionsPage";
import OrgChartPage from "./pages/OrgChartPage";
import AdminPage from "./pages/AdminPage";

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <StructureProvider>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route element={<ProtectedRoute />}>
              <Route element={<Layout />}>
                <Route path="/" element={<DashboardPage />} />
                <Route path="/structure" element={<StructureInputPage />} />
                <Route path="/actions" element={<ActionsPage />} />
                <Route path="/chart" element={<OrgChartPage />} />
                <Route path="/admin" element={<AdminPage />} />
              </Route>
            </Route>
          </Routes>
        </StructureProvider>
      </AuthProvider>
    </BrowserRouter>
  );
}
