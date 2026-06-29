import { FormEvent, useEffect, useState } from "react";
import { api } from "../api/client";
import { useStructure } from "../context/StructureContext";
import { Entity, StructureVersion } from "../types";

export default function EntityVersionSelector() {
  const { entityId, versionId, setEntityId, setVersionId } = useStructure();
  const [entities, setEntities] = useState<Entity[]>([]);
  const [versions, setVersions] = useState<StructureVersion[]>([]);
  const [newVersionLabel, setNewVersionLabel] = useState("");

  useEffect(() => {
    api.get<Entity[]>("/entities").then((res) => setEntities(res.data));
  }, []);

  useEffect(() => {
    if (entityId === null) {
      setVersions([]);
      return;
    }
    api
      .get<StructureVersion[]>("/structure-versions", { params: { entity_id: entityId } })
      .then((res) => setVersions(res.data));
  }, [entityId]);

  async function handleCreateVersion(e: FormEvent) {
    e.preventDefault();
    if (entityId === null || !newVersionLabel.trim()) return;
    const { data } = await api.post<StructureVersion>("/structure-versions", {
      entity_id: entityId,
      version_label: newVersionLabel.trim(),
    });
    setVersions((prev) => [data, ...prev]);
    setVersionId(data.id);
    setNewVersionLabel("");
  }

  return (
    <div className="card selector-card">
      <label>
        الجهة الحكومية
        <select
          value={entityId ?? ""}
          onChange={(e) => {
            const value = e.target.value ? Number(e.target.value) : null;
            setEntityId(value);
            setVersionId(null);
          }}
        >
          <option value="">اختر جهة</option>
          {entities.map((entity) => (
            <option key={entity.id} value={entity.id}>
              {entity.name}
            </option>
          ))}
        </select>
      </label>

      <label>
        نسخة الهيكل
        <select
          value={versionId ?? ""}
          onChange={(e) => setVersionId(e.target.value ? Number(e.target.value) : null)}
          disabled={entityId === null}
        >
          <option value="">اختر نسخة</option>
          {versions.map((version) => (
            <option key={version.id} value={version.id}>
              {version.version_label} ({version.status})
            </option>
          ))}
        </select>
      </label>

      {entityId !== null && (
        <form className="inline-form" onSubmit={handleCreateVersion}>
          <input
            placeholder="اسم نسخة جديدة"
            value={newVersionLabel}
            onChange={(e) => setNewVersionLabel(e.target.value)}
          />
          <button type="submit">إنشاء نسخة</button>
        </form>
      )}
    </div>
  );
}
