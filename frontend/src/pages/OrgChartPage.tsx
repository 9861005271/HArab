import { useEffect, useMemo, useState } from "react";
import ReactFlow, { Background, Controls, Edge, Node } from "reactflow";
import "reactflow/dist/style.css";
import { api } from "../api/client";
import EntityVersionSelector from "../components/EntityVersionSelector";
import { useStructure } from "../context/StructureContext";
import { flattenTree } from "../utils/tree";
import { ACTION_LABELS, ActionType, OrgUnitTreeNode, UnitAction } from "../types";

const ACTION_COLORS: Record<ActionType, string> = {
  merge: "#fde68a",
  dissolve: "#fca5a5",
  create: "#bbf7d0",
  rename: "#bfdbfe",
  modify: "#e9d5ff",
};
const DEFAULT_COLOR = "#e5e7eb";

const LEVEL_HEIGHT = 140;
const NODE_WIDTH = 220;

function layoutTree(
  nodes: OrgUnitTreeNode[],
  actionByUnit: Map<number, ActionType>,
): { flowNodes: Node[]; flowEdges: Edge[] } {
  const flowNodes: Node[] = [];
  const flowEdges: Edge[] = [];
  let nextX = 0;

  function visit(node: OrgUnitTreeNode, depth: number, parentId: string | null): number {
    if (node.children.length === 0) {
      const x = nextX * NODE_WIDTH;
      nextX += 1;
      placeNode(node, depth, x, parentId);
      return x;
    }
    const childXs = node.children.map((child) => visit(child, depth + 1, String(node.id)));
    const x = (childXs[0] + childXs[childXs.length - 1]) / 2;
    placeNode(node, depth, x, parentId);
    return x;
  }

  function placeNode(node: OrgUnitTreeNode, depth: number, x: number, parentId: string | null) {
    const action = actionByUnit.get(node.id);
    flowNodes.push({
      id: String(node.id),
      position: { x, y: depth * LEVEL_HEIGHT },
      data: {
        label: (
          <div>
            <div style={{ fontWeight: 600 }}>{node.name}</div>
            <div style={{ fontSize: 12 }}>{node.unit_type} · {node.job_count} وظيفة</div>
            {action && <div style={{ fontSize: 11 }}>{ACTION_LABELS[action]}</div>}
          </div>
        ),
      },
      style: {
        background: action ? ACTION_COLORS[action] : DEFAULT_COLOR,
        border: "1px solid #94a3b8",
        borderRadius: 8,
        padding: 8,
        width: 200,
      },
    });
    if (parentId) {
      flowEdges.push({ id: `${parentId}-${node.id}`, source: parentId, target: String(node.id) });
    }
  }

  nodes.forEach((root) => visit(root, 0, null));
  return { flowNodes, flowEdges };
}

export default function OrgChartPage() {
  const { versionId } = useStructure();
  const [tree, setTree] = useState<OrgUnitTreeNode[]>([]);
  const [actions, setActions] = useState<UnitAction[]>([]);

  useEffect(() => {
    if (versionId === null) {
      setTree([]);
      setActions([]);
      return;
    }
    Promise.all([
      api.get<OrgUnitTreeNode[]>("/org-units/tree", { params: { version_id: versionId } }),
      api.get<UnitAction[]>("/unit-actions", { params: { version_id: versionId } }),
    ]).then(([treeRes, actionsRes]) => {
      setTree(treeRes.data);
      setActions(actionsRes.data);
    });
  }, [versionId]);

  const actionByUnit = useMemo(() => {
    const map = new Map<number, ActionType>();
    for (const action of actions) {
      map.set(action.org_unit_id, action.action_type);
    }
    return map;
  }, [actions]);

  const { flowNodes, flowEdges } = useMemo(() => layoutTree(tree, actionByUnit), [tree, actionByUnit]);
  const allUnits = useMemo(() => flattenTree(tree), [tree]);

  return (
    <div className="page">
      <h1>المخطط الهرمي التفاعلي</h1>
      <EntityVersionSelector />

      {versionId !== null && (
        <div className="chart-wrapper">
          {allUnits.length === 0 ? (
            <p>لا توجد بيانات لعرضها لهذه النسخة.</p>
          ) : (
            <div style={{ height: 600, border: "1px solid #cbd5e1", borderRadius: 8 }}>
              <ReactFlow nodes={flowNodes} edges={flowEdges} fitView>
                <Background />
                <Controls />
              </ReactFlow>
            </div>
          )}
          <div className="legend">
            {(Object.keys(ACTION_LABELS) as ActionType[]).map((type) => (
              <span key={type} className="legend-item">
                <span className="legend-dot" style={{ background: ACTION_COLORS[type] }} />
                {ACTION_LABELS[type]}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
