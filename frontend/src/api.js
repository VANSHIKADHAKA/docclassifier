const BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";
export async function api(path, { token, json, ...opts } = {}) {
  const headers = {};
  if (token) headers.Authorization = `Bearer ${token}`;
  if (json) { headers["Content-Type"] = "application/json"; opts.body = JSON.stringify(json); }
  const res = await fetch(BASE + path, { ...opts, headers });
  const data = res.status === 204 ? null : await res.json();
  if (!res.ok) {
    const err = new Error(typeof data.detail === "string" ? data.detail : "Check your email and use 8+ characters for the password");
    err.status = res.status;
    throw err;
  }
  return data;
}
