# SentinelAI – Intelligent Incident Detection and Resolution Platform

An AI-powered incident management platform designed to detect anomalies, analyze system logs, identify potential root causes, correlate related incidents, and recommend resolution strategies.

## 🔗 Project Links

- **GitHub Repository:** [SentinelAI](https://github.com/ketki-mahajan/SentinelAI)
- **GitHub Profile:** [Ketki Mahajan](https://github.com/ketki-mahajan)
- **LinkedIn Profile:** [Ketki Mahajan](https://www.linkedin.com/in/ketki-mahajan-3484973b9/)
- **Application Screenshots:** [View All Screenshots](https://github.com/ketki-mahajan/SentinelAI/tree/main/screenshots)
- **Frontend Application:** `http://localhost:5173` (Local)
- **Backend API:** `http://127.0.0.1:8000` (Local)
- **Swagger API Documentation:** `http://127.0.0.1:8000/docs` (Local)

## 📌 Overview

SentinelAI combines machine learning, AI-driven analysis, and a modern dashboard to help teams monitor system activity and investigate incidents more efficiently.

The platform provides a centralized interface for monitoring incidents, analyzing logs, tracking incident history, and generating AI-assisted recommendations.

## ✨ Key Features

- **Anomaly Detection:** Detect unusual patterns in system logs using Isolation Forest.
- **Incident Classification:** Automatically categorize incidents based on their characteristics.
- **Priority Assessment:** Assign incident priorities and severity scores.
- **Root Cause Analysis:** Generate AI-assisted insights into potential incident causes.
- **Incident Correlation:** Identify relationships between related incidents.
- **AI Recommendations:** Suggest possible resolution strategies.
- **RAG-Based Analysis:** Retrieve relevant contextual information to support incident analysis.
- **Incident Management:** Create, view, update, and track incident status and history.
- **Analytics Dashboard:** Visualize incident statistics and trends.
- **Log Monitoring:** Process and analyze system logs through the dashboard.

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
| AI & NLP | Sentence Transformers, RAG |
| LLM Integration | Ollama, Llama 3.2 |
| API Communication | REST API, Axios |

## 🏗️ System Architecture

```text
React Frontend
      |
      | REST API
      v
FastAPI Backend
      |
      +---- Incident Management
      |
      +---- Log Processing
      |
      +---- AI Analysis Engine
      |        |
      |        +---- Anomaly Detection
      |        +---- Incident Classification
      |        +---- Priority Scoring
      |        +---- Root Cause Analysis
      |        +---- Incident Correlation
      |        +---- Recommendations
      |        +---- RAG and AI Agent
      |
      v
PostgreSQL Database
```

## 📁 Project Structure

```text
SentinelAI/
├── ai_engine/
│   ├── agents/
│   ├── anomaly_detection/
│   └── ...
├── backend/
│   └── app/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   └── services/
│   └── package.json
├── screenshots/
│   ├── dashboard-overview.png
│   ├── incident-management.png
│   ├── log-monitoring.png
│   └── analytics-insights.png
├── tests/
├── .env.example
├── .gitignore
├── pytest.ini
└── requirements.txt
```

## 🚀 Getting Started

### Prerequisites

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

Create and activate a virtual environment.

**Windows PowerShell:**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create your local environment file:

```powershell
Copy-Item .env.example .env
```

Update the database configuration in `.env` with your local PostgreSQL credentials.

Do not commit your `.env` file or expose database credentials.

### 4. Start the Backend

From the project root:

```powershell
python -m uvicorn backend.app.main:app --reload
```

Backend URL: `http://127.0.0.1:8000`

Interactive API documentation: `http://127.0.0.1:8000/docs`

### 5. Set Up the Frontend

Open another terminal:

```powershell
cd frontend
npm install
```

Start the development server:

```powershell
npm.cmd run dev
```

Frontend URL: `http://localhost:5173`

## 🔌 API Capabilities

The backend provides REST API endpoints for:

- Health checks and database connectivity
- Log creation and retrieval
- Anomaly detection and log processing
- Incident creation, retrieval, and updates
- Incident analysis and correlation
- AI-generated recommendations
- Incident history
- Analytics summary

Explore the interactive API documentation at:

`http://127.0.0.1:8000/docs`

## 🧪 Testing

Run backend tests from the project root:

```powershell
pytest
```

## 🔮 Future Enhancements

- Real-time log streaming and alerting
- Advanced incident prediction
- Integration with external monitoring platforms
- Production deployment and cloud infrastructure
- Expanded automated incident response workflows

## 👩‍💻 Author

**Ketki Mahajan**

Computer Engineering | AI & Software Development

- **GitHub:** [ketki-mahajan](https://github.com/ketki-mahajan)
- **LinkedIn:** [Ketki Mahajan](https://www.linkedin.com/in/ketki-mahajan-3484973b9/)

---

*SentinelAI — Intelligent monitoring, incident analysis, and AI-assisted resolution.*
