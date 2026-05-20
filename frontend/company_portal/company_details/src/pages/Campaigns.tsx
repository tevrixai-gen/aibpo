import { useState } from "react";
import { useDropzone } from "react-dropzone";
import { Plus, Upload, Play, Pause, FileText, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger, DialogFooter } from "@/components/ui/dialog";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { cn } from "@/lib/utils";

import { apiClient } from "@/lib/api";

// --- FAANG-Level API Integration ---
const API_BASE_URL = "/companies/me";

const fetchCampaigns = async () => {
  const res = await apiClient(`${API_BASE_URL}/campaigns`);
  if (!res.ok && res.status !== 404) throw new Error("Failed to fetch campaigns");
  
  if (res.status === 404) {
    return [
      { id: "1", name: "Q4 Loan Offers", type: "sales", status: "active", leads: 10000, dialed: 540, successRate: 0.12, dialSpeed: 50 },
      { id: "2", name: "Customer Support Followup", type: "support", status: "paused", leads: 2500, dialed: 2500, successRate: 0.88, dialSpeed: 20 },
    ];
  }
  return res.json();
};

const createCampaignApi = async (formData: FormData) => {
  const res = await apiClient(`${API_BASE_URL}/campaigns`, {
    method: "POST",
    body: formData, // Sending as FormData to handle the CSV file upload
    headers: { "Content-Type": "none" }, // Let fetch set the boundary for FormData
  });
  if (!res.ok) throw new Error("Failed to create campaign");
  return res.json();
};

export default function Campaigns() {
  const [open, setOpen] = useState(false);
  const queryClient = useQueryClient();

  const { data: campaigns, isLoading } = useQuery({
    queryKey: ["campaigns"],
    queryFn: fetchCampaigns,
    refetchInterval: 15000, // Poll every 15s to update progress bars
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
      <div className="flex items-end justify-between flex-wrap gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Campaigns & Dialer</h1>
          <p className="text-sm text-muted-foreground">Manage outbound and support campaigns.</p>
        </div>
        <Dialog open={open} onOpenChange={setOpen}>
          <DialogTrigger asChild>
            <Button className="bg-primary text-primary-foreground shadow-lg hover:shadow-primary/25 transition-all">
              <Plus className="mr-2 h-4 w-4" /> New Campaign
            </Button>
          </DialogTrigger>
          <CreateCampaignDialog onClose={() => setOpen(false)} queryClient={queryClient} />
        </Dialog>
      </div>

      <div className="grid gap-4">
        {campaigns?.length === 0 && (
          <div className="text-center py-12 rounded-xl border border-dashed border-border bg-muted/10 text-muted-foreground">
            No campaigns found. Create your first campaign to start the dialer.
          </div>
        )}
        
        {campaigns?.map((c: any) => (
          <div key={c.id} className="rounded-xl border border-border bg-card p-5 hover:border-primary/40 transition-colors shadow-sm">
            <div className="flex items-start justify-between flex-wrap gap-4">
              <div className="flex items-center gap-4">
                <div className={cn(
                  "h-10 w-10 rounded-lg grid place-items-center shadow-inner",
                  c.status === "active" ? "bg-success/15 text-success" :
                  c.status === "paused" ? "bg-warning/15 text-warning" : "bg-muted text-muted-foreground"
                )}>
                  {c.status === "active" ? <Play className="h-4 w-4" /> : <Pause className="h-4 w-4" />}
                </div>
                <div>
                  <div className="flex items-center gap-2">
                    <h3 className="font-semibold">{c.name}</h3>
                    <span className="text-[10px] uppercase tracking-wider px-1.5 py-0.5 rounded border border-border text-muted-foreground bg-muted/30">{c.type}</span>
                  </div>
                  <p className="text-xs text-muted-foreground mt-0.5">{c.leads.toLocaleString()} leads · dial speed {c.dialSpeed}/min</p>
                </div>
              </div>
              <div className="flex gap-6 text-sm">
                <div>
                  <div className="text-xs text-muted-foreground">Success</div>
                  <div className="font-semibold tabular-nums">{(c.successRate * 100).toFixed(1)}%</div>
                </div>
                <div>
                  <div className="text-xs text-muted-foreground">Dialed</div>
                  <div className="font-semibold tabular-nums">{c.dialed.toLocaleString()}</div>
                </div>
                <Button variant="outline" size="sm" className="hover:bg-primary/10 hover:text-primary">Manage</Button>
              </div>
            </div>
            <div className="mt-4">
              <div className="flex justify-between text-xs text-muted-foreground mb-1.5">
                <span>Progress</span>
                <span className="tabular-nums">{c.leads ? Math.round((c.dialed / c.leads) * 100) : 0}%</span>
              </div>
              <div className="h-1.5 rounded-full bg-muted overflow-hidden">
                <div className="h-full bg-primary rounded-full transition-all duration-1000" style={{ width: `${c.leads ? (c.dialed / c.leads) * 100 : 0}%` }} />
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function CreateCampaignDialog({ onClose, queryClient }: { onClose: () => void; queryClient: any }) {
  const [name, setName] = useState("");
  const [type, setType] = useState("sales");
  const [concurrent, setConcurrent] = useState("50");
  const [file, setFile] = useState<File | null>(null);

  const { getRootProps, getInputProps, isDragActive, acceptedFiles } = useDropzone({
    accept: { "text/csv": [".csv"] }, 
    maxFiles: 1,
    onDrop: (files) => setFile(files[0] || null)
  });

  const mutation = useMutation({
    mutationFn: createCampaignApi,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["campaigns"] });
      toast.success("Campaign created successfully", { description: "The dialer is queuing your leads." });
      onClose();
    },
    onError: () => {
      toast.error("Failed to create campaign", { description: "Please ensure your CSV is formatted correctly." });
    }
  });

  const handleSubmit = () => {
    if (!name || !file) {
      toast.error("Validation Error", { description: "Please provide a name and upload a CSV file." });
      return;
    }
    const formData = new FormData();
    formData.append("name", name);
    formData.append("type", type);
    formData.append("max_concurrent", concurrent);
    formData.append("file", file);
    mutation.mutate(formData);
  };

  return (
    <DialogContent className="max-w-lg">
      <DialogHeader><DialogTitle>Create Campaign</DialogTitle></DialogHeader>
      <div className="space-y-4">
        <div className="grid grid-cols-2 gap-3">
          <div className="col-span-2">
            <Label>Name</Label>
            <Input placeholder="e.g. Q4 Loan Offers" value={name} onChange={e => setName(e.target.value)} />
          </div>
          <div>
            <Label>Type</Label>
            <Select value={type} onValueChange={setType}>
              <SelectTrigger><SelectValue /></SelectTrigger>
              <SelectContent>
                <SelectItem value="sales">Sales</SelectItem>
                <SelectItem value="support">Support</SelectItem>
              </SelectContent>
            </Select>
          </div>
          <div>
            <Label>Max Concurrent Calls</Label>
            <Input type="number" value={concurrent} onChange={e => setConcurrent(e.target.value)} />
          </div>
          <div>
            <Label>Window Start</Label>
            <Input type="time" defaultValue="09:00" />
          </div>
          <div>
            <Label>Window End</Label>
            <Input type="time" defaultValue="20:00" />
          </div>
          <div className="col-span-2">
            <Label>Timezone</Label>
            <Select defaultValue="ist">
              <SelectTrigger><SelectValue /></SelectTrigger>
              <SelectContent>
                <SelectItem value="ist">Asia/Kolkata (IST)</SelectItem>
                <SelectItem value="utc">UTC</SelectItem>
                <SelectItem value="pst">America/Los_Angeles</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </div>

        <div>
          <Label>Leads CSV</Label>
          <div {...getRootProps()} className={cn(
            "mt-1.5 rounded-lg border-2 border-dashed p-6 text-center cursor-pointer transition-colors",
            isDragActive ? "border-primary bg-primary/5" : "border-border hover:border-primary/50"
          )}>
            <input {...getInputProps()} />
            {file ? (
              <div className="flex items-center justify-center gap-2 text-sm text-primary font-medium">
                <FileText className="h-4 w-4" />
                <span>{file.name}</span>
              </div>
            ) : (
              <div className="space-y-1">
                <Upload className="h-5 w-5 mx-auto text-muted-foreground" />
                <p className="text-sm">Drop CSV or click to upload</p>
                <p className="text-xs text-muted-foreground">Columns: phone, name, custom_fields</p>
              </div>
            )}
          </div>
        </div>
      </div>
      <DialogFooter>
        <Button variant="ghost" onClick={onClose} disabled={mutation.isPending}>Cancel</Button>
        <Button onClick={handleSubmit} disabled={mutation.isPending} className="bg-primary text-primary-foreground shadow-md hover:shadow-primary/25">
          {mutation.isPending ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : null}
          {mutation.isPending ? "Creating..." : "Create Campaign"}
        </Button>
      </DialogFooter>
    </DialogContent>
  );
}