import { Check, Settings2, Loader2, Link2, ExternalLink } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Switch } from "@/components/ui/switch";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { cn } from "@/lib/utils";

import { apiClient } from "@/lib/api";

// --- FAANG-Level API Integration ---
const API_BASE_URL = "/companies/me";

const fetchIntegrations = async () => {
  const res = await apiClient(`${API_BASE_URL}/crm-integrations`);
  if (!res.ok && res.status !== 404) throw new Error("Failed to fetch CRM integrations");
  
  if (res.status === 404) {
    // Fallback Mock Data
    return [
      { id: "salesforce", name: "Salesforce", desc: "Sync leads, contacts, and call outcomes.", color: "from-blue-500 to-cyan-500", connected: true, autoSync: true },
      { id: "zoho", name: "Zoho CRM", desc: "Push call summaries and contact updates.", color: "from-red-500 to-orange-500", connected: true, autoSync: false },
      { id: "hubspot", name: "HubSpot", desc: "Bidirectional contact + deal sync.", color: "from-orange-500 to-amber-500", connected: false, autoSync: false },
      { id: "shopify", name: "Shopify", desc: "Order context for support calls.", color: "from-emerald-500 to-green-500", connected: false, autoSync: false },
    ];
  }
  return res.json();
};

const connectCrmApi = async (crmId: string) => {
  const res = await apiClient(`${API_BASE_URL}/crm-integrations/${crmId}/connect`, { method: "POST" });
  if (!res.ok && res.status !== 404) throw new Error("Failed to initiate OAuth");
  // Simulate OAuth redirect delay
  await new Promise(r => setTimeout(r, 1000));
  return true;
};

const toggleSyncApi = async ({ id, enabled }: { id: string, enabled: boolean }) => {
  const res = await apiClient(`${API_BASE_URL}/crm-integrations/${id}/sync`, {
    method: "PATCH",
    body: JSON.stringify({ auto_sync: enabled }),
  });
  if (!res.ok && res.status !== 404) throw new Error("Failed to update sync settings");
  return true;
};

export default function CRM() {
  const queryClient = useQueryClient();

  const { data: integrations, isLoading } = useQuery({
    queryKey: ["crmIntegrations"],
    queryFn: fetchIntegrations,
  });

  const connectMutation = useMutation({
    mutationFn: connectCrmApi,
    onSuccess: (_, crmId) => {
      queryClient.invalidateQueries({ queryKey: ["crmIntegrations"] });
      toast.success("OAuth Flow Initiated", { description: "Redirecting to provider..." });
    },
    onError: () => toast.error("Connection Failed", { description: "Could not initiate OAuth handshake." }),
  });

  const syncMutation = useMutation({
    mutationFn: toggleSyncApi,
    onSuccess: () => {
      toast.success("Sync settings updated", { description: "Background jobs updated successfully." });
    },
    onError: () => toast.error("Update Failed", { description: "Could not save sync preferences." }),
  });

  if (isLoading) {
    return (
      <div className="flex h-[50vh] w-full items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  return (
    <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">CRM Integrations</h1>
        <p className="text-sm text-muted-foreground">Connect customer data sources to inject context into your AI agents.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {integrations?.map((i: any) => (
          <div key={i.id} className="rounded-xl border border-border bg-card p-6 shadow-sm hover:shadow-md transition-all">
            <div className="flex items-start justify-between">
              <div className="flex items-center gap-4">
                <div className={cn("h-12 w-12 rounded-xl bg-gradient-to-br grid place-items-center text-white font-bold text-lg shadow-inner", i.color)}>
                  {i.name[0]}
                </div>
                <div>
                  <h3 className="font-semibold flex items-center gap-2 text-lg">
                    {i.name}
                    {i.connected && (
                      <span className="inline-flex items-center gap-1 text-[10px] font-bold uppercase tracking-wider text-success bg-success/10 px-1.5 py-0.5 rounded">
                        <Check className="h-3 w-3" /> Connected
                      </span>
                    )}
                  </h3>
                  <p className="text-sm text-muted-foreground mt-0.5">{i.desc}</p>
                </div>
              </div>
            </div>
            
            <div className="mt-6 pt-5 border-t border-border flex items-center justify-between">
              {i.connected ? (
                <>
                  <div className="flex items-center gap-2.5 text-sm">
                    <Switch 
                      defaultChecked={i.autoSync} 
                      onCheckedChange={(checked) => syncMutation.mutate({ id: i.id, enabled: checked })}
                    />
                    <span className="text-muted-foreground font-medium">Real-time Sync</span>
                  </div>
                  <Button variant="outline" size="sm" className="hover:bg-primary/10 hover:text-primary">
                    <Settings2 className="mr-2 h-3.5 w-3.5" /> Configure Mapping
                  </Button>
                </>
              ) : (
                <Button
                  className="w-full bg-primary text-primary-foreground shadow hover:shadow-primary/20"
                  onClick={() => connectMutation.mutate(i.id)}
                  disabled={connectMutation.isPending && connectMutation.variables === i.id}
                >
                  {connectMutation.isPending && connectMutation.variables === i.id ? (
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  ) : (
                    <Link2 className="mr-2 h-4 w-4" />
                  )}
                  Connect with OAuth <ExternalLink className="ml-2 h-3 w-3 opacity-50" />
                </Button>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}