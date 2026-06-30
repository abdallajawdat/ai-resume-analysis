import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { analyze } from "../services/api";

export default function Home() {
  const navigate = useNavigate();
  const [mode, setMode] = useState("paste"); // "paste" | "upload"
  const [resumeText, setResumeText] = useState("");
  const [resumeFile, setResumeFile] = useState(null);
  const [jdText, setJdText] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const canSubmit =
    jdText.trim().length > 20 && (mode === "upload" ? resumeFile : resumeText.trim().length > 20);

  async function handleSubmit(e) {
    e.preventDefault();
    if (!canSubmit) return;
    setLoading(true);
    setError(null);
    try {
      const result = await analyze({
        jdText,
        resumeText: mode === "paste" ? resumeText : undefined,
        resumeFile: mode === "upload" ? resumeFile : undefined,
      });
      navigate(`/report/${result.id}`);
    } catch (err) {
      setError(err?.response?.data?.detail || "Something went wrong. Is the backend running?");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="max-w-4xl mx-auto px-6 py-12">
      <div className="mb-10">
        <p className="text-glow text-xs font-mono uppercase tracking-[0.2em] mb-3">
          Resume × Job Description
        </p>
        <h1 className="font-display text-4xl font-bold leading-tight">
          See exactly where your resume
          <br /> falls short — and how to fix it.
        </h1>
        <p className="text-ash mt-3 max-w-xl">
          Paste a job description and your resume. Matchlight scores the fit transparently,
          flags missing skills, rewrites weak bullets, and suggests projects to close the gap.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="flex flex-col gap-6">
        <div className="bg-panel border border-line rounded-2xl p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="font-display font-semibold">Your Resume</h3>
            <div className="flex gap-1 bg-ink/60 rounded-full p-1 border border-line">
              <button
                type="button"
                onClick={() => setMode("paste")}
                className={`text-xs px-3 py-1 rounded-full transition-colors ${mode === "paste" ? "bg-glow text-ink" : "text-ash"}`}
              >
                Paste text
              </button>
              <button
                type="button"
                onClick={() => setMode("upload")}
                className={`text-xs px-3 py-1 rounded-full transition-colors ${mode === "upload" ? "bg-glow text-ink" : "text-ash"}`}
              >
                Upload file
              </button>
            </div>
          </div>

          {mode === "paste" ? (
            <textarea
              value={resumeText}
              onChange={(e) => setResumeText(e.target.value)}
              placeholder="Paste your resume text here..."
              rows={8}
              className="w-full bg-ink/60 border border-line rounded-xl p-4 text-sm text-white placeholder:text-ash/60 focus:border-glow outline-none resize-none"
            />
          ) : (
            <label className="flex flex-col items-center justify-center gap-2 border border-dashed border-line rounded-xl py-10 cursor-pointer hover:border-glow/50 transition-colors">
              <input
                type="file"
                accept=".pdf,.docx,.txt"
                className="hidden"
                onChange={(e) => setResumeFile(e.target.files?.[0] || null)}
              />
              <span className="text-sm text-white">
                {resumeFile ? resumeFile.name : "Click to upload .pdf, .docx, or .txt"}
              </span>
              <span className="text-xs text-ash">Max one file</span>
            </label>
          )}
        </div>

        <div className="bg-panel border border-line rounded-2xl p-6">
          <h3 className="font-display font-semibold mb-4">Job Description</h3>
          <textarea
            value={jdText}
            onChange={(e) => setJdText(e.target.value)}
            placeholder="Paste the job description here..."
            rows={8}
            className="w-full bg-ink/60 border border-line rounded-xl p-4 text-sm text-white placeholder:text-ash/60 focus:border-glow outline-none resize-none"
          />
        </div>

        {error && (
          <div className="bg-coral/10 border border-coral/30 text-coral text-sm rounded-xl px-4 py-3">
            {error}
          </div>
        )}

        <button
          type="submit"
          disabled={!canSubmit || loading}
          className="self-start bg-glow text-ink font-display font-semibold px-6 py-3 rounded-full disabled:opacity-40 disabled:cursor-not-allowed hover:bg-glow2 transition-colors"
        >
          {loading ? "Analyzing..." : "Run Match Analysis"}
        </button>
      </form>
    </div>
  );
}
