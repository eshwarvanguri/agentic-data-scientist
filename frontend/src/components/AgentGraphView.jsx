import React, { useState } from 'react';
import { CheckCircle2, AlertTriangle, ShieldCheck, Code, ArrowRight, Play, Terminal } from 'lucide-react';

const AGENT_NODES = [
  { id: 'analyst', name: '1. Data Analyst Agent', role: 'Decomposes business goals & schema mapping' },
  { id: 'sql', name: '2. SQL Agent', role: 'Generates SQL & AST safety validation' },
  { id: 'quality', name: '3. Data Quality Agent', role: 'Audits missing values, outliers & duplicates' },
  { id: 'feature', name: '4. Feature Engineering Agent', role: 'Imputes, encodes, scales & creates interaction terms' },
  { id: 'model', name: '5. Model Selection Agent', role: 'Cross-validates XGBoost/LightGBM/RF & MLflow logging' },
  { id: 'eval', name: '6. Evaluation Agent', role: 'Computes SHAP feature importance & error analysis' },
  { id: 'insights', name: '7. Insight Generation Agent', role: 'Synthesizes executive business recommendations' },
];

export default function AgentGraphView({ pipelineData, isRunning, onTriggerRun, businessQuestion, setBusinessQuestion, selectedTable, setSelectedTable, availableTables }) {
  const [selectedAgentIndex, setSelectedAgentIndex] = useState(0);

  const stepHistory = pipelineData?.step_history || [];

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '1fr 380px', gap: '24px', padding: '0 20px 20px 20px' }}>
      {/* Main Graph & Control Card */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
        {/* Trigger Banner */}
        <div className="glass-panel" style={{ padding: '20px' }}>
          <h2 style={{ fontSize: '1.1rem', marginBottom: '12px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Play size={18} color="var(--primary-cyan)" /> Execute Autonomous Multi-Agent Pipeline
          </h2>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 200px 140px', gap: '12px', alignItems: 'center' }}>
            <div>
              <label style={{ fontSize: '0.75rem', color: 'var(--text-muted)', display: 'block', marginBottom: '4px' }}>Business Goal / Question:</label>
              <input
                type="text"
                value={businessQuestion}
                onChange={(e) => setBusinessQuestion(e.target.value)}
                style={{
                  width: '100%',
                  background: 'rgba(15,23,42,0.6)',
                  border: '1px solid var(--border-color)',
                  borderRadius: '8px',
                  padding: '8px 12px',
                  color: '#fff',
                  fontFamily: 'var(--font-sans)',
                  fontSize: '0.9rem'
                }}
              />
            </div>

            <div>
              <label style={{ fontSize: '0.75rem', color: 'var(--text-muted)', display: 'block', marginBottom: '4px' }}>Select Target Dataset:</label>
              <select
                value={selectedTable}
                onChange={(e) => setSelectedTable(e.target.value)}
                style={{
                  width: '100%',
                  background: 'rgba(15,23,42,0.6)',
                  border: '1px solid var(--border-color)',
                  borderRadius: '8px',
                  padding: '8px 12px',
                  color: '#fff',
                  fontFamily: 'var(--font-sans)',
                  fontSize: '0.9rem'
                }}
              >
                {availableTables.map(t => (
                  <option key={t} value={t}>{t}</option>
                ))}
              </select>
            </div>

            <button
              onClick={onTriggerRun}
              disabled={isRunning}
              className="btn-glow"
              style={{ marginTop: '16px', height: '38px', justifyContent: 'center' }}
            >
              {isRunning ? 'Running Agents...' : 'Run Pipeline'}
            </button>
          </div>
        </div>

        {/* 7-Node Agent Flow */}
        <div className="glass-panel" style={{ padding: '24px' }}>
          <h3 style={{ fontSize: '1rem', color: 'var(--text-muted)', marginBottom: '20px' }}>Multi-Agent Execution Pipeline Graph</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            {AGENT_NODES.map((node, idx) => {
              const stepInfo = stepHistory[idx];
              const isCompleted = stepInfo && stepInfo.status === 'completed';
              const isFailed = stepInfo && stepInfo.status === 'failed';
              const isSelected = selectedAgentIndex === idx;

              return (
                <div
                  key={node.id}
                  onClick={() => setSelectedAgentIndex(idx)}
                  className="glass-panel"
                  style={{
                    padding: '16px',
                    cursor: 'pointer',
                    borderColor: isSelected ? 'var(--primary-cyan)' : isCompleted ? 'rgba(34,197,94,0.3)' : 'var(--border-color)',
                    background: isSelected ? 'rgba(56,189,248,0.08)' : 'rgba(15,23,42,0.5)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between'
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
                    <div style={{
                      width: '36px', height: '36px', borderRadius: '50%',
                      background: isCompleted ? 'rgba(34,197,94,0.2)' : isFailed ? 'rgba(239,68,68,0.2)' : 'rgba(255,255,255,0.05)',
                      display: 'flex', alignItems: 'center', justifyContent: 'center',
                      color: isCompleted ? 'var(--success-green)' : isFailed ? 'var(--danger-red)' : 'var(--text-muted)',
                      border: `1px solid ${isCompleted ? 'var(--success-green)' : 'var(--border-color)'}`
                    }}>
                      {isCompleted ? <CheckCircle2 size={20} /> : (idx + 1)}
                    </div>
                    <div>
                      <h4 style={{ fontSize: '0.95rem', fontWeight: 600 }}>{node.name}</h4>
                      <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{node.role}</p>
                    </div>
                  </div>

                  <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                    {stepInfo?.validation_status && (
                      <span className="badge badge-approved" style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                        <ShieldCheck size={12} /> AST {stepInfo.validation_status}
                      </span>
                    )}

                    {stepInfo && (
                      <span style={{ fontSize: '0.8rem', color: 'var(--text-dim)' }}>
                        {stepInfo.execution_time_sec}s
                      </span>
                    )}
                    <ArrowRight size={16} color={isSelected ? 'var(--primary-cyan)' : 'var(--text-dim)'} />
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Side Inspector Drawer */}
      <div className="glass-panel" style={{ padding: '24px', overflowY: 'auto', maxHeight: '720px' }}>
        <h3 style={{ fontSize: '1rem', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--primary-cyan)' }}>
          <Terminal size={18} /> Agent Details & Sandbox Inspection
        </h3>

        {stepHistory[selectedAgentIndex] ? (
          <div>
            <div style={{ marginBottom: '16px' }}>
              <span className="badge badge-running">{stepHistory[selectedAgentIndex].agent_name}</span>
              <p style={{ marginTop: '8px', fontSize: '0.85rem', color: 'var(--text-main)' }}>
                {stepHistory[selectedAgentIndex].summary}
              </p>
            </div>

            {stepHistory[selectedAgentIndex].generated_code && (
              <div style={{ marginBottom: '16px' }}>
                <h4 style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '6px', display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <Code size={14} /> Generated Code (AST Validated):
                </h4>
                <pre style={{
                  background: '#050811',
                  padding: '12px',
                  borderRadius: '8px',
                  fontSize: '0.75rem',
                  color: '#38bdf8',
                  overflowX: 'auto',
                  border: '1px solid rgba(56,189,248,0.2)'
                }}>
                  {stepHistory[selectedAgentIndex].generated_code}
                </pre>
              </div>
            )}

            <h4 style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '6px' }}>Agent Output Payload:</h4>
            <pre style={{
              background: '#050811',
              padding: '12px',
              borderRadius: '8px',
              fontSize: '0.75rem',
              color: '#a855f7',
              maxHeight: '300px',
              overflowY: 'auto',
              border: '1px solid var(--border-color)'
            }}>
              {JSON.stringify(stepHistory[selectedAgentIndex].output_data, null, 2)}
            </pre>
          </div>
        ) : (
          <div style={{ textAlign: 'center', padding: '40px 0', color: 'var(--text-muted)', fontSize: '0.85rem' }}>
            Click on any agent node to inspect its execution logs, AST security validation, and payload output.
          </div>
        )}
      </div>
    </div>
  );
}
