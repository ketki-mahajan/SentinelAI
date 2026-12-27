# 🚀 SentinelAI – Intelligent Incident Detection and Resolution Platform

<p align="center">
  <strong>An AI-powered incident management platform for intelligent log monitoring, anomaly detection, incident analysis, and resolution recommendations.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11-blue?logo=python" />
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi" />
  <img src="https://img.shields.io/badge/React-Frontend-61DAFB?logo=react" />
  <img src="https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql" />
  <img src="https://img.shields.io/badge/Scikit--learn-Machine%20Learning-F7931E?logo=scikitlearn" />
</p>

<p align="center">
  <a href="https://github.com/ketki-mahajan/SentinelAI/actions/workflows/main.yml">
    <img src="https://github.com/ketki-mahajan/SentinelAI/actions/workflows/main.yml/badge.svg" alt="SentinelAI CI" />
  </a>
</p>

---

## 🔗 Project Links

- **GitHub Repository:** [SentinelAI](https://github.com/ketki-mahajan/SentinelAI)
- **GitHub Profile:** [Ketki Mahajan](https://github.com/ketki-mahajan)
- **LinkedIn Profile:** [Ketki Mahajan](https://www.linkedin.com/in/ketki-mahajan-3484973b9/)
- **Application Screenshots:** [View All Screenshots](https://github.com/ketki-mahajan/SentinelAI/tree/main/screenshots)

### Run Locally

- **Frontend:** `http://localhost:5173`
- **Backend API:** `http://127.0.0.1:8000`
- **Swagger API Documentation:** `http://127.0.0.1:8000/docs`

*Note: SentinelAI currently runs locally and is not publicly deployed.*

---

## 📌 Overview

SentinelAI is an intelligent incident detection and resolution platform that combines machine learning, AI-assisted analysis, and full-stack development to simplify system monitoring and incident investigation.

The platform provides a centralized dashboard where users can monitor system logs, detect unusual patterns, manage incidents, investigate potential root causes, track incident history, and receive resolution recommendations.

The goal is to make incident management more efficient through automated analysis, structured incident prioritization, and actionable insights.

## ✨ Key Features

- **Anomaly Detection:** Identify unusual patterns in system logs using the Isolation Forest machine learning algorithm.
- **Incident Classification:** Categorize incidents based on their characteristics and associated information.
- **Priority Assessment:** Assign incident priorities and severity scores to support efficient incident handling.
- **Root Cause Analysis:** Generate AI-assisted insights into potential causes of incidents.
- **Incident Correlation:** Identify relationships between related incidents.
- **AI Recommendations:** Provide suggested resolution strategies for detected incidents.
- **Incident Management:** Create, view, update, and manage incidents with status tracking.
- **Incident History:** Maintain a history of incident updates and status changes.
- **Log Monitoring:** Process and analyze system logs through the application dashboard.
- **Analytics Dashboard:** Visualize incident statistics, severity distribution, and trends.

## 🖥️ Application Screenshots

### 1. Dashboard Overview

![SentinelAI Dashboard](screenshots/dashboard-overview.png)

### 2. Incident Management

![Incident Management](screenshots/incident-management.png)

### 3. Log Monitoring

![Log Monitoring](screenshots/log-monitoring.png)

### 4. Analytics & Insights

![Analytics Dashboard](screenshots/analytics-insights.png)

## 🛠️ Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, Vite, JavaScript |
| UI & Visualization | CSS, Recharts, Lucide React |
| Backend | Python, FastAPI |
| Database | PostgreSQL, SQLAlchemy |
| Machine Learning | Scikit-learn, Isolation Forest |
| Data Processing | Pandas, NumPy |
| API Communication | REST API, Axios |
| Testing | Pytest |

## 🏗️ System Architecture

```text
                  React Frontend
                        |
                        | REST API
                        v
                  FastAPI Backend
                        |
          +-------------+-------------+
          |             |             |
          v             v             v
      Incident         Log        AI Analysis
     Management     Processing      Engine
                                     |
                        +------------+------------+
                        |            |            |
                        v            v            v
                    Anomaly    Classification  Priority
                   Detection                    Scoring
                        |            |            |
                        +------------+------------+
                                     |
                        +------------+------------+
                        |            |            |
                        v            v            v
                   Root Cause   Correlation  Recommendations
                    Analysis
                        |
                        v
                PostgreSQL Database
```

## 📁 Project Structure

```text
SentinelAI/
│
├── ai_engine/
│   ├── agents/
│   ├── anomaly_detection/
│   └── ...
│
├── backend/
│   └── app/
│       ├── main.py
│       ├── routers/
│       ├── models/
│       ├── schemas/
│       └── ...
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   └── services/
│   └── package.json
│
├── screenshots/
│   ├── dashboard-overview.png
│   ├── incident-management.png
│   ├── log-monitoring.png
│   └── analytics-insights.png
│
├── tests/
├── .env.example
├── .gitignore
├── pytest.ini
└── requirements.txt
```

## 🚀 Getting Started

Follow these instructions to run SentinelAI on your local machine.

### Prerequisites

Make sure you have the following installed:

- Python 3.11
- Node.js and npm
- PostgreSQL
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/ketki-mahajan/SentinelAI.git
cd SentinelAI
```

### 2. Set Up the Backend

Create a Python virtual environment:

**Windows PowerShell:**

```powershell
python -m venv venv
```

Activate the environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a local environment file:

```powershell
Copy-Item .env.example .env
```

Update the `.env` file with your local PostgreSQL database credentials and required configuration values.

**Important:** Never commit your `.env` file or expose database credentials in a public repository.

### 4. Start the Backend

From the project root, run:

```powershell
python -m uvicorn backend.app.main:app --reload
```

Backend URL:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### 5. Set Up the Frontend

Open a second terminal:

```powershell
cd frontend
npm install
```

Start the frontend development server:

```powershell
npm.cmd run dev
```

Frontend URL:

`http://localhost:5173`

## 🔌 API Capabilities

The backend provides REST API endpoints for:

- Application health checks and database connectivity.
- System log creation and retrieval.
- Machine learning-based anomaly detection.
- Log processing and analysis.
- Incident creation, retrieval, and updates.
- Incident classification and prioritization.
- Incident analysis and correlation.
- AI-assisted resolution recommendations.
- Incident history and status tracking.
- Analytics and incident summary.

Explore the interactive API documentation:

`http://127.0.0.1:8000/docs`

## 🧪 Testing

The backend test suite uses Pytest.

Run the tests from the project root:

```powershell
pytest
```

The project previously achieved **126 passing backend tests**. Run the current test suite to verify the latest result.

## 🔮 Future Enhancements

- Real-time log streaming and automated alerting.
- Advanced incident prediction using machine learning.
- Integration with external monitoring platforms.
- Enhanced AI-powered root cause investigation.
- Automated incident response workflows.
- Production deployment and cloud infrastructure.
- Expanded retrieval-augmented generation (RAG) capabilities.

## 👩‍💻 Author

**Ketki Mahajan**

Computer Engineering Graduate | AI & Software Development

- **GitHub:** [ketki-mahajan](https://github.com/ketki-mahajan)
- **LinkedIn:** [Ketki Mahajan](https://www.linkedin.com/in/ketki-mahajan-3484973b9/)

---

<p align="center">
  <strong>SentinelAI</strong><br/>
  Intelligent Monitoring • Incident Detection • AI-Assisted Resolution
</p>
