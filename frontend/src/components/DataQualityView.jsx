import React from 'react';
import { Database, AlertTriangle, CheckCircle, BarChart2 } from 'lucide-react';

export default function DataQualityView({ qualityData }) {
  if (!qualityData) {
    return (
      <div className="glass-panel" style={{ margin: '20px', padding: '40px', textAlign: 'center', color: 'var(--text-muted)' }}>
        Run the agent pipeline to view comprehensive data quality audits and statistical EDA.
      </div>
    );
  }

  const summary = qualityData.profile_summary || {};
  const columns = qualityData.column_metrics || [];
  const flags = qualityData.quality_flags || [];

  return (
    <div style={{ padding: '0 20px 20px 20px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* Overview Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '16px' }}>
        <div className="glass-panel" style={{ padding: '20px' }}>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Total Records</p>
          <h2 style={{ fontSize: '1.8rem', color: 'var(--primary-cyan)', marginTop: '4px' }}>{summary.num_rows || 0}</h2>
        </div>
        <div className="glass-panel" style={{ padding: '20px' }}>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Total Attributes</p>
          <h2 style={{ fontSize: '1.8rem', color: 'var(--accent-purple)', marginTop: '4px' }}>{summary.num_cols || 0}</h2>
        </div>
        <div className="glass-panel" style={{ padding: '20px' }}>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Duplicate Records</p>
          <h2 style={{ fontSize: '1.8rem', color: summary.duplicate_rows > 0 ? 'var(--warning-amber)' : 'var(--success-green)', marginTop: '4px' }}>
            {summary.duplicate_rows || 0} <span style={{ fontSize: '0.9rem' }}>({summary.duplicate_pct}%)</span>
          </h2>
        </div>
        <div className="glass-panel" style={{ padding: '20px' }}>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Quality Issues Flagged</p>
          <h2 style={{ fontSize: '1.8rem', color: flags.length > 0 ? 'var(--warning-amber)' : 'var(--success-green)', marginTop: '4px' }}>
            {flags.length}
          </h2>
        </div>
      </div>

      {/* Flagged Alerts */}
      {flags.length > 0 && (
        <div className="glass-panel" style={{ padding: '20px', borderLeft: '4px solid var(--warning-amber)' }}>
          <h3 style={{ fontSize: '1rem', color: 'var(--warning-amber)', marginBottom: '10px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <AlertTriangle size={18} /> Data Quality Anomaly Alerts
          </h3>
          <ul style={{ listStyle: 'none', paddingLeft: 0, display: 'flex', flexDirection: 'column', gap: '6px' }}>
            {flags.map((flag, idx) => (
              <li key={idx} style={{ fontSize: '0.85rem', color: 'var(--text-main)', display: 'flex', alignItems: 'center', gap: '8px' }}>
                <span style={{ color: 'var(--warning-amber)' }}>•</span> {flag}
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Detailed Column Profiling Table */}
      <div className="glass-panel" style={{ padding: '24px' }}>
        <h3 style={{ fontSize: '1rem', marginBottom: '16px', color: 'var(--primary-cyan)' }}>Column EDA & Statistical Profiling</h3>
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.85rem' }}>
            <thead>
              <tr style={{ borderBottom: '1px solid var(--border-color)', textAlign: 'left', color: 'var(--text-muted)' }}>
                <th style={{ padding: '12px' }}>Column Name</th>
                <th style={{ padding: '12px' }}>Type</th>
                <th style={{ padding: '12px' }}>Missing</th>
                <th style={{ padding: '12px' }}>Unique</th>
                <th style={{ padding: '12px' }}>Mean / Distribution</th>
                <th style={{ padding: '12px' }}>IQR Outliers</th>
              </tr>
            </thead>
            <tbody>
              {columns.map((col, idx) => (
                <tr key={idx} style={{ borderBottom: '1px solid rgba(255,255,255,0.04)' }}>
                  <td style={{ padding: '12px', fontWeight: 600 }}><code>{col.name}</code></td>
                  <td style={{ padding: '12px', color: 'var(--text-dim)' }}>{col.type}</td>
                  <td style={{ padding: '12px', color: col.missing_count > 0 ? 'var(--warning-amber)' : 'var(--text-main)' }}>
                    {col.missing_count} ({col.missing_pct}%)
                  </td>
                  <td style={{ padding: '12px' }}>{col.unique_count}</td>
                  <td style={{ padding: '12px', color: 'var(--text-muted)' }}>
                    {col.mean !== undefined ? `Mean: ${col.mean} (std: ${col.std})` : JSON.stringify(col.top_values || {})}
                  </td>
                  <td style={{ padding: '12px', color: col.outliers_count > 0 ? 'var(--warning-amber)' : 'var(--text-main)' }}>
                    {col.outliers_count !== undefined ? `${col.outliers_count} (${col.outliers_pct}%)` : 'N/A'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
