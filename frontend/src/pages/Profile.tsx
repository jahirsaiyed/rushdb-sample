import { useEffect, useState } from "react";
import { useAuth } from "../hooks/useAuth";
import { api } from "../lib/api";
import { Card, Chip, Spinner } from "../components/ui";

interface MemoryProfile {
  customer_id: string;
  memory: {
    customer?: { trust_score?: number; lifecycle_stage?: string; churn_risk?: number };
    preferences?: { tone?: string; verbosity?: string; language?: string };
    sentiment?: { current?: string; trend?: string; micro_frustrations?: number };
    recent_issues_count?: number;
    self_corrections_count?: number;
  };
}

export default function Profile() {
  const { customerId } = useAuth();
  const [profile, setProfile] = useState<MemoryProfile | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!customerId) return;

    async function load() {
      setLoading(true);
      try {
        const data = await api.get<MemoryProfile>(`/customers/${customerId}/memory`);
        setProfile(data);
      } catch (e) {
        setError(e instanceof Error ? e.message : "Failed to load profile");
      } finally {
        setLoading(false);
      }
    }

    load();
  }, [customerId]);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <Spinner size={32} />
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-xl">
        <h1 className="font-heading text-2xl font-bold text-navy mb-lg">Memory Profile</h1>
        <Card>
          <p className="text-slate text-sm text-center">
            {error.includes("403") ? "Memory profile requires admin access." : error}
          </p>
        </Card>
      </div>
    );
  }

  const mem = profile?.memory;

  return (
    <div className="p-xl max-w-3xl mx-auto">
      <h1 className="font-heading text-2xl font-bold text-navy mb-lg">Memory Profile</h1>
      <p className="text-sm text-slate mb-xl">Customer: {customerId}</p>

      {!mem ? (
        <Card>
          <p className="text-slate text-sm text-center">No memory profile available.</p>
        </Card>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-md">
          {/* Trust & Lifecycle */}
          <Card>
            <h3 className="font-heading text-base font-semibold text-navy mb-md">Customer Overview</h3>
            <div className="flex flex-col gap-sm">
              <div className="flex justify-between items-center">
                <span className="text-sm text-slate">Trust Score</span>
                <span className="font-mono text-sm font-medium text-navy">
                  {mem.customer?.trust_score?.toFixed(1) ?? "N/A"}
                </span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-slate">Lifecycle Stage</span>
                <Chip variant="filter-active">{mem.customer?.lifecycle_stage ?? "Unknown"}</Chip>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-slate">Churn Risk</span>
                <Chip
                  variant={
                    (mem.customer?.churn_risk ?? 0) > 0.7
                      ? "error"
                      : (mem.customer?.churn_risk ?? 0) > 0.4
                        ? "warning"
                        : "success"
                  }
                >
                  {mem.customer?.churn_risk != null
                    ? `${(mem.customer.churn_risk * 100).toFixed(0)}%`
                    : "N/A"}
                </Chip>
              </div>
            </div>
          </Card>

          {/* Preferences */}
          <Card>
            <h3 className="font-heading text-base font-semibold text-navy mb-md">Preferences</h3>
            <div className="flex flex-wrap gap-sm">
              {mem.preferences?.tone && (
                <Chip>Tone: {mem.preferences.tone}</Chip>
              )}
              {mem.preferences?.verbosity && (
                <Chip>Verbosity: {mem.preferences.verbosity}</Chip>
              )}
              {mem.preferences?.language && (
                <Chip>Language: {mem.preferences.language}</Chip>
              )}
            </div>
          </Card>

          {/* Sentiment */}
          <Card>
            <h3 className="font-heading text-base font-semibold text-navy mb-md">Sentiment</h3>
            <div className="flex flex-col gap-sm">
              <div className="flex justify-between items-center">
                <span className="text-sm text-slate">Current</span>
                <Chip
                  variant={
                    mem.sentiment?.current === "positive"
                      ? "success"
                      : mem.sentiment?.current === "negative"
                        ? "error"
                        : "filter"
                  }
                >
                  {mem.sentiment?.current ?? "Neutral"}
                </Chip>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-slate">Trend</span>
                <span className="text-sm text-navy">{mem.sentiment?.trend ?? "Stable"}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-slate">Micro-frustrations</span>
                <span className="font-mono text-sm text-navy">
                  {mem.sentiment?.micro_frustrations ?? 0}
                </span>
              </div>
            </div>
          </Card>

          {/* Interaction Stats */}
          <Card>
            <h3 className="font-heading text-base font-semibold text-navy mb-md">Interaction History</h3>
            <div className="flex flex-col gap-sm">
              <div className="flex justify-between items-center">
                <span className="text-sm text-slate">Recent Issues</span>
                <span className="font-mono text-sm text-navy">
                  {mem.recent_issues_count ?? 0}
                </span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-slate">Self-corrections</span>
                <span className="font-mono text-sm text-navy">
                  {mem.self_corrections_count ?? 0}
                </span>
              </div>
            </div>
          </Card>
        </div>
      )}
    </div>
  );
}
