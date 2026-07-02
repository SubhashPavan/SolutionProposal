import { useEffect } from "react";
import { Sparkles, Mic2, FileText } from "lucide-react";
import { useApp } from "./store";
import { BpLogo } from "./components/BpLogo";
import { LoadButton } from "./components/LoadButton";
import { ProcessingOverlay } from "./components/ProcessingOverlay";
import { SlideStage } from "./components/SlideStage";
import { StageNav } from "./components/StageNav";
import { MicButton } from "./components/MicButton";
import { CaptionBar } from "./components/CaptionBar";

export default function App() {
  const phase = useApp((s) => s.phase);
  const status = useApp((s) => s.status);
  const speechMode = useApp((s) => s.speechMode);
  const initSpeechMode = useApp((s) => s.initSpeechMode);
  const bootstrap = useApp((s) => s.bootstrap);
  const next = useApp((s) => s.answerNext);
  const prev = useApp((s) => s.answerPrev);

  useEffect(() => {
    initSpeechMode();
    bootstrap();
  }, [initSpeechMode, bootstrap]);

  useEffect(() => {
    if (phase !== "ready") return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "ArrowRight") next();
      if (e.key === "ArrowLeft") prev();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [phase, next, prev]);

  return (
    <>
      <div className="aurora" />
      <div className="relative z-[1] flex h-full flex-col">
        {/* Top bar */}
        <header className="flex items-center justify-between border-b border-[var(--hairline)] px-7 py-3.5">
          <BpLogo />
          <div className="flex items-center gap-2.5">
            {phase === "ready" && (
              <span className="inline-flex items-center gap-2 rounded-full border border-[var(--hairline)] bg-[rgba(52,211,153,0.1)] px-3 py-1.5 text-xs font-semibold text-[var(--positive)]">
                <span className="relative flex h-2 w-2">
                  <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-[var(--positive)] opacity-70" />
                  <span className="relative inline-flex h-2 w-2 rounded-full bg-[var(--positive)]" />
                </span>
                Live
              </span>
            )}
            {speechMode && (
              <span className="inline-flex items-center gap-1.5 rounded-full border border-[var(--hairline)] bg-white/[0.03] px-3 py-1.5 text-[11px] font-semibold text-[var(--text-dim)]">
                <Mic2 size={13} />
                {speechMode === "azure" ? "Azure Speech" : "Browser voice"}
              </span>
            )}
            {phase === "ready" ? <LoadButton variant="quiet" /> : <LoadButton />}
          </div>
        </header>

        {/* Main */}
        <main className="flex flex-1 items-center justify-center overflow-hidden px-7 py-6">
          {phase === "idle" && <Welcome />}
          {phase === "processing" && <ProcessingOverlay />}
          {phase === "error" && (
            <div className="max-w-md rounded-xl border border-red-500/30 bg-red-500/10 px-5 py-4 text-center text-sm text-red-300">
              {status?.message || "Something went wrong."}
            </div>
          )}
          {phase === "ready" && (
            <div className="grid h-full w-full max-w-[1720px] grid-cols-1 gap-6 overflow-y-auto lg:grid-cols-[minmax(0,1fr)_380px] lg:gap-7 lg:overflow-hidden">
              <div className="flex min-h-0 flex-col gap-5">
                <div className="min-h-0 flex-1">
                  <SlideStage />
                </div>
                <StageNav />
              </div>

              <aside className="glass-solid grad-border flex flex-col overflow-hidden rounded-[26px]">
                <div className="border-b border-[var(--hairline)] px-6 py-5">
                  <h3 className="font-display flex items-center gap-2 text-base font-bold text-[var(--text)]">
                    <Sparkles size={18} className="text-[var(--accent-2)]" />
                    Live Q&amp;A
                  </h3>
                  <p className="mt-1.5 text-[13px] leading-relaxed text-[var(--text-dim)]">
                    Ask about the proposal — the matching visual appears and narrates itself.
                    Related views play one after another.
                  </p>
                </div>

                <div className="flex flex-1 flex-col justify-between px-6 py-6">
                  <CaptionBar />
                  <div className="mt-6 flex justify-center">
                    <MicButton />
                  </div>
                </div>
              </aside>
            </div>
          )}
        </main>
      </div>
    </>
  );
}

function Welcome() {
  return (
    <div className="fade-up flex max-w-2xl flex-col items-center text-center">
      <div className="mb-7 flex items-center gap-2 rounded-full border border-[var(--hairline)] bg-white/[0.03] px-4 py-1.5 text-xs font-semibold tracking-wide text-[var(--text-dim)]">
        <Sparkles size={13} className="text-[var(--accent-2)]" />
        Powered by Claude · Solution Navigator
      </div>
      <h1 className="font-display text-[46px] font-bold leading-[1.05] tracking-tight text-[var(--text)]">
        Turn your proposal into a{" "}
        <span className="gradient-text">living presentation</span>
      </h1>
      <p className="mt-5 max-w-xl text-[16px] leading-relaxed text-[var(--text-dim)]">
        Load a solution proposal PDF. Claude reads it section by section and rebuilds the
        content as premium, on-brand visuals. When it&apos;s ready, just speak — and the
        right visual answers back.
      </p>
      <div className="mt-8">
        <LoadButton variant="hero" />
      </div>
      <div className="mt-5 flex items-center gap-2 text-xs text-[var(--text-faint)]">
        <FileText size={14} />
        Supports .pdf · voice-driven Q&amp;A
      </div>
    </div>
  );
}
