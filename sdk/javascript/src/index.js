/**
 * ResumeParse JavaScript SDK
 */

export class ResumeParsClient {
  constructor({ apiKey, baseUrl = "http://localhost:8000/api/v1" }) {
    this.baseUrl = baseUrl;
    this.headers = { "X-API-Key": apiKey };
  }

  async _request(method, path, options = {}) {
    const res = await fetch(`${this.baseUrl}${path}`, {
      method,
      headers: { ...this.headers, ...options.headers },
      body: options.body,
    });
    if (!res.ok) throw new Error(`API error ${res.status}: ${await res.text()}`);
    return res.json();
  }

  async parse(file, { webhookUrl, priority } = {}) {
    const fd = new FormData();
    fd.append("file", file);
    if (webhookUrl) fd.append("webhook_url", webhookUrl);
    if (priority) fd.append("priority", String(priority));
    return this._request("POST", "/parse", { body: fd });
  }

  async getCandidate(candidateId) {
    return this._request("GET", `/candidates/${candidateId}`);
  }

  async match(candidateId, jobId, weights) {
    return this._request("POST", "/matching/match", {
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ candidate_id: candidateId, job_id: jobId, weights }),
    });
  }
}
