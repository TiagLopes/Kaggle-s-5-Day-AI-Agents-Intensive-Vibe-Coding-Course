# 🎵 MuseFlow — Multi-Agent Music Composition & Discovery Platform

MuseFlow is a state-of-the-art intelligent assistant for music composition, lyric writing, scale transposition, and playlist curation, supporting **Guitar, Keyboard, and Bass**. 

Built with the **Google Agent Development Kit (ADK 2.0)** and powered by **Gemini 3.1 Flash Lite** to ensure high availability and robust quota management.

---

## 🛠️ Detailed Setup Instructions

Follow these steps to run and test the MuseFlow platform locally on your machine.

### Prerequisites
*   Python 3.11 or higher installed.
*   A Google Gemini API key.

### 1. Project Directory & Environment
Clone or navigate to the project directory:
```bash
cd museflow
```

Configure your environment variables by creating a `.env` file in the root directory:
```env
# Google Gemini API Credentials
GEMINI_API_KEY="your-gemini-api-key-here"

# Model override (defaults to gemini-3.1-flash-lite)
MUSEFLOW_MODEL="gemini-3.1-flash-lite"
MUSEFLOW_PORT="8090"
MUSEFLOW_HOST="127.0.0.1"
```

### 2. Install Dependencies
Create a virtual environment (optional but recommended) and install dependencies:
```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment (Windows)
.venv\Scripts\activate

# Install package in editable mode
pip install -e .
```

### 3. Initialize & Seed Database
Initialize the SQLite schema and seed the catalog with 30 classic songs (15 Brazilian, 15 International) and 10 common chord progressions:
```bash
# Run database initialization and seeding script
python -c "from data.database import init_db, seed_db; init_db(); seed_db()"
```
This will create the SQLite database file in `data/museflow.db`.

### 4. Run the Application
You can interact with MuseFlow via the interactive CLI console or through the premium Web Interface.

#### Option A: Web Interface (Recommended)
Launch the FastAPI and WebSocket streaming server:
```bash
python app.py
```
Open your browser and navigate to **[http://localhost:8090](http://localhost:8090)** to access the dashboard.

#### Option B: Interactive CLI Console
Run the command-line chat application to talk to the orchestrator:
```bash
python demo/run_cli.py
```

### 5. Running Automated Tests
Run unit tests validating database seeding, transpositions, vibe classification, and safety scrubbing:
```bash
pytest tests/ -v
```

---

## 🛡️ Architecture & Security Features

*   **Hierarchical Routing:** The central `Orchestrator` delegates commands dynamically to the `Songwriter Agent` (for music writing) or the `Discovery Agent` (for search/playlist compilation).
*   **Active Callbacks:** Intercepts prompt injection attacks and redacts personal PII (e.g., CPFs, emails) in real-time before queries reach the external LLM models.
*   **Structured Auditing:** Every transaction, generation, and blocked query is logged as structured JSON and recorded to an audit SQLite table.
