import { useEffect, useState } from "react";
import { api } from "../api/client";
import { Entity, StructureVersion } from "../types";

export default function DashboardPage() {
  const [entities, setEntities] = useState<Entity[]>([]);
  const [versionsByEntity, setVersionsByEntity] = useState<Record<number, StructureVersion[]>>({});

  useEffect(() => {
    api.get<Entity[]>("/entities").then(async ({ data }) => {
      setEntities(data);
      const entries = await Promise.all(
        data.map(async (entity) => {
          const res = await api.get<StructureVersion[]>("/structure-versions", {
            params: { entity_id: entity.id },
          });
          return [entity.id, res.data] as const;
        }),
      );
      setVersionsByEntity(Object.fromEntries(entries));
    });
  }, []);

  return (
    <div className="page">
      <h1>لوحة عامة — الجهات الحكومية ونسخ الهياكل</h1>
      {entities.length === 0 ? (
        <p>لا توجد جهات حكومية مسجلة بعد.</p>
      ) : (
        <table className="data-table">
          <thead>
            <tr>
              <th>الجهة</th>
              <th>الرمز</th>
              <th>عدد نسخ الهيكل</th>
              <th>أحدث الحالة</th>
            </tr>
          </thead>
          <tbody>
            {entities.map((entity) => {
              const versions = versionsByEntity[entity.id] ?? [];
              return (
                <tr key={entity.id}>
                  <td>{entity.name}</td>
                  <td>{entity.code}</td>
                  <td>{versions.length}</td>
                  <td>{versions[0]?.status ?? "—"}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      )}
    </div>
  );
}
