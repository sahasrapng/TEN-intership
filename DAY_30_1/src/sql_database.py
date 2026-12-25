
import pandas as pd


def generate_data(config):
    records = int(config.get("records", 85000))

    if records <= 0:
        raise ValueError("records must be positive")

    locations = [
        "Hyderabad", "Bangalore", "Chennai",
        "Mumbai", "Delhi", "Pune"
    ]

    titles = [
        "Data Analyst", "Data Scientist",
        "Python Developer", "Software Engineer",
        "Business Analyst"
    ]

    industries = [
        "Technology", "Finance", "Healthcare",
        "Education", "Retail"
    ]

    data = []

    for job_id in range(1, records + 1):
        data.append({
            "job_id": job_id,
            "company_id": ((job_id - 1) % 1000) + 1,
            "job_title": titles[job_id % len(titles)],
            "location": locations[job_id % len(locations)],
            "industry": industries[job_id % len(industries)],
            "salary": 30000 + (job_id % 15) * 5000,
            "experience": job_id % 10,
            "status": "Active" if job_id % 5 else "Closed"
        })

    df = pd.DataFrame(data)

    # Introduce missing values for cleaning tests.
    df.loc[df.index % 100 == 0, "salary"] = None
    df.loc[df.index % 150 == 0, "location"] = None

    return df
