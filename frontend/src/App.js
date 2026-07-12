import React, { useEffect } from "react";
import { useDispatch } from "react-redux";
import { fetchHCPs } from "./store/hcpSlice";
import { fetchInteractions } from "./store/interactionsSlice";
import LogInteractionScreen from "./components/LogInteractionScreen";
import InteractionList from "./components/InteractionList";

export default function App() {
  const dispatch = useDispatch();

  useEffect(() => {
    dispatch(fetchHCPs());
    dispatch(fetchInteractions());
  }, [dispatch]);

  return (
    <div style={styles.page}>
      <header style={styles.header}>
        <div style={styles.logo}>◆ AI-First CRM</div>
        <div style={styles.subtitle}>HCP Module — Log Interaction</div>
      </header>

      <main style={styles.main}>
        <LogInteractionScreen />

        <section style={styles.historySection}>
          <h3 style={styles.historyTitle}>Recent Interactions</h3>
          <InteractionList />
        </section>
      </main>
    </div>
  );
}

const styles = {
  page: { maxWidth: 760, margin: "0 auto", padding: "32px 20px 80px" },
  header: { marginBottom: 28 },
  logo: { fontSize: 20, fontWeight: 700, color: "var(--color-primary)" },
  subtitle: { fontSize: 14, color: "var(--color-text-muted)", marginTop: 2 },
  main: { display: "flex", flexDirection: "column", gap: 28 },
  historySection: { display: "flex", flexDirection: "column", gap: 12 },
  historyTitle: { margin: 0, fontSize: 15, fontWeight: 700, color: "var(--color-text-muted)" },
};
