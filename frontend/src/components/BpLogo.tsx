import InfosysLogo from "./InfosysLogo";

export function BpLogo() {
  return (
    <div className="flex items-center gap-3.5">
      <InfosysLogo height={22} color="#f8fafc" />
      <span className="h-6 w-px bg-[var(--hairline-strong)]" />
      <div className="font-display text-[15px] font-bold tracking-tight text-[var(--text)]">
        Solution Navigator
      </div>
    </div>
  );
}
