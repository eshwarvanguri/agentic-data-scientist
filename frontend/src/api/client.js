import axios from 'axios';

const API_BASE = '/api';

export const fetchTables = async () => {
  const res = await axios.get(`${API_BASE}/dataset/tables`);
  return res.data;
};

export const fetchTableSchema = async (tableName) => {
  const res = await axios.get(`${API_BASE}/dataset/schema/${tableName}`);
  return res.data;
};

export const executeSqlQuery = async (sql) => {
  const res = await axios.post(`${API_BASE}/dataset/query`, { sql });
  return res.data;
};

export const runAgentPipeline = async (params) => {
  const res = await axios.post(`${API_BASE}/pipeline/run`, params);
  return res.data;
};

export const fetchMlflowRuns = async () => {
  const res = await axios.get(`${API_BASE}/experiments/runs`);
  return res.data;
};

export const fetchBenchmark = async (targetTable, targetColumn) => {
  const res = await axios.get(`${API_BASE}/benchmark/run`, {
    params: { target_table: targetTable, target_column: targetColumn }
  });
  return res.data;
};

export const getReportHtmlUrl = (pipelineId) => `${API_BASE}/reports/html/${pipelineId}`;
export const getReportMarkdownUrl = (pipelineId) => `${API_BASE}/reports/markdown/${pipelineId}`;
