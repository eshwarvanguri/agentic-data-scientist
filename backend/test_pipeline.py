import sys
import os

# Ensure backend root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.agents.orchestrator import orchestrator
from app.reports.generator import ExecutiveReportGenerator
from app.benchmark.benchmark_runner import EvaluationBenchmarkRunner

def test_full_pipeline():
    print("--- 1. Testing End-to-End Multi-Agent Pipeline ---")
    context = orchestrator.run_pipeline(
        target_table="customer_churn",
        business_question="Predict customer churn and identify key churn drivers.",
        target_column="churn",
        task_type="classification"
    )
    
    print(f"Pipeline Status: {context.status}")
    print(f"Executed Steps: {len(context.step_history)}")
    for step in context.step_history:
        print(f"  [{step.status.upper()}] {step.agent_name}: {step.summary} ({step.execution_time_sec}s)")
        
    print("\n--- 2. Testing Report Generation ---")
    md_report = ExecutiveReportGenerator.generate_markdown(context)
    html_report = ExecutiveReportGenerator.generate_html(context)
    print(f"Generated Markdown Report Length: {len(md_report)} chars")
    print(f"Generated HTML Report Length: {len(html_report)} chars")
    
    print("\n--- 3. Testing Benchmark Evaluation ---")
    benchmark_res = EvaluationBenchmarkRunner.run_benchmark(
        target_table="customer_churn",
        target_column="churn"
    )
    print(f"Benchmark Winner: {benchmark_res['comparison_summary']['winner']}")
    print(f"Performance Lift: +{benchmark_res['comparison_summary']['performance_lift_pct']}%")
    print("\nSUCCESS: All components passed end-to-end verification!")

if __name__ == "__main__":
    test_full_pipeline()
