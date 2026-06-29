import { OrgUnitTreeNode } from "../types";

export function flattenTree(nodes: OrgUnitTreeNode[]): OrgUnitTreeNode[] {
  const result: OrgUnitTreeNode[] = [];
  for (const node of nodes) {
    result.push(node);
    result.push(...flattenTree(node.children));
  }
  return result;
}
