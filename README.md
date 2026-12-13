# QRTL — Quant Research & Trading Lab

A modular quantitative research platform focused on Indian equity market data. QRTL is being developed with a provider-independent market-data architecture, persistent historical data storage, and a foundation for future quantitative research and backtesting capabilities.

> **Project status:** Early development  
> **Current focus:** Market data foundation, instrument management, and persistent storage  
> **Disclaimer:** QRTL is an educational and research software project. It is not a brokerage platform and does not execute live trades.

## Overview

QRTL (Quant Research & Trading Lab) is a Python-based project designed to provide a structured foundation for quantitative analysis of financial markets.

The initial development focuses on building reliable market-data infrastructure before adding higher-level research capabilities. The architecture separates data providers, normalization and validation, business services, repositories, and database persistence so that individual components can evolve independently.



## Product vision — planned end-state concept

The following mockup illustrates the broader product experience QRTL is intended to grow toward. It is a **conceptual product vision**, not a screenshot of currently implemented functionality. Market indicators, live feeds, strategy execution, backtesting metrics, portfolio analytics, and dashboard interactions shown here are illustrative and remain subject to future implementation and data-provider availability.

![QRTL complete product concept dashboard](docs/images/qrtl-product-concept.png)

## Architecture and data flow

### Backend architecture

![QRTL current backend architecture](docs/images/architecture.png)

### Market-data pipeline

![QRTL market-data pipeline](docs/images/market-data-pipeline.png)

### Database conceptual model

![QRTL database conceptual model](docs/images/database-schema.png)

> The database graphic is a conceptual relationship view, not a column-level ERD. Refer to the SQLAlchemy models and Alembic migrations for the exact schema.

## Current capabilities

### Milestone 001 — Market Data Foundation

**Status: Complete**

- Defined domain concepts for instruments, exchanges, candle intervals, and historical-data requests.
- Introduced a provider interface using a Python `Protocol`.
- Implemented a Yahoo Finance data provider for NSE (`.NS`) and BSE (`.BO`) ticker conventions.
- Normalized provider output into a consistent OHLCV structure with adjusted-close data.
- Applied market-data validation and timezone normalization to `Asia/Kolkata`.
- Added mock-provider and Yahoo Finance integration checks.

### Milestone 002 — Database and Persistence

**Status: Complete**

- Set up PostgreSQL 18 as the persistent database.
- Integrated SQLAlchemy 2.x for database access.
- Added Alembic for schema migrations.
- Implemented database models and repository-layer persistence for instruments and historical candles.
- Added candle storage and retrieval, including upsert-oriented persistence.
- Integrated persistent storage into the market-data service workflow.

### Milestone 003 — Instrument Registry and Market Data Management

**Status: Planned / In progress**

The next development phase focuses on the instrument registry and the management of market-data records. Implementation details will be documented as the milestone is completed.

## Technology stack

| Area | Technology |
|---|---|
| Language | Python |
| API framework | FastAPI |
| Database | PostgreSQL 18 |
| ORM | SQLAlchemy 2.x |
| Database migrations | Alembic |
| Data processing | pandas, NumPy |
| Initial market-data provider | yfinance |
| Testing approach | Python validation and integration scripts |

Versions and dependencies are maintained in `backend/requirements.txt`.

## Architecture

QRTL follows a layered, provider-independent design.

```text
                    Client / API
                         |
                      FastAPI
                         |
                  Market Data Service
                         |
             Market Data Provider Interface
                         |
                 Yahoo Finance Provider
                         |
                 External Market Data
                         |
                 Normalization
                  and Validation
                         |
                  Repository Layer
                    /         \
             Instrument      Candle
             Repository    Repository
                    \         /
                     PostgreSQL
```

The provider interface is intended to reduce coupling between the application and any single market-data source. The service layer coordinates retrieval and persistence, while repositories isolate database operations from business logic.

This diagram represents the current architectural direction; it does not imply that every future component or provider has been implemented.

## Project structure

The repository is organized around the backend application and its supporting database and development scripts.

```text
QRTL/
├── backend/
│   ├── app/
│   │   ├── core/
│   │   ├── models/
│   │   ├── repositories/
│   │   ├── services/
│   │   └── main.py
│   ├── alembic/
│   ├── scripts/
│   ├── alembic.ini
│   └── requirements.txt
├── .gitignore
└── README.md
```

The tree is a high-level overview. Refer to the repository for the current complete file structure.

## Getting started

### Prerequisites

- Windows, macOS, or Linux
- Python version compatible with the dependencies in `backend/requirements.txt`
- PostgreSQL 18 (or a compatible PostgreSQL installation)
- Git

### 1. Clone the repository

```bash
git clone https://github.com/Deepak07S25/QRTL.git
cd QRTL
```

### 2. Create and activate a virtual environment

From the repository root:

```bash
cd backend
python -m venv .venv
```

Windows Command Prompt:

```cmd
.venv\Scripts\activate
```

macOS / Linux:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a local `.env` file in the location expected by the application configuration. Set the database connection details and any provider credentials required by your local setup.

**Do not commit `.env` files, passwords, API keys, or other secrets.** The repository's `.gitignore` is configured to exclude environment files.

### 5. Prepare the database

Create a PostgreSQL database and application user, then configure the matching connection settings in your local environment.

Run database migrations from the `backend` directory:

```bash
alembic upgrade head
```

### 6. Start the API

```bash
uvicorn app.main:app --reload
```

The API should be available at:

- Root endpoint: `http://127.0.0.1:8000/`
- Health endpoint: `http://127.0.0.1:8000/health`
- Interactive API documentation (FastAPI default): `http://127.0.0.1:8000/docs`

These instructions assume the application is configured with a working local database connection.

## Validation and tests

The project currently includes Python scripts under `backend/scripts/` for validating market-data behavior and database/service integration.

Run an individual validation script from the `backend` directory, for example:

```bash
python scripts/test_market_data_service_errors.py
```

Use the script names present in `backend/scripts/` for the checks available in your checkout. A consolidated automated test suite and continuous-integration workflow can be added as the project matures.

## Development roadmap

| Area | Status |
|---|---|
| Market-data provider abstraction | Complete |
| Yahoo Finance integration | Complete |
| OHLCV normalization and validation | Complete |
| PostgreSQL persistence foundation | Complete |
| SQLAlchemy repositories | Complete |
| Alembic migrations | Complete |
| Instrument registry and management | Planned / in progress |
| Additional market-data providers | Planned |
| Quantitative indicators and analytics | Planned |
| Strategy research framework | Planned |
| Historical backtesting engine | Planned |
| Portfolio and risk analytics | Planned |

Roadmap items are intentions, not claims of existing functionality. Their status will be updated as implementation progresses.

## Engineering principles

- **Provider independence:** keep provider-specific behavior behind a common interface.
- **Separation of concerns:** keep API, service, repository, and persistence responsibilities distinct.
- **Data quality:** normalize and validate market data before it enters downstream workflows.
- **Reproducibility:** make data handling and research workflows explicit and testable.
- **Incremental development:** build and verify the foundation before introducing strategy and execution features.

## Contributing

This project is currently under active personal development. If you are exploring the code, open an issue to discuss a bug or proposed improvement before making substantial changes.

## License

No license has been added yet. Unless and until a license is included, the code is not granted an open-source license for reuse or redistribution.

## Author

**Deepak Singh**

GitHub: [@Deepak07S25](https://github.com/Deepak07S25)
