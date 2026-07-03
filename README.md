# 🎓 EduPro E-Learning Platform — Learner Intelligence Dashboard & Analytics

![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)

A state-of-the-art **Learner Intelligence and Educational Analytics Suite** designed to explore user demographics, course enrollment behavior, and platform engagement on the **EduPro E-Learning Platform**.

Built with a stunning **dark-mode glassmorphism UI**, customized Plotly charts, interactive filtering, and real-time data export capabilities.

---

## 🚀 Quick Start & Installation

### 1. Prerequisites
Ensure you have **Python 3.8+** installed on your system.

### 2. Install Dependencies
Open your terminal in the project root directory and run:

```powershell
pip install -r requirements.txt
```

### 3. Run Automated Data Validation
To verify referential integrity and data completeness before launching the application:

```powershell
python src/validate_data.py
```

### 4. Launch the Streamlit Dashboard
Start the local web application:

```powershell
streamlit run app.py
```
Once launched, the dashboard will be automatically available in your web browser at:  
👉 **http://localhost:8501** *(or **http://127.0.0.1:8501**)*

---

## 🗂️ Project Architecture & Directory Structure

```text
Project of Nirjana/
├── app.py                      # Main Streamlit web application & UI components
├── requirements.txt            # Project Python dependency declarations
├── README.md                   # Comprehensive project documentation
├── EduPro Online Platform...   # Root fallback spreadsheet asset
├── data/                       # Cleaned CSV Datasets
│   ├── users.csv               # 3,000 Registered Learner Demographic records
│   ├── courses.csv             # 37 Course Catalog offerings across 5 categories
│   └── transactions.csv        # 8,649 Longitudinal Course Enrollment transactions
├── src/                        # Core Data Engineering & Validation Modules
│   ├── data_loader.py          # Data ingestion, age standardization, and relational merging
│   └── validate_data.py        # Automated assertions for referential integrity & schemas
└── reports/                    # Policy & Research Intelligence Documents
    ├── executive_summary.md    # High-level policy recommendations & stakeholder summary
    └── research_paper.md       # In-depth descriptive statistical EDA & behavioral findings
```

---

## 📊 Dashboard Features & Interactive Modules

The application features **5 core navigation tabs**, dynamically reactive to the sidebar filters panel, with dedicated dataset exports available directly from the sidebar:

* **🔄 One-Click Filter Reset & Live Coverage Badge**: Instantly restore default filtering parameters and view real-time data coverage percentages above the main KPI grid.
* **📥 Sidebar Data Sources & Export**: Dedicated one-click CSV download buttons located at the bottom of the sidebar for instant access to:
  - *Integrated Master Table*
  - *Cleaned Learner Demographic Records*
  - *Course Catalog Offerings*
  - *Enrollment Transactions Log*

1. **👥 Learner Demographics**
   - Interactive breakdown of age cohorts (`<18`, `18-25`, `26-35`, `36-45`, `45+`) and gender parity.
   - Cross-tabular analysis separating active learners ($\ge 1$ enrollment) from inactive accounts.
2. **📊 Course Enrollment Analysis**
   - Popularity rankings across course categories (*Technology*, *Business*, *Creative Arts*, *Health & Fitness*, *Personal Development*).
   - Delivery format evaluation (*Video Lectures*, *Reading Material*, *Interactive Coding*, *Live Webinars*) and skill difficulty distribution.
3. **🔥 Demographics × Course Preference**
   - High-density normalized heatmaps revealing category preferences across age cohorts.
   - Detailed breakdown of core demographic learner segments and gender-specific difficulty preference.
4. **🧠 Behavioral Insights & Segmentation**
   - Longitudinal accumulation tracking and course volume per learner distribution.
   - **Pareto Concentration Analysis (80/20 Rule)** demonstrating how the top 20% of active power-users drive over 43.5% of total course enrollments.
   - **Engagement Tier Clustering**: Categorizes active learners into *⚡ Casual Learners* (1 course), *📈 Regular Learners* (2-4 courses), and *👑 Power Champions* (5+ courses).
   - **Gamified CRM Leaderboard**: Identifies top 25 power users for loyalty rewards, ambassador programs, and targeted beta testing, complete with one-click CSV export.

---

## 🧪 Data Engineering & Quality Assurances

The pipeline enforces rigorous data cleaning and integrity rules via `src/data_loader.py` and `src/validate_data.py`:
- **Referential Integrity**: Guarantees zero orphan foreign keys (`UserID` and `CourseID` exist across all relational joins).
- **Standardized Mapping**: Automates age bracket mapping and gender string normalization.
- **Unique Primary Keys**: Verifies 100% uniqueness of `TransactionID` across 8,649 records.

---

## 📑 Research & Policy Reports

For executive decision-makers, comprehensive markdown reports are provided in the `reports/` folder:
- [Executive Summary](file:///c:/Users/skmah/Downloads/Project%20of%20Nirjana/reports/executive_summary.md): Actionable public sector recommendations, tuition subsidies, and vocational integration strategies.
- [Research Paper](file:///c:/Users/skmah/Downloads/Project%20of%20Nirjana/reports/research_paper.md): Detailed methodology, explanatory data analysis, Pareto distributions, and curriculum optimization strategies.
