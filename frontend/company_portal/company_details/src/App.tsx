import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Route, Routes } from "react-router-dom";
import { Suspense, lazy } from "react";
import { Toaster as Sonner } from "@/components/ui/sonner";
import { Toaster } from "@/components/ui/toaster";
import { TooltipProvider } from "@/components/ui/tooltip";
import AppLayout from "./components/layout/AppLayout.tsx";
import NotFound from "./pages/NotFound.tsx";
import { useAuthStore } from "./stores/authStore";

const Dashboard = lazy(() => import("./pages/Dashboard.tsx"));
const Campaigns = lazy(() => import("./pages/Campaigns.tsx"));
const Voice = lazy(() => import("./pages/Voice.tsx"));
const Analytics = lazy(() => import("./pages/Analytics.tsx"));
const CRM = lazy(() => import("./pages/CRM.tsx"));
const Compliance = lazy(() => import("./pages/Compliance.tsx"));
const Billing = lazy(() => import("./pages/Billing.tsx"));
const Auth = lazy(() => import("./pages/Auth.tsx"));
const Workspace = lazy(() => import("./pages/Workspace.tsx"));

const queryClient = new QueryClient();

// Auth Guard Component
const ProtectedRoute = ({ children }: { children: React.ReactNode }) => {
  const token = useAuthStore((s) => s.token);
  if (!token) return <Auth />;
  return <>{children}</>;
};

const App = () => (
  <QueryClientProvider client={queryClient}>
    <TooltipProvider>
      <Toaster />
      <Sonner />
      <BrowserRouter>
        <Suspense fallback={<div className="min-h-screen bg-background" />}>
          <Routes>
            <Route path="/auth" element={<Auth />} />
            <Route element={<ProtectedRoute><AppLayout /></ProtectedRoute>}>
              <Route path="/" element={<Dashboard />} />
              <Route path="/campaigns" element={<Campaigns />} />
              <Route path="/voice" element={<Voice />} />
              <Route path="/analytics" element={<Analytics />} />
              <Route path="/crm" element={<CRM />} />
              <Route path="/compliance" element={<Compliance />} />
              <Route path="/billing" element={<Billing />} />
              <Route path="/workspace" element={<Workspace />} />
            </Route>
            <Route path="*" element={<NotFound />} />
          </Routes>
        </Suspense>
      </BrowserRouter>
    </TooltipProvider>
  </QueryClientProvider>
);

export default App;
