import { Outlet, useLocation } from "react-router-dom";
import { SidebarProvider, SidebarTrigger } from "@/components/ui/sidebar";
import { AppSidebar } from "./AppSidebar";
import { useLatency } from "@/hooks/useMockSocket";
import { Bell, ChevronRight } from "lucide-react";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { Button } from "@/components/ui/button";

const titles: Record<string, string> = {
  "/": "Command Dashboard",
  "/campaigns": "Campaigns & Dialer",
  "/voice": "AI Voice Agent",
  "/analytics": "Call Analytics",
  "/crm": "CRM Integrations",
  "/compliance": "Compliance & DNC",
  "/billing": "Billing",
  "/workspace": "Workspace Activation Center",
};

export default function AppLayout() {
  const latency = useLatency();
  const { pathname } = useLocation();
  const title = titles[pathname] ?? "Workspace";

  return (
    <SidebarProvider>
      <div className="min-h-screen flex w-full bg-background">
        <AppSidebar />
        <div className="flex-1 flex flex-col min-w-0">
          <header className="sticky top-0 z-40 h-14 flex items-center gap-3 px-4 border-b border-border glass">
            <SidebarTrigger />
            <nav className="flex items-center gap-1.5 text-sm">
              <span className="text-muted-foreground">Acme BPO</span>
              <ChevronRight className="h-3.5 w-3.5 text-muted-foreground" />
              <span className="font-medium">{title}</span>
            </nav>

            <div className="ml-auto flex items-center gap-3">
              <div className="hidden sm:flex items-center gap-2 px-3 py-1.5 rounded-full border border-border bg-card/50">
                <span className="relative flex h-2 w-2">
                  <span className="absolute inline-flex h-full w-full rounded-full bg-success opacity-60 animate-ping" />
                  <span className="relative inline-flex h-2 w-2 rounded-full bg-success" />
                </span>
                <span className="text-xs font-medium tabular-nums">
                  System Latency: <span className="text-foreground">{latency}ms</span>
                </span>
              </div>
              <Button variant="ghost" size="icon" className="h-9 w-9">
                <Bell className="h-4 w-4" />
              </Button>
              <Avatar className="h-8 w-8 ring-2 ring-border">
                <AvatarFallback className="bg-gradient-primary text-primary-foreground text-xs font-semibold">AB</AvatarFallback>
              </Avatar>
            </div>
          </header>

          <main className="flex-1 overflow-y-auto">
            <div className="p-6 max-w-[1600px] mx-auto animate-fade-in">
              <Outlet />
            </div>
          </main>
        </div>
      </div>
    </SidebarProvider>
  );
}