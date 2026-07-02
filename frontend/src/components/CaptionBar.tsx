import { Quote, Sparkles } from "lucide-react";
import { useApp } from "../store";

export function CaptionBar() {
  const heardText = useApp((s) => s.heardText);
  const answerText = useApp((s) => s.answerText);

  if (!heardText && !answerText) {
    return (
      <div className="rounded-2xl border border-dashed border-[var(--hairline)] bg-white/[0.02] px-4 py-5 text-center text-sm leading-relaxed text-[var(--text-faint)]">
        Tap the mic and ask anything about the proposal — the matching slide appears and
        speaks for itself.
      </div>
    );
  }

  return (
    <div className="fade-up space-y-3">
      {heardText && (
        <div className="flex items-start gap-2 rounded-xl border border-[var(--hairline)] bg-white/[0.03] px-3.5 py-2.5 text-sm text-[var(--text-dim)]">
          <Quote size={14} className="mt-0.5 shrink-0 text-[var(--accent-2)]" />
          <span className="italic">{heardText}</span>
        </div>
      )}
      {answerText && (
        <div
          className="grad-border flex items-start gap-2.5 rounded-2xl px-4 py-3.5 text-[15px] leading-relaxed text-[var(--text)]"
          style={{ background: "rgba(99,102,241,0.10)" }}
        >
          <Sparkles size={17} className="mt-0.5 shrink-0 text-[var(--accent-2)]" />
          <span>{answerText}</span>
        </div>
      )}
    </div>
  );
}
