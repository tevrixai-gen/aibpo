import { useEffect } from "react";
import { Outlet, useLocation, useNavigate } from "react-router-dom";
import { SidebarProvider, SidebarTrigger } from "@/components/ui/sidebar";
import { AppSidebar } from "@/components/admin/AppSidebar";
import { StatusPill } from "@/components/shared/StatusPill";
import { useAdminStore } from "@/stores/adminStore";
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuLabel, DropdownMenuSeparator, DropdownMenuTrigger } from "@/components/ui/dropdown-menu";
import { ChevronRight } from "lucide-react";

const labels: Record<string, string> = {
  dashboard: "Global Dashboard", companies: "Companies", infrastructure: "Infrastructure", telecom: "Telecom · SIP", billing: "Billing",
};

export default function AdminLayout() {
  const start = useAdminStore((s) => s.start);
  const stop = useAdminStore((s) => s.stop);
  const { pathname } = useLocation();
  const navigate = useNavigate();
  const seg = pathname.split("/").filter(Boolean)[1] ?? "dashboard";

  useEffect(() => {
    const token = localStorage.getItem("super_admin_token");
    if (!token) {
      navigate("/login", { replace: true });
      return;
    }
    start();
    return () => stop();
  }, [start, stop, navigate]);
  return (
    <SidebarProvider>
      <div className="flex min-h-screen w-full bg-background">
        <AppSidebar />
        <div className="flex min-w-0 flex-1 flex-col">
          <header className="glass sticky top-0 z-30 flex h-14 items-center justify-between border-b border-border px-4">
            <div className="flex items-center gap-3">
              <SidebarTrigger />
              <nav className="flex items-center gap-1.5 text-sm">
                <span className="text-muted-foreground">Admin</span>
                <ChevronRight className="h-3.5 w-3.5 text-muted-foreground" />
                <span className="font-medium">{labels[seg] ?? seg}</span>
              </nav>
            </div>
            <div className="flex items-center gap-3">
              <StatusPill />
              <DropdownMenu>
                <DropdownMenuTrigger className="grid h-8 w-8 place-items-center rounded-full border border-border bg-card text-xs font-medium hover:bg-secondary">AK</DropdownMenuTrigger>
                <DropdownMenuContent align="end" className="w-52">
                  <DropdownMenuLabel><div className="text-sm">Aria Khan</div><div className="text-xs text-muted-foreground">Platform Admin</div></DropdownMenuLabel>
                  <DropdownMenuSeparator />
                  <DropdownMenuItem>Account settings</DropdownMenuItem>
                  <DropdownMenuItem>Audit log</DropdownMenuItem>
                  <DropdownMenuItem className="text-destructive">Sign out</DropdownMenuItem>
                </DropdownMenuContent>
              </DropdownMenu>
            </div>
          </header>
          <main className="flex-1 overflow-auto p-6"><Outlet /></main>
        </div>
      </div>
    </SidebarProvider>
  );
}
