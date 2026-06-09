# RAG-Powered Project Intelligence Assistant 💜

A state-of-the-art Retrieval-Augmented Generation (RAG) platform designed to index, search, and visually map enterprise projects. Built using **FastAPI** on the backend, **Vanilla HTML/CSS/JS** on the frontend, and backed by a local **ChromaDB** vector database.

---

## 🎨 Design System: Lavender & White Light Theme

The frontend is styled using a modern **Lavender & White Light Mode** with a premium glassmorphic feel:
- **Canvas Backdrop**: Crisp off-white (`#FAF9FD`) featuring a subtle lavender check grid format.
- **Side Panel**: Styled in a rich lavender glass panel (`rgba(229, 224, 250, 0.85)`) for navigation.
- **Glassmorphic Cards**: Highly-translucent containers with soft borders matching the lavender accent.
- **Micro-Animations**: Elevating the user experience with hover scaling, floating input animations, and smooth CSS-driven hierarchical transitions.

---

## 🚀 Key Features

### 1. Interactive Mind Map (Navigational Intelligence)
- Visualizes 100 enterprise projects categorized into three portfolios: **ML/AI Portfolio**, **NLP / GenAI Portfolio**, and **Data Engineering Portfolio**.
- Collapsible/expandable hierarchical tree node structure:
  - **Problem Node**
  - **Solution Node**
  - **Tech Stack Node**
  - **Logistics Node** (Domain, Team Size, Duration)
  - **Outcome Node** (ROI, savings, metrics)

### 2. Intelligent RAG Chatbot
- **Intent Parsing**: Extracted using regex-based NLP filters (Domain, Team Size, Duration, and Technologies).
- **Hierarchical Prompt Formatting**: Responses from the AI are formatted in an identical hierarchical list pattern to align with the visual Mind Map.
- **Token Analytics**: Displays token usage count and active LLM provider directly in chat bubbles.

### 3. Resilient Multi-Tier LLM Pipeline
- **Tier 1 (Primary)**: Google Gemini API (`gemini-2.5-flash`).
- **Tier 2 (Secondary Fallback)**: Groq API (`llama-3.3-70b-versatile`).
- **Tier 3 (Tertiary Local Fallback)**: Local structured fallback using ChromaDB metadata keys to ensure high availability.

### 4. Technical Report Document Compiler
- Includes a standalone Python script `generate_docs.py` to compile an exhaustive Word Report (`Project_Intelligence_Assistant_Documentation.docx`) detailing architectural design decisions, technology selection rationales, and UML diagrams.

---

## 🛠️ Architecture & Tech Stack

```mermaid
graph TD
    A[Frontend: Vanilla CSS/JS] -->|Queries & Filters| B[FastAPI Backend]
    B -->|Regex Intent Parser| C[Intent Constraints & Keywords]
    C -->|Semantic Search + Metadata Filters| D[(ChromaDB Vector Store)]
    D -->|Top Matched Project Segments| E[Multi-Tier LLM Engine]
    E -->|1. Gemini 2.5 Flash| F[Hierarchical Markdown Response]
    E -->|2. Llama 3.3 Groq Fallback| F
    E -->|3. Local Metadata Fallback| F
    F -->|Render| A
```

- **Backend**: FastAPI (Python)
- **Vector DB**: ChromaDB
- **Embeddings Model**: local `all-MiniLM-L6-v2` via `sentence-transformers`
- **Frontend**: Vanilla JavaScript, Custom CSS, and HTML5 (served statically)
- **Document Ingestion**: `python-docx` & `python-pptx`

---

## 📦 Local Installation & Setup

### 1. Prerequisites
Ensure you have **Python 3.8+** installed.

### 2. Clone the Repository
```bash
git clone https://github.com/Harshg193/RAG-Powered-Project-Intelligence-Assistant-.git
cd RAG-Powered-Project-Intelligence-Assistant-
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a file named `.env` in the root directory and add your API keys:
```env
GEMINI_API_KEY="your-gemini-api-key"
GROQ_API_KEY="your-groq-api-key" # Optional fallback
```

### 5. Start the Application
To run the server locally:
```bash
python -m backend.main
```
On startup, the system will check if ChromaDB is populated. If empty, it will parse the DOCX files in the `Separated Documents` directory and automatically ingest them.

### 6. Access the Application
Open your web browser and navigate to:
```
http://127.0.0.1:9010
```

---

## 📄 Generating Technical Documentation Report
You can generate a comprehensive Word Document (`.docx`) detailing the system architecture and diagrams by running:
```bash
python generate_docs.py
```
This saves the compiled report in the root directory as `Project_Intelligence_Assistant_Documentation.docx`.
