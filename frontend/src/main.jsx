import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { api } from "./api";
import "./style.css";

const Auth = createContext();

function Login() {
  const { setToken } = useContext(Auth);
  const [email, setEmail] = useState(""), [password, setPassword] = useState("");
  const [isNew, setNew] = useState(false), [error, setError] = useState("");
  async function submit(e) {
    e.preventDefault(); setError("");
    try {
      if (isNew) await api("/auth/register", { method: "POST", json: { email, password } });
      const r = await api("/auth/login", { method: "POST", body: new URLSearchParams({ username: email, password }) });
      setToken(r.access_token);
    } catch (x) { setError(x.message); }
  }
  return (
    <form className="panel" onSubmit={submit}>
      <h2>{isNew ? "Create account" : "Log in"}</h2>
      <label>Email<input type="email" required value={email} onChange={e => setEmail(e.target.value)} /></label>
      <label>Password<input type="password" required minLength={8} value={password} onChange={e => setPassword(e.target.value)} /></label>
      <p role="alert" className="error">{error}</p>
      <button>{isNew ? "Create account" : "Log in"}</button>
      <button type="button" className="link" onClick={() => setNew(!isNew)}>{isNew ? "I have an account" : "Create an account"}</button>
    </form>
  );
}

function Uploader({ onDone }) {
  const { call } = useContext(Auth);
  const [busy, setBusy] = useState(false), [result, setResult] = useState(null), [error, setError] = useState("");
  async function send(file) {
    if (!file) return;
    setBusy(true); setError(""); setResult(null);
    try {
      const body = new FormData(); body.append("file", file);
      const doc = await call("/upload", { method: "POST", body });
      setResult(await call(`/predict/${doc.id}`, { method: "POST" }));
    } catch (x) { setError(x.message); }
    setBusy(false); onDone();
  }
  return (
    <section>
      <label className="drop" onDragOver={e => e.preventDefault()} onDrop={e => { e.preventDefault(); send(e.dataTransfer.files[0]); }}>
        {busy ? "Reading your document…" : "Drop an Aadhaar, PAN or marksheet here, or choose a file (PNG, JPG, PDF)"}
        <input type="file" accept=".png,.jpg,.jpeg,.pdf" disabled={busy} onChange={e => { send(e.target.files[0]); e.target.value = ""; }} />
      </label>
      <p role="alert" className="error">{error}</p>
      {result && <div className="panel" aria-live="polite">
        <span className="stamp">{result.label}</span>
        {Object.entries(result.scores).map(([name, p]) =>
          <div className="score" key={name}><span>{name}</span><meter min="0" max="1" value={p} /><span>{(p * 100).toFixed(1)}%</span></div>)}
      </div>}
    </section>
  );
}

function History({ version }) {
  const { call } = useContext(Auth);
  const [docs, setDocs] = useState([]), [error, setError] = useState("");
  const load = useCallback(() => call("/documents").then(setDocs).catch(x => setError(x.message)), [call]);
  useEffect(() => { load(); }, [load, version]);
  const change = (id, opts) => call(`/documents/${id}`, opts).then(load).catch(x => setError(x.message));
  return (
    <section>
      <h2>History</h2><p className="error">{error}</p>
      {!docs.length && <p>No documents yet. Upload one to see it here.</p>}
      <ul>{docs.map(d => <li key={d.id}>
        <span className="name">{d.filename}</span>
        <select aria-label="Correct the type" value={d.label || "Unknown"} onChange={e => change(d.id, { method: "PATCH", json: { label: e.target.value } })}>
          {["Aadhaar", "PAN", "Marksheet", "Unknown"].map(l => <option key={l}>{l}</option>)}
        </select>
        <span>{d.confidence != null ? `${(d.confidence * 100).toFixed(1)}%` : "Not read"}</span>
        <button className="link" onClick={() => change(d.id, { method: "DELETE" })}>Delete</button>
      </li>)}</ul>
    </section>
  );
}

function App() {
  const [token, setToken] = useState(() => sessionStorage.getItem("token"));
  const [version, setVersion] = useState(0);
  useEffect(() => { token ? sessionStorage.setItem("token", token) : sessionStorage.removeItem("token"); }, [token]);
  const call = useCallback((path, opts) => api(path, { ...opts, token }).catch(x => { if (x.status === 401) setToken(null); throw x; }), [token]);
  return (
    <Auth.Provider value={{ token, setToken, call }}>
      <header><h1>DocSort</h1>{token && <button className="link" onClick={() => setToken(null)}>Log out</button>}</header>
      <main>{token ? <><Uploader onDone={() => setVersion(v => v + 1)} /><History version={version} /></> : <Login />}</main>
    </Auth.Provider>
  );
}
createRoot(document.getElementById("root")).render(<App />);
