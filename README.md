<div align="center">

# HIRLY

### From resume to hired.

**Your all-in-one AI career companion.**

Build · Match · Apply · Grow

![Status](https://img.shields.io/badge/Status-In_Development-84cc16?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-120_Passed-22c55e?style=for-the-badge)
![Market](https://img.shields.io/badge/Market-India-84cc16?style=for-the-badge)

</div>

---

## About Hirly

Hirly is an emerging AI-powered career intelligence platform designed to simplify the journey from résumé creation to job discovery and application.

Our mission is to help students, fresh graduates and early-career professionals make better career decisions using real-world job market intelligence, personalised recommendations and artificial intelligence.

Hirly is being developed with an India-first approach.

## The Problem

- Job opportunities are scattered across multiple platforms.
- Candidates struggle to identify relevant opportunities.
- Résumés often fail to communicate relevant skills.
- Students lack visibility into industry skill requirements.
- Job searching and application tracking are time-consuming.

Hirly aims to bring these experiences together into one intelligent platform.

## Platform Modules

| Module | Purpose | Status |
|---|---|---|
| Hirly Insights | Job market and skill demand analytics | Implemented |
| Hirly Jobs | Multi-provider job discovery | Implemented — backend |
| Hirly Skills | Skill extraction and gap analysis | Partially implemented |
| Hirly Resume | AI-powered résumé analysis and building | Planned |
| Hirly Match | Personalised job recommendations | Planned |
| Hirly Apply | Application management and assistance | Planned |
| Hirly Prep | Personalised interview preparation | Planned |
| Hirly Copilot | AI career assistant | Planned |

## Current Engineering Metrics

| Metric | Result |
|---|---:|
| International research dataset | 1,702 jobs |
| International research companies | 5 |
| Indian market company sources | 7 |
| Indian market listings collected | 212 |
| Listings with Indian location evidence | 171 |
| API providers | 3 |
| Standardized job features | 23 |
| Configured technical skills | 80 |
| Detected unique skills | 70 |
| Job-skill matches in research dataset | 3,466 |
| Automated tests passed | 120 |

*Metrics represent development snapshots and are not live platform statistics.*

## System Architecture

```mermaid
flowchart TD
    A[Greenhouse API] --> D[Multi-Provider Connectors]
    B[Lever API] --> D
    C[Ashby API] --> D

    D --> E[Unified Job Normalization]
    E --> F[Location Intelligence]
    F --> G[Data Validation and Deduplication]
    G --> H[Local Dataset Storage]

    H --> I[Feature Engineering]
    I --> J[NLP Skill Extraction]
    J --> K[Job Market Analytics]

    H -.-> L[PostgreSQL Database]
    L -.-> M[Resume Intelligence]
    M -.-> N[Semantic Job Matching]
    N -.-> O[AI Career Copilot]

    classDef completed fill:#16351e,stroke:#84cc16,color:#ffffff
    classDef planned fill:#202020,stroke:#777777,color:#ffffff,stroke-dasharray:5 5

    class A,B,C,D,E,F,G,H,I,J,K completed
    class L,M,N,O planned
```

Solid connections represent implemented components. Dashed connections represent planned integrations. Existing analytics currently operate on the research dataset.

## Indian Job Market Integration

Hirly integrates public job posting interfaces from three recruitment technology providers.

| Company | Provider | Collected Jobs | Indian Jobs |
|---|---|---:|---:|
| Groww | Greenhouse | 8 | 8 |
| InMobi | Greenhouse | 55 | 34 |
| CRED | Lever | 15 | 15 |
| Meesho | Lever | 63 | 63 |
| Sarvam AI | Ashby | 47 | 46 |
| Composio | Ashby | 18 | 0 |
| Atlan | Ashby | 6 | 5 |
| **Total** | **3 Providers** | **212** | **171** |

The ingestion system includes:

- Configuration-driven source management.
- Provider-specific API adapters.
- Unified job schema.
- UTC timestamp normalization.
- HTML description cleaning.
- Indian city and location classification.
- Multiple-location handling.
- Duplicate source ID detection.
- Source failure handling.
- Persistent local storage.

## Skill Intelligence

Hirly uses rule-based NLP and contextual pattern matching to extract technical skills from job descriptions.

Supported skill categories include:

- Programming
- Databases
- Data Analytics
- Machine Learning
- Generative AI
- Cloud Computing
- Data Engineering
- DevOps and MLOps
- Web Development
- Statistics

The extraction pipeline includes alias recognition, ambiguous keyword handling, regular expression matching and repeated boilerplate removal.

### Research Dataset — Top Skills

| Skill | Job Mentions |
|---|---:|
| Python | 281 |
| SQL | 260 |
| Generative AI | 222 |
| LLM | 215 |
| Forecasting | 211 |
| Machine Learning | 138 |
| AI Agents | 133 |
| JavaScript | 133 |
| CI/CD | 122 |
| Tableau | 108 |

These figures describe the research dataset, not the entire Indian job market.

## Technology Stack

### Currently Implemented

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=flat-square&logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=flat-square&logo=numpy&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-F37626?style=flat-square&logo=jupyter&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white)
![Git](https://img.shields.io/badge/Git-F05032?style=flat-square&logo=git&logoColor=white)

- REST APIs
- BeautifulSoup
- Regular Expressions
- Matplotlib
- Seaborn
- JSON and CSV
- GitHub

### Planned Production Stack

- PostgreSQL and pgvector
- FastAPI
- SQLAlchemy
- Sentence Transformers
- Large Language Models
- Retrieval-Augmented Generation
- LangGraph
- React
- Docker
- CI/CD

## Repository Structure

```text
hirly/
│
├── config/
│   ├── companies.json
│   ├── job_sources.json
│   └── skills.json
│
├── data/
│   ├── raw/
│   └── processed/
│
├── src/
│   ├── ingestion/
│   │   ├── connectors/
│   │   │   ├── job_connectors.py
│   │   │   ├── job_normalizer.py
│   │   │   └── location_intelligence.py
│   │   └── fetch_india_market.py
│   │
│   ├── processing/
│   │   ├── clean_jobs.py
│   │   ├── clean_descriptions.py
│   │   ├── extract_experience.py
│   │   ├── feature_engineering.py
│   │   ├── remove_boilerplate.py
│   │   └── extract_skills.py
│   │
│   └── analytics/
│       ├── explore_jobs.py
│       └── skill_demand.py
│
├── notebooks/
├── reports/
├── tests/
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Getting Started

### Clone the repository

```bash
git clone https://github.com/harsh0416-P/hirly.git
cd hirly
```

### Create a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Verify the environment

```bash
python main.py
```

### Run the Indian market ingestion pipeline

```bash
python src/ingestion/fetch_india_market.py
```

Live ingestion requires internet connectivity and appropriate permission to access and use the source data.

### Run automated tests

```bash
python -m pytest tests/ -q
```

Latest development result:

```text
120 passed in 2.59s
```

Some existing data-dependent tests may require locally generated datasets.

## Development Roadmap

### Phase 01 — Data Foundation

- [x] Environment setup
- [x] Job data collection
- [x] Data cleaning and validation
- [x] Multi-company integration
- [x] Exploratory data analysis
- [x] Feature engineering
- [x] NLP skill extraction
- [x] Indian job market integration

### Phase 02 — Production Infrastructure

- [ ] PostgreSQL database architecture
- [ ] Job lifecycle management
- [ ] Automated data refresh
- [ ] Historical market intelligence
- [ ] Backend REST API
- [ ] Production monitoring

### Phase 03 — Artificial Intelligence

- [ ] Résumé parsing
- [ ] Semantic embeddings
- [ ] Personalised job matching
- [ ] Skill gap analysis
- [ ] Career roadmap generation
- [ ] AI career copilot

### Phase 04 — Product Launch

- [ ] User authentication
- [ ] Interactive web application
- [ ] Résumé builder
- [ ] Application tracker
- [ ] Interview preparation
- [ ] Privacy and security controls
- [ ] Student beta testing
- [ ] Public MVP launch

## Data Privacy and Responsible AI

Hirly is being designed around responsible data usage.

- Third-party job descriptions are not intended for public redistribution without appropriate permissions.
- Newly collected Indian market datasets are excluded from Git version control.
- Unknown information is not intentionally replaced with fabricated values.
- Future résumé processing will require appropriate privacy, consent and deletion controls.
- AI-generated recommendations will be designed to assist candidates rather than guarantee employment.

Commercial data reuse permissions are currently under evaluation.

## Founder and Developer

**Harsh Sanchaniya**

MSc Data Science — REVA University

Building at the intersection of Data Science, Artificial Intelligence and real-world career technology.

[GitHub](https://github.com/harsh0416-P)

---

<div align="center">

### Your career. Your potential. Your next move.

**HIRLY — From resume to hired.**

Built with Python, Data Science and a vision for intelligent career discovery.

</div>
