import { create } from "zustand";
import { api, type DocStatus, type Visual } from "./api";
import { getSpeechEngine } from "./speech";

type Phase = "idle" | "processing" | "ready" | "error";

let advanceTimer: ReturnType<typeof setTimeout> | null = null;
function clearAdvance() {
  if (advanceTimer) {
    clearTimeout(advanceTimer);
    advanceTimer = null;
  }
}

interface AppState {
  phase: Phase;
  status: DocStatus | null;
  visuals: Visual[];
  speechMode: "azure" | "browser" | null;

  // active answer = an ordered list of visuals to show one after another
  answerIds: number[];
  answerPos: number;
  currentId: number | null;

  listening: boolean;
  speaking: boolean;
  heardText: string;
  answerText: string;

  uploadDoc: (file: File) => Promise<void>;
  pollUntilReady: () => Promise<void>;
  bootstrap: () => Promise<void>;
  initSpeechMode: () => Promise<void>;
  ask: () => Promise<void>;
  answerNext: () => void;
  answerPrev: () => void;
  goTo: (pos: number) => void;
}

export const useApp = create<AppState>((set, get) => ({
  phase: "idle",
  status: null,
  visuals: [],
  speechMode: null,
  answerIds: [],
  answerPos: 0,
  currentId: null,
  listening: false,
  speaking: false,
  heardText: "",
  answerText: "",

  async initSpeechMode() {
    const engine = await getSpeechEngine();
    set({ speechMode: engine.mode });
  },

  async uploadDoc(file) {
    clearAdvance();
    set({
      phase: "processing", visuals: [], answerIds: [], answerPos: 0,
      currentId: null, heardText: "", answerText: "",
    });
    await api.upload(file);
    await get().pollUntilReady();
  },

  async pollUntilReady() {
    // eslint-disable-next-line no-constant-condition
    while (true) {
      const status = await api.status();
      set({ status, phase: status.state as Phase });
      if (status.state === "ready") {
        const doc = await api.document();
        set({ visuals: doc.visuals, currentId: doc.visuals[0]?.id ?? null });
        return;
      }
      if (status.state === "error" || status.state === "idle") return;
      await new Promise((r) => setTimeout(r, 1400));
    }
  },

  async bootstrap() {
    try {
      const status = await api.status();
      set({ status, phase: status.state as Phase });
      if (status.state === "ready") {
        const doc = await api.document();
        set({ visuals: doc.visuals, currentId: doc.visuals[0]?.id ?? null });
      } else if (status.state === "processing") {
        await get().pollUntilReady();
      }
    } catch {
      /* backend not up yet */
    }
  },

  async ask() {
    if (get().listening || get().speaking) return;
    clearAdvance();
    const engine = await getSpeechEngine();
    set({ listening: true, heardText: "", answerText: "" });

    engine.listen(
      async (text) => {
        set({ listening: false, heardText: text });
        try {
          const result = await api.query(text);
          const ids = result.visual_ids.length ? result.visual_ids : [];
          set({
            answerIds: ids,
            answerPos: 0,
            currentId: ids[0] ?? get().currentId,
            answerText: result.narration,
            speaking: true,
          });
          await engine.speak(result.narration);
          set({ speaking: false });
          // After narration, auto-advance through the remaining answer visuals.
          if (ids.length > 1) scheduleAdvance(set, get);
        } catch (e) {
          set({ answerText: `Sorry — ${String(e)}`, speaking: false });
        }
      },
      (err) => set({ listening: false, answerText: err }),
    );
  },

  answerNext() {
    clearAdvance();
    const { answerIds, answerPos } = get();
    if (answerPos < answerIds.length - 1) {
      const pos = answerPos + 1;
      set({ answerPos: pos, currentId: answerIds[pos] });
    }
  },

  answerPrev() {
    clearAdvance();
    const { answerIds, answerPos } = get();
    if (answerPos > 0) {
      const pos = answerPos - 1;
      set({ answerPos: pos, currentId: answerIds[pos] });
    }
  },

  goTo(pos) {
    clearAdvance();
    const { answerIds } = get();
    if (pos >= 0 && pos < answerIds.length) {
      set({ answerPos: pos, currentId: answerIds[pos] });
    }
  },
}));

function scheduleAdvance(
  set: (partial: Partial<AppState>) => void,
  get: () => AppState,
) {
  clearAdvance();
  advanceTimer = setTimeout(() => {
    const { answerIds, answerPos } = get();
    if (answerPos < answerIds.length - 1) {
      const pos = answerPos + 1;
      set({ answerPos: pos, currentId: answerIds[pos] });
      scheduleAdvance(set, get);
    }
  }, 6000);
}
