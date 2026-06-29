import { FormEvent, useEffect, useState } from "react";
import { api } from "../api/client";
import EntityVersionSelector from "../components/EntityVersionSelector";
import { useStructure } from "../context/StructureContext";
import { OrgUnit, OrgUnitTreeNode, UNIT_TYPE_OPTIONS, UnitType } from "../types";

function TreeNode({ node, onSelectParent }: { node: OrgUnitTreeNode; onSelectParent: (id: number) => void }) {
  return (
    <li>
      <div className="tree-row">
        <span className="unit-type-badge">{node.unit_type}</span>
        <span>{node.name}</span>
        <span className="job-count">({node.job_count} وظيفة)</span>
        <button type="button" className="link-button" onClick={() => onSelectParent(node.id)}>
          + إضافة فرعي
        </button>
      </div>
      {node.children.length > 0 && (
        <ul>
          {node.children.map((child) => (
            <TreeNode key={child.id} node={child} onSelectParent={onSelectParent} />
          ))}
        </ul>
      )}
    </li>
  );
}

export default function StructureInputPage() {
  const { entityId, versionId } = useStructure();
  const [tree, setTree] = useState<OrgUnitTreeNode[]>([]);
  const [name, setName] = useState("");
  const [unitType, setUnitType] = useState<UnitType>("إدارة");
  const [jobCount, setJobCount] = useState(0);
  const [description, setDescription] = useState("");
  const [parentId, setParentId] = useState<number | null>(null);

  async function loadTree() {
    if (versionId === null) {
      setTree([]);
      return;
    }
    const { data } = await api.get<OrgUnitTreeNode[]>("/org-units/tree", {
      params: { version_id: versionId },
    });
    setTree(data);
  }

  useEffect(() => {
    loadTree();
  }, [versionId]);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (entityId === null || versionId === null || !name.trim()) return;
    await api.post<OrgUnit>("/org-units", {
      entity_id: entityId,
      version_id: versionId,
      parent_id: parentId,
      name: name.trim(),
      unit_type: unitType,
      job_count: jobCount,
      description: description || null,
    });
    setName("");
    setJobCount(0);
    setDescription("");
    setParentId(null);
    await loadTree();
  }

  return (
    <div className="page">
      <h1>إدخال الهيكل التنظيمي الحالي</h1>
      <EntityVersionSelector />

      {versionId !== null && (
        <div className="grid-two">
          <div className="card">
            <h2>إضافة مكون تنظيمي{parentId !== null && ` (فرعي للمكون رقم ${parentId})`}</h2>
            <form onSubmit={handleSubmit}>
              <label>
                الاسم
                <input value={name} onChange={(e) => setName(e.target.value)} required />
              </label>
              <label>
                النوع
                <select value={unitType} onChange={(e) => setUnitType(e.target.value as UnitType)}>
                  {UNIT_TYPE_OPTIONS.map((type) => (
                    <option key={type} value={type}>
                      {type}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                عدد الوظائف
                <input
                  type="number"
                  min={0}
                  value={jobCount}
                  onChange={(e) => setJobCount(Number(e.target.value))}
                />
              </label>
              <label>
                المهام والاختصاصات
                <textarea value={description} onChange={(e) => setDescription(e.target.value)} />
              </label>
              {parentId !== null && (
                <button type="button" className="link-button" onClick={() => setParentId(null)}>
                  إلغاء الإضافة كفرعي (إضافة كمكون جذر)
                </button>
              )}
              <button type="submit">حفظ المكون</button>
            </form>
          </div>

          <div className="card">
            <h2>الهيكل الحالي</h2>
            {tree.length === 0 ? (
              <p>لا توجد مكونات بعد. ابدأ بإضافة مكون جذر (إدارة).</p>
            ) : (
              <ul className="tree-root">
                {tree.map((node) => (
                  <TreeNode key={node.id} node={node} onSelectParent={setParentId} />
                ))}
              </ul>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
