import React from "react";
import { Link } from "react-router-dom";
import {
  Pulse,
  CodeSimple,
  ChartLineUp,
  Lightning,
  ShieldCheck,
  Brain,
  Detective,
  ArrowRight,
} from "@phosphor-icons/react";

const HERO_IMG = "https://static.prod-images.emergentagent.com/jobs/feda03b2-9305-475b-8e6f-4a03622dcb83/images/101ff347285c8c0396c25cc71b793cca7c2bbef7a0427c8887b9c1b34f4dc5bb.png";

const agents = [
  { icon: Brain, name: "Coordinator", desc: "Routes work across the agent swarm." },
  { icon: CodeSimple, name: "Cleaning", desc: "Detects nulls, duplicates, drift, dtype rot." },
  { icon: ChartLineUp, name: "Insight", desc: "Finds trends, KPIs, correlations a CEO cares about." },
  { icon: Detective, name: "Anomaly", desc: "Isolation Forest scoring with severity ranking." },
  { icon: Lightning, name: "Forecast", desc: "Time-series projection with confidence bands." },
  { icon: ShieldCheck, name: "Reporter", desc: "PDF executive summaries on demand." },
];

export default function Landing() {
  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white grid-bg">
      {/* Nav */}
      <header className="border-b border-[#262626]">
        <div className="max-w-[1400px] mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-2" data-testid="brand">
            <Pulse size={22} weight="bold" className="text-[#FF4500]" />
            <span className="font-display font-black tracking-tighter text-lg">DataSage<span className="text-[#FF4500]">.</span>AI</span>
          </div>
          <nav className="flex items-center gap-3">
            <Link to="/login" className="text-sm font-mono uppercase tracking-[0.2em] text-[#aaa] hover:text-white" data-testid="nav-login">Login</Link>
            <Link to="/signup" data-testid="nav-signup" className="bg-[#FF4500] hover:bg-white hover:text-[#FF4500] text-white px-4 py-2 text-xs font-mono uppercase tracking-[0.2em] transition-colors flex items-center gap-2">
              Get started <ArrowRight size={12} weight="bold" />
            </Link>
          </nav>
        </div>
      </header>

      {/* Hero */}
      <section className="relative border-b border-[#262626]">
        <div className="max-w-[1400px] mx-auto px-6 py-20 md:py-28 grid md:grid-cols-12 gap-8 items-start">
          <div className="md:col-span-7">
            <div className="text-[10px] font-mono uppercase tracking-[0.35em] text-[#FF4500] mb-6">
              [ AUTONOMOUS MULTI-AGENT ANALYTICS / v1.0 ]
            </div>
            <h1 className="font-display font-black tracking-tighter text-5xl md:text-6xl leading-[0.95]">
              Drop a dataset.<br />
              <span className="text-[#FF4500]">Get answers</span><br />
              from a swarm of AI analysts.
            </h1>
            <p className="mt-8 text-base md:text-lg text-[#bbb] max-w-xl leading-relaxed">
              Upload CSV, XLSX or JSON. Seven specialized AI agents clean, profile, visualize,
              detect anomalies, forecast trends and write your executive summary — in under a minute.
            </p>
            <div className="mt-10 flex flex-wrap gap-3">
              <Link to="/signup" data-testid="hero-cta-signup" className="bg-[#FF4500] hover:bg-white hover:text-[#FF4500] text-white px-6 py-3 text-sm font-mono uppercase tracking-[0.2em] transition-colors flex items-center gap-2">
                Launch DataSage <ArrowRight size={14} weight="bold" />
              </Link>
              <Link to="/login" data-testid="hero-cta-login" className="border border-[#262626] hover:border-[#FF4500] hover:text-[#FF4500] px-6 py-3 text-sm font-mono uppercase tracking-[0.2em]">
                I already have an account
              </Link>
            </div>
            <div className="mt-10 flex gap-6 font-mono text-[10px] uppercase tracking-[0.2em] text-[#666]">
              <span>· No credit card</span>
              <span>· Free tier</span>
              <span>· Gemini 2.5 Flash</span>
            </div>
          </div>

          <div className="md:col-span-5">
            <div className="relative border border-[#262626] overflow-hidden">
              <img src={HERO_IMG} alt="Abstract data visual" className="w-full h-[420px] object-cover opacity-90" />
              <div className="absolute inset-0 bg-gradient-to-tr from-[#0A0A0A] via-transparent to-transparent" />
              <div className="absolute bottom-0 left-0 right-0 px-4 py-3 border-t border-[#262626] bg-[#0A0A0A]/90 font-mono text-[10px] uppercase tracking-[0.2em] text-[#888]">
                <span className="text-[#FF4500]">agent.coordinator</span> » dispatching analysis…
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Agent showcase */}
      <section className="border-b border-[#262626]">
        <div className="max-w-[1400px] mx-auto px-6 py-20">
          <div className="grid md:grid-cols-12 gap-8 items-end mb-10">
            <div className="md:col-span-7">
              <div className="text-[10px] font-mono uppercase tracking-[0.35em] text-[#FF4500] mb-3">[ THE SWARM ]</div>
              <h2 className="font-display font-black tracking-tighter text-4xl md:text-5xl">
                Seven agents.<br />One executive answer.
              </h2>
            </div>
            <p className="md:col-span-5 text-[#aaa] text-sm leading-relaxed">
              Each agent runs in isolation, owns a slice of the analytics problem, and reports back to the
              coordinator. Their combined output reads like a board memo, not a spreadsheet.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-px bg-[#262626] border border-[#262626]">
            {agents.map((a, i) => (
              <div key={i} className="bg-[#0d0d0d] p-6 group hover:bg-[#0f0f0f] transition-colors" data-testid={`agent-${a.name.toLowerCase()}`}>
                <div className="flex items-center justify-between mb-4">
                  <a.icon size={26} weight="bold" className="text-[#FF4500]" />
                  <span className="font-mono text-[10px] uppercase tracking-[0.2em] text-[#666]">agent.{a.name.toLowerCase()}</span>
                </div>
                <h3 className="font-display font-bold text-xl tracking-tight mb-2">{a.name} Agent</h3>
                <p className="text-sm text-[#aaa]">{a.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Terminal showcase */}
      <section className="border-b border-[#262626]">
        <div className="max-w-[1400px] mx-auto px-6 py-20 grid md:grid-cols-12 gap-8">
          <div className="md:col-span-5">
            <div className="text-[10px] font-mono uppercase tracking-[0.35em] text-[#FF4500] mb-3">[ TALK TO YOUR DATA ]</div>
            <h2 className="font-display font-black tracking-tighter text-3xl md:text-4xl mb-4">Conversational, streaming, grounded.</h2>
            <p className="text-[#aaa] text-sm leading-relaxed">
              Ask in plain English. DataSage grounds every answer in your dataset's actual schema and
              statistics. Streaming responses arrive token-by-token.
            </p>
          </div>
          <div className="md:col-span-7 border border-[#262626] bg-[#050505]">
            <div className="border-b border-[#262626] px-4 py-2 font-mono text-[10px] uppercase tracking-[0.2em] text-[#666] flex items-center gap-2">
              <span className="w-2 h-2 bg-[#FF4500]" />
              datasage // sales_2025.csv
            </div>
            <div className="p-5 font-mono text-sm space-y-3">
              <div><span className="text-[#FF4500]">user »</span> Why did revenue drop in March?</div>
              <div className="text-[#bbb]">
                <span className="text-[#FF4500]">agent »</span> March revenue fell ~14% vs Feb. The West region accounted
                for 71% of the drop. Anomaly agent flagged a 3.2σ dip on Mar 11 in unit_price.
                <span className="blink text-[#FF4500]">▍</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      <footer className="py-10">
        <div className="max-w-[1400px] mx-auto px-6 flex items-center justify-between font-mono text-[10px] uppercase tracking-[0.2em] text-[#666]">
          <span>© 2026 DataSage AI</span>
          <span>built with gemini 2.5 flash</span>
        </div>
      </footer>
    </div>
  );
}
