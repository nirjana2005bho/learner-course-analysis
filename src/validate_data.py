import sys
import os

# Add parent dir to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from data_loader import load_clean_data

def run_checks():
    print("=== AUTOMATED DATA INTEGRITY CHECKS ===")
    
    try:
        merged_df, users_df, courses_df, transactions_df = load_clean_data()
        
        # Check 1: Shapes and Row Counts
        print(f"Users records: {len(users_df)}")
        print(f"Courses records: {len(courses_df)}")
        print(f"Transactions records: {len(transactions_df)}")
        print(f"Merged records: {len(merged_df)}")
        
        assert len(users_df) == 3000, f"Expected 3000 users, got {len(users_df)}"
        assert len(courses_df) == 37, f"Expected 37 courses, got {len(courses_df)}"
        assert len(transactions_df) == 8649, f"Expected 8649 transactions, got {len(transactions_df)}"
        assert len(merged_df) == 8649, f"Expected 8649 merged records, got {len(merged_df)}"
        print("[OK] Check 1: Record counts match expected values.")
        
        # Check 2: Key Integration and Referential Integrity
        assert not merged_df['UserID'].isna().any(), "Found null UserID in merged data!"
        assert not merged_df['CourseID'].isna().any(), "Found null CourseID in merged data!"
        assert not merged_df['TransactionID'].isna().any(), "Found null TransactionID in merged data!"
        print("[OK] Check 2: Key fields are non-null in integrated dataset.")
        
        # Check 3: Unique transaction identifiers
        assert transactions_df['TransactionID'].is_unique, "TransactionIDs are not unique!"
        print("[OK] Check 3: TransactionIDs are unique.")
        
        # Check 4: Age Bands mapping
        age_bands = merged_df['AgeBand'].unique()
        print("Mapped Age Bands in integrated dataset:", list(age_bands))
        for band in age_bands:
            assert band in ["<18", "18-25", "26-35", "36-45", "45+", "Unknown"], f"Invalid age band detected: {band}"
        print("[OK] Check 4: All age band mappings are valid.")
        
        # Check 5: Time Extraction checks
        assert not merged_df['TransactionDate'].isna().any(), "TransactionDate contains NaNs!"
        print("[OK] Check 5: TransactionDate is valid and converted to datetime.")
        
        print("\n=== DATA INTEGRITY CHECKS COMPLETED: ALL SUCCESSFUL ===")
        return True
        
    except Exception as e:
        print("\n[FAIL] DATA INTEGRITY CHECK FAILED!")
        print("Error details:", e)
        return False

if __name__ == "__main__":
    success = run_checks()
    if not success:
        sys.exit(1)
