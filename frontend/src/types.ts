export type UserRole = "specialist" | "analyst" | "approver" | "admin";

export interface User {
  id: number;
  name: string;
  email: string;
  role: UserRole;
  entity_id: number | null;
}

export interface Entity {
  id: number;
  name: string;
  code: string;
  created_at: string;
}

export type VersionStatus = "draft" | "submitted" | "approved";

export interface StructureVersion {
  id: number;
  entity_id: number;
  version_label: string;
  status: VersionStatus;
  created_at: string;
}

export type UnitType = "إدارة" | "مديرية" | "قسم";
export type UnitStatus = "current" | "proposed" | "archived";

export interface OrgUnit {
  id: number;
  entity_id: number;
  version_id: number;
  parent_id: number | null;
  name: string;
  unit_type: UnitType;
  code: string | null;
  job_count: number;
  description: string | null;
  status: UnitStatus;
}

export interface OrgUnitTreeNode extends OrgUnit {
  children: OrgUnitTreeNode[];
}

export type ActionType = "merge" | "dissolve" | "create" | "rename" | "modify";

export interface UnitAction {
  id: number;
  org_unit_id: number;
  version_id: number;
  action_type: ActionType;
  related_unit_ids: number[] | null;
  justification: string | null;
  created_at: string;
}

export const ACTION_LABELS: Record<ActionType, string> = {
  merge: "دمج",
  dissolve: "إلغاء",
  create: "استحداث",
  rename: "تعديل اسم",
  modify: "تعديل",
};

export const UNIT_TYPE_OPTIONS: UnitType[] = ["إدارة", "مديرية", "قسم"];
