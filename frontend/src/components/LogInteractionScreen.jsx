import React from "react";
import StructuredForm from "./StructuredForm";
import ChatInterface from "./ChatInterface";

export default function LogInteractionScreen() {
  return (
    <div style={styles.split}>
      <div style={{ ...styles.pane, ...styles.formPane }}>
        <StructuredForm />
      </div>
      <div style={{ ...styles.pane, ...styles.chatPane }}>
        <ChatInterface />
      </div>
    </div>
  );
}

const styles = {
  split: { display: "flex", gap: 20, alignItems: "flex-start", flexWrap: "wrap" },
  pane: {
    background: "var(--color-surface)",
    border: "1px solid var(--color-border)",
    borderRadius: "var(--radius)",
    boxShadow: "var(--shadow)",
    padding: 22,
  },
  formPane: { flex: "1 1 380px", minWidth: 320 },
  chatPane: { flex: "1 1 320px", minWidth: 300, alignSelf: "stretch" },
};
