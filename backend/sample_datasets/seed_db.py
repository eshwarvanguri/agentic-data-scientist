import sqlite3
import pandas as pd
import numpy as np
import os

def create_sample_databases(data_dir: str):
    os.makedirs(data_dir, exist_ok=True)
    db_path = os.path.join(data_dir, "agentic_ds.db")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 1. Customer Churn Dataset
    np.random.seed(42)
    n_customers = 1200
    
    customer_ids = [f"CUST_{i:04d}" for i in range(1, n_customers + 1)]
    age = np.random.randint(18, 70, size=n_customers)
    tenure_months = np.random.randint(1, 60, size=n_customers)
    monthly_charges = np.round(np.random.uniform(20.0, 120.0, size=n_customers), 2)
    total_charges = np.round(monthly_charges * tenure_months + np.random.normal(0, 50, size=n_customers), 2)
    total_charges = np.maximum(total_charges, monthly_charges)
    
    contract_types = np.random.choice(["Month-to-Month", "One Year", "Two Year"], size=n_customers, p=[0.55, 0.25, 0.20])
    payment_methods = np.random.choice(["Electronic Check", "Mailed Check", "Bank Transfer", "Credit Card"], size=n_customers)
    paperless_billing = np.random.choice([1, 0], size=n_customers, p=[0.6, 0.4])
    support_tickets = np.random.poisson(lam=1.5, size=n_customers)
    internet_service = np.random.choice(["Fiber Optic", "DSL", "No"], size=n_customers, p=[0.45, 0.40, 0.15])
    
    # Inject missing values for data quality testing
    total_charges_missing = total_charges.copy()
    missing_indices = np.random.choice(n_customers, size=35, replace=False)
    total_charges_missing[missing_indices] = np.nan
    
    # Churn probability logic
    logit = (
        -1.2
        + 0.03 * (monthly_charges - 60)
        - 0.05 * tenure_months
        + 0.4 * (contract_types == "Month-to-Month")
        + 0.3 * (support_tickets > 2)
        + 0.25 * (internet_service == "Fiber Optic")
    )
    prob_churn = 1 / (1 + np.exp(-logit))
    churned = (np.random.rand(n_customers) < prob_churn).astype(int)
    
    # Inject duplicates for data quality testing
    df_churn = pd.DataFrame({
        "customer_id": customer_ids,
        "age": age,
        "tenure_months": tenure_months,
        "monthly_charges": monthly_charges,
        "total_charges": total_charges_missing,
        "contract_type": contract_types,
        "payment_method": payment_methods,
        "paperless_billing": paperless_billing,
        "support_tickets": support_tickets,
        "internet_service": internet_service,
        "churn": churned
    })
    
    # Add 15 duplicate rows
    dupes = df_churn.sample(n=15, random_state=42)
    df_churn_with_dupes = pd.concat([df_churn, dupes], ignore_index=True)
    
    df_churn_with_dupes.to_sql("customer_churn", conn, if_exists="replace", index=False)
    
    # 2. Credit Risk Dataset
    n_credit = 1000
    credit_ids = [f"CR_{i:04d}" for i in range(1, n_credit + 1)]
    income = np.round(np.random.exponential(scale=50000, size=n_credit) + 20000, 2)
    loan_amount = np.round(income * np.random.uniform(0.1, 0.8, size=n_credit), 2)
    credit_score = np.random.randint(300, 850, size=n_credit)
    debt_to_income = np.round(loan_amount / income + np.random.uniform(0.01, 0.1, size=n_credit), 3)
    previous_defaults = np.random.choice([0, 1, 2, 3], size=n_credit, p=[0.75, 0.15, 0.07, 0.03])
    employment_years = np.random.randint(0, 30, size=n_credit)
    home_ownership = np.random.choice(["RENT", "OWN", "MORTGAGE"], size=n_credit, p=[0.4, 0.2, 0.4])
    
    # Default risk formula
    def_logit = (
        0.5 
        - 0.008 * (credit_score - 600) 
        + 1.5 * debt_to_income 
        + 0.8 * previous_defaults 
        - 0.04 * employment_years
    )
    prob_default = 1 / (1 + np.exp(-def_logit))
    defaulted = (np.random.rand(n_credit) < prob_default).astype(int)
    
    df_credit = pd.DataFrame({
        "applicant_id": credit_ids,
        "income": income,
        "loan_amount": loan_amount,
        "credit_score": credit_score,
        "debt_to_income": debt_to_income,
        "previous_defaults": previous_defaults,
        "employment_years": employment_years,
        "home_ownership": home_ownership,
        "defaulted": defaulted
    })
    
    df_credit.to_sql("credit_risk", conn, if_exists="replace", index=False)
    
    conn.commit()
    conn.close()
    print(f"Sample databases successfully created at: {db_path}")
    return db_path

if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    create_sample_databases(current_dir)
