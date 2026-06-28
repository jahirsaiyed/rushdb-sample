import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { Button, Input } from "../components/ui";
import { useAuth } from "../hooks/useAuth";

export default function Login() {
  const [customerId, setCustomerId] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (!customerId.trim()) {
      setError("Customer ID is required");
      return;
    }
    setError("");
    setLoading(true);
    try {
      await login(customerId.trim());
      navigate("/", { replace: true });
    } catch {
      setError("Failed to sign in. Check your Customer ID.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex items-center justify-center min-h-screen bg-bg">
      <div className="w-full max-w-sm">
        <div className="bg-surface rounded-lg p-xl shadow-md">
          <h1 className="font-heading text-2xl font-bold text-navy mb-2">Support Chat</h1>
          <p className="text-sm text-slate mb-xl">Sign in with your Customer ID</p>
          <form onSubmit={handleSubmit} className="flex flex-col gap-md">
            <Input
              label="Customer ID"
              placeholder="e.g. cust_001"
              value={customerId}
              onChange={(e) => setCustomerId(e.target.value)}
              error={error}
              disabled={loading}
            />
            <Button type="submit" disabled={loading}>
              {loading ? "Signing in..." : "Sign In"}
            </Button>
          </form>
        </div>
      </div>
    </div>
  );
}
