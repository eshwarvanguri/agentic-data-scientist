import React from 'react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { ShieldAlert, Cpu, Activity, AlertCircle } from 'lucide-react';

export default function ShapErrorView({ evalData }) {
  if (!evalData) {
    return (
      <div className="glass-panel" style={{ margin: '20px', padding: '40px', textAlign: 'center', color: 'var(--text-muted)' }}>
        Run the agent pipeline to view SHAP explainability visualizations and misclassification error analysis.
      </div>
    );
  }

  const shapInfo = evalData.shap_analysis || {};
  const errorInfo = evalData.error_analysis || {};
  const cm = errorInfo.confusion_matrix || {};
  
  const featureImportances = (shapInfo.global_feature_importance || []).slice(0, 8);

  return (
    <div style={{ padding: '0 20px 20px 20px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* SHAP Chart & Confusion Matrix Side-by-Side */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 360px', gap: '20px' }}>
        {/* SHAP Feature Importance Chart */}
        <div className="glass-panel" style={{ padding: '24px' }}>
          <h3 style={{ fontSize: '1rem', marginBottom: '8px', color: 'var(--primary-cyan)', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Cpu size={18} /> Global Feature Importances (TreeSHAP)
          </h3>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '20px' }}>
            Mean absolute SHAP value impact per predictive attribute.
          </p>

          <div style={{ width: '100%', height: '300px' }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={featureImportances} layout="vertical" margin={{ top: 5, right: 30, left: 100, bottom: 5 }}>
                <XAxis type="number" stroke="var(--text-dim)" fontSize={12} />
                <YAxis dataKey="feature" type="category" stroke="#fff" fontSize={12} width={120} />
                <Tooltip
                  contentStyle={{ background: '#0f172a', border: '1px solid var(--border-color)', borderRadius: '8px' }}
                  labelStyle={{ color: 'var(--primary-cyan)' }}
                />
                <Bar dataKey="shap_importance" radius={[0, 4, 4, 0]}>
                  {featureImportances.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={index === 0 ? '#38bdf8' : index === 1 ? '#3b82f6' : '#a855f7'} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Confusion Matrix / Error Summary */}
        <div className="glass-panel" style={{ padding: '24px', display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
          <div>
            <h3 style={{ fontSize: '1rem', marginBottom: '8px', color: 'var(--accent-purple)', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <ShieldAlert size={18} /> Confusion Matrix Breakdown
            </h3>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '16px' }}>
              Classification precision audit across true vs predicted labels.
            </p>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', textAlign: 'center' }}>
              <div style={{ background: 'rgba(34,197,94,0.1)', border: '1px solid var(--success-green)', padding: '14px', borderRadius: '8px' }}>
                <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>True Negatives</p>
                <h4 style={{ fontSize: '1.4rem', color: 'var(--success-green)' }}>{cm.true_negatives || 0}</h4>
              </div>

              <div style={{ background: 'rgba(245,158,11,0.1)', border: '1px solid var(--warning-amber)', padding: '14px', borderRadius: '8px' }}>
                <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>False Positives</p>
                <h4 style={{ fontSize: '1.4rem', color: 'var(--warning-amber)' }}>{cm.false_positives || 0}</h4>
              </div>

              <div style={{ background: 'rgba(239,68,68,0.1)', border: '1px solid var(--danger-red)', padding: '14px', borderRadius: '8px' }}>
                <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>False Negatives</p>
                <h4 style={{ fontSize: '1.4rem', color: 'var(--danger-red)' }}>{cm.false_negatives || 0}</h4>
              </div>

              <div style={{ background: 'rgba(56,189,248,0.1)', border: '1px solid var(--primary-cyan)', padding: '14px', borderRadius: '8px' }}>
                <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>True Positives</p>
                <h4 style={{ fontSize: '1.4rem', color: 'var(--primary-cyan)' }}>{cm.true_positives || 0}</h4>
              </div>
            </div>
          </div>

          <div style={{ marginTop: '20px', background: 'rgba(15,23,42,0.6)', padding: '12px', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
              <strong>Error Pattern Summary:</strong> {errorInfo.error_pattern_summary || 'Analysis complete.'}
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
