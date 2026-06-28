export type ConnectionStatus = "connected" | "reconnecting" | "disconnected";

const statusConfig: Record<ConnectionStatus, { dot: string; text: string; bg: string }> = {
  connected: { dot: "bg-success", text: "", bg: "" },
  reconnecting: { dot: "bg-warning", text: "Reconnecting...", bg: "bg-warning-bg" },
  disconnected: { dot: "bg-error", text: "Connection lost. Using limited connectivity.", bg: "bg-error-bg" },
};

export function ConnectionBanner({ status }: { status: ConnectionStatus }) {
  const config = statusConfig[status];
  if (status === "connected") return null;

  return (
    <div className={`flex items-center gap-sm px-md py-sm text-sm ${config.bg}`}>
      <span className={`w-2 h-2 rounded-full ${config.dot}`} />
      <span>{config.text}</span>
    </div>
  );
}
