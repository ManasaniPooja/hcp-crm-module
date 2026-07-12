import React, { useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { updateInteraction } from "../store/interactionsSlice";

const SENTIMENT_COLOR = {
  positive: "var(--color-positive)",
  neutral: "var(--color-neutral)",
  negative: "var(--color-negative)",
};

export default function InteractionList() {
  const dispatch = useDispatch();
  const interactions = useSelector((s) => s.interactions.items);
  const hcps = useSelector((s) => s.hcps.items);
  const hcpMap = Object.fromEntries(hcps.map((h) => [h.id, h.name]));
  const [editingId, setEditingId] = useState(null);
  const [draft, setDraft] = useState("");

  const startEdit = (row) => {
    setEditingId(row.id);
    setDraft(row.summary || "");
  };

  const saveEdit = async (id) => {
    await dispatch(updateInteraction({ id, updates: { summary: draft } }));
    setEditingId(null);
  };

  if (interactions.length === 0) {
    return (
      <div style={styles.empty}>No interactions logged yet — use the form or chat above.</div>
    );
  }

  return (
    <div style={styles.list}>
      {interactions.map((row) => (
        <div key={row.id} style={styles.row}>
          <div style={styles.rowHeader}>
            <div>
              <strong>{hcpMap[row.hcp_id] || "Unknown HCP"}</strong>{" "}
              <span style={styles.meta}>
                · {row.interaction_type?.replace("_", " ")} ·{" "}
                {new Date(row.interaction_date).toLocaleDateString()}
              </span>
            </div>
            <span style={{ ...styles.sentiment, color: SENTIMENT_COLOR[row.sentiment] || SENTIMENT_COLOR.neutral }}>
              ● {row.sentiment}
            </span>
          </div>

          {editingId === row.id ? (
            <div style={styles.editRow}>
              <textarea
                value={draft}
                onChange={(e) => setDraft(e.target.value)}
                rows={2}
                style={styles.editInput}
              />
              <button style={styles.saveBtn} onClick={() => saveEdit(row.id)}>
                Save
              </button>
              <button style={styles.cancelBtn} onClick={() => setEditingId(null)}>
                Cancel
              </button>
            </div>
          ) : (
            <>
              <p style={styles.summary}>{row.summary}</p>
              <div style={styles.tags}>
                {row.topics_discussed &&
                  row.topics_discussed.split(",").filter(Boolean).map((t) => (
                    <span key={t} style={styles.tag}>{t.trim()}</span>
                  ))}
              </div>
              {row.compliance_flag && (
                <div style={styles.complianceFlag}>⚠ Compliance: {row.compliance_flag}</div>
              )}
              {row.follow_up_actions && (
                <div style={styles.followUp}>➜ Follow-up: {row.follow_up_actions}</div>
              )}
              <button style={styles.editBtn} onClick={() => startEdit(row)}>
                Edit summary
              </button>
            </>
          )}
        </div>
      ))}
    </div>
  );
}

const styles = {
  list: { display: "flex", flexDirection: "column", gap: 12 },
  empty: { color: "var(--color-text-muted)", fontSize: 14, padding: 12 },
  row: {
    background: "#fff",
    border: "1px solid var(--color-border)",
    borderRadius: "var(--radius)",
    padding: 16,
  },
  rowHeader: { display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 },
  meta: { color: "var(--color-text-muted)", fontSize: 12, fontWeight: 400 },
  sentiment: { fontSize: 12, fontWeight: 600, textTransform: "capitalize" },
  summary: { margin: "4px 0 8px", fontSize: 14, lineHeight: 1.5 },
  tags: { display: "flex", gap: 6, flexWrap: "wrap", marginBottom: 8 },
  tag: {
    fontSize: 11,
    background: "var(--color-bg)",
    borderRadius: 20,
    padding: "3px 10px",
    color: "var(--color-text-muted)",
  },
  complianceFlag: { fontSize: 12, color: "#b45309", marginBottom: 6 },
  followUp: { fontSize: 12, color: "var(--color-primary)", marginBottom: 6 },
  editBtn: { border: "none", background: "none", color: "var(--color-primary)", fontSize: 12, fontWeight: 600, padding: 0 },
  editRow: { display: "flex", gap: 8, alignItems: "flex-start", marginBottom: 8 },
  editInput: { flex: 1, padding: 8, borderRadius: 8, border: "1px solid var(--color-border)", fontSize: 13 },
  saveBtn: { border: "none", background: "var(--color-primary)", color: "#fff", borderRadius: 8, padding: "6px 12px", fontSize: 12, fontWeight: 600 },
  cancelBtn: { border: "1px solid var(--color-border)", background: "#fff", borderRadius: 8, padding: "6px 12px", fontSize: 12 },
};
