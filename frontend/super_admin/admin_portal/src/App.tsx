import { lazy, Suspense } from "react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { Toaster as Sonner } from "@/components/ui/sonner";
import { Toaster } from "@/components/ui/toaster";
import { TooltipProvider } from "@/components/ui/tooltip";
import Landing from "./pages/Landing";
import NotFound from "./pages/NotFound";
import Login from "./pages/Login";
import AdminLayout from "./layouts/AdminLayout";
import { RouteFallback } from "./components/shared/RouteFallback";

const AdminDashboard = lazy(() => import("./pages/admin/Dashboard"));
const AdminCompanies = lazy(() => import("./pages/admin/Companies"));
const AdminInfrastructure = lazy(() => import("./pages/admin/Infrastructure"));
const AdminTelecom = lazy(() => import("./pages/admin/Telecom"));
const AdminBilling = lazy(() => import("./pages/admin/Billing"));
const AgentWorkspace = lazy(() => import("./pages/agent/Workspace"));

const queryClient = new QueryClient({
  defaultOptions: { queries: { staleTime: 30_000, refetchOnWindowFocus: false } },
});

const App = () => (
  <QueryClientProvider client={queryClient}>
    <TooltipProvider>
      <Toaster />
      <Sonner />
      <BrowserRouter>
        <Suspense fallback={<RouteFallback />}>
          <Routes>
            <Route path="/" element={<Landing />} />
            <Route path="/login" element={<Login />} />
            <Route path="/admin" element={<AdminLayout />}>
              <Route index element={<Navigate to="dashboard" replace />} />
              <Route path="dashboard" element={<AdminDashboard />} />
              <Route path="companies" element={<AdminCompanies />} />
              <Route path="infrastructure" element={<AdminInfrastructure />} />
              <Route path="telecom" element={<AdminTelecom />} />
              <Route path="billing" element={<AdminBilling />} />
            </Route>
            <Route path="/agent" element={<AgentWorkspace />} />
            <Route path="*" element={<NotFound />} />
          </Routes>
        </Suspense>
      </BrowserRouter>
    </TooltipProvider>
  </QueryClientProvider>
);

export default App;
