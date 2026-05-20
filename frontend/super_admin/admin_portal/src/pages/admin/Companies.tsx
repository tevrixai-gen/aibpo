import { CompanyTable } from "@/components/admin/CompanyTable";
export default function Companies() {
  return (
    <div className="animate-fade-in space-y-4">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Companies</h1>
        <p className="text-sm text-muted-foreground">Tenant management, quotas, and lifecycle controls.</p>
      </div>
      <CompanyTable />
    </div>
  );
}
