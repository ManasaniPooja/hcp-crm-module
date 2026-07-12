import React, { useState, useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import { createInteraction, updateInteraction, clearActiveInteraction } from "../store/interactionsSlice";

const INTERACTION_TYPES = ["in_person", "video_call", "phone_call", "email", "conference"];
const SENTIMENTS = ["positive", "neutral", "negative"];

const emptyForm = {
  hcp_id: "",
  rep_name: "Field Rep",
  interaction_type: "in_person",
  date: new Date().toISOString().slice(0, 10),
  time: new Date().toTimeString().slice(0, 5),
  attendees: "",
  raw_notes: "",
  topics_discussed: "",
  materials_shared: "",
  samples_provided: "",
  outcomes: "",
  follow_up_actions: "",
  sentiment: "neutral",
};

export default function StructuredForm() {
  const dispatch = useDispatch();
  const hcps = useSelector((s) => s.hcps.items);
  const activeInteraction = useSelector((s) => s.interactions.activeInteraction);
  const [form, setForm] = useState(emptyForm);
  const [submitting, setSubmitting] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [autoFilled, setAutoFilled] = useState(false);

  // When the AI Assistant logs/edits an interaction, auto-populate this form
  // with the returned data, mirroring the reference "live auto-fill" behavior.
  useEffect(() => {
    if (!activeInteraction) return;
    const d = activeInteraction.interaction_date
      ? new Date(activeInteraction.interaction_date)
      : new Date();
    setForm({
      hcp_id: activeInteraction.hcp_id || "",
      rep_name: activeInteraction.rep_name || "Field Rep",
      interaction_type: activeInteraction.interaction_type || "in_person",
      date: d.toISOString().slice(0, 10),
      time: d.toTimeString().slice(0, 5),
      attendees: activeInteraction.attendees || "",
      raw_notes: activeInteraction.raw_notes || "",
      topics_discussed: activeInteraction.topics_discussed || "",
      materials_shared: activeInteraction.materials_shared || "",
      samples_provided: activeInteraction.samples_provided || "",
      outcomes: activeInteraction.outcomes || "",
      follow_up_actions: activeInteraction.follow_up_actions || "",
      sentiment: activeInteraction.sentiment || "neutral",
      _id: activeInteraction.id,
    });
    setAutoFilled(true);
    setSubmitted(false);
  }, [activeInteraction]);

  const onChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });
  const setSentiment = (s) => setForm({ ...form, sentiment: s });

  const startNew = () => {
    setForm(emptyForm);
    setAutoFilled(false);
    setSubmitted(false);
    dispatch(clearActiveInteraction());
  };

  const onSubmit = async (e) => {
    e.preventDefault();
    if (!form.hcp_id) return;
    setSubmitting(true);
    setSubmitted(false);
    try {
      if (form._id) {
        await dispatch(
          updateInteraction({
            id: form._id,
            updates: {
              interaction_type: form.interaction_type,
              attendees: form.attendees,
              raw_notes: form.raw_notes,
              topics_discussed: form.topics_discussed,
              materials_shared: form.materials_shared,
              samples_provided: form.samples_provided,
              outcomes: form.outcomes,
              follow_up_actions: form.follow_up_actions,
              sentiment: form.sentiment,
            },
          })
        ).unwrap();
      } else {
        await dispatch(
          createInteraction({
            hcp_id: form.hcp_id,
            rep_name: form.rep_name,
            interaction_type: form.interaction_type,
            raw_notes: form.raw_notes || form.topics_discussed || "No notes provided.",
          })
        ).unwrap();
        startNew();
      }
      setSubmitted(true);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <form onSubmit={onSubmit} style={styles.form}>
      <div style={styles.headerRow}>
        <h3 style={styles.panelTitle}>Log HCP Interaction</h3>
        {autoFilled && (
          <span style={styles.autoFillBadge}>✨ Auto-filled by AI Assistant</span>
        )}
      </div>

      <div style={styles.row}>
        <div style={{ ...styles.field, flex: 2 }}>
          <label style={styles.label}>HCP Name</label>
          <select name="hcp_id" value={form.hcp_id} onChange={onChange} style={styles.input} required>
            <option value="">Search or select HCP…</option>
            {hcps.map((h) => (
              <option key={h.id} value={h.id}>
                {h.name} {h.specialty ? `— ${h.specialty}` : ""}
              </option>
            ))}
          </select>
        </div>
        <div style={{ ...styles.field, flex: 1 }}>
          <label style={styles.label}>Interaction Type</label>
          <select name="interaction_type" value={form.interaction_type} onChange={onChange} style={styles.input}>
            {INTERACTION_TYPES.map((t) => (
              <option key={t} value={t}>{t.replace("_", " ")}</option>
            ))}
          </select>
        </div>
      </div>

      <div style={styles.row}>
        <div style={{ ...styles.field, flex: 1 }}>
          <label style={styles.label}>Date</label>
          <input type="date" name="date" value={form.date} onChange={onChange} style={styles.input} />
        </div>
        <div style={{ ...styles.field, flex: 1 }}>
          <label style={styles.label}>Time</label>
          <input type="time" name="time" value={form.time} onChange={onChange} style={styles.input} />
        </div>
      </div>

      <div style={styles.field}>
        <label style={styles.label}>Attendees</label>
        <input
          name="attendees"
          value={form.attendees}
          onChange={onChange}
          placeholder="Enter names or search…"
          style={styles.input}
        />
      </div>

      <div style={styles.field}>
        <label style={styles.label}>Notes / Topics Discussed</label>
        <textarea
          name="raw_notes"
          value={form.raw_notes}
          onChange={onChange}
          rows={3}
          placeholder='Describe the interaction (e.g. "Met Dr. Smith, discussed Prodo-X efficacy, positive sentiment, shared brochure") — the AI extracts structured details automatically on submit.'
          style={{ ...styles.input, resize: "vertical" }}
        />
      </div>

      <div style={styles.row}>
        <div style={{ ...styles.field, flex: 1 }}>
          <label style={styles.label}>Materials Shared</label>
          <input
            name="materials_shared"
            value={form.materials_shared}
            onChange={onChange}
            placeholder="e.g. brochures, leave-behinds"
            style={styles.input}
          />
        </div>
        <div style={{ ...styles.field, flex: 1 }}>
          <label style={styles.label}>Samples Distributed</label>
          <input
            name="samples_provided"
            value={form.samples_provided}
            onChange={onChange}
            placeholder="e.g. Cardiozen x2"
            style={styles.input}
          />
        </div>
      </div>

      <div style={styles.field}>
        <label style={styles.label}>Observed / Inferred HCP Sentiment</label>
        <div style={styles.sentimentRow}>
          {SENTIMENTS.map((s) => (
            <button
              type="button"
              key={s}
              onClick={() => setSentiment(s)}
              style={form.sentiment === s ? { ...styles.sentimentBtn, ...styles.sentimentBtnActive[s] } : styles.sentimentBtn}
            >
              {s}
            </button>
          ))}
        </div>
      </div>

      <div style={styles.field}>
        <label style={styles.label}>Outcomes</label>
        <input
          name="outcomes"
          value={form.outcomes}
          onChange={onChange}
          placeholder="Key outcomes or agreements…"
          style={styles.input}
        />
      </div>

      <div style={styles.field}>
        <label style={styles.label}>Follow-up Actions</label>
        <input
          name="follow_up_actions"
          value={form.follow_up_actions}
          onChange={onChange}
          placeholder="Next steps…"
          style={styles.input}
        />
      </div>

      <div style={styles.buttonRow}>
        <button type="submit" disabled={submitting} style={styles.button}>
          {submitting ? "Saving…" : form._id ? "Save Changes" : "Log Interaction"}
        </button>
        {(form._id || form.hcp_id) && (
          <button type="button" onClick={startNew} style={styles.secondaryButton}>
            + New Interaction
          </button>
        )}
      </div>
      {submitted && <div style={styles.success}>✓ Saved successfully.</div>}
    </form>
  );
}

const styles = {
  form: { display: "flex", flexDirection: "column", gap: 14 },
  headerRow: { display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 8 },
  panelTitle: { margin: 0, fontSize: 15, fontWeight: 700 },
  autoFillBadge: {
    fontSize: 11,
    fontWeight: 600,
    color: "var(--color-primary)",
    background: "#eef1ff",
    borderRadius: 20,
    padding: "3px 10px",
  },
  row: { display: "flex", gap: 12, minWidth: 0 },
  field: { display: "flex", flexDirection: "column", gap: 6, minWidth: 0, flex: 1 },
  label: { fontSize: 12, fontWeight: 600, color: "var(--color-text-muted)" },
  input: {
    padding: "9px 11px",
    borderRadius: "var(--radius)",
    border: "1px solid var(--color-border)",
    fontSize: 13,
    background: "#fff",
    width: "100%",
    minWidth: 0,
    boxSizing: "border-box",
  },
  sentimentRow: { display: "flex", gap: 8 },
  sentimentBtn: {
    flex: 1,
    padding: "8px 10px",
    borderRadius: "var(--radius)",
    border: "1px solid var(--color-border)",
    background: "#fff",
    fontSize: 12,
    fontWeight: 600,
    textTransform: "capitalize",
    color: "var(--color-text-muted)",
  },
  sentimentBtnActive: {
    positive: { background: "#e6f7ef", borderColor: "var(--color-positive)", color: "var(--color-positive)" },
    neutral: { background: "#f1f2f4", borderColor: "var(--color-neutral)", color: "var(--color-neutral)" },
    negative: { background: "#fdecec", borderColor: "var(--color-negative)", color: "var(--color-negative)" },
  },
  buttonRow: { display: "flex", gap: 10, marginTop: 4 },
  button: {
    padding: "10px 16px",
    borderRadius: "var(--radius)",
    border: "none",
    background: "var(--color-primary)",
    color: "#fff",
    fontWeight: 600,
    fontSize: 13,
  },
  secondaryButton: {
    padding: "10px 16px",
    borderRadius: "var(--radius)",
    border: "1px solid var(--color-border)",
    background: "#fff",
    color: "var(--color-text)",
    fontWeight: 600,
    fontSize: 13,
  },
  success: { color: "var(--color-positive)", fontSize: 12, fontWeight: 500 },
};