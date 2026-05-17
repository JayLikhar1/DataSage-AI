import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "@/lib/api";
import { UploadSimple, ArrowRight, ClockCounterClockwise, ChartLineUp } from "@phosphor-icons/react";

export default function Home() {
  const [items, setItems] = useState(null);

  useEffect(() => {
    api.get("/datasets").then((r) => setItems(r.data)).catch(() => setItems([]));
  }, []);

  return (
    <div className="flex-1 overflow-y-auto">
      <header className="border-b border-[#262626] px-6 py-4 flex items-center justify-between">
        <div className="font-mono text-[10px] uppercase tracking-[0.25em] text-[#888]">
          <span className="text-[#FF4500]">datasage</span> // workspace
        </div>
        <Link to="/app/upload" data-testid="new-analysis-btn" className="bg-[#FF4500] hover:bg-white hover:text-[#FF4500] text-white px-4 py-2 text-xs font-mono uppercase tracking-[0.2em] flex items-center gap-2 transition-colors">
          <UploadSimple size={12} weight="bold" /> New analysis
        </Link>
      </header>

      <div className="max-w-[1200px] mx-auto px-6 py-10">
        <div className="text-[10px] font-mono uppercase tracking-[0.35em] text-[#FF4500] mb-3">[ home ]</div>
        <h1 className="font-display font-black tracking-tighter text-4xl md:text-5xl mb-3">Your analytics workspace</h1>
        <p className="text-[#888] max-w-xl mb-10">
          Upload a dataset to spin up the agent swarm, or jump back into a recent analysis.
        </p>

        <div className="grid md:grid-cols-3 gap-px bg-[#262626] border border-[#262626] mb-12">
          <ActionCard
            icon={UploadSimple}
            title="Ingest dataset"
            desc="CSV / XLSX / JSON · up to 50MB"
            to="/app/upload"
            tid="action-upload"
          />
          <ActionCard
            icon={ChartLineUp}
            title="Open latest"
            desc={items && items[0] ? items[0].filename : "—"}
            to={items && items[0] ? `/app/datasets/${items[0].id}` : "/app/upload"}
            tid="action-latest"
            disabled={!items || !items[0]}
          />
          <ActionCard
            icon={ClockCounterClockwise}
            title="History"
            desc={`${items?.length || 0} dataset${items?.length === 1 ? "" : "s"} analyzed`}
            to="/app/history"
            tid="action-history"
          />
        </div>

        <div className="text-[10px] font-mono uppercase tracking-[0.25em] text-[#666] mb-3">Recent datasets</div>
        {items === null ? (
          <Loader />
        ) : items.length === 0 ? (
          <div className="border border-dashed border-[#262626] p-10 text-center text-sm text-[#888]" data-testid="empty-state">
            <p className="font-mono text-[#FF4500] mb-3">[ NO DATASETS YET ]</p>
            <Link to="/app/upload" className="underline hover:text-[#FF4500]" data-testid="empty-upload-link">Upload your first dataset →</Link>
          </div>
        ) : (
          <div className="border border-[#262626]">
            {items.slice(0, 6).map((d) => (
              <Link
                key={d.id}
                to={`/app/datasets/${d.id}`}
                data-testid={`recent-dataset-${d.id}`}
                className="flex items-center justify-between px-5 py-4 border-b border-[#262626] last:border-b-0 hover:bg-[#0f0f0f] transition-colors"
              >
                <div>
                  <div className="font-mono text-sm text-white">{d.filename}</div>
                  <div className="font-mono text-[10px] uppercase tracking-[0.2em] text-[#666] mt-1">
                    {d.rows} rows × {d.columns} cols · {new Date(d.created_at).toLocaleString()}
                  </div>
                </div>
                <ArrowRight size={14} className="text-[#FF4500]" weight="bold" />
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

function ActionCard({ icon: Icon, title, desc, to, tid, disabled }) {
  const inner = (
    <div className={`bg-[#0d0d0d] p-6 h-full flex flex-col justify-between min-h-[150px] ${disabled ? "opacity-50 cursor-not-allowed" : "hover:bg-[#111] cursor-pointer"} transition-colors`}>
      <Icon size={26} weight="bold" className="text-[#FF4500]" />
      <div>
        <div className="font-display font-bold text-xl tracking-tight">{title}</div>
        <div className="text-xs text-[#888] mt-1 truncate">{desc}</div>
      </div>
    </div>
  );
  return disabled ? <div data-testid={tid}>{inner}</div> : <Link to={to} data-testid={tid}>{inner}</Link>;
}

function Loader() {
  return (
    <div className="border border-[#262626] p-10 text-center font-mono text-sm text-[#FF4500] ascii-pulse">
      [ LOADING… ]
    </div>
  );
}
