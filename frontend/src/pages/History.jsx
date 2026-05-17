import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "@/lib/api";
import { ArrowRight, Trash, UploadSimple } from "@phosphor-icons/react";

export default function History() {
  const [items, setItems] = useState(null);

  useEffect(() => { load(); }, []);
  function load() {
    api.get("/datasets").then((r) => setItems(r.data)).catch(() => setItems([]));
  }

  async function del(id) {
    if (!window.confirm("Delete this dataset and analysis?")) return;
    try {
      await api.delete(`/datasets/${id}`);
      load();
    } catch {}
  }

  return (
    <div className="flex-1 overflow-y-auto">
      <header className="border-b border-[#262626] px-6 py-4 flex items-center justify-between">
        <div className="font-mono text-[10px] uppercase tracking-[0.25em] text-[#888]">
          <span className="text-[#FF4500]">datasage</span> // history
        </div>
        <Link to="/app/upload" data-testid="history-new-btn" className="bg-[#FF4500] hover:bg-white hover:text-[#FF4500] text-white px-4 py-2 text-xs font-mono uppercase tracking-[0.2em] flex items-center gap-2 transition-colors">
          <UploadSimple size={12} weight="bold" /> New analysis
        </Link>
      </header>

      <div className="max-w-[1200px] mx-auto px-6 py-10">
        <div className="text-[10px] font-mono uppercase tracking-[0.35em] text-[#FF4500] mb-3">[ archive ]</div>
        <h1 className="font-display font-black tracking-tighter text-4xl md:text-5xl mb-8">Dataset history</h1>

        {items === null ? (
          <div className="border border-[#262626] p-10 text-center font-mono text-sm text-[#FF4500] ascii-pulse">[ LOADING… ]</div>
        ) : items.length === 0 ? (
          <div className="border border-dashed border-[#262626] p-10 text-center text-sm text-[#888]" data-testid="history-empty">
            <p className="font-mono text-[#FF4500] mb-3">[ EMPTY ARCHIVE ]</p>
            <Link to="/app/upload" className="underline hover:text-[#FF4500]" data-testid="history-empty-link">Upload your first dataset →</Link>
          </div>
        ) : (
          <div className="border border-[#262626] overflow-hidden" data-testid="history-table">
            <div className="grid grid-cols-12 gap-3 px-5 py-3 border-b border-[#262626] bg-[#0d0d0d] font-mono text-[10px] uppercase tracking-[0.2em] text-[#666]">
              <div className="col-span-5">File</div>
              <div className="col-span-2 text-right">Rows</div>
              <div className="col-span-1 text-right">Cols</div>
              <div className="col-span-3">Uploaded</div>
              <div className="col-span-1"></div>
            </div>
            {items.map((d) => (
              <div key={d.id} className="grid grid-cols-12 gap-3 px-5 py-4 border-b border-[#262626] last:border-b-0 hover:bg-[#0f0f0f] transition-colors items-center" data-testid={`history-row-${d.id}`}>
                <div className="col-span-5">
                  <Link to={`/app/datasets/${d.id}`} className="font-mono text-sm text-white hover:text-[#FF4500] flex items-center gap-2">
                    {d.filename} <ArrowRight size={12} weight="bold" />
                  </Link>
                  <div className="font-mono text-[10px] uppercase tracking-[0.2em] text-[#555] mt-1">.{d.file_type}</div>
                </div>
                <div className="col-span-2 font-mono text-sm text-right text-[#E1DEC8]">{d.rows.toLocaleString()}</div>
                <div className="col-span-1 font-mono text-sm text-right text-[#E1DEC8]">{d.columns}</div>
                <div className="col-span-3 font-mono text-xs text-[#888]">{new Date(d.created_at).toLocaleString()}</div>
                <div className="col-span-1 flex justify-end">
                  <button onClick={() => del(d.id)} data-testid={`history-delete-${d.id}`} className="text-[#888] hover:text-[#FF4500]">
                    <Trash size={14} weight="bold" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
