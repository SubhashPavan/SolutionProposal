import InfosysLogo from "./InfosysLogo";

export function BpLogo() {
  return (
    <div className="flex items-center gap-3.5">
      <InfosysLogo height={22} color="#f8fafc" />
      <span className="h-6 w-px bg-[var(--hairline-strong)]" />
      <div className="leading-tight">
        <div className="font-display text-[15px] font-bold tracking-tight text-[var(--text)]">
          Solution Navigator
        </div>
        <div className="text-[10px] font-semibold uppercase tracking-[0.22em] text-[var(--text-faint)]">
          BP Global
        </div>
      </div>
    </div>
  );
}
