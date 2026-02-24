"use client";

import { ChangeEvent, FormEvent, useMemo, useState } from "react";

type ConvertMode = "jpg-to-img" | "heic-to-png";

const modeConfig: Record<ConvertMode, { title: string; accept: string; endpoint: string }> = {
  "jpg-to-img": {
    title: "JPG to IMG (rename extension)",
    accept: ".jpg,.jpeg,image/jpeg",
    endpoint: "/api/convert/jpg-to-img",
  },
  "heic-to-png": {
    title: "HEIC to PNG",
    accept: ".heic,.heif,image/heic,image/heif",
    endpoint: "/api/convert/heic-to-png",
  },
};

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

function parseDownloadFilename(headerValue: string | null): string | null {
  if (!headerValue) {
    return null;
  }
  const match = /filename="(.+?)"/.exec(headerValue);
  return match?.[1] ?? null;
}

export default function HomePage() {
  const [mode, setMode] = useState<ConvertMode>("jpg-to-img");
  const [file, setFile] = useState<File | null>(null);
  const [error, setError] = useState<string>("");
  const [loading, setLoading] = useState(false);

  const selectedConfig = useMemo(() => modeConfig[mode], [mode]);

  const onFileChange = (event: ChangeEvent<HTMLInputElement>) => {
    const picked = event.target.files?.[0] ?? null;
    setFile(picked);
    setError("");
  };

  const onSubmit = async (event: FormEvent) => {
    event.preventDefault();
    if (!file) {
      setError("Please choose a file first.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const formData = new FormData();
      formData.append("file", file);

      const response = await fetch(`${API_BASE_URL}${selectedConfig.endpoint}`, {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        const payload = (await response.json().catch(() => ({}))) as { detail?: string };
        throw new Error(payload.detail ?? "Conversion failed.");
      }

      const blob = await response.blob();
      const filename =
        parseDownloadFilename(response.headers.get("Content-Disposition")) ?? "converted-file";
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = filename;
      document.body.appendChild(anchor);
      anchor.click();
      anchor.remove();
      URL.revokeObjectURL(url);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Unexpected error occurred.";
      setError(message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="container">
      <h1>Photo Converter</h1>
      <p className="subtitle">Upload a file and convert it instantly.</p>

      <div className="mode-row">
        <button
          type="button"
          className={mode === "jpg-to-img" ? "mode-btn active" : "mode-btn"}
          onClick={() => {
            setMode("jpg-to-img");
            setFile(null);
            setError("");
          }}
        >
          JPG to IMG
        </button>
        <button
          type="button"
          className={mode === "heic-to-png" ? "mode-btn active" : "mode-btn"}
          onClick={() => {
            setMode("heic-to-png");
            setFile(null);
            setError("");
          }}
        >
          HEIC to PNG
        </button>
      </div>

      <form className="panel" onSubmit={onSubmit}>
        <h2>{selectedConfig.title}</h2>
        <input aria-label="Choose file" type="file" accept={selectedConfig.accept} onChange={onFileChange} />
        <button type="submit" disabled={loading}>
          {loading ? "Converting..." : "Convert and Download"}
        </button>
      </form>

      {file ? <p className="file-label">Selected: {file.name}</p> : null}
      {error ? <p className="error">{error}</p> : null}
    </main>
  );
}
