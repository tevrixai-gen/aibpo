import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Button } from "@/components/ui/button";
import { Plus, FileText, Building2, Trash2, Upload } from "lucide-react";

interface LoanPlan {
  id: string;
  name: string;
  interestRate: string;
  tenure: string;
  eligibility: string;
}

interface CompanyDetails {
  name: string;
  description: string;
  contact: string;
}

interface KnowledgeDoc {
  id: string;
  name: string;
  status: "indexing" | "ready";
}

const AdminView = () => {
  const navigate = useNavigate();
  const [company, setCompany] = useState<CompanyDetails>({
    name: "",
    description: "",
    contact: "",
  });
  const [loanPlans, setLoanPlans] = useState<LoanPlan[]>([]);
  const [docs, setDocs] = useState<KnowledgeDoc[]>([
    { id: "1", name: "Loan Regulations 2026.pdf", status: "ready" },
  ]);
  const [activeTab, setActiveTab] = useState<"company" | "loans" | "regulations">("company");
  const [dragOver, setDragOver] = useState(false);
  const [dbStatus, setDbStatus] = useState<{connected: boolean, message: string} | null>(null);

  const checkDbConnection = async () => {
    try {
      const response = await fetch("http://localhost:8000/db-status");
      const data = await response.json();
      setDbStatus(data);
    } catch (error) {
      setDbStatus({ connected: false, message: "Could not connect to API Gateway" });
    }
  };

  const addLoanPlan = () => {
    setLoanPlans((prev) => [
      ...prev,
      {
        id: crypto.randomUUID(),
        name: "",
        interestRate: "",
        tenure: "",
        eligibility: "",
      },
    ]);
  };

  const updateLoanPlan = (id: string, field: keyof LoanPlan, value: string) => {
    setLoanPlans((prev) =>
      prev.map((p) => (p.id === id ? { ...p, [field]: value } : p))
    );
  };

  const removeLoanPlan = (id: string) => {
    setLoanPlans((prev) => prev.filter((p) => p.id !== id));
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    const files = Array.from(e.dataTransfer.files);
    files.forEach((file) => {
      const newDoc: KnowledgeDoc = {
        id: crypto.randomUUID(),
        name: file.name,
        status: "indexing",
      };
      setDocs((prev) => [...prev, newDoc]);
      // Simulate indexing
      setTimeout(() => {
        setDocs((prev) =>
          prev.map((d) => (d.id === newDoc.id ? { ...d, status: "ready" } : d))
        );
      }, 3000);
    });
  };

  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(e.target.files || []);
    files.forEach((file) => {
      const newDoc: KnowledgeDoc = {
        id: crypto.randomUUID(),
        name: file.name,
        status: "indexing",
      };
      setDocs((prev) => [...prev, newDoc]);
      setTimeout(() => {
        setDocs((prev) =>
          prev.map((d) => (d.id === newDoc.id ? { ...d, status: "ready" } : d))
        );
      }, 3000);
    });
  };

  const tabs = [
    { key: "company" as const, label: "Company", icon: Building2 },
    { key: "loans" as const, label: "Loan Plans", icon: FileText },
    { key: "regulations" as const, label: "Regulations", icon: Upload },
  ];

  return (
    <div className="flex min-h-screen bg-canvas-gradient">
      {/* Sidebar */}
      <aside className="flex w-64 flex-col border-r border-border bg-sidebar p-6">
        <h2 className="mb-1 font-heading text-xl text-foreground">Knowledge</h2>
        <p className="mb-6 font-body text-xs text-muted-foreground">
          Anjali's brain
        </p>

        <nav className="mb-8 space-y-1">
          {tabs.map((tab) => (
            <button
              key={tab.key}
              onClick={() => setActiveTab(tab.key)}
              className={`flex w-full items-center gap-3 rounded-lg px-3 py-2.5 font-body text-sm transition-colors ${
                activeTab === tab.key
                  ? "bg-primary/10 text-primary"
                  : "text-muted-foreground hover:text-foreground"
              }`}
            >
              <tab.icon className="h-4 w-4" />
              {tab.label}
            </button>
          ))}
        </nav>

        <div className="flex-1">
          <h3 className="mb-3 font-body text-xs font-semibold uppercase tracking-wider text-muted-foreground">
            Indexed Documents
          </h3>
          <div className="space-y-2">
            {docs.map((doc) => (
              <div
                key={doc.id}
                className="flex items-center gap-2 rounded-lg bg-muted/30 px-3 py-2"
              >
                <div
                  className={`h-2 w-2 rounded-full ${
                    doc.status === "ready" ? "bg-green-500" : "bg-primary animate-pulse"
                  }`}
                />
                <span className="truncate font-body text-xs text-foreground">
                  {doc.name}
                </span>
              </div>
            ))}
          </div>
        </div>

        <button
          onClick={() => navigate("/customer")}
          className="mt-6 font-body text-xs text-muted-foreground transition-colors hover:text-foreground"
        >
          ← Customer View
        </button>
      </aside>

      {/* Main courtyard */}
      <main className="flex-1 p-10">
        <div className="mx-auto max-w-2xl">
          {/* Company Details */}
          {activeTab === "company" && (
            <div style={{ animation: "fade-up-in 0.4s ease-out forwards" }}>
              <h1 className="mb-6 font-heading text-2xl text-foreground">
                Company Details
              </h1>
              <div className="glass-panel space-y-5 rounded-2xl p-8">
                <div>
                  <label className="mb-1.5 block font-body text-sm text-muted-foreground">
                    Company Name
                  </label>
                  <Input
                    value={company.name}
                    onChange={(e) =>
                      setCompany((c) => ({ ...c, name: e.target.value }))
                    }
                    placeholder="Fortune Financial Services"
                    className="h-11 border-border bg-muted/20 text-foreground placeholder:text-muted-foreground focus-visible:ring-primary"
                  />
                </div>
                <div>
                  <label className="mb-1.5 block font-body text-sm text-muted-foreground">
                    Description
                  </label>
                  <Textarea
                    value={company.description}
                    onChange={(e) =>
                      setCompany((c) => ({ ...c, description: e.target.value }))
                    }
                    placeholder="A brief description of your company and services…"
                    className="border-border bg-muted/20 text-foreground placeholder:text-muted-foreground focus-visible:ring-primary"
                    rows={3}
                  />
                </div>
                <div>
                  <label className="mb-1.5 block font-body text-sm text-muted-foreground">
                    Contact Information
                  </label>
                  <Input
                    value={company.contact}
                    onChange={(e) =>
                      setCompany((c) => ({ ...c, contact: e.target.value }))
                    }
                    placeholder="support@fortune.com | +91 98765 43210"
                    className="h-11 border-border bg-muted/20 text-foreground placeholder:text-muted-foreground focus-visible:ring-primary"
                  />
                </div>
                <Button className="bg-primary font-body text-primary-foreground hover:bg-primary/90">
                  Save Details
                </Button>
              </div>

              {/* Database Status Section */}
              <div className="glass-panel mt-6 rounded-2xl p-8">
                <h3 className="mb-4 font-heading text-lg text-foreground">
                  System Connectivity
                </h3>
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <div className={`h-3 w-3 rounded-full ${
                      dbStatus === null ? "bg-muted" : dbStatus.connected ? "bg-green-500" : "bg-red-500"
                    }`} />
                    <span className="font-body text-sm text-foreground">
                      MySQL Database: {dbStatus === null ? "Not checked" : dbStatus.connected ? "Connected" : "Error"}
                    </span>
                  </div>
                  <Button 
                    variant="outline" 
                    size="sm" 
                    onClick={checkDbConnection}
                    className="border-primary/20 text-xs text-primary hover:bg-primary/5"
                  >
                    Check Connection
                  </Button>
                </div>
                {dbStatus && !dbStatus.connected && (
                  <p className="mt-3 font-body text-xs text-red-400">
                    {dbStatus.message}
                  </p>
                )}
                {dbStatus && dbStatus.connected && (
                  <p className="mt-3 font-body text-xs text-green-400">
                    {dbStatus.message}
                  </p>
                )}
              </div>
            </div>
          )}

          {/* Loan Plans */}
          {activeTab === "loans" && (
            <div style={{ animation: "fade-up-in 0.4s ease-out forwards" }}>
              <div className="mb-6 flex items-center justify-between">
                <h1 className="font-heading text-2xl text-foreground">
                  Loan Plans
                </h1>
                <Button
                  onClick={addLoanPlan}
                  size="sm"
                  className="gap-1.5 bg-primary font-body text-primary-foreground hover:bg-primary/90"
                >
                  <Plus className="h-4 w-4" />
                  Add Plan
                </Button>
              </div>

              <div className="space-y-4">
                {loanPlans.length === 0 && (
                  <div className="glass-panel rounded-2xl p-10 text-center">
                    <p className="font-body text-sm text-muted-foreground">
                      No loan plans yet. Click "Add Plan" to create one.
                    </p>
                  </div>
                )}
                {loanPlans.map((plan) => (
                  <div key={plan.id} className="glass-panel rounded-2xl p-6">
                    <div className="mb-4 flex items-start justify-between">
                      <Input
                        value={plan.name}
                        onChange={(e) =>
                          updateLoanPlan(plan.id, "name", e.target.value)
                        }
                        placeholder="Plan Name (e.g. Prime Home Loan)"
                        className="h-10 max-w-xs border-border bg-muted/20 font-body text-foreground placeholder:text-muted-foreground focus-visible:ring-primary"
                      />
                      <button
                        onClick={() => removeLoanPlan(plan.id)}
                        className="ml-2 text-muted-foreground transition-colors hover:text-destructive"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </div>
                    <div className="grid grid-cols-3 gap-3">
                      <div>
                        <label className="mb-1 block font-body text-xs text-muted-foreground">
                          Interest Rate
                        </label>
                        <Input
                          value={plan.interestRate}
                          onChange={(e) =>
                            updateLoanPlan(plan.id, "interestRate", e.target.value)
                          }
                          placeholder="8.25%"
                          className="h-9 border-border bg-muted/20 text-sm text-foreground placeholder:text-muted-foreground focus-visible:ring-primary"
                        />
                      </div>
                      <div>
                        <label className="mb-1 block font-body text-xs text-muted-foreground">
                          Tenure
                        </label>
                        <Input
                          value={plan.tenure}
                          onChange={(e) =>
                            updateLoanPlan(plan.id, "tenure", e.target.value)
                          }
                          placeholder="5–30 years"
                          className="h-9 border-border bg-muted/20 text-sm text-foreground placeholder:text-muted-foreground focus-visible:ring-primary"
                        />
                      </div>
                      <div>
                        <label className="mb-1 block font-body text-xs text-muted-foreground">
                          Eligibility
                        </label>
                        <Input
                          value={plan.eligibility}
                          onChange={(e) =>
                            updateLoanPlan(plan.id, "eligibility", e.target.value)
                          }
                          placeholder="Min ₹5L income"
                          className="h-9 border-border bg-muted/20 text-sm text-foreground placeholder:text-muted-foreground focus-visible:ring-primary"
                        />
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Regulations Upload */}
          {activeTab === "regulations" && (
            <div style={{ animation: "fade-up-in 0.4s ease-out forwards" }}>
              <h1 className="mb-6 font-heading text-2xl text-foreground">
                Regulations & Knowledge
              </h1>
              <div
                onDragOver={(e) => {
                  e.preventDefault();
                  setDragOver(true);
                }}
                onDragLeave={() => setDragOver(false)}
                onDrop={handleDrop}
                className={`glass-panel flex flex-col items-center justify-center rounded-2xl border-2 border-dashed p-16 transition-colors ${
                  dragOver
                    ? "border-primary bg-primary/5"
                    : "border-border"
                }`}
              >
                <Upload className="mb-4 h-10 w-10 text-muted-foreground" />
                <p className="mb-2 font-body text-sm text-foreground">
                  Drop PDFs here to teach Anjali
                </p>
                <p className="mb-6 font-body text-xs text-muted-foreground">
                  Loan regulations, compliance docs, product sheets
                </p>
                <label>
                  <input
                    type="file"
                    accept=".pdf"
                    multiple
                    className="hidden"
                    onChange={handleFileInput}
                  />
                  <span className="cursor-pointer rounded-lg bg-primary px-6 py-2.5 font-body text-sm font-semibold text-primary-foreground transition-transform hover:scale-[1.02]">
                    Browse Files
                  </span>
                </label>
              </div>
            </div>
          )}
        </div>
      </main>
    </div>
  );
};

export default AdminView;
