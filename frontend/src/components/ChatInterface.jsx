import React, { useState, useRef, useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import { addUserMessage, sendChatMessage } from "../store/chatSlice";
import { fetchInteractions, fetchInteractionById } from "../store/interactionsSlice";

const SUGGESTIONS = [
  'Met Dr. Anjali Rao, discussed cardiology trial data, positive sentiment, shared brochure',
  "What did we last discuss with Dr. Marcus Chen?",
  "Schedule a follow-up to send updated efficacy data next week.",
];

export default function ChatInterface() {
  const dispatch = useDispatch();
  const { messages, status } = useSelector((s) => s.chat);
  const [input, setInput] = useState("");
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, status]);

  const send = async (text) => {
    const msg = (text ?? input).trim();
    if (!msg) return;
    dispatch(addUserMessage(msg));
    setInput("");
    const action = await dispatch(sendChatMessage(msg));

    // If the agent logged or edited an interaction, pull the fresh record and
    // surface it so the structured form on the left auto-populates live,
    // matching the reference "AI Assistant fills the form" behavior.
    const toolCalls = action.payload?.tool_calls || [];
    for (const tc of toolCalls) {
      if (tc.tool === "log_interaction" || tc.tool === "edit_interaction") {
        try {
          const parsed = JSON.parse(tc.result);
          if (parsed.interaction_id) {
            dispatch(fetchInteractionById(parsed.interaction_id));
          }
        } catch {
          // ignore parse errors, non-fatal
        }
      }
    }
    dispatch(fetchInteractions());
  };

  return (
    <div style={styles.wrap}>
      <div style={styles.panelHeader}>
        <span>🤖</span>
        <span style={styles.panelTitle}>AI Assistant</span>
      </div>
      <div style={styles.subtitle}>Log interaction details here via chat</div>

      <div style={styles.thread}>
        {messages.length === 0 && (
          <div style={styles.emptyState}>
            <p style={{ color: "var(--color-text-muted)", fontSize: 13 }}>
              Log interaction details here (e.g. "Met Dr. Smith, discussed Prodo-X
              efficacy, positive sentiment, shared brochure") or ask for help. The
              form on the left fills in automatically from what you type.
            </p>
            <div style={styles.suggestions}>
              {SUGGESTIONS.map((s) => (
                <button key={s} onClick={() => send(s)} style={styles.chip}>
                  {s}
                </button>
              ))}
            </div>
          </div>
        )}
        {messages.map((m, i) => (
          <div key={i} style={m.role === "user" ? styles.userBubbleRow : styles.aiBubbleRow}>
            <div style={m.role === "user" ? styles.userBubble : styles.aiBubble}>
              {m.content}
              {m.toolCalls && m.toolCalls.length > 0 && (
                <div style={styles.toolCalls}>
                  {m.toolCalls.map((tc, j) => (
                    <div key={j} style={styles.toolChip}>🛠 {tc.tool}</div>
                  ))}
                </div>
              )}
            </div>
          </div>
        ))}
        {status === "loading" && (
          <div style={styles.aiBubbleRow}>
            <div style={styles.aiBubble}>Thinking…</div>
          </div>
        )}
        <div ref={endRef} />
      </div>

      <form
        style={styles.inputRow}
        onSubmit={(e) => {
          e.preventDefault();
          send();
        }}
      >
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Describe Interaction…"
          style={styles.textInput}
        />
        <button type="submit" style={styles.sendButton} disabled={status === "loading"}>
          Send
        </button>
      </form>
    </div>
  );
}

const styles = {
  wrap: { display: "flex", flexDirection: "column", height: "100%" },
  panelHeader: { display: "flex", alignItems: "center", gap: 6, marginBottom: 2 },
  panelTitle: { fontSize: 14, fontWeight: 700 },
  subtitle: { fontSize: 12, color: "var(--color-text-muted)", marginBottom: 10 },
  thread: { flex: 1, overflowY: "auto", display: "flex", flexDirection: "column", gap: 10, padding: 4, minHeight: 260 },
  emptyState: { display: "flex", flexDirection: "column", gap: 10 },
  suggestions: { display: "flex", flexDirection: "column", gap: 8 },
  chip: {
    textAlign: "left",
    padding: "9px 11px",
    borderRadius: "var(--radius)",
    border: "1px solid var(--color-border)",
    background: "#fff",
    fontSize: 12,
    color: "var(--color-text)",
  },
  userBubbleRow: { display: "flex", justifyContent: "flex-end" },
  aiBubbleRow: { display: "flex", justifyContent: "flex-start" },
  userBubble: {
    background: "var(--color-primary)",
    color: "#fff",
    padding: "9px 12px",
    borderRadius: "14px 14px 2px 14px",
    maxWidth: "85%",
    fontSize: 13,
  },
  aiBubble: {
    background: "#fff",
    border: "1px solid var(--color-border)",
    padding: "9px 12px",
    borderRadius: "14px 14px 14px 2px",
    maxWidth: "85%",
    fontSize: 13,
  },
  toolCalls: { marginTop: 8, display: "flex", gap: 6, flexWrap: "wrap" },
  toolChip: {
    fontSize: 11,
    background: "var(--color-bg)",
    border: "1px solid var(--color-border)",
    borderRadius: 20,
    padding: "3px 8px",
    color: "var(--color-text-muted)",
  },
  inputRow: { display: "flex", gap: 8, marginTop: 12 },
  textInput: {
    flex: 1,
    padding: "9px 11px",
    borderRadius: "var(--radius)",
    border: "1px solid var(--color-border)",
    fontSize: 13,
  },
  sendButton: {
    padding: "9px 16px",
    borderRadius: "var(--radius)",
    border: "none",
    background: "var(--color-primary)",
    color: "#fff",
    fontWeight: 600,
    fontSize: 13,
  },
};
