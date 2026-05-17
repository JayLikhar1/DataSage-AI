import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "@/lib/auth";
import { Pulse, ArrowRight } from "@phosphor-icons/react";

const TEXTURE = "https://static.prod-images.emergentagent.com/jobs/feda03b2-9305-475b-8e6f-4a03622dcb83/images/c3cbadc59959b7def3a61b53ce994b38e1707f4575c86732725e1354e51aa8e7.png";

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [err, setErr] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setErr("");
    setLoading(true);
    try {
      await login(email, password);
      navigate("/app");
    } catch (e) {
      setErr(e?.response?.data?.detail || "Login failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen grid md:grid-cols-2 bg-[#0A0A0A] text-white">
      <div className="flex items-center justify-center p-6 md:p-12 border-r border-[#262626]">
        <div className="w-full max-w-md">
          <Link to="/" className="flex items-center gap-2 mb-12" data-testid="brand-link">
            <Pulse size={22} weight="bold" className="text-[#FF4500]" />
            <span className="font-display font-black tracking-tighter text-lg">DataSage<span className="text-[#FF4500]">.</span>AI</span>
          </Link>
          <div className="text-[10px] font-mono uppercase tracking-[0.35em] text-[#FF4500] mb-3">[ access ]</div>
          <h1 className="font-display font-black tracking-tighter text-4xl mb-8">Welcome back.</h1>

          <form onSubmit={submit} className="space-y-5" data-testid="login-form">
            <Field label="Email" type="email" value={email} onChange={setEmail} tid="login-email" />
            <Field label="Password" type="password" value={password} onChange={setPassword} tid="login-password" />
            {err && (
              <div className="border border-[#FF4500] bg-[#FF4500]/10 text-sm font-mono px-3 py-2" data-testid="login-error">
                <span className="text-[#FF4500]">»</span> {err}
              </div>
            )}
            <button
              type="submit"
              disabled={loading}
              data-testid="login-submit"
              className="w-full bg-[#FF4500] hover:bg-white hover:text-[#FF4500] text-white px-4 py-3 text-sm font-mono uppercase tracking-[0.25em] flex items-center justify-center gap-2 disabled:opacity-50"
            >
              {loading ? "[ authenticating… ]" : <>Sign in <ArrowRight size={14} weight="bold" /></>}
            </button>
          </form>
          <p className="mt-8 text-xs text-[#888] font-mono">
            No account? <Link to="/signup" className="text-[#FF4500] hover:underline" data-testid="goto-signup">Create one</Link>
          </p>
        </div>
      </div>
      <div className="hidden md:block relative overflow-hidden">
        <img src={TEXTURE} alt="" className="absolute inset-0 w-full h-full object-cover opacity-70" />
        <div className="absolute inset-0 bg-gradient-to-l from-transparent to-[#0A0A0A]/70" />
        <div className="absolute bottom-8 left-8 right-8 font-mono text-xs uppercase tracking-[0.2em] text-[#aaa]">
          <div className="text-[#FF4500] mb-2">// observation</div>
          Anomalies cluster where nobody is looking. DataSage looks.
        </div>
      </div>
    </div>
  );
}

function Field({ label, type, value, onChange, tid }) {
  return (
    <label className="block">
      <span className="text-[10px] font-mono uppercase tracking-[0.25em] text-[#888]">{label}</span>
      <input
        type={type}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        required
        data-testid={tid}
        className="mt-1 block w-full bg-[#0a0a0a] border border-[#262626] focus:border-[#FF4500] px-3 py-3 text-sm font-mono text-white outline-none"
      />
    </label>
  );
}
