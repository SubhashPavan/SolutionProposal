import { ChevronLeft, ChevronRight, Layers } from "lucide-react";
import { useApp } from "../store";

export function StageNav() {
  const visuals = useApp((s) => s.visuals);
  const answerIds = useApp((s) => s.answerIds);
  const answerPos = useApp((s) => s.answerPos);
  const currentId = useApp((s) => s.currentId);
  const next = useApp((s) => s.answerNext);
  const prev = useApp((s) => s.answerPrev);
  const goTo = useApp((s) => s.goTo);

  const current = visuals.find((v) => v.id === currentId);

  // No active answer yet → just show the current visual's title.
  if (answerIds.length <= 1) {
    return (
      <div className="flex items-center justify-center">
        <span className="font-display truncate text-sm font-semibold text-[var(--text-dim)]">
          {current?.title ?? ""}
        </span>
      </div>
    );
  }

  const atStart = answerPos <= 0;
  const atEnd = answerPos >= answerIds.length - 1;
  const btn =
    "flex h-10 w-10 items-center justify-center rounded-full glass text-[var(--text-dim)] transition hover:text-white hover:border-[var(--hairline-strong)] disabled:opacity-25";

  return (
    <div className="flex items-center justify-center gap-5">
      <button onClick={prev} disabled={atStart} aria-label="Previous view" className={btn}>
        <ChevronLeft size={20} />
      </button>

      <div className="flex flex-col items-center">
        <span className="flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-[0.14em] text-[var(--accent-2)]">
          <Layers size={12} /> View {answerPos + 1} of {answerIds.length}
        </span>
        <span className="font-display mt-1 max-w-[420px] truncate text-sm font-semibold text-[var(--text)]">
          {current?.title ?? ""}
        </span>
        <div className="mt-2 flex items-center gap-1.5">
          {answerIds.map((id, idx) => (
            <button
              key={id}
              onClick={() => goTo(idx)}
              aria-label={`View ${idx + 1}`}
              className="h-1.5 rounded-full transition-all duration-300"
              style={
                idx === answerPos
                  ? { width: 22, background: "var(--grad-hero)" }
                  : { width: 6, background: "rgba(255,255,255,0.18)" }
              }
            />
          ))}
        </div>
      </div>

      <button onClick={next} disabled={atEnd} aria-label="Next view" className={btn}>
        <ChevronRight size={20} />
      </button>
    </div>
  );
}
