import { FormEvent, useEffect, useState } from "react";
import { api } from "../api/client";
import { useAuth } from "../auth/AuthContext";
import { Entity, UserRole } from "../types";

const ROLE_OPTIONS: UserRole[] = ["specialist", "analyst", "approver", "admin"];

export default function AdminPage() {
  const { user } = useAuth();
  const [entities, setEntities] = useState<Entity[]>([]);
  const [entityName, setEntityName] = useState("");
  const [entityCode, setEntityCode] = useState("");
  const [entityError, setEntityError] = useState<string | null>(null);

  const [userName, setUserName] = useState("");
  const [userEmail, setUserEmail] = useState("");
  const [userPassword, setUserPassword] = useState("");
  const [userRole, setUserRole] = useState<UserRole>("specialist");
  const [userEntityId, setUserEntityId] = useState<number | "">("");
  const [userMessage, setUserMessage] = useState<string | null>(null);
  const [userError, setUserError] = useState<string | null>(null);

  async function loadEntities() {
    const { data } = await api.get<Entity[]>("/entities");
    setEntities(data);
  }

  useEffect(() => {
    loadEntities();
  }, []);

  if (user?.role !== "admin") {
    return <p className="page">هذه الصفحة مخصصة لمدير النظام فقط.</p>;
  }

  async function handleCreateEntity(e: FormEvent) {
    e.preventDefault();
    setEntityError(null);
    try {
      await api.post("/entities", { name: entityName, code: entityCode });
      setEntityName("");
      setEntityCode("");
      await loadEntities();
    } catch {
      setEntityError("تعذّر إنشاء الجهة. تحقق من أن الرمز غير مستخدم مسبقاً.");
    }
  }

  async function handleCreateUser(e: FormEvent) {
    e.preventDefault();
    setUserError(null);
    setUserMessage(null);
    try {
      await api.post("/auth/register", {
        name: userName,
        email: userEmail,
        password: userPassword,
        role: userRole,
        entity_id: userEntityId === "" ? null : userEntityId,
      });
      setUserMessage(`تم إنشاء المستخدم ${userEmail} بنجاح`);
      setUserName("");
      setUserEmail("");
      setUserPassword("");
      setUserRole("specialist");
      setUserEntityId("");
    } catch {
      setUserError("تعذّر إنشاء المستخدم. تحقق من أن البريد الإلكتروني غير مستخدم مسبقاً.");
    }
  }

  return (
    <div className="page">
      <h1>إدارة النظام</h1>
      <div className="grid-two">
        <div className="card">
          <h2>الجهات الحكومية</h2>
          <form onSubmit={handleCreateEntity}>
            <label>
              اسم الجهة
              <input value={entityName} onChange={(e) => setEntityName(e.target.value)} required />
            </label>
            <label>
              رمز الجهة
              <input value={entityCode} onChange={(e) => setEntityCode(e.target.value)} required />
            </label>
            {entityError && <p className="error">{entityError}</p>}
            <button type="submit">إضافة جهة</button>
          </form>
          <ul>
            {entities.map((entity) => (
              <li key={entity.id}>
                {entity.name} ({entity.code})
              </li>
            ))}
          </ul>
        </div>

        <div className="card">
          <h2>إضافة مستخدم</h2>
          <form onSubmit={handleCreateUser}>
            <label>
              الاسم
              <input value={userName} onChange={(e) => setUserName(e.target.value)} required />
            </label>
            <label>
              البريد الإلكتروني
              <input
                type="email"
                value={userEmail}
                onChange={(e) => setUserEmail(e.target.value)}
                required
              />
            </label>
            <label>
              كلمة المرور
              <input
                type="password"
                value={userPassword}
                onChange={(e) => setUserPassword(e.target.value)}
                required
              />
            </label>
            <label>
              الدور
              <select value={userRole} onChange={(e) => setUserRole(e.target.value as UserRole)}>
                {ROLE_OPTIONS.map((role) => (
                  <option key={role} value={role}>
                    {role}
                  </option>
                ))}
              </select>
            </label>
            <label>
              الجهة التابع لها
              <select
                value={userEntityId}
                onChange={(e) => setUserEntityId(e.target.value ? Number(e.target.value) : "")}
              >
                <option value="">بدون جهة</option>
                {entities.map((entity) => (
                  <option key={entity.id} value={entity.id}>
                    {entity.name}
                  </option>
                ))}
              </select>
            </label>
            {userError && <p className="error">{userError}</p>}
            {userMessage && <p>{userMessage}</p>}
            <button type="submit">إنشاء المستخدم</button>
          </form>
        </div>
      </div>
    </div>
  );
}
