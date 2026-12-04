# Design Notes – Library Management Analytics
## 1. Project Purpose
The purpose of this project is to analyse library borrowing history and present useful insights through an interactive dashboard.
## 2. Dataset Design
The project uses simulated borrowing records.
Each record contains:
- Transaction ID
- Book ID and book name
- Book category
- Member ID
- Issue date
- Due date
- Return date
- Borrowing status
## 3. Technology Choices
- Python: Main programming language.
- Pandas: Data cleaning and analysis.
- Streamlit: Dashboard development.
- Plotly: Interactive visualizations.
- Pytest: Automated testing.
- GitHub Actions: Continuous integration.
## 4. Dashboard Design
The dashboard contains:
- Summary metrics
- Monthly borrowing trends
- Popular book analysis
- Category-wise borrowing distribution
- Date and category filters
- Borrowing history table
## 5. Validation and Error Handling
- Check whether the dataset exists.
- Validate required columns.
- Check date formats.
- Detect duplicate transaction IDs.
- Validate borrowing status.
- Display errors instead of crashing the dashboard.
## 6. Limitations
- The dataset contains simulated records.
- The dashboard is an analytical demonstration, not a complete library management system.
- Borrowing patterns are based on the available sample records.
## 7. Future Improvements
- Connect a real library database.
- Add member-wise borrowing analysis.
- Include downloadable reports.
- Add more detailed overdue analysis.
