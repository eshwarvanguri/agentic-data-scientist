import React, { useState, useEffect } from 'react';
import Header from './components/Header';
import AgentGraphView from './components/AgentGraphView';
import DataQualityView from './components/DataQualityView';
import ModelLeaderboard from './components/ModelLeaderboard';
import ShapErrorView from './components/ShapErrorView';
import ExecutiveReportView from './components/ExecutiveReportView';
import BenchmarkView from './components/BenchmarkView';
import { fetchTables, runAgentPipeline } from './api/client';

export default function App() {
  const [activeTab, setActiveTab] = useState('agents');
  const [availableTables, setAvailableTables] = useState(['customer_churn', 'credit_risk']);
  const [selectedTable, setSelectedTable] = useState('customer_churn');
  const [businessQuestion, setBusinessQuestion] = useState('Predict customer churn risk and identify primary risk drivers to reduce churn rate.');
  const [targetColumn, setTargetColumn] = useState('churn');
  
  const [pipelineData, setPipelineData] = useState(null);
  const [isRunning, setIsRunning] = useState(false);

  useEffect(() => {
    fetchTables()
      .then(res => {
        if (res.tables && res.tables.length > 0) {
          setAvailableTables(res.tables);
          setSelectedTable(res.tables[0]);
        }
      })
      .catch(err => console.error('Could not fetch tables:', err));
  }, []);

  const handleTriggerRun = async () => {
    setIsRunning(true);
    try {
      const data = await runAgentPipeline({
        target_table: selectedTable,
        business_question: businessQuestion,
        target_column: selectedTable === 'credit_risk' ? 'defaulted' : 'churn',
        task_type: 'classification'
      });
      setPipelineData(data);
    } catch (err) {
      console.error('Error running pipeline:', err);
    } finally {
      setIsRunning(false);
    }
  };

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
      <Header
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        activeTable={selectedTable}
      />

      <main style={{ flex: 1 }}>
        {activeTab === 'agents' && (
          <AgentGraphView
            pipelineData={pipelineData}
            isRunning={isRunning}
            onTriggerRun={handleTriggerRun}
            businessQuestion={businessQuestion}
            setBusinessQuestion={setBusinessQuestion}
            selectedTable={selectedTable}
            setSelectedTable={setSelectedTable}
            availableTables={availableTables}
          />
        )}

        {activeTab === 'quality' && (
          <DataQualityView qualityData={pipelineData?.data_quality_output} />
        )}

        {activeTab === 'models' && (
          <ModelLeaderboard modelData={pipelineData?.model_selection_output} />
        )}

        {activeTab === 'shap' && (
          <ShapErrorView evalData={pipelineData?.evaluation_output} />
        )}

        {activeTab === 'report' && (
          <ExecutiveReportView pipelineData={pipelineData} />
        )}

        {activeTab === 'benchmark' && (
          <BenchmarkView
            selectedTable={selectedTable}
            targetColumn={selectedTable === 'credit_risk' ? 'defaulted' : 'churn'}
          />
        )}
      </main>
    </div>
  );
}
