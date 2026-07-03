import pandas as pd
import numpy as np
import os

def get_age_band(age):
    if pd.isna(age):
        return "Unknown"
    if age < 18:
        return "<18"
    elif age <= 25:
        return "18-25"
    elif age <= 35:
        return "26-35"
    elif age <= 45:
        return "36-45"
    else:
        return "45+"

def load_clean_data(data_dir=None):
    if data_dir is None:
        # Default to relative path
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        data_dir = os.path.join(base_dir, "data")
        
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    root_users_path = os.path.join(base_dir, "EduPro Online Platform.xlsx - Users.csv.xls")
    
    if os.path.exists(root_users_path):
        users_path = root_users_path
    else:
        users_path = os.path.join(data_dir, "users.csv")
        
    courses_path = os.path.join(data_dir, "courses.csv")
    transactions_path = os.path.join(data_dir, "transactions.csv")
    
    # Check that paths exist
    if not os.path.exists(users_path):
        raise FileNotFoundError(f"Users file not found at: {users_path}")
    if not os.path.exists(courses_path):
        raise FileNotFoundError(f"Courses file not found at: {courses_path}")
    if not os.path.exists(transactions_path):
        raise FileNotFoundError(f"Transactions file not found at: {transactions_path}")
        
    # Read files
    users_df = pd.read_csv(users_path)
    courses_df = pd.read_csv(courses_path)
    transactions_df = pd.read_csv(transactions_path)
    
    # 1. Clean Users
    # Age cleaning
    users_df['Age'] = pd.to_numeric(users_df['Age'], errors='coerce')
    users_df['AgeBand'] = users_df['Age'].apply(get_age_band)
    
    # Gender cleaning - standardize representation
    users_df['Gender'] = users_df['Gender'].fillna('Unknown').str.strip().str.capitalize()
    
    # 2. Clean Courses
    courses_df['CourseLevel'] = courses_df['CourseLevel'].str.strip().str.capitalize()
    courses_df['CourseCategory'] = courses_df['CourseCategory'].str.strip()
    courses_df['CourseType'] = courses_df['CourseType'].str.strip()
    
    # 3. Clean Transactions
    transactions_df['TransactionDate'] = pd.to_datetime(transactions_df['TransactionDate'], errors='coerce')
    
    # 4. Integrate data
    # Join Transactions with Users
    merged_df = pd.merge(transactions_df, users_df, on="UserID", how="inner")
    
    # Join with Courses
    merged_df = pd.merge(merged_df, courses_df, on="CourseID", how="inner")
    
    # Additional time-based fields
    merged_df['YearMonth'] = merged_df['TransactionDate'].dt.to_period('M')
    merged_df['MonthName'] = merged_df['TransactionDate'].dt.strftime('%B')
    merged_df['DayOfWeek'] = merged_df['TransactionDate'].dt.strftime('%A')
    
    return merged_df, users_df, courses_df, transactions_df

if __name__ == "__main__":
    # Test data loading
    try:
        merged, users, courses, trans = load_clean_data()
        print("Data loaded successfully!")
        print(f"Merged Shape: {merged.shape}")
        print(f"Users Shape: {users.shape}")
        print(f"Courses Shape: {courses.shape}")
        print(f"Transactions Shape: {trans.shape}")
        print("\nMerged columns:")
        print(merged.columns.tolist())
    except Exception as e:
        print("Error loading data:", e)
