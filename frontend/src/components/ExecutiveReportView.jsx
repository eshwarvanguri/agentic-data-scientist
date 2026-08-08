import React from 'react';
import { FileText, Download, ExternalLink } from 'lucide-react';
import { getReportHtmlUrl, getReportMarkdownUrl } from '../api/client';

export default function ExecutiveReportView({ pipelineData }) {
  if (!pipelineData || !pipelineData.pipeline_id) {
    return (
      <div className="glass-panel" style={{ margin: '20px', padding: '40px', textAlign: 'center', color: 'var(--text-muted)' }}>
        Run the agent pipeline to generate the automated Executive Markdown & HTML report.
      </div>
    );
  }

  const pipelineId = pipelineData.pipeline_id;
  const insights = pipelineData.insights_output || {};
  const quality = pipelineData.data_quality_output || {};
  const models = pipelineData.model_selection_output || {};

  return (
    <div style={{ padding: '0 20px 20px 20px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* Download Action Bar */}
      <div className="glass-panel" style={{ padding: '20px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <h3 style={{ fontSize: '1.1rem', color: 'var(--primary-cyan)', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <FileText size={20} /> Automated Executive Report Ready
          </h3>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
            Pipeline ID: <code>{pipelineId}</code> • Synthesized by Insight Generation Agent
          </p>
        </div>

        <div style={{ display: 'flex', gap: '12px' }}>
          <a
            href={getReportMarkdownUrl(pipelineId)}
            target="_blank"
            rel="noreferrer"
            className="btn-secondary"
            style={{ textDecoration: 'none', fontSize: '0.85rem' }}
          >
            <Download size={16} /> Markdown Format
          </a>

          <a
            href={getReportHtmlUrl(pipelineId)}
            target="_blank"
            rel="noreferrer"
            className="btn-glow"
            style={{ textDecoration: 'none', fontSize: '0.85rem' }}
          >
            <ExternalLink size={16} /> Open Interactive HTML Report
          </a>
        </div>
      </div>

      {/* Report Summary Card */}
      <div className="glass-panel" style={{ padding: '32px' }}>
        <h2 style={{ fontSize: '1.4rem', color: '#fff', marginBottom: '16px', borderBottom: '1px solid var(--border-color)', paddingBottom: '12px' }}>
          Executive Business Recommendations
        </h2>

        <div style={{ background: 'rgba(56,189,248,0.08)', borderLeft: '4px solid var(--primary-cyan)', padding: '20px', borderRadius: '8px', marginBottom: '24px' }}>
          <p style={{ fontSize: '0.95rem', lineHeight: 1.6, color: '#f8fafc' }}>
            {insights.executive_summary || 'Executive analysis complete.'}
          </p>
        </div>

        <h3 style={{ fontSize: '1.1rem', color: 'var(--primary-cyan)', marginBottom: '12px' }}>Actionable Strategic Next Steps:</h3>
        <ul style={{ paddingLeft: '20px', lineHeight: 1.8, marginBottom: '32px' }}>
          {(insights.actionable_recommendations || []).map((rec, idx) => (
            <li key={idx} style={{ color: 'var(--text-main)' }}>
              {rec}
            </li>
          ))}
        </ul>

        <h2 style={{ fontSize: '1.4rem', color: '#fff', marginBottom: '16px', borderBottom: '1px solid var(--border-color)', paddingBottom: '12px' }}>
          Automated Lifecycle Audit Breakdown
        </h2>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '16px' }}>
          <div style={{ background: 'rgba(15,23,42,0.6)', padding: '16px', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
            <h4 style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginBottom: '6px' }}>1. Data Quality</h4>
            <p style={{ fontSize: '0.9rem', fontWeight: 600, color: 'var(--success-green)' }}>
              {quality.quality_flags?.length || 0} Issues Flagged & Auto-Imputed
            </p>
          </div>

          <div style={{ background: 'rgba(15,23,42,0.6)', padding: '16px', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
            <h4 style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginBottom: '6px' }}>2. Winning Algorithm</h4>
            <p style={{ fontSize: '0.9rem', fontWeight: 600, color: 'var(--primary-cyan)' }}>
              {models.best_model_name} (Score: {models.best_score})
            </p>
          </div>

          <div style={{ background: 'rgba(15,23,42,0.6)', padding: '16px', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
            <h4 style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginBottom: '6px' }}>3. Code & SQL Security</h4>
            <p style={{ fontSize: '0.9rem', fontWeight: 600, color: 'var(--accent-purple)' }}>
              AST Sandboxed Execution
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
