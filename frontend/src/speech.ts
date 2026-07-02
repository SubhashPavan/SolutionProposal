import * as SpeechSDK from "microsoft-cognitiveservices-speech-sdk";
import { api } from "./api";

/**
 * Unified speech interface with two backends:
 *  - Azure Speech Services (when a token is available) — neural voices + robust ASR
 *  - Browser Web Speech API (fallback) — zero-config, Chrome/Edge
 */
export interface SpeechEngine {
  mode: "azure" | "browser";
  listen(onFinal: (text: string) => void, onError: (e: string) => void): void;
  stop(): void;
  speak(text: string): Promise<void>;
  cancelSpeak(): void;
}

const AZURE_VOICE = "en-GB-RyanNeural"; // calm British presenter voice

async function createAzureEngine(): Promise<SpeechEngine | null> {
  let tok: Awaited<ReturnType<typeof api.speechToken>>;
  try {
    tok = await api.speechToken();
  } catch {
    return null;
  }
  if (!tok.enabled || !tok.token) return null;

  const speechConfig = SpeechSDK.SpeechConfig.fromAuthorizationToken(
    tok.token,
    tok.region,
  );
  speechConfig.speechRecognitionLanguage = "en-US";
  speechConfig.speechSynthesisVoiceName = AZURE_VOICE;

  let recognizer: SpeechSDK.SpeechRecognizer | null = null;
  let synthesizer: SpeechSDK.SpeechSynthesizer | null = null;

  return {
    mode: "azure",
    listen(onFinal, onError) {
      const audio = SpeechSDK.AudioConfig.fromDefaultMicrophoneInput();
      recognizer = new SpeechSDK.SpeechRecognizer(speechConfig, audio);
      recognizer.recognizeOnceAsync(
        (result) => {
          if (result.reason === SpeechSDK.ResultReason.RecognizedSpeech) {
            onFinal(result.text);
          } else {
            onError("Didn't catch that — try again.");
          }
          recognizer?.close();
          recognizer = null;
        },
        (err) => {
          onError(String(err));
          recognizer?.close();
          recognizer = null;
        },
      );
    },
    stop() {
      recognizer?.close();
      recognizer = null;
    },
    speak(text) {
      return new Promise((resolve) => {
        synthesizer = new SpeechSDK.SpeechSynthesizer(speechConfig);
        synthesizer.speakTextAsync(
          text,
          () => {
            synthesizer?.close();
            synthesizer = null;
            resolve();
          },
          () => {
            synthesizer?.close();
            synthesizer = null;
            resolve();
          },
        );
      });
    },
    cancelSpeak() {
      synthesizer?.close();
      synthesizer = null;
    },
  };
}

/* eslint-disable @typescript-eslint/no-explicit-any */
function createBrowserEngine(): SpeechEngine {
  const w = window as any;
  const Rec = w.SpeechRecognition || w.webkitSpeechRecognition;
  let recognition: any = null;

  function pickVoice(): SpeechSynthesisVoice | null {
    const voices = window.speechSynthesis?.getVoices?.() || [];
    return (
      voices.find((v) => /en-GB/i.test(v.lang)) ||
      voices.find((v) => /en/i.test(v.lang)) ||
      voices[0] ||
      null
    );
  }

  return {
    mode: "browser",
    listen(onFinal, onError) {
      if (!Rec) {
        onError("Speech recognition isn't supported in this browser. Use Chrome or Edge.");
        return;
      }
      recognition = new Rec();
      recognition.lang = "en-US";
      recognition.interimResults = false;
      recognition.maxAlternatives = 1;
      recognition.onresult = (e: any) => onFinal(e.results[0][0].transcript);
      recognition.onerror = (e: any) => onError(e.error || "recognition error");
      recognition.start();
    },
    stop() {
      recognition?.stop?.();
      recognition = null;
    },
    speak(text) {
      return new Promise((resolve) => {
        if (!window.speechSynthesis) return resolve();
        window.speechSynthesis.cancel();
        const u = new SpeechSynthesisUtterance(text);
        const v = pickVoice();
        if (v) u.voice = v;
        u.rate = 1;
        u.onend = () => resolve();
        u.onerror = () => resolve();
        window.speechSynthesis.speak(u);
      });
    },
    cancelSpeak() {
      window.speechSynthesis?.cancel();
    },
  };
}

let cached: SpeechEngine | null = null;

export async function getSpeechEngine(): Promise<SpeechEngine> {
  if (cached) return cached;
  cached = (await createAzureEngine()) ?? createBrowserEngine();
  return cached;
}
