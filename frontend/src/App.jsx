import React, { useEffect, useState } from "react";
import { groupByPriority, signalChips } from "./lib.js";

const TEAM_COLORS = {
  Development: "#2563eb",
  Platform: "#7c3aed",
  IT: "#0d9488",
};

function Card({ t }) {
  return (
    <div className="card">
      <div className="card-head">
        <span className="id">{t.id}</span>
        <span className="team" style={{ background: TEAM_COLORS[t.team] || "#555" }}>
          {t.team}
        </span>
      </div>
      <div className="subject">{t.subject}</div>
      <div className="type">{t.type}</div>
      <div className="chips">
        {signalChips(t.signals).map((c, i) => (
          <span className="chip" key={i}>{c}</span>
        ))}
      </div>
      <div className="rationale">{t.rationale}</div>
    </div>
  );
}

function Classifier() {
  const [subject, setSubject] = useState("");
  const [body, setBody] = useState("");
  const [result, setResult] = useState(null);

  async function run() {
    const res = await fetch("/api/classify", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ subject, body }),
    });
    setResult(await res.json());
  }

  return (
    <div className="classifier">
      <h2>Try a ticket</h2>
      <input
        placeholder="Subject"
        value={subject}
        onChange={(e) => setSubject(e.target.value)}
      />
      <textarea
        placeholder="Body"
        value={body}
        onChange={(e) => setBody(e.target.value)}
      />
      <button onClick={run} disabled={!subject}>Classify</button>
      {result && (
        <div className="result">
          <strong>{result.priority} · {result.priority_label}</strong> —{" "}
          {result.team} · {result.type}
          <div className="rationale">{result.rationale}</div>
        </div>
      )}
    </div>
  );
}

export default function App() {
  const [tickets, setTickets] = useState([]);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetch("/api/tickets")
      .then((r) => r.json())
      .then(setTickets)
      .catch(() => setError("Could not reach backend on :8000"));
  }, []);

  const groups = groupByPriority(tickets);

  return (
    <div className="app">
      <h1>Ticket Priority Board</h1>
      {error && <div className="error">{error}</div>}
      <div className="board">
        {groups.map((g) => (
          <div className="column" key={g.key}>
            <div className={`col-head ${g.key}`}>
              {g.key} · {g.label} <span className="count">{g.tickets.length}</span>
            </div>
            {g.tickets.map((t) => (
              <Card t={t} key={t.id} />
            ))}
          </div>
        ))}
      </div>
      <Classifier />
    </div>
  );
}