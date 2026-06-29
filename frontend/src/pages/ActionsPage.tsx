import { FormEvent, useEffect, useState } from "react";
import { api } from "../api/client";
import EntityVersionSelector from "../components/EntityVersionSelector";
import { useStructure } from "../context/StructureContext";
import { flattenTree } from "../utils/tree";
import { ACTION_LABELS, ActionType, OrgUnitTreeNode, UnitAction } from "../types";

const ACTION_TYPES: ActionType[] = ["merge", "dissolve", "create", "rename", "modify"];

export default function ActionsPage() {
  const { versionId } = useStructure();
  const [units, setUnits] = useState<OrgUnitTreeNode[]>([]);
  const [actions, setActions] = useState<UnitAction[]>([]);

  const [orgUnitId, setOrgUnitId] = useState<number | "">("");
  const [actionType, setActionType] = useState<ActionType>("create");
  const [relatedUnitIds, setRelatedUnitIds] = useState<number[]>([]);
  const [justification, setJustification] = useState("");

  async function loadData() {
    if (versionId === null) {
      setUnits([]);
      setActions([]);
      return;
    }
    const [treeRes, actionsRes] = await Promise.all([
      api.get<OrgUnitTreeNode[]>("/org-units/tree", { params: { version_id: versionId } }),
      api.get<UnitAction[]>("/unit-actions", { params: { version_id: versionId } }),
    ]);
    setUnits(flattenTree(treeRes.data));
    setActions(actionsRes.data);
  }

  useEffect(() => {
    loadData();
  }, [versionId]);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (versionId === null || orgUnitId === "") return;
    await api.post<UnitAction>("/unit-actions", {
      org_unit_id: orgUnitId,
      version_id: versionId,
      action_type: actionType,
      related_unit_ids: relatedUnitIds.length > 0 ? relatedUnitIds : null,
      justification: justification || null,
    });
    setOrgUnitId("");
    setRelatedUnitIds([]);
    setJustification("");
    await loadData();
  }

  function unitName(id: number): string {
    return units.find((u) => u.id === id)?.name ?? `#${id}`;
  }

  return (
    <div className="page">
      <h1>توثيق الإجراءات على المكونات التنظيمية</h1>
      <EntityVersionSelector />

      {versionId !== null && (
        <div className="grid-two">
          <div className="card">
            <h2>تسجيل إجراء جديد</h2>
            <form onSubmit={handleSubmit}>
              <label>
                المكون التنظيمي
                <select
                  value={orgUnitId}
                  onChange={(e) => setOrgUnitId(e.target.value ? Number(e.target.value) : "")}
                  required
                >
                  <option value="">اختر مكوناً</option>
                  {units.map((unit) => (
                    <option key={unit.id} value={unit.id}>
                      {unit.unit_type} - {unit.name}
                    </option>
                  ))}
                </select>
              </label>

              <label>
                نوع الإجراء
                <select value={actionType} onChange={(e) => setActionType(e.target.value as ActionType)}>
                  {ACTION_TYPES.map((type) => (
                    <option key={type} value={type}>
                      {ACTION_LABELS[type]}
                    </option>
                  ))}
                </select>
              </label>

              {actionType === "merge" && (
                <label>
                  المكونات المدموجة معه
                  <select
                    multiple
                    value={relatedUnitIds.map(String)}
                    onChange={(e) =>
                      setRelatedUnitIds(Array.from(e.target.selectedOptions).map((o) => Number(o.value)))
                    }
                  >
                    {units
                      .filter((u) => u.id !== orgUnitId)
                      .map((unit) => (
                        <option key={unit.id} value={unit.id}>
                          {unit.name}
                        </option>
                      ))}
                  </select>
                </label>
              )}

              <label>
                المبرر
                <textarea value={justification} onChange={(e) => setJustification(e.target.value)} />
              </label>

              <button type="submit">حفظ الإجراء</button>
            </form>
          </div>

          <div className="card">
            <h2>الإجراءات المسجلة</h2>
            {actions.length === 0 ? (
              <p>لا توجد إجراءات مسجلة بعد.</p>
            ) : (
              <ul className="action-list">
                {actions.map((action) => (
                  <li key={action.id}>
                    <strong>{ACTION_LABELS[action.action_type]}</strong> — {unitName(action.org_unit_id)}
                    {action.related_unit_ids && action.related_unit_ids.length > 0 && (
                      <span> مع: {action.related_unit_ids.map(unitName).join("، ")}</span>
                    )}
                    {action.justification && <p className="justification">{action.justification}</p>}
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
