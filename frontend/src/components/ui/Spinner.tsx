interface SpinnerProps {
  size?: number;
}

export function Spinner({ size = 24 }: SpinnerProps) {
  return (
    <div
      className="animate-spin rounded-full border-2 border-border border-t-teal"
      style={{ width: size, height: size }}
      role="status"
      aria-label="Loading"
    />
  );
}
