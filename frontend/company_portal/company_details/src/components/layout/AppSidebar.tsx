import { NavLink, useLocation, useNavigate } from "react-router-dom";
import {
  LayoutDashboard, PhoneCall, Mic2, BarChart3, Plug, ShieldCheck, CreditCard, Sparkles, Settings, LogOut,
} from "lucide-react";
import {
  Sidebar, SidebarContent, SidebarGroup, SidebarGroupContent, SidebarGroupLabel,
  SidebarMenu, SidebarMenuButton, SidebarMenuItem, SidebarHeader, useSidebar, SidebarFooter,
} from "@/components/ui/sidebar";
import { useAuthStore } from "@/stores/authStore";

const items = [
  { title: "Dashboard", url: "/", icon: LayoutDashboard },
  { title: "Campaigns & Dialer", url: "/campaigns", icon: PhoneCall },
  { title: "AI Voice Agent", url: "/voice", icon: Mic2 },
  { title: "Call Analytics", url: "/analytics", icon: BarChart3 },
  { title: "CRM Integrations", url: "/crm", icon: Plug },
  { title: "Compliance & DNC", url: "/compliance", icon: ShieldCheck },
  { title: "Billing", url: "/billing", icon: CreditCard },
  { title: "Workspace Activation", url: "/workspace", icon: Sparkles },
];

export function AppSidebar() {
  const { state } = useSidebar();
  const collapsed = state === "collapsed";
  const { pathname } = useLocation();
  const navigate = useNavigate();
  const logout = useAuthStore((s) => s.logout);
  const isActive = (url: string) => (url === "/" ? pathname === "/" : pathname.startsWith(url));

  const handleLogout = () => {
    logout();
    navigate("/auth");
  };

  return (
    <Sidebar collapsible="icon" className="border-r border-sidebar-border">
      <SidebarHeader className="px-3 py-4">
        <div className="flex items-center gap-2.5">
          <div className="h-9 w-9 rounded-xl bg-gradient-primary grid place-items-center shadow-glow shrink-0">
            <Sparkles className="h-4.5 w-4.5 text-primary-foreground" strokeWidth={2.5} />
          </div>
          {!collapsed && (
            <div className="flex flex-col leading-tight">
              <span className="font-bold tracking-tight">Vox Command</span>
              <span className="text-[10px] uppercase tracking-widest text-muted-foreground">AI BPO Platform</span>
            </div>
          )}
        </div>
      </SidebarHeader>

      <SidebarContent>
        <SidebarGroup>
          <SidebarGroupLabel>Workspace</SidebarGroupLabel>
          <SidebarGroupContent>
            <SidebarMenu>
              {items.map((item) => (
                <SidebarMenuItem key={item.url}>
                  <SidebarMenuButton asChild isActive={isActive(item.url)} tooltip={item.title}>
                    <NavLink to={item.url} end={item.url === "/"}>
                      <item.icon className="h-4 w-4" />
                      <span>{item.title}</span>
                    </NavLink>
                  </SidebarMenuButton>
                </SidebarMenuItem>
              ))}
            </SidebarMenu>
          </SidebarGroupContent>
        </SidebarGroup>
      </SidebarContent>

      <SidebarFooter className="p-3">
        <SidebarMenu>
          <SidebarMenuItem>
             <SidebarMenuButton onClick={handleLogout} tooltip="Logout" className="text-destructive hover:text-destructive hover:bg-destructive/10">
                <LogOut className="h-4 w-4" />
                <span>Sign Out</span>
             </SidebarMenuButton>
          </SidebarMenuItem>
        </SidebarMenu>
      </SidebarFooter>
    </Sidebar>
  );
}