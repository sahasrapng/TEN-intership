import numpy as np
import pandas as pd


def generate_jobs(record_count=85000, random_seed=42):
    if not isinstance(record_count, int) or record_count < 1:
        raise ValueError("Record count must be a positive integer.")

    rng = np.random.default_rng(random_seed)

    titles = [
        "Data Scientist",
        "Python Developer",
        "Data Analyst",
        "Software Engineer",
        "Machine Learning Engineer",
        "Business Analyst",
        "Frontend Developer",
        "Backend Developer",
        "Cloud Engineer",
        "AI Engineer"
    ]

    companies = [
        "TechNova", "Infosys", "Google", "Microsoft",
        "Amazon", "TCS", "Accenture", "Deloitte",
        "Wipro", "IBM"
    ]

    locations = [
        "Bangalore", "Hyderabad", "Chennai",
        "Mumbai", "Pune", "Delhi",
        "Visakhapatnam", "Remote"
    ]

    job_types = [
        "Full-time", "Part-time", "Contract", "Internship"
    ]

    experience_levels = [
        "Fresher", "Entry-level", "Mid-level", "Senior"
    ]

    skills = [
        "Python", "SQL", "Machine Learning",
        "Pandas", "NumPy", "Java",
        "React", "AWS", "Excel",
        "Deep Learning", "Power BI", "Scikit-learn"
    ]

    data = {
        "job_id": np.arange(1, record_count + 1),
        "title": rng.choice(titles, record_count),
        "company": rng.choice(companies, record_count),
        "location": rng.choice(locations, record_count),
        "job_type": rng.choice(job_types, record_count),
        "experience_level": rng.choice(
            experience_levels, record_count
        ),
        "salary_min": rng.integers(
            15000, 150000, record_count
        ),
        "salary_max": rng.integers(
            160000, 500001, record_count
        ),
        "posted_days_ago": rng.integers(
            0, 91, record_count
        ),
        "remote": rng.choice(
            [True, False], record_count
        ),
        "skills": [
            ", ".join(
                rng.choice(
                    skills,
                    size=3,
                    replace=False
                )
            )
            for _ in range(record_count)
        ]
    }

    return pd.DataFrame(data)
