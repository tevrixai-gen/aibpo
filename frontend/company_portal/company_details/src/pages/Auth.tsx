import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuthStore } from "@/stores/authStore";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { toast } from "sonner";
import { Loader2, ShieldCheck, Zap } from "lucide-react";

export default function Auth() {
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const setAuth = useAuthStore((s) => s.setAuth);

  const handleLogin = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setLoading(true);
    const formData = new FormData(e.currentTarget);
    const data = Object.fromEntries(formData);

    try {
      const res = await fetch("/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      });
      
      const result = await res.json();
      if (!res.ok) {
        // Handle FastAPI validation errors (422) which return detail as a list
        let errorMsg = result.detail;
        if (Array.isArray(result.detail)) {
          errorMsg = result.detail.map((err: any) => `${err.loc[err.loc.length - 1]}: ${err.msg}`).join(", ");
        }
        throw new Error(errorMsg || "Invalid credentials");
      }
      
      // The backend returns { success: true, data: { access_token, user: { company_id, ... } } }
      setAuth(result.data.access_token, result.data.user, { id: result.data.user.company_id });
      toast.success("Welcome back!");
      navigate("/");
    } catch (err: any) {
      toast.error(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleRegister = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setLoading(true);
    const formData = new FormData(e.currentTarget);
    const data = Object.fromEntries(formData);

    try {
      const res = await fetch("/auth/company-register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      });

      const result = await res.json();
      if (!res.ok) {
        // Handle FastAPI validation errors (422) which return detail as a list
        let errorMsg = result.detail;
        if (Array.isArray(result.detail)) {
          errorMsg = result.detail.map((err: any) => `${err.loc[err.loc.length - 1]}: ${err.msg}`).join(", ");
        }
        throw new Error(errorMsg || "Registration failed");
      }
      
      setAuth(result.data.access_token, result.data.user, { id: result.data.user.company_id });
      toast.success("Company registered successfully!");
      navigate("/");
    } catch (err: any) {
      toast.error(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-muted/30 p-4">
      <div className="absolute top-8 left-8 flex items-center gap-2">
        <div className="grid h-8 w-8 place-items-center rounded-lg bg-primary shadow-lg shadow-primary/20">
          <Zap className="h-5 w-5 text-primary-foreground" />
        </div>
        <span className="text-xl font-bold tracking-tight">Tevrix AI</span>
      </div>

      <div className="w-full max-w-[440px] space-y-6 animate-in fade-in zoom-in-95 duration-500">
        <Tabs defaultValue="login" className="w-full">
          <TabsList className="grid w-full grid-cols-2 mb-4">
            <TabsTrigger value="login">Login</TabsTrigger>
            <TabsTrigger value="register">Register</TabsTrigger>
          </TabsList>

          <TabsContent value="login">
            <Card className="border-border/50 shadow-xl shadow-primary/5">
              <CardHeader className="space-y-1">
                <CardTitle className="text-2xl font-bold">Sign in</CardTitle>
                <CardDescription>Enter your credentials to access your portal</CardDescription>
              </CardHeader>
              <form onSubmit={handleLogin}>
                <CardContent className="space-y-4">
                  <div className="space-y-2">
                    <Label htmlFor="email">Email address</Label>
                    <Input id="email" name="email" type="email" placeholder="admin@tevrix.ai" required />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="password">Password</Label>
                    <Input id="password" name="password" type="password" required />
                  </div>
                </CardContent>
                <CardFooter>
                  <Button className="w-full" type="submit" disabled={loading}>
                    {loading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
                    Sign In
                  </Button>
                </CardFooter>
              </form>
            </Card>
          </TabsContent>

          <TabsContent value="register">
            <Card className="border-border/50 shadow-xl shadow-primary/5">
              <CardHeader className="space-y-1">
                <CardTitle className="text-2xl font-bold">Create company</CardTitle>
                <CardDescription>Start your AI BPO journey today</CardDescription>
              </CardHeader>
              <form onSubmit={handleRegister}>
                <CardContent className="space-y-4 max-h-[400px] overflow-y-auto pr-2 custom-scrollbar">
                  <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-2">
                      <Label htmlFor="company_name">Company Name</Label>
                      <Input id="company_name" name="company_name" placeholder="Tevrix AI" required />
                    </div>
                    <div className="space-y-2">
                      <Label htmlFor="company_slug">Slug</Label>
                      <Input id="company_slug" name="company_slug" placeholder="tevrix-ai" required />
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-2">
                      <Label htmlFor="admin_first_name">First Name</Label>
                      <Input id="admin_first_name" name="admin_first_name" required />
                    </div>
                    <div className="space-y-2">
                      <Label htmlFor="admin_last_name">Last Name</Label>
                      <Input id="admin_last_name" name="admin_last_name" required />
                    </div>
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="reg_email">Admin Email</Label>
                    <Input id="reg_email" name="admin_email" type="email" required />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="reg_password">Password</Label>
                    <Input id="reg_password" name="admin_password" type="password" required />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="admin_phone">Phone</Label>
                    <Input id="admin_phone" name="admin_phone" required />
                  </div>
                </CardContent>
                <CardFooter className="pt-4">
                  <Button className="w-full" type="submit" disabled={loading}>
                    {loading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
                    Create Account
                  </Button>
                </CardFooter>
              </form>
            </Card>
          </TabsContent>
        </Tabs>

        <div className="flex items-center justify-center gap-2 text-xs text-muted-foreground">
          <ShieldCheck className="h-3.5 w-3.5" />
          <span>FAANG-Grade Security Architecture</span>
        </div>
      </div>
    </div>
  );
}
