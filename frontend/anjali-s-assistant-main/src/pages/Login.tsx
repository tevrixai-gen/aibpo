import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";

const Login = () => {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const res = await fetch("http://localhost:8000/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username: email, password })
      });
      if (!res.ok) {
        throw new Error("Invalid credentials");
      }
      const data = await res.json();
      localStorage.setItem("token", data.access_token);
      
      // Decode token to find role (crude client-side decode)
      const payload = JSON.parse(atob(data.access_token.split('.')[1]));
      if (payload.role === "admin") {
        navigate("/admin");
      } else {
        navigate("/customer");
      }
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-canvas-gradient">
      <div
        className="glass-panel w-full max-w-md rounded-2xl p-10"
        style={{ animation: "fade-up-in 0.6s ease-out forwards" }}
      >
        <div className="mb-8 text-center">
          <h1 className="font-heading text-3xl font-normal tracking-wide text-foreground">
            Anjali
          </h1>
          <p className="mt-2 font-body text-sm text-muted-foreground">
            Premium BPO Intelligence
          </p>
        </div>

        <form onSubmit={handleLogin} className="space-y-6">
          <div>
            <Input
              type="email"
              placeholder="you@company.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              className="h-12 border-border bg-muted/30 text-foreground placeholder:text-muted-foreground focus-visible:ring-primary"
            />
          </div>

          <div>
            <Input
              type="password"
              placeholder="••••••••"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              className="h-12 border-border bg-muted/30 text-foreground placeholder:text-muted-foreground focus-visible:ring-primary"
            />
            <div className="mt-4 rounded-lg border border-primary/20 bg-primary/5 p-3 text-center">
              <p className="font-body text-xs text-muted-foreground">
                <strong>Admin:</strong> madhu@gmail.com / madhu123
              </p>
              <p className="font-body text-xs text-muted-foreground mt-1">
                <strong>Company:</strong> companu@gmail.com / company123
              </p>
            </div>
          </div>

          {error && <p className="font-body text-sm text-red-500 text-center">{error}</p>}

          <Button
            type="submit"
            disabled={loading}
            className="h-12 w-full rounded-lg bg-primary font-body text-base font-semibold text-primary-foreground transition-transform duration-200 hover:scale-[1.02] hover:bg-primary/90"
          >
            {loading ? "Authenticating..." : "Enter"}
          </Button>
        </form>
      </div>
    </div>
  );
};

export default Login;
