import React, { useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { UploadSimple, FileCsv, ArrowRight, X } from "@phosphor-icons/react";
import { api } from "@/lib/api";

export default function Upload() {
  const navigate = useNavigate();
  const inputRef = useRef(null);
  const [file, setFile] = useState(null);
  const [drag, setDrag] = useState(false);
  const [err, setErr] = useState("");
  const [uploading, setUploading] = useState(false);

  function onPick(f) {
    setErr("");
    if (!f) return;
    const ext = (f.name.split(".").pop() || "").toLowerCase();
    if (!["csv", "xlsx", "xls", "json"].includes(ext)) {
      setErr("Unsupported file type. Use CSV, XLSX or JSON.");
      return;
    }
    setFile(f);
  }

  async function submit() {
    if (!file) return;
    setUploading(true);
    setErr("");
    try {
      const form = new FormData();
      form.append("file", file);
      const r = await api.post("/datasets/upload", form, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      navigate(`/app/datasets/${r.data.id}`);
    } catch (e) {
      setErr(e?.response?.data?.detail || "Upload failed");
    } finally {
      setUploading(false);
    }
  }

  return (
    <div className="flex-1 overflow-y-auto">
      <Header />
      <div className="max-w-3xl mx-auto px-6 py-12">
        <div className="text-[10px] font-mono uppercase tracking-[0.35em] text-[#FF4500] mb-3">[ ingest ]</div>
        <h1 className="font-display font-black tracking-tighter text-4xl md:text-5xl mb-2">Drop a dataset</h1>
        <p className="text-[#888] mb-10 max-w-xl">Supported: CSV, XLSX, JSON. Max 50MB. Files stay on this server.</p>

        <div
          onDragOver={(e) => { e.preventDefault(); setDrag(true); }}
          onDragLeave={() => setDrag(false)}
          onDrop={(e) => { e.preventDefault(); setDrag(false); onPick(e.dataTransfer.files?.[0]); }}
          className={`border-2 border-dashed ${drag ? "border-[#FF4500] bg-[#1a0a04]" : "border-[#262626] bg-[#0d0d0d]"} px-8 py-16 text-center transition-colors`}
          data-testid="upload-dropzone"
        >
          <input
            type="file"
            ref={inputRef}
            className="hidden"
            accept=".csv,.xlsx,.xls,.json"
            onChange={(e) => onPick(e.target.files?.[0])}
            data-testid="upload-file-input"
          />
          {!file ? (
            <>
              <UploadSimple size={48} weight="thin" className="mx-auto text-[#FF4500] mb-4" />
              <div className="font-display tracking-tight text-2xl mb-2">Drag & drop your file here</div>
              <div className="text-xs font-mono uppercase tracking-[0.2em] text-[#666] mb-6">— or —</div>
              <button
                onClick={() => inputRef.current?.click()}
                data-testid="upload-browse-btn"
                className="border border-[#262626] hover:border-[#FF4500] hover:text-[#FF4500] px-6 py-3 text-sm font-mono uppercase tracking-[0.2em]"
              >
                Browse files
              </button>
            </>
          ) : (
            <div className="flex items-center justify-between gap-4" data-testid="upload-selected">
              <div className="flex items-center gap-4">
                <FileCsv size={36} weight="bold" className="text-[#FF4500]" />
                <div className="text-left">
                  <div className="font-mono text-sm text-white">{file.name}</div>
                  <div className="font-mono text-[10px] uppercase tracking-[0.2em] text-[#666]">{(file.size / 1024).toFixed(1)} KB</div>
                </div>
              </div>
              <button onClick={() => setFile(null)} className="text-[#888] hover:text-[#FF4500]" data-testid="upload-clear-btn">
                <X size={20} weight="bold" />
              </button>
            </div>
          )}
        </div>

        {err && (
          <div className="mt-4 border border-[#FF4500] bg-[#FF4500]/10 text-sm font-mono px-3 py-2" data-testid="upload-error">
            <span className="text-[#FF4500]">»</span> {err}
          </div>
        )}

        <div className="mt-8 flex items-center justify-end">
          <button
            onClick={submit}
            disabled={!file || uploading}
            data-testid="upload-submit-btn"
            className="bg-[#FF4500] hover:bg-white hover:text-[#FF4500] text-white px-6 py-3 text-sm font-mono uppercase tracking-[0.25em] flex items-center gap-2 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
          >
            {uploading ? "[ uploading… ]" : <>Run analysis <ArrowRight size={14} weight="bold" /></>}
          </button>
        </div>
      </div>
    </div>
  );
}

function Header() {
  return (
    <header className="border-b border-[#262626] px-6 py-4 flex items-center justify-between">
      <div className="font-mono text-[10px] uppercase tracking-[0.25em] text-[#888]">
        <span className="text-[#FF4500]">datasage</span> // upload
      </div>
    </header>
  );
}
