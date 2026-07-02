import { useRef } from "react";
import { Upload, Plus } from "lucide-react";
import { useApp } from "../store";

export function LoadButton({ variant = "solid" }: { variant?: "solid" | "hero" | "quiet" }) {
  const inputRef = useRef<HTMLInputElement>(null);
  const uploadDoc = useApp((s) => s.uploadDoc);
  const phase = useApp((s) => s.phase);
  const busy = phase === "processing";

  const pick = () => inputRef.current?.click();
  const input = (
    <input
      ref={inputRef}
      type="file"
      accept=".pdf"
      hidden
      onChange={(e) => {
        const file = e.target.files?.[0];
        if (file) uploadDoc(file);
        e.target.value = "";
      }}
    />
  );

  // Quiet control — used once a proposal is loaded, so it isn't shouting.
  if (variant === "quiet") {
    return (
      <>
        {input}
        <button
          onClick={pick}
          disabled={busy}
          className="inline-flex items-center gap-1.5 rounded-full border border-[var(--hairline)] bg-white/[0.03] px-3.5 py-2 text-xs font-semibold text-[var(--text-dim)] transition hover:text-white hover:border-[var(--hairline-strong)] disabled:opacity-50"
        >
          <Plus size={14} /> New proposal
        </button>
      </>
    );
  }

  const hero = variant === "hero";
  return (
    <>
      {input}
      <button
        onClick={pick}
        disabled={busy}
        className={`group inline-flex items-center gap-2 rounded-full font-semibold text-white transition disabled:opacity-50 ${
          hero ? "px-7 py-3.5 text-[15px]" : "px-5 py-2.5 text-sm"
        }`}
        style={{
          background: "var(--grad-hero)",
          boxShadow: hero
            ? "0 10px 40px -8px rgba(96,165,250,0.55)"
            : "0 6px 22px -8px rgba(96,165,250,0.5)",
        }}
      >
        <Upload size={hero ? 19 : 17} className="transition group-hover:-translate-y-0.5" />
        Load proposal
      </button>
    </>
  );
}
