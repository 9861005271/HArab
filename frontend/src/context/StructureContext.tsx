import { createContext, useContext, useState, ReactNode } from "react";

interface StructureContextValue {
  entityId: number | null;
  versionId: number | null;
  setEntityId: (id: number | null) => void;
  setVersionId: (id: number | null) => void;
}

const StructureContext = createContext<StructureContextValue | undefined>(undefined);

export function StructureProvider({ children }: { children: ReactNode }) {
  const [entityId, setEntityId] = useState<number | null>(null);
  const [versionId, setVersionId] = useState<number | null>(null);

  return (
    <StructureContext.Provider value={{ entityId, versionId, setEntityId, setVersionId }}>
      {children}
    </StructureContext.Provider>
  );
}

export function useStructure(): StructureContextValue {
  const ctx = useContext(StructureContext);
  if (!ctx) throw new Error("useStructure must be used within StructureProvider");
  return ctx;
}
