import React from 'react';
import { Award, Zap, GitBranch, Database, Clock } from 'lucide-react';

export default function ModelLeaderboard({ modelData }) {
  if (!modelData) {
    return (
      <div className="glass-panel" style={{ margin: '20px', padding: '40px', textAlign: 'center', color: 'var(--text-muted)' }}>
        Run the agent pipeline to compare machine learning algorithms and log runs to MLflow.
      </div>
    );
  }

  const leaderboard = modelData.leaderboard || [];
  const bestModelName = modelData.best_model_name;
  const primaryMetric = modelData.primary_metric || 'score';

  return (
    <div style={{ padding: '0 20px 20px 20px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* Top Banner */}
      <div className="glass-panel" style={{ padding: '24px', background: 'linear-gradient(135deg, rgba(56,189,248,0.1), rgba(168,85,247,0.1))', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <span className="badge badge-approved" style={{ marginBottom: '8px', display: 'inline-block' }}>Top Performing Algorithm</span>
          <h2 style={{ fontSize: '1.6rem', color: '#fff', display: 'flex', alignItems: 'center', gap: '10px' }}>
            <Award color="var(--primary-cyan)" size={28} /> {bestModelName}
          </h2>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: '4px' }}>
            Cross-Validated {primaryMetric.toUpperCase()}: <strong style={{ color: 'var(--primary-cyan)' }}>{modelData.best_score}</strong>
          </p>
        </div>

        <div style={{ textAlign: 'right', fontSize: '0.8rem', color: 'var(--text-dim)' }}>
          <p style={{ display: 'flex', alignItems: 'center', gap: '6px', justifyContent: 'flex-end' }}>
            <Database size={14} /> Dataset Version: <code>{modelData.dataset_version}</code>
          </p>
          <p style={{ display: 'flex', alignItems: 'center', gap: '6px', justifyContent: 'flex-end', marginTop: '4px' }}>
            <GitBranch size={14} /> Feature Version: <code>{modelData.feature_version}</code>
          </p>
          <p style={{ display: 'flex', alignItems: 'center', gap: '6px', justifyContent: 'flex-end', marginTop: '4px', color: 'var(--primary-cyan)' }}>
            MLflow Run ID: <code>{modelData.mlflow_run_id}</code>
          </p>
        </div>
      </div>

      {/* Model Leaderboard Table */}
      <div className="glass-panel" style={{ padding: '24px' }}>
        <h3 style={{ fontSize: '1rem', marginBottom: '16px', color: 'var(--primary-cyan)' }}>5-Fold Cross-Validation Leaderboard</h3>
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.9rem' }}>
            <thead>
              <tr style={{ borderBottom: '1px solid var(--border-color)', textAlign: 'left', color: 'var(--text-muted)' }}>
                <th style={{ padding: '14px' }}>Algorithm Name</th>
                <th style={{ padding: '14px' }}>ROC-AUC / R2</th>
                <th style={{ padding: '14px' }}>Accuracy</th>
                <th style={{ padding: '14px' }}>F1-Score</th>
                <th style={{ padding: '14px' }}>Precision</th>
                <th style={{ padding: '14px' }}>Recall</th>
                <th style={{ padding: '14px' }}>Fit Time</th>
              </tr>
            </thead>
            <tbody>
              {leaderboard.map((m, idx) => {
                const isWinner = m.model_name === bestModelName;
                return (
                  <tr
                    key={idx}
                    style={{
                      borderBottom: '1px solid rgba(255,255,255,0.04)',
                      background: isWinner ? 'rgba(56,189,248,0.1)' : 'transparent',
                      fontWeight: isWinner ? 600 : 400
                    }}
                  >
                    <td style={{ padding: '14px', display: 'flex', alignItems: 'center', gap: '8px' }}>
                      {m.model_name}
                      {isWinner && <span className="badge badge-approved">WINNER</span>}
                    </td>
                    <td style={{ padding: '14px', color: 'var(--primary-cyan)' }}>{m.roc_auc || m.r2 || 'N/A'}</td>
                    <td style={{ padding: '14px' }}>{m.accuracy || 'N/A'}</td>
                    <td style={{ padding: '14px' }}>{m.f1_score || 'N/A'}</td>
                    <td style={{ padding: '14px' }}>{m.precision || 'N/A'}</td>
                    <td style={{ padding: '14px' }}>{m.recall || 'N/A'}</td>
                    <td style={{ padding: '14px', color: 'var(--text-dim)' }}>{m.fit_time_sec}s</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
