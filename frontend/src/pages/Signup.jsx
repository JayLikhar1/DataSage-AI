import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "@/lib/auth";
import { Pulse, ArrowRight } from "@phosphor-icons/react";

const TEXTURE = "https://static.prod-images.emergentagent.com/jobs/feda03b2-9305-475b-8e6f-4a03622dcb83/images/c3cbadc59959b7def3a61b53ce994b38e1707f4575c86732725e1354e51aa8e7.png";

export default function Signup() {
  const { signup } = useAuth();
  const navigate = useNavigate();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [err, setErr] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setErr("");
    setLoading(true);
    try {
      await signup(email, password, name);
      navigate("/app");
    } catch (e) {
      setErr(e?.response?.data?.detail || "Signup failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen grid md:grid-cols-2 bg-[#0A0A0A] text-white">
      <div className="hidden md:block relative overflow-hidden order-2 md:order-1">
        <img src={TEXTURE} alt="" className="absolute inset-0 w-full h-full object-cover opacity-70" />
        <div className="absolute inset-0 bg-gradient-to-r from-transparent to-[#0A0A0A]/70" />
        <div className="absolute bottom-8 left-8 right-8 font-mono text-xs uppercase tracking-[0.2em] text-[#aaa]">
          <div className="text-[#FF4500] mb-2">// the swarm</div>
          Seven autonomous agents. One executive answer. Zero spreadsheets.
        </div>
      </div>
      <div className="flex items-center justify-center p-6 md:p-12 border-l md:border-l border-[#262626] order-1 md:order-2">
        <div className="w-full max-w-md">
          <Link to="/" className="flex items-center gap-2 mb-12" data-testid="brand-link">
            <Pulse size={22} weight="bold" className="text-[#FF4500]" />
            <span className="font-display font-black tracking-tighter text-lg">DataSage<span className="text-[#FF4500]">.</span>AI</span>
          </Link>
          <div className="text-[10px] font-mono uppercase tracking-[0.35em] text-[#FF4500] mb-3">[ provision ]</div>
          <h1 className="font-display font-black tracking-tighter text-4xl mb-8">Create your account.</h1>

          <form onSubmit={submit} className="space-y-5" data-testid="signup-form">
            <Field label="Name" type="text" value={name} onChange={setName} tid="signup-name" />
            <Field label="Email" type="email" value={email} onChange={setEmail} tid="signup-email" required />
            <Field label="Password (min 6 chars)" type="password" value={password} onChange={setPassword} tid="signup-password" required />
            {err && (
              <div className="border border-[#FF4500] bg-[#FF4500]/10 text-sm font-mono px-3 py-2" data-testid="signup-error">
                <span className="text-[#FF4500]">»</span> {err}
              </div>
            )}
            <button
              type="submit"
              disabled={loading}
              data-testid="signup-submit"
              className="w-full bg-[#FF4500] hover:bg-white hover:text-[#FF4500] text-white px-4 py-3 text-sm font-mono uppercase tracking-[0.25em] flex items-center justify-center gap-2 disabled:opacity-50"
            >
              {loading ? "[ provisioning… ]" : <>Create account <ArrowRight size={14} weight="bold" /></>}
            </button>
          </form>
          <p className="mt-8 text-xs text-[#888] font-mono">
            Already onboard? <Link to="/login" className="text-[#FF4500] hover:underline" data-testid="goto-login">Sign in</Link>
          </p>
        </div>
      </div>
    </div>
  );
}

function Field({ label, type, value, onChange, tid, required }) {
  return (
    <label className="block">
      <span className="text-[10px] font-mono uppercase tracking-[0.25em] text-[#888]">{label}</span>
      <input
        type={type}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        required={required}
        data-testid={tid}
        className="mt-1 block w-full bg-[#0a0a0a] border border-[#262626] focus:border-[#FF4500] px-3 py-3 text-sm font-mono text-white outline-none"
      />
    </label>
  );
}
