# AI-Powered Role-Based Candidate Screening System

A technical screening platform designed to assess candidate skills by generating grounded, role-specific technical questions using Retrieval-Augmented Generation (RAG) against a structured knowledge base, with full traceability and detailed evaluation scorecards.

---

## 🏗️ System Architecture

```
                       +-------------------+
                       |  React Frontend   |
                       |   (Vite + CSS)    |
                       +---------+---------+
                                 |  (REST API calls)
                                 v
                       +---------+---------+
                       |  FastAPI Backend  |
                       +----+-+-------+-+--+
           +----------------+ |       | +---------------+
           |                  |       |                 |
           v                  v       v                 v
   +---------------+   +------+   +---+---+   +---------+---------+
   |   PostgreSQL  |   | RAG  |   | Claude|   | Vector Database   |
   | (SQLAlchemy & |   | Serv |   |  SDK  |   | (ChromaDB Local)  |
   |   Alembic)    |   +------+   +-------+   +-------------------+
   +---------------+
```

The system employs a multi-tiered architecture:
1. **Frontend Stage Flow**: An interactive React layout guiding candidates through four clean states: **Upload** ➔ **Role Select & Preview** ➔ **Interview Q&A Interface** ➔ **Structured Summary Evaluation**.
2. **FastAPI Business Logic Layer**: Fully async routing built using repositories for data persistence and independent service layers for resume parsing, vector retrieval, and LLM querying.
3. **RAG Pipeline**: PDF text is chunked and embedded locally using `sentence-transformers` and indexed into role-specific ChromaDB collections. During an interview, the query builder constructs context retrieval queries.
4. **Relational Persistence**: PostgreSQL stores candidate profiles, session states, and traces which grounding chunks formulated each question.

---

## ⚡ Quick Start Guide

### 1. Prerequisites
- **Python**: v3.10+
- **Node.js**: v18+
- **PostgreSQL**: Standard server instance running locally on port `5432`

---

### 2. Database Configuration
1. Open PostgreSQL (via pgAdmin or psql shell) and create a database named `candidate_screening`:
   ```sql
   CREATE DATABASE candidate_screening;
   ```
2. Verify that your PostgreSQL server accepts connections.

---

### 3. Backend Setup
1. Open a terminal and navigate to `/backend`.
2. Create and activate a Python virtual environment:
   ```bash
   # Windows PowerShell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
3. Install required packages:
   ```bash
   pip install -r requirements.txt
   ```
4. Copy the `.env.example` file to `.env`:
   ```bash
   copy .env.example .env
   ```
5. Open `.env` and verify the values. Update your PostgreSQL password in the `DATABASE_URL` string:
   ```env
   DATABASE_URL=postgresql://postgres:[YOUR_PASSWORD]@localhost:5432/candidate_screening
   # Optional: Add your Anthropic API Key to test live Claude responses.
   # Leave blank to run fully locally using the high-quality mock generator fallback!
   ANTHROPIC_API_KEY=
   ```
6. Run database migrations to construct tables:
   ```bash
   alembic upgrade head
   ```

---

### 4. Seeding the Knowledge Base (ChromaDB)
To populate the vector database with role textbooks (AI/ML, Backend, and Data Science) and index them, run the seeding script:
```bash
python seed_kb.py
```
*This script uses `reportlab` to compile reference PDFs, splits them into overlapping chunks, downloads the `all-MiniLM-L6-v2` embedding model, and writes them into local Chroma collections.*

---

### 5. Frontend Setup
1. Open another terminal in the `/frontend` directory.
2. Install node dependencies:
   ```bash
   npm install
   ```

---

### 6. Running the Applications
Start both services in their respective terminals:
- **Backend (FastAPI)**:
  ```bash
  # Inside /backend with venv active
  uvicorn app.main:app --reload
  ```
  *The API will be available at `http://127.0.0.1:8000`. Open `http://127.0.0.1:8000/docs` to view Swagger docs.*

- **Frontend (Vite React)**:
  ```bash
  # Inside /frontend
  npm run dev
  ```
  *Open your browser and navigate to `http://localhost:5173` to test the UI.*

---

## 🛠️ Running the End-to-End Dry Run
We have provided a sample candidate resume builder in the root folder.
1. Run the script in the workspace root:
   ```bash
   python generate_resume.py
   ```
   *This creates a `sample_resume.pdf` in your workspace.*
2. Open the frontend UI at `http://localhost:5173`.
3. Upload `sample_resume.pdf` on **Stage 1**.
4. Observe the parsed skills and choose the **AI/ML Engineer** or **Backend Engineer** track on **Stage 2**.
5. Submit detailed answers to the 5 technical questions on **Stage 3**.
6. Check your final evaluation scorecard, review topic coverage tags, expand Q&A transcript items to see the grounding chunks, and click **Export Scorecard JSON** on **Stage 4**.

---

## 💡 Key Design Decisions

### 1. Chunking Strategy Choice
- **Decision**: Page-by-page paragraph splitting (recursive splitting) with a size of 600 characters and 60 characters overlap.
- **Rationale**: Keeps context boundaries tight. An overlap of 60 characters ensures that sentences spanning across chunk splits are not lost. Using page numbers and source filenames in the chunk metadata ensures 100% traceability when rendering citations.

### 2. Local Embedding & Vector Store (ChromaDB)
- **Decision**: ChromaDB (file-persisted locally) paired with the `all-MiniLM-L6-v2` sentence-transformer.
- **Rationale**: Local, lightweight, fast, and free. It avoids external network requests and API key requirements. The `all-MiniLM-L6-v2` model is compact (80MB) and embeds texts with high semantic resolution on CPU, making it perfect for dev environments.

### 3. LLM Prompting & Adaptability
- **Decision**: Claude System Prompts enforcing JSON structure responses and dynamic difficulty tracking.
- **Rationale**: Claude models (`claude-3-5-sonnet`) support high-quality system instructions. We pass candidate profile parameters (skills/tech from resume) and the conversation history. If the candidate answers well, the prompt tells Claude to "increase the depth"; if they struggle, it tells Claude to ask "clarifying or foundational questions," creating an adaptive interview experience.

### 4. Trade-offs Made Under Time Constraints
- **Sync/Async DB Operations**: FastAPI runs async endpoints, but we utilized standard sync SQLAlchemy sessions with `psycopg2-binary`. Sync ORM operations are highly stable and reliable on Windows, and FastAPI handles them inside a separate thread pool automatically, preventing blocking.
- **Mock Fallback**: The mock generator is built with a pre-configured, high-quality question bank filtered by the candidate's parsed skills. This ensures the app is fully testable and responsive offline, matching standard production fallbacks.
