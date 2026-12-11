
# URBIX
### Urban Mobility & Infrastructure Intelligence

URBIX is a data-driven analytics platform designed to
investigate urban transportation patterns and electric
vehicle charging infrastructure utilization.

## Project Objectives

- Analyze urban mobility patterns.
- Investigate congestion pricing trends.
- Evaluate EV charging infrastructure utilization.
- Identify geographical and temporal patterns.
- Develop data-driven infrastructure insights.

## Technology Stack

- Python
- SQL / PostgreSQL
- Pandas and NumPy
- Power BI
- Machine Learning
- Git and GitHub

## Project Status

Currently in development.

## Neon PostgreSQL

The project uses Neon PostgreSQL for persistent data. `src.utils.database.connect_database()`
loads `DATABASE_URL` from the project-root `.env` (then `.env.local` if needed), resolves
the hostname before connecting, enforces SSL, and uses a 15-second connection timeout.
Both environment files are ignored by Git.

Install the Python dependencies and run the staged connection diagnostic with the
project's `.venv-1` interpreter:

```powershell
.venv-1\Scripts\python.exe -m pip install -r requirements.txt
.venv-1\Scripts\python.exe -m unittest discover -s tests -p test_neon_connection.py -v
```

For a direct smoke check after DNS is working:

```powershell
.venv-1\Scripts\python.exe -m src.utils.database
```

`npm run build` performs Python source syntax compilation for this repository.

## Author

Your Name
