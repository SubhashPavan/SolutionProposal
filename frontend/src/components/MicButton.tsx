import { Mic, Loader2, Volume2 } from "lucide-react";
import { useApp } from "../store";

export function MicButton() {
  const ask = useApp((s) => s.ask);
  const listening = useApp((s) => s.listening);
  const speaking = useApp((s) => s.speaking);
  const busy = listening || speaking;

  const label = listening ? "Listening…" : speaking ? "Answering…" : "Ask a question";

  return (
    <div className="flex flex-col items-center gap-3">
      <button
        onClick={ask}
        disabled={busy}
        aria-label={label}
        className={`relative flex h-20 w-20 items-center justify-center rounded-full text-white transition ${
          listening ? "pulse-glow" : ""
        }`}
        style={{
          background: "var(--grad-hero)",
          boxShadow: "0 12px 44px -8px rgba(99,102,241,0.75)",
        }}
      >
        <span
          className="absolute inset-0 rounded-full opacity-60"
          style={{ boxShadow: "inset 0 1px 6px rgba(255,255,255,0.5)" }}
        />
        {listening ? (
          <Mic size={30} className="relative" />
        ) : speaking ? (
          <Volume2 size={28} className="relative" />
        ) : (
          <Mic size={30} className="relative" />
        )}
        {speaking && (
          <Loader2 size={72} className="absolute animate-spin opacity-30" />
        )}
      </button>
      <span className="text-xs font-semibold tracking-wide text-[var(--text-dim)]">
        {label}
      </span>
    </div>
  );
}
