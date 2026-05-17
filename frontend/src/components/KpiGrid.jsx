import React from "react";

export default function KpiGrid({ kpis }) {
  if (!kpis?.length) return null;
  return (
    <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-px bg-[#262626] border border-[#262626]" data-testid="kpi-grid">
      {kpis.map((k, i) => (
        <div key={i} className="bg-[#0d0d0d] p-4 min-h-[96px] flex flex-col justify-between" data-testid={`kpi-${i}`}>
          <div className="text-[10px] font-mono uppercase tracking-[0.2em] text-[#888]">{k.label}</div>
          <div className="font-mono text-2xl md:text-3xl tracking-tight text-white">
            {typeof k.value === "number" ? k.value.toLocaleString() : k.value}
          </div>
        </div>
      ))}
    </div>
  );
}
