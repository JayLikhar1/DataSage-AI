import React from "react";
import {
  ResponsiveContainer,
  LineChart, Line,
  BarChart, Bar,
  ScatterChart, Scatter,
  PieChart, Pie, Cell,
  AreaChart, Area,
  XAxis, YAxis, CartesianGrid, Tooltip, ReferenceArea,
} from "recharts";

const NEUTRAL = "#E1DEC8";
const ORANGE = "#FF4500";
const PIE_COLORS = ["#FF4500", "#E1DEC8", "#888888", "#555555", "#333333", "#FFB089"];

function FrameTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="border border-[#FF4500] bg-[#0a0a0a] px-3 py-2 text-xs font-mono">
      <div className="text-[#888] uppercase tracking-[0.2em] text-[10px] mb-1">{label}</div>
      {payload.map((p, i) => (
        <div key={i} className="text-white">
          {p.name}: <span className="text-[#FF4500]">{typeof p.value === "number" ? p.value.toLocaleString() : p.value}</span>
        </div>
      ))}
    </div>
  );
}

const axisProps = {
  stroke: "#444",
  tick: { fill: "#888", fontSize: 10, fontFamily: "IBM Plex Mono" },
  tickLine: false,
  axisLine: false,
};

export default function ChartCard({ chart, idx }) {
  const { type, title, data, x_label, y_label, explanation } = chart;
  return (
    <div className="border border-[#262626] bg-[#0d0d0d] p-4 flex flex-col" data-testid={`chart-${idx}`}>
      <div className="flex items-baseline justify-between mb-2">
        <div>
          <div className="text-[10px] font-mono uppercase tracking-[0.25em] text-[#FF4500]">{type}</div>
          <h3 className="font-display font-bold text-base tracking-tight">{title}</h3>
        </div>
      </div>
      <div className="h-[220px]">
        <ResponsiveContainer width="100%" height="100%">
          {renderChart(type, data)}
        </ResponsiveContainer>
      </div>
      {explanation && (
        <p className="mt-3 text-xs text-[#aaa] font-mono leading-relaxed border-t border-[#262626] pt-3">
          <span className="text-[#FF4500]">»</span> {explanation}
        </p>
      )}
    </div>
  );
}

function renderChart(type, data) {
  if (!data || data.length === 0) return <div />;
  if (type === "line") {
    return (
      <LineChart data={data} margin={{ top: 8, right: 8, bottom: 8, left: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="#262626" />
        <XAxis dataKey="x" {...axisProps} />
        <YAxis {...axisProps} />
        <Tooltip content={<FrameTooltip />} />
        <Line type="monotone" dataKey="y" stroke={NEUTRAL} strokeWidth={1.5} dot={false} />
      </LineChart>
    );
  }
  if (type === "bar") {
    return (
      <BarChart data={data} margin={{ top: 8, right: 8, bottom: 8, left: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="#262626" />
        <XAxis dataKey="x" {...axisProps} interval={0} angle={-25} textAnchor="end" height={50} />
        <YAxis {...axisProps} />
        <Tooltip content={<FrameTooltip />} cursor={{ fill: "rgba(255,69,0,0.06)" }} />
        <Bar dataKey="y" fill={NEUTRAL} />
      </BarChart>
    );
  }
  if (type === "scatter") {
    return (
      <ScatterChart margin={{ top: 8, right: 8, bottom: 8, left: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="#262626" />
        <XAxis dataKey="x" {...axisProps} type="number" />
        <YAxis dataKey="y" {...axisProps} type="number" />
        <Tooltip content={<FrameTooltip />} />
        <Scatter data={data} fill={ORANGE} />
      </ScatterChart>
    );
  }
  if (type === "pie") {
    return (
      <PieChart>
        <Tooltip content={<FrameTooltip />} />
        <Pie data={data} dataKey="value" nameKey="name" outerRadius={80} stroke="#0A0A0A">
          {data.map((entry, i) => (
            <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />
          ))}
        </Pie>
      </PieChart>
    );
  }
  if (type === "area") {
    return (
      <AreaChart data={data} margin={{ top: 8, right: 8, bottom: 8, left: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="#262626" />
        <XAxis dataKey="x" {...axisProps} />
        <YAxis {...axisProps} />
        <Tooltip content={<FrameTooltip />} />
        <Area type="monotone" dataKey="y" stroke={NEUTRAL} fill="rgba(225,222,200,0.1)" />
      </AreaChart>
    );
  }
  return <div />;
}

export function ForecastChart({ forecast }) {
  if (!forecast?.available) return null;
  const data = [
    ...forecast.history.map((d) => ({ x: d.x, hist: d.y })),
    ...forecast.forecast.map((d) => ({ x: d.x, fcst: d.y, lower: d.lower, upper: d.upper })),
  ];
  return (
    <div className="border border-[#262626] bg-[#0d0d0d] p-4" data-testid="forecast-chart">
      <div className="flex items-baseline justify-between mb-2">
        <div>
          <div className="text-[10px] font-mono uppercase tracking-[0.25em] text-[#FF4500]">forecast · {forecast.horizon_days}d</div>
          <h3 className="font-display font-bold text-base tracking-tight">{forecast.target} — projected ({forecast.trend})</h3>
        </div>
        <div className="font-mono text-[10px] uppercase tracking-[0.2em] text-[#888]">slope {forecast.slope}</div>
      </div>
      <div className="h-[260px]">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data} margin={{ top: 8, right: 8, bottom: 8, left: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#262626" />
            <XAxis dataKey="x" {...axisProps} />
            <YAxis {...axisProps} />
            <Tooltip content={<FrameTooltip />} />
            <Area type="monotone" dataKey="upper" stroke="none" fill="rgba(255,69,0,0.10)" />
            <Area type="monotone" dataKey="lower" stroke="none" fill="#0d0d0d" />
            <Line type="monotone" dataKey="hist" stroke={NEUTRAL} dot={false} strokeWidth={1.5} />
            <Line type="monotone" dataKey="fcst" stroke={ORANGE} strokeDasharray="4 3" dot={false} strokeWidth={1.5} />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
