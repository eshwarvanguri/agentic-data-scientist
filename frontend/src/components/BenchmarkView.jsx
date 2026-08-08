import React, { useState } from 'react';
import { Award, Zap, CheckCircle2, XCircle, Play } from 'lucide-react';
import { fetchBenchmark } from '../api/client';

export default function BenchmarkView({ selectedTable, targetColumn }) {
  const [benchmarkResult, setBenchmarkResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleRunBenchmark = async () => {
    setLoading(true);
    try {
      const data = await fetchBenchmark(selectedTable, targetColumn || 'churn');
      setBenchmarkResult(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const manual = benchmarkResult?.manual_baseline;
  const agent = benchmarkResult?.agentic_data_scientist;
  const summary = benchmarkResult?.comparison_summary;

  return (
    <div style={{ padding: '0 20px 20px 20px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* Banner */}
      <div className="glass-panel" style={{ padding: '24px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <h2 style={{ fontSize: '1.2rem', color: 'var(--primary-cyan)', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Award size={22} /> Evaluation Benchmark Studio
          </h2>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
            Compare autonomous 7-agent pipeline performance against standard manual baseline scripts on <code>{selectedTable}</code>.
          </p>
        </div>

        <button onClick={handleRunBenchmark} disabled={loading} className="btn-glow">
          <Play size={16} /> {loading ? 'Running Benchmark...' : 'Execute Benchmark'}
        </button>
      </div>

      {benchmarkResult ? (
        <>
          {/* Comparison Lift Cards */}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
            {/* Manual Baseline Card */}
            <div className="glass-panel" style={{ padding: '24px', opacity: 0.85 }}>
              <span className="badge badge-warning" style={{ marginBottom: '8px', display: 'inline-block' }}>Manual Baseline Script</span>
              <h3 style={{ fontSize: '1.2rem', marginBottom: '16px' }}>{manual.name}</h3>

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '12px', textAlign: 'center', marginBottom: '20px' }}>
                <div style={{ background: 'rgba(15,23,42,0.6)', padding: '12px', borderRadius: '8px' }}>
                  <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>ROC-AUC / R2</p>
                  <h4 style={{ fontSize: '1.3rem', color: 'var(--warning-amber)' }}>{manual.roc_auc}</h4>
                </div>
                <div style={{ background: 'rgba(15,23,42,0.6)', padding: '12px', borderRadius: '8px' }}>
                  <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Accuracy</p>
                  <h4 style={{ fontSize: '1.3rem' }}>{manual.accuracy}</h4>
                </div>
                <div style={{ background: 'rgba(15,23,42,0.6)', padding: '12px', borderRadius: '8px' }}>
                  <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Fit Time</p>
                  <h4 style={{ fontSize: '1.3rem' }}>{manual.execution_time_sec}s</h4>
                </div>
              </div>

              <ul style={{ listStyle: 'none', paddingLeft: 0, fontSize: '0.85rem', display: 'flex', flexDirection: 'column', gap: '8px' }}>
                <li style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--text-dim)' }}><XCircle size={16} color="var(--danger-red)" /> No AST SQL query safety validation</li>
                <li style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--text-dim)' }}><XCircle size={16} color="var(--danger-red)" /> Basic mean imputation, no feature interactions</li>
                <li style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--text-dim)' }}><XCircle size={16} color="var(--danger-red)" /> No SHAP explainability or automated executive reporting</li>
              </ul>
            </div>

            {/* Agentic Data Scientist Card */}
            <div className="glass-panel" style={{ padding: '24px', border: '1px solid var(--primary-cyan)', background: 'linear-gradient(135deg, rgba(56,189,248,0.1), rgba(15,23,42,0.8))' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                <span className="badge badge-approved">Agentic Data Scientist</span>
                <span className="badge badge-approved" style={{ background: 'var(--primary-cyan)', color: '#000' }}>
                  +{summary.performance_lift_pct}% Lift
                </span>
              </div>
              <h3 style={{ fontSize: '1.2rem', marginBottom: '16px', color: 'var(--primary-cyan)' }}>{agent.name}</h3>

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '12px', textAlign: 'center', marginBottom: '20px' }}>
                <div style={{ background: 'rgba(56,189,248,0.15)', padding: '12px', borderRadius: '8px', border: '1px solid var(--primary-cyan)' }}>
                  <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>ROC-AUC / R2</p>
                  <h4 style={{ fontSize: '1.3rem', color: 'var(--primary-cyan)' }}>{agent.roc_auc}</h4>
                </div>
                <div style={{ background: 'rgba(56,189,248,0.15)', padding: '12px', borderRadius: '8px' }}>
                  <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Accuracy</p>
                  <h4 style={{ fontSize: '1.3rem', color: '#fff' }}>{agent.accuracy}</h4>
                </div>
                <div style={{ background: 'rgba(56,189,248,0.15)', padding: '12px', borderRadius: '8px' }}>
                  <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Fit Time</p>
                  <h4 style={{ fontSize: '1.3rem', color: '#fff' }}>{agent.execution_time_sec}s</h4>
                </div>
              </div>

              <ul style={{ listStyle: 'none', paddingLeft: 0, fontSize: '0.85rem', display: 'flex', flexDirection: 'column', gap: '8px' }}>
                {summary.key_advantages.map((adv, idx) => (
                  <li key={idx} style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--text-main)' }}>
                    <CheckCircle2 size={16} color="var(--success-green)" /> {adv}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </>
      ) : (
        <div className="glass-panel" style={{ padding: '40px', textAlign: 'center', color: 'var(--text-muted)' }}>
          Click <strong>Execute Benchmark</strong> above to run side-by-side evaluation comparison.
        </div>
      )}
    </div>
  );
}
