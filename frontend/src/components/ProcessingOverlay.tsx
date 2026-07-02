import { useApp } from "../store";

export function ProcessingOverlay() {
  const status = useApp((s) => s.status);
  const pct = status?.total
    ? Math.round((status.processed / status.total) * 100)
    : null;

  return (
    <div className="fade-up flex flex-col items-center gap-7 text-center">
      {/* Gradient conic ring spinner */}
      <div className="relative flex h-28 w-28 items-center justify-center">
        <div
          className="spin-slow absolute inset-0 rounded-full"
          style={{
            background:
              "conic-gradient(from 0deg, transparent 0deg, #6366f1 140deg, #22d3ee 280deg, transparent 360deg)",
          }}
        />
        <div className="absolute inset-[4px] rounded-full bg-[var(--bg)]" />
        <div
          className="absolute inset-[26px] rounded-full"
          style={{ background: "var(--grad-hero)", filter: "blur(6px)", opacity: 0.85 }}
        />
        <span className="relative font-display text-lg font-bold text-white">
          {pct != null ? `${pct}%` : ""}
        </span>
      </div>

      <div>
        <h2 className="font-display text-2xl font-bold text-[var(--text)]">
          Designing your presentation
        </h2>
        <p className="mx-auto mt-2 max-w-md text-sm text-[var(--text-dim)]">
          Claude is reading{" "}
          <span className="text-[var(--text)]">{status?.filename}</span> section by
          section and rebuilding the content as premium visuals.
        </p>
      </div>

      <div className="w-96">
        <div className="h-1.5 w-full overflow-hidden rounded-full bg-white/8">
          <div
            className="h-full rounded-full transition-all duration-700"
            style={{
              width: pct != null ? `${pct}%` : "35%",
              background: "var(--grad-hero)",
            }}
          />
        </div>
        <p className="mt-3 text-xs font-medium tracking-wide text-[var(--text-faint)]">
          {status?.message || "Working…"}
          {status?.total ? ` · ${status.processed}/${status.total}` : ""}
        </p>
      </div>
    </div>
  );
}
