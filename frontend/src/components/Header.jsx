import React from 'react';
import { Bot, Database, Activity, Award, FileText } from 'lucide-react';

export default function Header({ activeTab, setActiveTab, activeTable, onRunBenchmark }) {
  return (
    <header className="glass-panel" style={{ margin: '20px', padding: '16px 24px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
        <div style={{ background: 'linear-gradient(135deg, #38bdf8, #3b82f6)', padding: '10px', borderRadius: '12px', display: 'flex' }}>
          <Bot size={24} color="#fff" />
        </div>
        <div>
          <h1 style={{ fontSize: '1.25rem', fontWeight: 700, background: 'linear-gradient(90deg, #38bdf8, #a855f7)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
            Agentic Data Scientist
          </h1>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
            Autonomous AI Multi-Agent Platform • Table: <code style={{ color: 'var(--primary-cyan)' }}>{activeTable}</code>
          </p>
        </div>
      </div>

      <nav style={{ display: 'flex', gap: '8px' }}>
        {[
          { id: 'agents', label: 'Agent Pipeline', icon: Activity },
          { id: 'quality', label: 'Data Quality & EDA', icon: Database },
          { id: 'models', label: 'Model Leaderboard', icon: Award },
          { id: 'shap', label: 'SHAP & Errors', icon: Bot },
          { id: 'report', label: 'Executive Report', icon: FileText },
          { id: 'benchmark', label: 'Benchmark Studio', icon: Award },
        ].map((tab) => {
          const Icon = tab.icon;
          const isActive = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={isActive ? 'btn-glow' : 'btn-secondary'}
              style={{ fontSize: '0.85rem', padding: '8px 14px' }}
            >
              <Icon size={16} />
              {tab.label}
            </button>
          );
        })}
      </nav>
    </header>
  );
}
