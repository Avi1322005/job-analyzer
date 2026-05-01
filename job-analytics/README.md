# 💼 Job Market Analytics

## Overview
A simple, modern, and elegant data analytics dashboard built with Python and Streamlit. This application analyzes job posting data to help users understand job market trends, identify in-demand skills, and evaluate their personal skill gaps.

## Features
- **Data Ingestion**: Safely load job data from CSV files or fetch real-time data from the public Adzuna API.
- **KPI Dashboard**: View total jobs, companies, locations, and the most demanded skill at a glance.
- **Interactive Visualizations**: Clean charts displaying top skills, locations, companies, and experience levels using Plotly Express.
- **Skill Gap Analyzer**: Input your current skills and see how you match against the market's top demanded skills, along with personalized recommendations.
- **Automated Insights**: AI-generated text insights based on current market data.
- **Dynamic Filtering**: Filter jobs by location, experience level, and keyword search.

## Tech Stack
- **Frontend / App**: Streamlit
- **Data Processing**: Python, Pandas, NumPy, Regex, Collections Counter
- **Visualizations**: Plotly Express
- **API Requests**: Requests

## Folder Structure
```text
job-analytics/
│
├── app.py                 # Main Streamlit application
├── requirements.txt       # Project dependencies
├── README.md              # Project documentation
├── data/
│   └── sample_jobs.csv    # Dummy job dataset for testing
└── utils/
    ├── data_ingestion.py  # Unified loader for CSV and API
    ├── skill_extractor.py # Regex-based skill extraction logic
    └── insights.py        # Automated text insights generator
```

## How to Run

1. **Clone the repository** or download the project files.
2. **Navigate** into the project directory:
   ```bash
   cd job-analytics
   ```
3. **Install the dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Run the Streamlit application**:
   ```bash
   streamlit run app.py
   ```

## Future Improvements
- **Advanced NLP**: Replace regex-based skill extraction with a more robust NER (Named Entity Recognition) model (e.g., using SpaCy).
- **Salary Parsing**: Add advanced numeric parsing to handle complex salary formats (e.g., "$100k - $120k") to render salary distribution charts.
- **Database Storage**: Integrate SQLite or PostgreSQL to cache API results and manage larger datasets.
- **User Accounts**: Allow users to save their profile skills and track market changes over time.
