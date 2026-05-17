import React from "react";

export function Section({ title, kicker, action, children, testid }) {
  return (
    <section className="border border-[#262626] bg-[#0d0d0d]" data-testid={testid}>
      <header className="flex items-center justify-between px-5 py-3 border-b border-[#262626]">
        <div>
          {kicker && (
            <div className="text-[10px] font-mono uppercase tracking-[0.25em] text-[#FF4500]">{kicker}</div>
          )}
          <h2 className="font-display tracking-tight text-lg font-bold">{title}</h2>
        </div>
        {action}
      </header>
      <div className="p-5">{children}</div>
    </section>
  );
}

export function Kicker({ children }) {
  return (
    <div className="text-[10px] font-mono uppercase tracking-[0.25em] text-[#FF4500]">{children}</div>
  );
}
