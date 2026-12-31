# QuerySense AI

**AI-powered banking complaint classification and management system**

QuerySense AI is an end-to-end machine learning project that classifies banking customer complaints and helps support teams search, review, track, and resolve them. It combines a trained NLP pipeline with a Flask REST API, a MySQL database, and an interactive Streamlit dashboard.

> **Project status:** Working local prototype. The classification and cleanup jobs are available as command-line tasks; automatic scheduling, authentication, and public deployment are not yet configured.

## Features

- **Complaint classification:** Categorizes unclassified banking queries using a TF-IDF + Logistic Regression pipeline.
- **77 categories:** Uses the Banking77 label set for detailed issue classification.
- **Tracking codes:** Generates a code using the predicted category ID, date, and unique database record ID (for example, `14-20261222-000125`).
- **Complaint inbox:** Search by partial complaint code, category, customer information, or message; filter by category and status.
- **Complaint details:** View message, tracking code, customer details (when available), category, timestamps, and status.
- **Resolution workflow:** Mark complaints as resolved and record the resolution timestamp.
- **Retention cleanup:** A separate job can delete complaints that have been resolved for at least 10 days.
- **Dashboard statistics:** View total, pending, and resolved complaint counts.

## Tech stack

| Area | Technology |
| --- | --- |
| Language | Python |
| NLP | scikit-learn TF-IDF |
| Classification | Logistic Regression |
| Model serialization | joblib |
| REST API | Flask |
| Database | MySQL with `mysql-connector-python` |
| Dashboard | Streamlit |
| HTTP client | Requests |
| Configuration | Environment variables / `python-dotenv` |

## How it works

1. Complaint records are added to the MySQL `complaints` table by an external complaint-registration process or imported from a CSV dataset.
2. `data_update()` retrieves records whose `category` is SQL `NULL`.
3. The saved NLP pipeline predicts a category ID and name.
4. The service generates a tracking code and updates the complaint record.
5. Flask exposes complaint retrieval, statistics, and resolution endpoints.
6. Streamlit uses the Flask API to display the inbox and update complaint status.
7. A separate cleanup command can remove resolved complaints after the retention period.

**Architecture:** `External complaint source → MySQL ↔ Flask service layer ↔ Streamlit dashboard`

Classification and cleanup jobs access MySQL through the service layer independently of the dashboard.

## Dataset and model selection

The NLP experiments used the **Banking77** dataset, which contains banking support queries organized into 77 categories. Word2Vec embeddings (CBOW and Skip-Gram) with an artificial neural network were explored, and the TF-IDF + Logistic Regression approach performed better in the project's experiments. The selected pipeline is saved with `joblib` for inference.

CBOW + ANN:
    accuracy                           0.72      2001
   macro avg       0.72      0.71      0.70      2001
weighted avg       0.73      0.72      0.72      2001

Skip-gram + ANN:
    accuracy                           0.80      2001
   macro avg       0.81      0.79      0.79      2001
weighted avg       0.81      0.80      0.80      2001

TF-IDF + Logistic regression:
    accuracy                           0.87      2001
   macro avg       0.88      0.86      0.87      2001
weighted avg       0.88      0.87      0.87      2001

## Project layout

```text
QuerySense_AI/
├── app.py                  # Streamlit dashboard
├── api.py                  # Flask API entry point
├── src/
│   ├── __init__.py
│   ├── database.py         # MySQL connection
│   ├── classifier.py       # Loads model and predicts categories
│   ├── text_preprocessing.py
│   ├── complaint_service.py
│   ├── cleanup.py          # Deletes expired resolved complaints
│   ├── jobs.py             # Manual entry points for background jobs
│   └── exception.py
├── models/
│   └── tfidf_model.joblib
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

Adjust the layout above if your actual repository uses different filenames.

## Local setup

### 1. Clone the repository

```bash
git clone https://github.com/developrishu-cell/QuerySense_AI.git
cd QuerySense_AI
```

### 2. Create a virtual environment and install dependencies

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Then install the project dependencies:

```bash
pip install -r requirements.txt
```

Ensure the requirements include Flask, Streamlit, Requests, scikit-learn, joblib, mysql-connector-python, and python-dotenv, along with any packages required by your saved preprocessing pipeline.

### 3. Configure MySQL

Create a MySQL database named `querysense_ai` and a `complaints` table matching the fields used by `complaint_service.py`:

- `id` (unique numeric primary key)
- `complaint_code` (unique tracking code)
- `name`, `email`, `contact` (nullable customer information)
- `message` (complaint text)
- `category` (nullable predicted category)
- `status` (`Pending` or `Resolved`)
- `created_at`, `resolved_at` (timestamps)

The table must exist before starting the application. For demonstration, import sample complaints with `name`, `email`, and `contact` set to `NULL` if that information is unavailable. Do not publish real customer data.

### 4. Configure environment variables

Create a local `.env` file from `.env.example` and fill in your own credentials:

```dotenv
DB_HOST=localhost
DB_PORT=3306
DB_USER=your_database_user
DB_PASSWORD=your_password
DB_NAME=querysense_ai
```

Never commit `.env` or real credentials. The application expects `src/database.py` to load these environment variables.

### 5. Start the Flask API

From the repository root:

```bash
python -m api
```

The local API is expected at `http://127.0.0.1:5000`.

### 6. Start the Streamlit dashboard

In a second terminal:

```bash
streamlit run app.py
```

The dashboard uses the local Flask API. Open the URL displayed by Streamlit.

## REST API

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/complaints` | List complaints |
| `GET` | `/complaints/<complaint_code>` | Retrieve a complaint by tracking code |
| `PATCH` | `/complaints/<complaint_code>/resolve` | Mark a pending complaint as resolved |
| `GET` | `/statistics` | Get pending, resolved, and total counts |

**Example:**

```bash
curl http://127.0.0.1:5000/statistics
```

Expected response structure (values depend on the database):

```json
{"pending": 10, "resolved": 3, "total": 13}
```

## Background jobs

The project includes callable jobs for processing new complaints and removing expired resolved complaints.

```bash
python -m src.jobs classify
python -m src.jobs cleanup
```

These commands run **once** when invoked. They are **not automatically scheduled** in the current project. A scheduler could run classification hourly and cleanup daily when the system is deployed. Test the cleanup command against disposable records first, because it deletes database rows.

## Screenshots

Add screenshots of your running dashboard here:

![Dashboard](image.png)
![Complaint Inbox and Complaint Details](image-1.png)
![Complaint Search](image-2.png)
![Resolved Complaints](image-3.png)

Suggested folder: `screenshots/` (use fictional or anonymized data).

## Limitations and planned improvements

- No employee authentication or role-based authorization yet. **Do not expose the API or real customer information publicly in this state.**
- The local Flask URL and local MySQL configuration must be replaced with hosted services for a public deployment.
- Classification and cleanup are currently manual jobs; scheduled execution has not been configured.
- Complaint listing currently loads a large set of records. Server-side filtering and pagination are planned.
- Concurrent classification workers would require additional coordination to prevent duplicate processing.
- Automated tests, structured logging, and deployment configuration are future improvements.

## Acknowledgements

- Banking77 dataset for banking intent classification experiments.
- Flask, Streamlit, MySQL, and scikit-learn open-source ecosystems.

---

**QuerySense AI** is a learning and portfolio project focused on NLP, REST APIs, relational databases, and full-stack ML application development.

