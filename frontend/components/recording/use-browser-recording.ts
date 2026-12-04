"use client";

import { useCallback, useEffect, useRef, useState } from "react";

export type CompletedRecording = {
  title: string;
  blob: Blob;
  url: string;
  durationSeconds: number;
};

type RecordingState = "idle" | "requesting" | "recording" | "stopping";

function stopTracks(stream?: MediaStream) {
  stream?.getTracks().forEach((track) => track.stop());
}

type CaptureStage =
  | "preflight"
  | "tab"
  | "microphone"
  | "audio mixing"
  | "recording";

function getCaptureError(error: unknown, stage: CaptureStage) {
  const errorName = error instanceof DOMException ? error.name : "";
  const errorMessage = error instanceof Error ? error.message : "";
  if (
    errorName === "NotSupportedError" ||
    errorMessage.trim().toLowerCase() === "not supported"
  ) {
    if (stage === "tab")
      return "This browser could not share tab audio. If you’re in an embedded preview, open localhost:3000 in a full Chrome or Edge window. Then choose the call tab and enable Share tab audio.";
    if (stage === "microphone")
      return "This browser could not open the microphone. Check site microphone permissions, then try again.";
    if (stage === "audio mixing" || stage === "recording")
      return "This browser cannot mix and record the selected audio sources. Try the latest desktop Chrome or Edge.";
    return "This browser does not support the required capture APIs. Try the latest desktop Chrome or Edge.";
  }
  if (error instanceof DOMException && error.name === "NotAllowedError") {
    return "Capture was cancelled or permission was denied. Nothing was recorded.";
  }
  if (error instanceof DOMException && error.name === "NotFoundError") {
    return "No audio input was found. Connect a microphone and try again.";
  }
  return error instanceof Error
    ? error.message
    : "Could not start recording. Check browser permissions and try again.";
}

export function useBrowserRecording(
  onComplete: (recording: CompletedRecording) => void,
) {
  const [state, setState] = useState<RecordingState>("idle");
  const [error, setError] = useState("");
  const [elapsedSeconds, setElapsedSeconds] = useState(0);
  const [audioUrl, setAudioUrl] = useState("");
  const recorderRef = useRef<MediaRecorder | null>(null);
  const contextRef = useRef<AudioContext | null>(null);
  const displayRef = useRef<MediaStream | null>(null);
  const microphoneRef = useRef<MediaStream | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const startedAtRef = useRef(0);
  const titleRef = useRef("");
  const onCompleteRef = useRef(onComplete);
  const audioUrlRef = useRef("");

  useEffect(() => {
    onCompleteRef.current = onComplete;
  }, [onComplete]);

  const releaseCapture = useCallback(() => {
    stopTracks(displayRef.current ?? undefined);
    stopTracks(microphoneRef.current ?? undefined);
    displayRef.current = null;
    microphoneRef.current = null;
    const context = contextRef.current;
    contextRef.current = null;
    if (context && context.state !== "closed") void context.close();
  }, []);

  const stop = useCallback(() => {
    const recorder = recorderRef.current;
    if (!recorder || recorder.state === "inactive") return;
    setState("stopping");
    recorder.stop();
  }, []);

  const start = useCallback(
    async (title: string) => {
      setError("");
      setState("requesting");
      titleRef.current = title;
      let captureStage: CaptureStage = "preflight";

      try {
        if (!window.isSecureContext) {
          throw new Error(
            "Browser audio capture requires a secure page. Open Vinxa over HTTPS or at localhost.",
          );
        }
        if (
          !navigator.mediaDevices?.getDisplayMedia ||
          !navigator.mediaDevices?.getUserMedia
        ) {
          throw new Error(
            "This browser does not support the required audio capture APIs. Try the latest Chrome or Edge.",
          );
        }
        if (
          typeof MediaRecorder === "undefined" ||
          typeof AudioContext === "undefined"
        ) {
          throw new Error(
            "This browser cannot mix and record audio. Try the latest Chrome or Edge.",
          );
        }

        // The user must select the meeting tab and enable its audio in the browser picker.
        captureStage = "tab";
        displayRef.current = await navigator.mediaDevices.getDisplayMedia({
          video: true,
          audio: true,
        });
        const displaySurface = displayRef.current
          .getVideoTracks()[0]
          ?.getSettings().displaySurface;
        if (displaySurface && displaySurface !== "browser") {
          throw new Error(
            "Choose the browser-tab option in the share picker. Vinxa records one tab, not your full screen or another app.",
          );
        }
        if (displayRef.current.getAudioTracks().length === 0) {
          throw new Error(
            "No tab audio was shared. Select the meeting tab and turn on “Share tab audio” in the browser picker.",
          );
        }

        captureStage = "microphone";
        microphoneRef.current = await navigator.mediaDevices.getUserMedia({
          audio: true,
        });

        captureStage = "audio mixing";
        const context = new AudioContext();
        contextRef.current = context;
        await context.resume();
        const mixedAudio = context.createMediaStreamDestination();
        context
          .createMediaStreamSource(
            new MediaStream(displayRef.current.getAudioTracks()),
          )
          .connect(mixedAudio);
        context
          .createMediaStreamSource(microphoneRef.current)
          .connect(mixedAudio);

        captureStage = "recording";
        const mimeType = [
          "audio/webm;codecs=opus",
          "audio/webm",
          "audio/mp4",
        ].find((candidate) => MediaRecorder.isTypeSupported(candidate));
        const recorder = mimeType
          ? new MediaRecorder(mixedAudio.stream, { mimeType })
          : new MediaRecorder(mixedAudio.stream);
        chunksRef.current = [];
        recorder.ondataavailable = (event) => {
          if (event.data.size > 0) chunksRef.current.push(event.data);
        };
        recorder.onstop = () => {
          const durationSeconds = Math.max(
            1,
            Math.round((Date.now() - startedAtRef.current) / 1000),
          );
          const blob = new Blob(chunksRef.current, {
            type: recorder.mimeType || "audio/webm",
          });
          const url = URL.createObjectURL(blob);
          if (audioUrlRef.current) URL.revokeObjectURL(audioUrlRef.current);
          audioUrlRef.current = url;
          setAudioUrl(url);
          recorderRef.current = null;
          releaseCapture();
          setElapsedSeconds(durationSeconds);
          setState("idle");
          onCompleteRef.current({
            title: titleRef.current,
            blob,
            url,
            durationSeconds,
          });
        };
        recorder.onerror = () => {
          setError(
            "The browser stopped recording unexpectedly. Please try again.",
          );
          if (recorder.state !== "inactive") recorder.stop();
        };
        recorderRef.current = recorder;
        startedAtRef.current = Date.now();
        recorder.start(1000);
        setElapsedSeconds(0);
        setState("recording");

        // Stop the recording if the user ends tab sharing from the browser's own indicator.
        displayRef.current.getVideoTracks().forEach((track) => {
          track.onended = () => stop();
        });
        displayRef.current.getAudioTracks().forEach((track) => {
          track.onended = () => stop();
        });
        return true;
      } catch (captureError) {
        releaseCapture();
        recorderRef.current = null;
        setState("idle");
        setError(getCaptureError(captureError, captureStage));
        return false;
      }
    },
    [releaseCapture, stop],
  );

  useEffect(() => {
    if (state !== "recording") return;
    const timer = window.setInterval(
      () =>
        setElapsedSeconds(
          Math.floor((Date.now() - startedAtRef.current) / 1000),
        ),
      1000,
    );
    return () => window.clearInterval(timer);
  }, [state]);

  useEffect(
    () => () => {
      const recorder = recorderRef.current;
      if (recorder && recorder.state !== "inactive") recorder.stop();
      releaseCapture();
      if (audioUrlRef.current) URL.revokeObjectURL(audioUrlRef.current);
    },
    [releaseCapture],
  );

  return {
    state,
    error,
    elapsedSeconds,
    audioUrl,
    isRecording: state === "recording" || state === "stopping",
    isRequesting: state === "requesting",
    clearError: () => setError(""),
    start,
    stop,
  };
}
