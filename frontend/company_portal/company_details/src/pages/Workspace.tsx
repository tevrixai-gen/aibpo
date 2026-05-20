import { useState, useEffect } from "react";
import { useAuthStore } from "@/stores/authStore";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Card, CardContent, CardDescription, CardHeader, CardTitle, CardFooter } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { toast } from "sonner";
import { 
  Loader2, Upload, Clock, Globe, Settings as SettingsIcon, Building, 
  Trash2, ShieldCheck, Mic2, BrainCircuit, Rocket, CheckCircle2, 
  AlertCircle, ChevronRight, PlayCircle, Zap, Database, Search
} from "lucide-react";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Checkbox } from "@/components/ui/checkbox";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";
import { apiClient } from "@/lib/api";

const STEPS = [
  { id: "identity", title: "Company Identity", icon: Building },
  { id: "domain", title: "Domain Intelligence", icon: Globe },
  { id: "knowledge", title: "AI Knowledge System", icon: Database },
  { id: "compliance", title: "Compliance Center", icon: ShieldCheck },
  { id: "voice", title: "Voice AI Studio", icon: Mic2 },
  { id: "sandbox", title: "AI Sandbox", icon: PlayCircle },
  { id: "deployment", title: "Deployment", icon: Rocket },
];

export default function Workspace() {
  const [loading, setLoading] = useState(false);
  const [activeStep, setActiveStep] = useState(0);
  const [workspaceData, setWorkspaceData] = useState<any>(null);
  const [domains, setDomains] = useState<any[]>([]);
  const [selectedDomain, setSelectedDomain] = useState<string | null>(null);
  const company = useAuthStore((s) => s.company);
  const [logoPreview, setLogoPreview] = useState<string | null>(null);

  useEffect(() => {
    fetchWorkspaceStatus();
    fetchDomains();
  }, []);

  const fetchWorkspaceStatus = async () => {
    try {
      const res = await apiClient("/workspace/status");
      const data = await res.json();
      setWorkspaceData(data);
    } catch (err) {
      console.error("Failed to fetch workspace status", err);
    }
  };

  const fetchDomains = async () => {
    try {
      const res = await apiClient("/domains");
      const json = await res.json();
      setDomains(json.data || []);
    } catch (err) {
      console.error("Failed to fetch domains", err);
    }
  };

  const handleDomainSelect = async (domainId: string) => {
    setLoading(true);
    try {
      await apiClient("/domains/company/select", {
        method: "POST",
        body: JSON.stringify({ domain_id: domainId })
      });
      setSelectedDomain(domainId);
      toast.success(`${domainId.toUpperCase()} Domain Bootstrapped!`);
      fetchWorkspaceStatus();
    } catch (err: any) {
      toast.error(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleDeploy = async () => {
    setLoading(true);
    try {
      await apiClient("/workspace/deploy", { method: "POST" });
      toast.success("AI Workspace Live!");
      fetchWorkspaceStatus();
    } catch (err: any) {
      toast.error(err.message);
    } finally {
      setLoading(false);
    }
  };

  const readiness = workspaceData?.readiness_score || 0;
  const status = workspaceData?.status || "draft";

  return (
    <div className="max-w-6xl mx-auto space-y-8 pb-20 animate-in fade-in slide-in-from-bottom-4 duration-700">
      {/* --- Readiness Header --- */}
      <header className="relative overflow-hidden rounded-3xl border border-border/50 bg-card/30 backdrop-blur-xl p-8 shadow-2xl ring-1 ring-white/10">
        <div className="absolute top-0 right-0 p-8">
           <Badge variant={status === "live" ? "success" : "warning"} className="px-4 py-1 text-sm font-bold uppercase tracking-widest animate-pulse">
             {status}
           </Badge>
        </div>
        
        <div className="space-y-6">
          <div className="flex items-end justify-between">
            <div>
              <h1 className="text-4xl font-black tracking-tighter bg-gradient-to-r from-foreground to-foreground/70 bg-clip-text text-transparent">
                WORKSPACE ACTIVATION
              </h1>
              <p className="text-muted-foreground text-lg font-medium">Ready to deploy your enterprise AI BPO infrastructure.</p>
            </div>
            <div className="text-right">
              <span className="text-5xl font-black tabular-nums tracking-tighter text-primary">
                {readiness}%
              </span>
              <p className="text-xs uppercase tracking-widest font-bold text-muted-foreground">Readiness Score</p>
            </div>
          </div>
          
          <div className="space-y-2">
            <Progress value={readiness} className="h-3 bg-primary/10" />
            <div className="flex justify-between text-[10px] uppercase font-black tracking-widest text-muted-foreground/60">
               <span>Initialization</span>
               <span>Domain Config</span>
               <span>Intelligence Training</span>
               <span>Compliance Lock</span>
               <span>Deployment Ready</span>
            </div>
          </div>
        </div>
      </header>

      <div className="grid grid-cols-1 lg:grid-cols-[300px_1fr] gap-8">
        {/* --- Stepper Sidebar --- */}
        <aside className="space-y-2">
          {STEPS.map((step, idx) => {
            const isCompleted = workspaceData?.steps[step.id];
            const isActive = activeStep === idx;
            
            return (
              <button
                key={step.id}
                onClick={() => setActiveStep(idx)}
                className={cn(
                  "w-full flex items-center gap-4 p-4 rounded-2xl transition-all duration-300 group relative overflow-hidden border",
                  isActive 
                    ? "bg-primary text-primary-foreground border-primary shadow-lg shadow-primary/20 scale-[1.02]" 
                    : "bg-card/50 text-muted-foreground border-border/50 hover:bg-card hover:border-border"
                )}
              >
                <div className={cn(
                  "h-10 w-10 rounded-xl flex items-center justify-center shrink-0 transition-colors",
                  isActive ? "bg-white/20" : "bg-muted group-hover:bg-primary/10"
                )}>
                  <step.icon className="h-5 w-5" />
                </div>
                <div className="flex flex-col items-start leading-tight">
                  <span className="text-[10px] uppercase font-bold tracking-widest opacity-60">Step 0{idx + 1}</span>
                  <span className="font-bold tracking-tight">{step.title}</span>
                </div>
                {isCompleted && !isActive && (
                  <CheckCircle2 className="ml-auto h-5 w-5 text-success" />
                )}
                {isActive && (
                  <div className="ml-auto h-2 w-2 rounded-full bg-white animate-pulse" />
                )}
              </button>
            );
          })}
        </aside>

        {/* --- Active Step Content --- */}
        <main className="min-w-0">
          {activeStep === 0 && <StepIdentity company={company} onRefresh={fetchWorkspaceStatus} />}
          {activeStep === 1 && <StepDomain domains={domains} onSelect={handleDomainSelect} selected={selectedDomain} />}
          {activeStep === 2 && <StepKnowledge />}
          {activeStep === 3 && <StepCompliance />}
          {activeStep === 4 && <StepVoice />}
          {activeStep === 5 && <StepSandbox />}
          {activeStep === 6 && <StepDeployment onDeploy={handleDeploy} readiness={readiness} />}
        </main>
      </div>
    </div>
  );
}

// --- SUB-COMPONENTS FOR EACH STEP ---

function StepIdentity({ company, onRefresh }: { company: any, onRefresh: () => void }) {
  const [loading, setLoading] = useState(false);

  const handleProfileUpdate = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setLoading(true);
    const data = Object.fromEntries(new FormData(e.currentTarget));
    try {
      await apiClient("/company/profile", { method: "PATCH", body: JSON.stringify(data) });
      toast.success("Identity updated!");
      onRefresh();
    } catch (err: any) {
      toast.error(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Card className="border-border/50 shadow-2xl bg-card/30 backdrop-blur-sm overflow-hidden">
      <CardHeader className="border-b border-border/50 bg-muted/20">
        <CardTitle className="text-2xl font-bold tracking-tight">Enterprise Identity</CardTitle>
        <CardDescription>Configure your global business profile and brand assets.</CardDescription>
      </CardHeader>
      <form onSubmit={handleProfileUpdate}>
        <CardContent className="p-8 space-y-8">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            <div className="space-y-4">
               <div className="space-y-2">
                  <Label className="text-xs uppercase font-black tracking-widest text-muted-foreground">Legal Entity Name</Label>
                  <Input name="company_name" defaultValue={company?.name} className="h-12 bg-background/50 text-lg font-semibold" required />
               </div>
               <div className="space-y-2">
                  <Label className="text-xs uppercase font-black tracking-widest text-muted-foreground">Primary Timezone</Label>
                  <Input name="timezone" defaultValue="Asia/Kolkata" className="h-12 bg-background/50" required />
               </div>
            </div>
            
            <div className="space-y-4">
               <Label className="text-xs uppercase font-black tracking-widest text-muted-foreground">Corporate Branding</Label>
               <div className="h-40 border-2 border-dashed border-border rounded-3xl bg-muted/10 flex flex-col items-center justify-center group hover:bg-muted/20 hover:border-primary/50 transition-all cursor-pointer overflow-hidden relative">
                  <Upload className="h-8 w-8 text-muted-foreground group-hover:text-primary transition-colors mb-2" />
                  <span className="text-xs font-bold text-muted-foreground uppercase tracking-widest">Upload High-Res Logo</span>
                  <span className="text-[10px] text-muted-foreground/60 mt-1">SVG, PNG (Max 5MB)</span>
               </div>
            </div>
          </div>
        </CardContent>
        <CardFooter className="p-6 bg-muted/10 border-t border-border/50 flex justify-end">
           <Button type="submit" disabled={loading} className="h-12 px-8 font-bold rounded-xl shadow-lg shadow-primary/20">
             {loading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
             Save & Continue
           </Button>
        </CardFooter>
      </form>
    </Card>
  );
}

function StepDomain({ domains, onSelect, selected }: { domains: any[], onSelect: (id: string) => void, selected: string | null }) {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold tracking-tight">Domain Selection</h2>
          <p className="text-muted-foreground">Select a pre-trained intelligence model for your industry.</p>
        </div>
        <Badge variant="outline" className="h-8 px-4 font-bold border-primary/20 text-primary">MASTER DOMAINS AVAILABLE: {domains.length}</Badge>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {domains.map((domain) => (
          <Card 
            key={domain.id} 
            className={cn(
              "relative overflow-hidden cursor-pointer transition-all duration-300 border-2",
              selected === domain.id ? "border-primary bg-primary/5 shadow-xl scale-[1.02]" : "border-border/50 hover:border-border hover:bg-muted/50"
            )}
            onClick={() => onSelect(domain.id)}
          >
             <CardHeader>
                <div className="flex items-center justify-between mb-2">
                  <div className="h-12 w-12 rounded-2xl bg-primary/10 flex items-center justify-center">
                    <Globe className="h-6 w-6 text-primary" />
                  </div>
                  {selected === domain.id && <CheckCircle2 className="h-6 w-6 text-primary fill-primary/20" />}
                </div>
                <CardTitle className="text-xl font-bold">{domain.name}</CardTitle>
                <CardDescription className="line-clamp-2">{domain.description || "Industry-specific AI workflows and compliance guardrails."}</CardDescription>
             </CardHeader>
             <CardContent>
                <div className="flex flex-wrap gap-2">
                   <Badge variant="secondary" className="text-[10px] uppercase">Trained Prompt</Badge>
                   <Badge variant="secondary" className="text-[10px] uppercase">CRM Schema</Badge>
                   <Badge variant="secondary" className="text-[10px] uppercase">Compliance V2</Badge>
                </div>
             </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}

function StepKnowledge() {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
           <div className="h-14 w-14 rounded-2xl bg-primary/10 flex items-center justify-center shrink-0">
             <Database className="h-7 w-7 text-primary" />
           </div>
           <div>
             <h2 className="text-3xl font-black tracking-tight">AI KNOWLEDGE OS</h2>
             <p className="text-muted-foreground">Structured and Unstructured intelligence training center.</p>
           </div>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" size="sm" className="font-bold border-border/50">
            <Search className="h-4 w-4 mr-2" /> Search KB
          </Button>
          <Button size="sm" className="font-bold shadow-lg shadow-primary/20">
             <Upload className="h-4 w-4 mr-2" /> Add Knowledge
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
         <Card className="bg-card/30 border-border/50 group hover:border-primary/50 transition-all">
            <CardHeader>
              <div className="h-10 w-10 rounded-xl bg-blue-500/10 flex items-center justify-center mb-2">
                 <Zap className="h-5 w-5 text-blue-500" />
              </div>
              <CardTitle className="text-lg">Structured Data</CardTitle>
              <CardDescription>Product catalogs, pricing sheets, and eligibility rules (SQL-backed).</CardDescription>
            </CardHeader>
            <CardFooter>
               <Button variant="ghost" className="w-full text-xs font-bold uppercase tracking-widest text-blue-500 hover:text-blue-600 hover:bg-blue-500/10">Manage Sheets <ChevronRight className="h-3 w-3 ml-1" /></Button>
            </CardFooter>
         </Card>
         
         <Card className="bg-card/30 border-border/50 group hover:border-primary/50 transition-all">
            <CardHeader>
              <div className="h-10 w-10 rounded-xl bg-purple-500/10 flex items-center justify-center mb-2">
                 <BrainCircuit className="h-5 w-5 text-purple-500" />
              </div>
              <CardTitle className="text-lg">Unstructured Base</CardTitle>
              <CardDescription>PDFs, training manuals, and call scripts (Vector-backed).</CardDescription>
            </CardHeader>
            <CardFooter>
               <Button variant="ghost" className="w-full text-xs font-bold uppercase tracking-widest text-purple-500 hover:text-purple-600 hover:bg-purple-500/10">Manage Files <ChevronRight className="h-3 w-3 ml-1" /></Button>
            </CardFooter>
         </Card>

         <Card className="bg-card/30 border-border/50 group hover:border-primary/50 transition-all">
            <CardHeader>
              <div className="h-10 w-10 rounded-xl bg-orange-500/10 flex items-center justify-center mb-2">
                 <ShieldCheck className="h-5 w-5 text-orange-500" />
              </div>
              <CardTitle className="text-lg">Guardrails & Rules</CardTitle>
              <CardDescription>Explicit constraints and forbidden response logic.</CardDescription>
            </CardHeader>
            <CardFooter>
               <Button variant="ghost" className="w-full text-xs font-bold uppercase tracking-widest text-orange-500 hover:text-orange-600 hover:bg-orange-500/10">Manage Rules <ChevronRight className="h-3 w-3 ml-1" /></Button>
            </CardFooter>
         </Card>
      </div>

      <div className="rounded-3xl border border-border/50 bg-muted/10 p-8 flex flex-col items-center justify-center space-y-4">
         <div className="h-16 w-16 rounded-full border-4 border-dashed border-muted-foreground/30 flex items-center justify-center text-muted-foreground/30">
            <Database className="h-8 w-8" />
         </div>
         <div className="text-center">
            <p className="font-bold text-lg">No Knowledge Context Loaded</p>
            <p className="text-sm text-muted-foreground max-w-xs mx-auto">Upload documents or sync your CRM data to train the AI agent on your business logic.</p>
         </div>
         <Button className="font-bold rounded-xl h-12 px-10 shadow-lg shadow-primary/20">Initialize Ingestion Pipeline</Button>
      </div>
    </div>
  );
}

function StepCompliance() {
  return (
    <Card className="border-border/50 bg-card/30 backdrop-blur-sm">
      <CardHeader>
        <CardTitle>Compliance Center</CardTitle>
        <CardDescription>Enable legal guardrails and DNC registry enforcement.</CardDescription>
      </CardHeader>
      <CardContent className="space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
           {[
             { title: "Record All Conversations", desc: "For legal audit and quality assurance." },
             { title: "Real-time PII Redaction", desc: "Automatically mask sensitive data in transcripts." },
             { title: "DNC Registry Sync", desc: "Auto-block numbers on national DNC lists." },
             { title: "Working Hours Lock", desc: "Prevent calls outside authorized time windows." }
           ].map((item, idx) => (
             <div key={idx} className="flex items-start gap-4 p-4 border border-border/50 rounded-2xl bg-muted/20">
                <Checkbox id={`comp-${idx}`} className="mt-1" defaultChecked />
                <div className="space-y-1">
                  <Label htmlFor={`comp-${idx}`} className="font-bold cursor-pointer">{item.title}</Label>
                  <p className="text-xs text-muted-foreground">{item.desc}</p>
                </div>
             </div>
           ))}
        </div>
      </CardContent>
    </Card>
  );
}

function StepVoice() {
  return (
    <Card className="border-border/50 bg-card/30 backdrop-blur-sm">
       <CardHeader>
         <CardTitle>Voice AI Studio</CardTitle>
         <CardDescription>Tune the personality and acoustic profile of your AI agent.</CardDescription>
       </CardHeader>
       <CardContent className="space-y-8">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
             <div className="space-y-4">
                <Label className="text-xs font-black uppercase tracking-widest text-muted-foreground">Select Voice Model</Label>
                <div className="grid grid-cols-2 gap-4">
                   <div className="p-4 border-2 border-primary rounded-2xl bg-primary/5 cursor-pointer relative">
                      <span className="font-bold block">Rachel</span>
                      <span className="text-[10px] text-muted-foreground uppercase">Professional Female</span>
                      <CheckCircle2 className="absolute top-2 right-2 h-4 w-4 text-primary" />
                   </div>
                   <div className="p-4 border border-border rounded-2xl hover:bg-muted/50 cursor-pointer">
                      <span className="font-bold block">Marcus</span>
                      <span className="text-[10px] text-muted-foreground uppercase">Senior Consultant</span>
                   </div>
                </div>
             </div>
             
             <div className="space-y-6">
                <div className="space-y-3">
                  <div className="flex justify-between">
                    <Label className="text-xs font-black uppercase tracking-widest">Acoustic Stability</Label>
                    <span className="text-xs font-bold text-primary">85%</span>
                  </div>
                  <Progress value={85} className="h-1.5" />
                </div>
                <div className="space-y-3">
                  <div className="flex justify-between">
                    <Label className="text-xs font-black uppercase tracking-widest">Latency Optimization</Label>
                    <span className="text-xs font-bold text-primary">Ultra-Low</span>
                  </div>
                  <Progress value={95} className="h-1.5" />
                </div>
             </div>
          </div>
          
          <Button variant="outline" className="w-full h-14 rounded-2xl border-dashed border-2 hover:bg-muted/50 font-bold group">
             <Mic2 className="mr-2 h-5 w-5 text-primary group-hover:scale-110 transition-transform" /> 
             Preview AI Voice Personality
          </Button>
       </CardContent>
    </Card>
  );
}

function StepSandbox() {
  return (
    <div className="space-y-6">
       <div className="p-10 border-2 border-dashed border-border rounded-[2rem] bg-muted/10 flex flex-col items-center justify-center text-center space-y-6">
          <div className="h-24 w-24 rounded-full bg-gradient-to-tr from-primary to-blue-600 p-[2px] animate-pulse">
             <div className="h-full w-full rounded-full bg-background flex items-center justify-center">
                <PlayCircle className="h-10 w-10 text-primary" />
             </div>
          </div>
          <div className="space-y-2">
             <h3 className="text-2xl font-black tracking-tight uppercase">AI Simulation Sandbox</h3>
             <p className="text-muted-foreground max-w-sm mx-auto">Verify your Knowledge Base and Voice settings by interacting with the agent in a safe, non-billing environment.</p>
          </div>
          <div className="flex gap-4">
             <Button className="h-12 px-10 rounded-2xl font-bold shadow-lg shadow-primary/20 bg-gradient-to-r from-primary to-blue-600 border-0">Start Voice Test</Button>
             <Button variant="outline" className="h-12 px-10 rounded-2xl font-bold border-border/50">Open Chat Console</Button>
          </div>
       </div>
       
       <div className="grid grid-cols-2 gap-4">
          <div className="p-4 border border-border/50 rounded-2xl bg-muted/20">
             <p className="text-xs font-bold uppercase tracking-widest text-muted-foreground mb-2">Simulated Confidence</p>
             <span className="text-2xl font-black">-- %</span>
          </div>
          <div className="p-4 border border-border/50 rounded-2xl bg-muted/20">
             <p className="text-xs font-bold uppercase tracking-widest text-muted-foreground mb-2">Hallucination Risk</p>
             <span className="text-2xl font-black text-success">Low</span>
          </div>
       </div>
    </div>
  );
}

function StepDeployment({ onDeploy, readiness }: { onDeploy: () => void, readiness: number }) {
  const isReady = readiness >= 80;

  return (
    <div className="flex flex-col items-center justify-center py-12 text-center space-y-8">
       <div className={cn(
         "h-32 w-32 rounded-full flex items-center justify-center text-white shadow-2xl relative",
         isReady ? "bg-primary shadow-primary/40" : "bg-muted text-muted-foreground"
       )}>
          <Rocket className={cn("h-16 w-16", isReady && "animate-bounce")} />
          {isReady && (
            <div className="absolute inset-0 rounded-full bg-primary animate-ping opacity-20" />
          )}
       </div>

       <div className="space-y-2">
          <h2 className="text-4xl font-black tracking-tighter uppercase">Production Launchpad</h2>
          <p className="text-muted-foreground max-w-md mx-auto text-lg font-medium">
             Deploy your AI Call Center to production. This will provision your dedicated SIP infrastructure and initialize real-time event logs.
          </p>
       </div>

       {!isReady && (
         <div className="flex items-center gap-2 p-4 bg-warning/10 border border-warning/20 rounded-2xl text-warning text-sm font-bold">
            <AlertCircle className="h-5 w-5" />
            Minimum 80% Readiness Score required for Production.
         </div>
       )}

       <div className="flex flex-col items-center gap-4 w-full max-w-sm">
          <Button 
            onClick={onDeploy} 
            disabled={!isReady} 
            className="h-16 w-full rounded-2xl text-xl font-black uppercase tracking-widest shadow-2xl transition-all hover:scale-[1.02] active:scale-[0.98]"
          >
             Initialize Production
          </Button>
          <p className="text-[10px] text-muted-foreground uppercase tracking-widest font-black">
             Estimated Provisioning Time: ~180 Seconds
          </p>
       </div>
    </div>
  );
}
