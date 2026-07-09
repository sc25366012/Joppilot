# JobPilot

JobPilot is an AI-powered IT Career Support Dashboard for international students seeking IT jobs in Japan.

The system analyzes real job postings collected from HelloWork and helps users evaluate their skills, identify skill gaps, and discover suitable career opportunities.

---

## Features

### Career Match
- Match jobs based on user skills
- JLPT level analysis
- Experience filtering
- Job category filtering
- Match score calculation

### Skill Gap Analysis
- Compare user skills with job requirements
- Show missing skills
- Calculate skill readiness

### AI Career Recommendation
- Recommend suitable career paths
- Provide personalized learning suggestions

### Market Dashboard
- Total job statistics
- Top requested skills
- Job category distribution
- Experience distribution

---

## Dataset

- Source: HelloWork Japan
- Total IT job postings: **1,000**

---

## Technologies

- Python
- Streamlit
- Pandas
- Plotly
- Playwright

---

## Installation

Install the required packages

```bash
pip install -r requirements.txt
```

Install Playwright browser

```bash
playwright install
```

Run the application

```bash
streamlit run app.py
```

---

## Project Structure

```
JobPilot/
│
├── app.py
├── hellowork4.py
├── job_category.py
├── skill_keywords.py
├── requirements.txt
├── README.md
│
└── data/
    └── jobs6.xlsx
```

---

## Future Improvements

- Resume Analysis
- Interview Preparation
- Salary Analysis
- More AI-powered Career Recommendations

---

## Author

France
Tokyo Technical College
Data Science + AI