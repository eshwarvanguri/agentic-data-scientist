# 🤖 Agentic Data Scientist — Autonomous AI Data Science Platform

**Agentic Data Scientist** is a controlled, production-grade autonomous data science system that executes an end-to-end data science workflow: **SQL Database Exploration → Data Quality Audits & EDA → Feature Engineering → Model Selection & Tuning → SHAP & Error Analysis → Automated Executive Insights & Benchmarking**.

Unlike simple LLM wrappers, **Agentic Data Scientist** features AST-sandboxed execution, SQL safety validators, cross-validated multi-model competition (XGBoost, LightGBM, Random Forest, ExtraTrees), MLflow experiment tracking, interactive React glassmorphism dashboard, and a built-in evaluation benchmark suite.

---

## 🌟 Key Architecture & Multi-Agent Flow

```
                                  ┌───────────────────────────┐
                                  │   Business Question & DB  │
                                  └─────────────┬─────────────┘
                                                │
                                                ▼
 ┌──────────────────────┐        ┌───────────────────────────┐        ┌──────────────────────────┐
 │ 1. Data Analyst Agent├───────►│       2. SQL Agent        ├───────►│  3. Data Quality Agent   │
 │ Formulates strategy  │        │ AST safety & query execution │      │ Audits missing/outliers  │
 └──────────────────────┘        └───────────────────────────┘        └────────────┬─────────────┘
                                                                                   │
 ┌──────────────────────┐        ┌───────────────────────────┐                     │
 │6. Evaluation Agent   │◄───────┤ 5. Model Selection Agent  │◄────────────────────┘
 │ SHAP & error analysis│        │ CV Leaderboard & MLflow   │        ┌──────────────────────────┐
 └──────────┬───────────┘        └───────────────────────────┘        │ 4. Feature Eng Agent     │
            │                                                         │ AST sandboxed transform  │
            ▼                                                         └──────────────────────────┘
 ┌──────────────────────┐        ┌───────────────────────────┐
 │7. Insight Agent      ├───────►│ Executive Report &        │
 │ Business summary     │        │ Benchmark Evaluation      │
 └──────────────────────┘        └───────────────────────────┘
```

### 7 Autonomous Agents:
1. **Data Analyst Agent**: Analyzes business objective, maps schema metadata, identifies target column & task type.
2. **SQL Agent**: Formulates schema-aware read-only SQL queries, enforces AST SQL validation (`SELECT`/`WITH` read-only rule).
3. **Data Quality Agent**: Runs statistical EDA, IQR outlier profiling, duplicate checks, missing value matrix, and correlation structures.
4. **Feature Engineering Agent**: Executes AST-validated feature transformation pipeline (median/mode imputations, one-hot/label encodings, feature interaction terms, zero-variance pruning, StandardScaler).
5. **Model Selection Agent**: Competes 6 algorithms (LogisticRegression, RandomForest, ExtraTrees, XGBoost, LightGBM), performs 5-Fold Cross Validation, ranks leaderboard, logs runs to MLflow.
6. **Evaluation Agent**: Computes TreeSHAP feature importances, individual force sample impacts, confusion matrix breakdowns, and misclassification error patterns.
7. **Insight Generation Agent**: Synthesizes empirical outputs into executive recommendations, key business takeaways, and actionable next steps.

---

## 🛡️ Execution Safety & Sandboxing

- **SQL AST Validator (`app/sandbox/sql_validator.py`)**: Restricts queries to safe `SELECT` / `WITH` statements, strictly rejecting destructive commands (`DROP`, `DELETE`, `UPDATE`, `INSERT`, `ALTER`, `TRUNCATE`).
- **Python Code AST Sandbox (`app/sandbox/code_sandbox.py`)**: Parses Python AST before execution to block dangerous imports (`os`, `subprocess`, `socket`, `sys`) and function calls (`eval`, `exec`).

---

## 🚀 Quickstart Guide

### Option 1: Local Python & Node Execution

#### 1. Backend Setup:
```bash
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
python sample_datasets/seed_db.py
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
FastAPI documentation available at: `http://localhost:8000/docs`

#### 2. Frontend Setup:
```bash
cd frontend
npm install
npm run dev
```
Open application at: `http://localhost:3000`

---

### Option 2: Docker Compose

```bash
docker-compose up --build
```
- **React Frontend**: `http://localhost:3000`
- **FastAPI Backend**: `http://localhost:8000`
- **MLflow Tracking Dashboard**: `http://localhost:5000`
- **PostgreSQL Database**: `localhost:5432`

---

## 📊 Evaluation Benchmark Harness

Run comparative evaluation comparing Agentic Data Scientist against standard manual analysis scripts:

Via API: `GET http://localhost:8000/api/benchmark/run?target_table=customer_churn`  
Via UI: Navigate to **Benchmark Studio** tab and click **Execute Benchmark**.
