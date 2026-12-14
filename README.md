# Let's Travel India AI

> **Discover India. Experience More. Travel Smarter.**

An AI-powered India Travel Intelligence Platform designed to help
travellers discover destinations, understand local travel options, and
build informed travel plans across India.

**Repository:**
[Anish7718/Lets-Travel-India-AI](https://github.com/Anish7718/Lets-Travel-India-AI)\
**Current development stage:** Foundation setup completed; application
development is next.

------------------------------------------------------------------------

## Table of Contents

-   [Project Overview](#project-overview)
-   [Vision and Objectives](#vision-and-objectives)
-   [Planned Features](#planned-features)
-   [AI and Multi-LLM Strategy](#ai-and-multi-llm-strategy)
-   [Advanced RAG Strategy](#advanced-rag-strategy)
-   [Proposed Technology Stack](#proposed-technology-stack)
-   [High-Level Architecture](#high-level-architecture)
-   [Project Structure](#project-structure)
-   [Development Environment](#development-environment)
-   [Setup and Run](#setup-and-run)
-   [Configuration and Secrets](#configuration-and-secrets)
-   [Data, Sources and Reliability](#data-sources-and-reliability)
-   [Security and Privacy](#security-and-privacy)
-   [Testing and Evaluation](#testing-and-evaluation)
-   [Development Roadmap](#development-roadmap)
-   [Git Workflow](#git-workflow)
-   [Current Project Status](#current-project-status)
-   [Contributing](#contributing)
-   [License](#license)

------------------------------------------------------------------------

## Project Overview

**Let's Travel India AI** is planned as a location-aware travel
intelligence platform focused on India's diverse travel ecosystem. It
aims to help users explore destinations at multiple geographic
levels---from states and districts to towns, local areas and nearby
points of interest.

The platform is intended to combine structured travel information,
location services, retrieval-augmented generation (RAG), and multiple
large language model (LLM) providers. Its purpose is not simply to
generate travel suggestions, but to help users make better-informed
decisions using traceable information and clearly communicated data
limitations.

> **Project status note:** This repository currently contains the
> initial development setup and documentation. The application features
> and architecture described below are planned capabilities, not claims
> that they are already implemented.

## Vision and Objectives

-   Make travel discovery across India easier and more context-aware.
-   Support searches based on a user's starting location, destination,
    interests and travel preferences.
-   Organize information by state, district, town, locality and nearby
    places.
-   Bring destinations, accommodation, food, activities and transport
    information into one experience.
-   Use RAG to ground answers in relevant documents and trusted
    information sources.
-   Allow configurable use of cloud and local LLMs.
-   Provide source references where available and distinguish verified
    facts from generated suggestions.
-   Build a modular, maintainable and testable application that can
    evolve over time.

## Planned Features

### 1. Location-aware travel discovery

Users should be able to explore places by geographic area and category,
including:

-   Temples, religious and spiritual destinations
-   Tourist attractions and sightseeing locations
-   Historical places, forts, monuments and heritage sites
-   Mountains, valleys, lakes, waterfalls and nature destinations
-   Wildlife areas, national parks and sanctuaries
-   Camping, trekking and adventure activities
-   Beaches, hill stations and scenic routes
-   Local markets, food destinations and lesser-known attractions

The discovery experience is intended to support state, district, town,
locality and nearby-place searches, subject to the coverage and accuracy
of available data.

### 2. Travel planning and itineraries

Planned planning capabilities include:

-   Starting point and destination selection
-   Interest-based destination recommendations
-   Day-wise itinerary generation
-   Suggested visit order and approximate travel distances
-   Trip duration and practical travel considerations
-   Family, solo, group and other trip-context preferences
-   Editable plans that users can refine

Generated itineraries will need to communicate assumptions and should
not present estimates as confirmed bookings or live schedules.

### 3. Transport intelligence

The platform aims to help users understand possible travel options, such
as:

-   Train, bus, taxi, flight and local transport options where relevant
-   Route and connectivity information
-   Approximate distances and journey-time estimates
-   Links to official booking or operator sources when available

Live schedules, fares, seat availability and booking status must come
from suitable live data providers or official sources. An LLM response
alone will not be treated as proof of current availability.

### 4. Accommodation and local experiences

Planned discovery categories include:

-   Hotels, resorts, homestays and guest houses
-   Restaurants, cafes and regional food
-   Local markets and shopping areas
-   Camping and activity providers
-   Local attractions and experiences

Availability, prices, opening hours and contact details may change.
Where live verification is unavailable, the interface should clearly
disclose that limitation and direct users to an appropriate source.

### 5. Maps and nearby places

The planned map experience may include:

-   Interactive maps
-   Nearby points of interest
-   Distance-based discovery
-   Destination markers and route context
-   Geographic filters

Map and geocoding services will be selected based on coverage,
licensing, usage limits and reliability.

### 6. Multi-LLM experience

Users are intended to be able to select an available model/provider. A
comparison mode may send the same prompt to multiple selected models,
compare their responses and produce a consolidated result.

The comparison process will consider relevance, completeness,
consistency, source support and response quality. It should not assume
that majority agreement makes a claim correct. Model availability and
execution mode will depend on configured providers and available
hardware.

------------------------------------------------------------------------

## AI and Multi-LLM Strategy

The application is planned to support a provider abstraction so that
model integrations can be changed without rewriting core travel logic.

### Intended provider options

  -----------------------------------------------------------------------
  Provider / Runtime      Intended role           Status
  ----------------------- ----------------------- -----------------------
  Groq API                Cloud-hosted inference  Planned
                          through an API          

  Ollama                  Local model inference   Installed locally;
                                                  application integration
                                                  pending

  Azure AI / compatible   Configurable hosted     Planned
  endpoints               model endpoints         

  Other compatible        Future extensibility    Future consideration
  providers               through adapters        
  -----------------------------------------------------------------------

### Local models currently available on the development machine

These models were found in the existing Ollama model store:

-   `llama3.2:latest`
-   `qwen2.5:3b-instruct`
-   `gemma3:4b`
-   `codellama:7b`

Their presence on the development machine does **not** mean they are
already integrated into the application.

### Planned model-selection design

-   Provider and model selection through configuration and, later, the
    user interface.
-   Provider-specific adapters behind a common interface.
-   Configurable timeouts, retries and error handling.
-   Sequential execution option for resource-constrained machines.
-   Optional parallel execution when resources and provider limits
    allow.
-   Response comparison and synthesis with traceability to each model
    output.
-   Clear handling of unavailable providers, rate limits and failed
    requests.

The development laptop has 8 GB RAM and an NVIDIA GTX 1650 with 4 GB
VRAM. Local inference may therefore require smaller quantized models and
sequential execution. CPU inference is an acceptable fallback; GPU
acceleration is an optimization, not a prerequisite for development.

------------------------------------------------------------------------

## Advanced RAG Strategy

RAG (Retrieval-Augmented Generation) is planned as a core capability for
answering questions using relevant source material rather than relying
only on a model's internal knowledge.

### Intended ingestion and retrieval pipeline

1.  **Document ingestion** --- accept supported documents such as PDFs
    and extract their content.
2.  **Text processing** --- clean extracted text while preserving useful
    structure and metadata.
3.  **Chunking** --- use configurable chunking strategies suited to the
    document type and content.
4.  **Metadata enrichment** --- retain source, page, section and other
    useful metadata where available.
5.  **Embedding generation** --- generate semantic embeddings using a
    suitable Sentence Transformers model.
6.  **Dense retrieval** --- retrieve semantically relevant chunks using
    FAISS.
7.  **Sparse retrieval** --- use BM25 for keyword-oriented retrieval.
8.  **Hybrid retrieval** --- combine dense and sparse results using a
    tested fusion strategy.
9.  **Reranking** --- optionally rerank candidate passages with a
    cross-encoder.
10. **Context construction** --- select and organize evidence within the
    model's context budget.
11. **Grounded generation** --- instruct the LLM to answer from
    retrieved evidence and acknowledge missing information.
12. **Citation and traceability** --- expose source references, such as
    document names and page numbers, where available.
13. **Evaluation** --- measure retrieval quality and answer faithfulness
    with repeatable test sets.

### Techniques to evaluate

The architecture may support the following techniques when they improve
measured performance:

-   Parent-child retrieval
-   Multi-query retrieval and query expansion
-   Metadata filtering
-   Contextual retrieval or context enrichment
-   Result fusion and deduplication
-   Cross-encoder reranking
-   Configurable chunk sizes and overlap
-   Query rewriting and intent-aware retrieval

These techniques should be introduced and evaluated incrementally. More
components do not automatically mean better retrieval.

### RAG evaluation

Planned evaluation measures include:

-   Precision@K
-   Recall@K
-   Mean Reciprocal Rank (MRR)
-   Retrieval relevance
-   Answer faithfulness / groundedness
-   Citation correctness
-   Answer relevance and completeness
-   Latency and resource consumption

The RAG pipeline should be modular so that retrieval strategies can be
compared rather than assumed to be effective.

------------------------------------------------------------------------

## Proposed Technology Stack

The stack below is the current architectural direction. Exact package
versions and integrations will be selected and tested during
implementation.

  -----------------------------------------------------------------------
  Layer                   Proposed technology     Purpose
  ----------------------- ----------------------- -----------------------
  Frontend                React                   User interface

  Styling                 Tailwind CSS            Responsive UI styling

  Backend                 Python, FastAPI         API and application
                                                  services

  Database                PostgreSQL              Persistent structured
                                                  data

  Vector search           FAISS                   Dense vector retrieval

  Sparse retrieval        BM25                    Keyword-based retrieval

  Embeddings              Sentence Transformers   Text embeddings

  Reranking               Cross-Encoder           Candidate reranking

  LLM orchestration       Provider adapters;      Model and RAG workflows
                          LangChain where useful  

  Local inference         Ollama                  Local LLM execution

  Cloud inference         Groq API, Azure AI /    Hosted inference
                          compatible endpoints    

  Maps                    Leaflet with a suitable Map visualization
                          map/geocoding provider  

  Version control         Git and GitHub          Source control

  Testing                 Pytest and frontend     Quality assurance
                          test tooling            

  Deployment              To be selected          Hosting and operations
  -----------------------------------------------------------------------

Technology choices may be adjusted when implementation tests reveal a
better-supported or more suitable option.

------------------------------------------------------------------------

## High-Level Architecture

The intended logical flow is:

``` text
                         USER
                          |
                          v
                 REACT + TAILWIND UI
                          |
                          v
                    FASTAPI BACKEND
                          |
          +---------------+----------------+
          |               |                |
          v               v                v
   Travel Services    RAG Services     User / Auth
          |               |                |
          v               v                v
   Location & Data   Document Pipeline  PostgreSQL
   Integrations      Embeddings
                     FAISS + BM25
                     Hybrid Retrieval
                     Reranking
                          |
                          v
                   LLM PROVIDER LAYER
                          |
             +------------+------------+
             |            |            |
             v            v            v
           GROQ         OLLAMA       AZURE AI
             |            |            |
             +------------+------------+
                          |
                          v
               GROUNDED RESPONSE
               + SOURCE REFERENCES
                          |
                          v
                    REACT UI
```

This is a proposed logical architecture. Actual service boundaries, data
flows and deployment topology will be documented and refined as
implementation progresses.

## Project Structure

The initial workspace directories have been created. The structure will
evolve as modules are implemented.

``` text
Lets-Travel-India-AI/
│
├── backend/                 # FastAPI application and backend services
├── frontend/                # React + Tailwind application
├── data/                    # Local datasets and data workspace
├── documents/               # Local source documents (not committed by default)
├── models/                  # Local model artifacts (not committed by default)
├── tests/                   # Automated tests
├── scripts/                 # Setup, maintenance and utility scripts
├── documentation/           # Architecture and project documentation
├── cache/                   # Local cache (ignored by Git)
├── logs/                    # Local logs (ignored by Git)
│
├── .venv/                   # Python virtual environment (ignored by Git)
├── .vscode/                 # Workspace editor settings
├── .gitignore               # Git ignore rules
├── .npmrc                   # Local npm configuration (ignored by Git)
├── explanation.docx         # Project explanation document
└── README.md                # Project overview and documentation
```

### Important repository note

The current `.gitignore` intentionally excludes local environments,
secrets, caches, logs, local npm configuration, and selected local
data/model files. Only files intentionally added to Git should be
published. Review ignore rules before adding datasets or documents.

------------------------------------------------------------------------

## Development Environment

The initial development environment has been configured and verified on
Windows.

  Component                Verified setup
  ------------------------ ---------------------------------------------
  Operating system         Windows
  Project workspace        `E:\GitProjects\Lets-Travel-India-AI`
  Python                   3.12.3
  Python environment       Project-local `.venv`
  Node.js                  v26.15.0
  npm                      11.21.3
  Git                      2.56.1.windows.2
  Git Credential Manager   3.1.0
  VS Code                  Installed and configured for this workspace
  Ollama CLI               0.40.19
  Ollama model store       Existing models on D: drive
  GitHub branch            `main`

Project-related dependencies, caches and working files are being kept on
the E: drive where practical. Existing software installations and the
Ollama model store remain in their current locations.

### Current machine constraints

The development machine has 8 GB RAM and an NVIDIA GTX 1650 with 4 GB
VRAM. Model execution performance will be measured during development.
Smaller quantized models and sequential inference may be more practical
than running several local models simultaneously.

------------------------------------------------------------------------

## Setup and Run

> **Current status:** The environment is ready, but the FastAPI and
> React applications have not yet been implemented. The commands below
> describe the planned development setup; they are not a claim that the
> application can already be launched.

### 1. Clone the repository

``` powershell
git clone https://github.com/Anish7718/Lets-Travel-India-AI.git
cd Lets-Travel-India-AI
```

### 2. Create and activate a Python virtual environment

For a new local setup, use a compatible Python 3.12 installation:

``` powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install backend dependencies

A dependency manifest will be added when the backend dependency set is
finalized. Once `backend/requirements.txt` exists:

``` powershell
python -m pip install -r backend/requirements.txt
```

### 4. Install frontend dependencies

Once the React application and its `package.json` are created:

``` powershell
cd frontend
npm install
```

### 5. Configure environment variables

Create a local `.env` file from the future `.env.example` template.
Never commit real API keys or credentials.

### 6. Start development services

Backend and frontend start commands will be documented here after their
application entry points and scripts are implemented.

------------------------------------------------------------------------

## Configuration and Secrets

Provider credentials and environment-specific settings will be managed
through environment variables or a secure secrets manager.

A future `.env.example` may contain placeholders such as:

``` dotenv
APP_ENV=development
APP_HOST=127.0.0.1
APP_PORT=8000

DATABASE_URL=

GROQ_API_KEY=

OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=llama3.2:latest

AZURE_AI_ENDPOINT=
AZURE_AI_API_KEY=
AZURE_AI_MODEL=
```

These are illustrative configuration names. The final names and required
values will be determined by the implemented settings module.

**Security rules:**

-   Never commit `.env` files, API keys, passwords, tokens or private
    certificates.
-   Keep `.env.example` limited to placeholder values.
-   Do not put secrets in frontend source code or browser-delivered
    configuration.
-   Rotate any credential that is accidentally exposed.
-   Use least-privilege credentials and validate external input.

------------------------------------------------------------------------

## Data, Sources and Reliability

Travel information can become outdated. The application should
distinguish between:

1.  **Verified information** --- retrieved from a trusted source with a
    timestamp or reference.
2.  **Document-grounded information** --- supported by retrieved source
    documents.
3.  **Estimated information** --- calculated or inferred, with
    assumptions disclosed.
4.  **Generated suggestions** --- model-generated recommendations that
    still require user verification.

For time-sensitive information such as transport schedules, prices,
opening hours, booking availability and weather, use appropriate live
data providers or official sources where possible.

The application should:

-   Preserve source attribution and retrieval metadata.
-   Display update timestamps when available.
-   Avoid inventing schedules, prices, bookings or availability.
-   State when information could not be verified.
-   Handle missing, conflicting or stale data transparently.
-   Respect the terms, licensing and usage limits of data providers.

------------------------------------------------------------------------

## Security and Privacy

Security will be considered throughout development.

Planned controls include:

-   Secure authentication and authorization where user accounts are
    introduced.
-   Server-side handling of provider credentials.
-   Input validation and safe file-upload handling.
-   File-type and file-size restrictions for document ingestion.
-   Protection against unsafe document content and prompt injection.
-   Access controls for private documents and user data.
-   Safe logging that avoids secrets and unnecessary personal
    information.
-   Dependency updates and vulnerability checks.
-   Clear retention and deletion policies for uploaded documents and
    user data.

------------------------------------------------------------------------

## Testing and Evaluation

Testing will be introduced alongside each feature rather than postponed
until the end.

  -----------------------------------------------------------------------
  Area                                Planned checks
  ----------------------------------- -----------------------------------
  Backend APIs                        Request validation, response
                                      schemas, error handling

  Database                            Models, constraints, migrations and
                                      query behaviour

  Frontend                            Component behaviour, forms and
                                      responsive layouts

  RAG retrieval                       Precision@K, Recall@K, MRR and
                                      relevance

  Generated answers                   Faithfulness, citations and
                                      completeness

  Multi-LLM                           Provider failures, consistency,
                                      latency and comparison quality

  Travel data                         Source validity, freshness and
                                      geographic correctness

  Security                            Authentication, file uploads,
                                      secrets and access controls

  Performance                         API latency, memory usage and model
                                      execution time
  -----------------------------------------------------------------------

Evaluation datasets and acceptance criteria will be documented as the
relevant modules are built.

------------------------------------------------------------------------

## Development Roadmap

The following roadmap covers the intended work from the current
foundation through deployment. Items are planned unless explicitly
marked complete in the status section.

### Phase 1 --- Environment and version control

-   [x] Create project workspace on E: drive.
-   [x] Configure Python 3.12.3 virtual environment.
-   [x] Configure VS Code workspace and Python interpreter.
-   [x] Install and verify Node.js and npm.
-   [x] Verify existing Ollama installation and local models.
-   [x] Initialize Git repository and configure `.gitignore`.
-   [x] Create initial commit.
-   [x] Create public GitHub repository.
-   [x] Configure GitHub authentication and push the `main` branch.
-   [ ] Add and maintain complete project documentation.

### Phase 2 --- Architecture and backend foundation

-   [ ] Finalize application architecture and module boundaries.
-   [ ] Define backend configuration and dependency management.
-   [ ] Build the FastAPI application entry point.
-   [ ] Add health-check and version endpoints.
-   [ ] Define API schemas, error handling and logging.
-   [ ] Add database connectivity and migrations.
-   [ ] Add authentication and authorization if required.

### Phase 3 --- Frontend foundation

-   [ ] Initialize React application.
-   [ ] Configure Tailwind CSS.
-   [ ] Build responsive application layout and navigation.
-   [ ] Create search and destination discovery interfaces.
-   [ ] Connect frontend to backend APIs.
-   [ ] Add loading, empty, error and success states.

### Phase 4 --- Database and travel data model

-   [ ] Design PostgreSQL schema.
-   [ ] Model geographic hierarchy and points of interest.
-   [ ] Model categories, destinations and source metadata.
-   [ ] Add accommodation, food and activity data structures.
-   [ ] Add ingestion and update workflows.
-   [ ] Validate geographic relationships and data quality.

### Phase 5 --- Advanced RAG engine

-   [ ] Implement PDF/document ingestion.
-   [ ] Extract and clean document text.
-   [ ] Implement configurable chunking and metadata.
-   [ ] Generate Sentence Transformers embeddings.
-   [ ] Build FAISS dense retrieval.
-   [ ] Implement BM25 sparse retrieval.
-   [ ] Combine results using hybrid retrieval.
-   [ ] Add configurable reranking with a cross-encoder.
-   [ ] Evaluate parent-child and multi-query retrieval.
-   [ ] Build grounded answer generation and source citations.
-   [ ] Create retrieval and answer evaluation datasets.
-   [ ] Measure quality, latency and resource use.

### Phase 6 --- Multi-LLM integration

-   [ ] Design a common provider interface.
-   [ ] Integrate Groq API.
-   [ ] Integrate Ollama local inference.
-   [ ] Add configurable Azure AI / compatible endpoints.
-   [ ] Add model and provider selection.
-   [ ] Add timeout, retry and failure handling.
-   [ ] Implement model comparison mode.
-   [ ] Evaluate response quality and synthesis.
-   [ ] Optimize execution for limited local hardware.

### Phase 7 --- India Travel Intelligence

-   [ ] Implement geographic and category-based discovery.
-   [ ] Add destination search and filtering.
-   [ ] Add nearby-place discovery.
-   [ ] Integrate suitable maps and geocoding services.
-   [ ] Add itinerary generation and editing.
-   [ ] Add transport information and source links.
-   [ ] Add accommodation, food and activity discovery.
-   [ ] Add freshness indicators and source verification.
-   [ ] Validate coverage across selected Indian regions.

### Phase 8 --- Quality, security and performance

-   [ ] Add automated backend and frontend tests.
-   [ ] Evaluate RAG retrieval and answer quality.
-   [ ] Test provider failure and fallback behaviour.
-   [ ] Validate security and privacy controls.
-   [ ] Optimize API and database performance.
-   [ ] Measure local model resource consumption.
-   [ ] Add monitoring and operational logging.

### Phase 9 --- Deployment and release

-   [ ] Select deployment architecture and hosting.
-   [ ] Configure production database and secrets.
-   [ ] Set up CI checks and deployment workflow.
-   [ ] Deploy backend and frontend.
-   [ ] Configure domain, HTTPS and monitoring.
-   [ ] Perform production smoke tests.
-   [ ] Publish release documentation.

------------------------------------------------------------------------

## Git Workflow

The project uses Git for version control and GitHub for remote hosting.

### Check repository status

``` powershell
git status
```

### Stage changes

``` powershell
git add .
```

Review staged files before committing, especially to ensure that
secrets, private documents, datasets and model weights are not included.

### Commit changes

``` powershell
git commit -m "Describe the change"
```

### Push to GitHub

``` powershell
git push
```

### Pull remote changes

``` powershell
git pull
```

The current local branch is `main`, tracking `origin/main`.

------------------------------------------------------------------------

## Current Project Status

### Completed and verified

-   Windows development workspace created at
    `E:\GitProjects\Lets-Travel-India-AI`.
-   Python 3.12.3 virtual environment created inside the project.
-   VS Code workspace settings and interpreter configured.
-   Node.js v26.15.0 and npm 11.21.3 verified.
-   Git 2.56.1.windows.2 and Git Credential Manager 3.1.0 verified.
-   Ollama CLI verified and four existing local models listed.
-   `.gitignore` created and local `.npmrc` and `.venv` excluded from
    Git.
-   Initial commit created: `e196b3e` --- `Initial project setup`.
-   Public GitHub repository created.
-   Local `main` branch pushed to GitHub and configured to track
    `origin/main`.

### Not yet implemented

-   FastAPI application and API endpoints
-   React frontend and Tailwind UI
-   PostgreSQL schema and data layer
-   Document ingestion and advanced RAG pipeline
-   Groq, Ollama and Azure model-provider adapters
-   Multi-model comparison and synthesis
-   Travel discovery, maps and itinerary services
-   Automated tests, production deployment and monitoring

**The repository is at the foundation/documentation stage.** The roadmap
above is the intended implementation plan, not a list of completed
application features.

------------------------------------------------------------------------

## Contributing

This project is currently being developed as a structured application.
Contributions, suggestions and technical feedback are welcome.

Before proposing a change:

1.  Check the existing project documentation and roadmap.
2.  Keep changes modular and testable.
3.  Do not commit secrets, private data, local environments or large
    model files.
4.  Include tests or clear verification steps where appropriate.
5.  Describe the change and its limitations in the pull request.

------------------------------------------------------------------------

## License

A license has not yet been selected. Until a license is added to this
repository, do not assume that the source code is available for
unrestricted reuse, modification or redistribution.

------------------------------------------------------------------------

## Project Information

**Project:** Let's Travel India AI\
**Tagline:** Discover India. Experience More. Travel Smarter.\
**Repository:**
[github.com/Anish7718/Lets-Travel-India-AI](https://github.com/Anish7718/Lets-Travel-India-AI)\
**Primary language:** Python (planned backend) and JavaScript/TypeScript
(planned frontend)\
**Focus areas:** AI, Machine Learning, RAG, LLMs, Travel Intelligence,
Location-aware Applications

------------------------------------------------------------------------

*Built with the vision of making travel across India more discoverable,
informed and intelligent.*
