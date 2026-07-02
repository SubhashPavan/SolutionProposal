export interface Visual {
  id: number;
  title: string;
  svg: string;
  summary: string;
  questions: string[];
  section_title: string;
  pages: number[];
}

export interface DocStatus {
  state: "idle" | "processing" | "ready" | "error";
  filename: string;
  message: string;
  total: number;
  processed: number;
  visuals: number;
  progress: number;
}

export interface QueryResult {
  query: string;
  visual_ids: number[];
  narration: string;
  matches: { id: number; score: number }[];
}

export interface SpeechToken {
  enabled: boolean;
  region: string;
  token: string;
}

async function json<T>(res: Response): Promise<T> {
  if (!res.ok) throw new Error((await res.text()) || res.statusText);
  return res.json() as Promise<T>;
}

export const api = {
  async health() {
    return json<{ ok: boolean; llm_ready: boolean; speech_ready: boolean }>(
      await fetch("/api/health"),
    );
  },

  async upload(file: File) {
    const form = new FormData();
    form.append("file", file);
    return json<{ ok: boolean; filename: string }>(
      await fetch("/api/upload", { method: "POST", body: form }),
    );
  },

  async status() {
    return json<DocStatus>(await fetch("/api/status"));
  },

  async document() {
    return json<{ filename: string; state: string; visuals: Visual[] }>(
      await fetch("/api/document"),
    );
  },

  async query(text: string) {
    return json<QueryResult>(
      await fetch("/api/query", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text }),
      }),
    );
  },

  async speechToken() {
    return json<SpeechToken>(await fetch("/api/speech/token"));
  },
};
