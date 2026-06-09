"""
RAG Bot Project Documentation Generator
========================================
Generates a comprehensive Word (.docx) document containing:
- Project Architecture
- Pipeline Description
- Workflow Explanation
- Technology Stack
- Use Case Diagram (PlantUML text + description)
- Sequence Diagram
- Activity Diagram

Uses Gemini API for intelligent content generation.
Run: python generate_docs.py
"""

import os
import sys
from dotenv import load_dotenv

load_dotenv()

from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
import google.generativeai as genai

# ── Configuration ────────────────────────────────────────────────────────────
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
OUTPUT_FILE = "Project_Intelligence_Assistant_Documentation.docx"

# ── Gemini Setup ─────────────────────────────────────────────────────────────
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-2.5-flash')
    print("[OK] Gemini API configured.")
else:
    model = None
    print("[WARN] No GEMINI_API_KEY found.")

# ── Groq Setup (fallback) ───────────────────────────────────────────────────
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
groq_client = None
if GROQ_API_KEY:
    try:
        from groq import Groq
        groq_client = Groq(api_key=GROQ_API_KEY)
        print("[OK] Groq API configured (fallback).")
    except ImportError:
        print("[WARN] groq package not installed.")


def ask_llm(prompt: str) -> str:
    """Call Gemini first, then Groq as fallback. Returns empty string if both fail."""
    # Tier 1: Gemini
    if model:
        try:
            response = model.generate_content(prompt)
            print("  -> Gemini responded")
            return response.text
        except Exception as e:
            print(f"  -> Gemini failed: {type(e).__name__}")
    
    # Tier 2: Groq
    if groq_client:
        try:
            chat = groq_client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model="llama-3.3-70b-versatile",
            )
            print("  -> Groq responded (fallback)")
            return chat.choices[0].message.content
        except Exception as e:
            print(f"  -> Groq failed: {type(e).__name__}")
    
    print("  -> Using hardcoded content")
    return ""


# ── Document Styling Helpers ─────────────────────────────────────────────────

def set_cell_shading(cell, color_hex):
    """Set background color of a table cell."""
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
    shading = OxmlElement('w:shd')
    shading.set(qn('w:fill'), color_hex)
    shading.set(qn('w:val'), 'clear')
    cell._tc.get_or_add_tcPr().append(shading)


def add_styled_heading(doc, text, level=1):
    """Add a heading with custom styling."""
    heading = doc.add_heading(text, level=level)
    for run in heading.runs:
        run.font.color.rgb = RGBColor(0x1A, 0x23, 0x7E)  # Deep blue
    return heading


def add_styled_paragraph(doc, text, bold=False, italic=False, font_size=11):
    """Add a styled paragraph."""
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.size = Pt(font_size)
    run.bold = bold
    run.italic = italic
    return p


def add_code_block(doc, code_text):
    """Add a monospaced code block."""
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(1)
    run = p.add_run(code_text)
    run.font.name = 'Consolas'
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(0x2D, 0x2D, 0x2D)
    return p


def add_table_from_data(doc, headers, rows, col_widths=None):
    """Add a professionally styled table."""
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = 'Light Grid Accent 1'

    # Header row
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = header
        for paragraph in cell.paragraphs:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in paragraph.runs:
                run.bold = True
                run.font.size = Pt(10)

    # Data rows
    for row_idx, row_data in enumerate(rows):
        for col_idx, cell_text in enumerate(row_data):
            cell = table.rows[row_idx + 1].cells[col_idx]
            cell.text = str(cell_text)
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(10)

    doc.add_paragraph()  # spacing
    return table


def add_diagram_text(doc, title, plantuml_code, description):
    """Add a UML diagram section with PlantUML code and description."""
    add_styled_heading(doc, title, level=2)
    add_styled_paragraph(doc, description)
    doc.add_paragraph()
    add_styled_paragraph(doc, "PlantUML Code (paste into plantuml.com to render):", bold=True, font_size=10)
    add_code_block(doc, plantuml_code)
    doc.add_paragraph()


# ── Project Context (hardcoded truth about the actual codebase) ──────────────

PROJECT_CONTEXT = """
PROJECT: RAG-Powered Project Intelligence Assistant

ARCHITECTURE:
- Frontend: Single-page HTML/CSS/JS application with glassmorphism UI, dark theme, chat interface with markdown rendering, and a collapsible Mind Map project tree.
- Backend: Python FastAPI server (port 9010) serving REST API endpoints (/api/chat, /api/projects).
- Database: ChromaDB (persistent vector store) using sentence-transformers (all-MiniLM-L6-v2) for embedding 100 enterprise AI/ML/Data Engineering project documents.
- LLM Layer: Multi-tier LLM failover system:
  - Tier 1: Google Gemini 2.5 Flash (primary)
  - Tier 2: Groq Llama 3.3 70B (fallback)
  - Tier 3: Local structured metadata response (offline fallback)

KEY FILES:
- backend/main.py: FastAPI app, startup ingestion, API endpoints
- backend/core/rag_pipeline.py: RAG orchestration, multi-tier LLM calls, prompt engineering
- backend/core/intent.py: NLP intent parser with regex-based extraction of team_size, duration, domain, technology filters
- backend/database/vector_store.py: ChromaDB wrapper, embedding, upsert, semantic search
- backend/ingestion/doc_parser.py: DOCX parser extracting structured project data (ID, name, domain, team_size, duration, technologies, problem, solution, outcomes)
- backend/ingestion/ppt_parser.py: PowerPoint parser for slide-based project data
- frontend/index.html: Main HTML with chat UI and mind map sidebar
- frontend/app.js: Chat logic, markdown rendering, project tree rendering, API calls
- frontend/styles.css: Dark theme, glassmorphism, animations, responsive design

PIPELINE FLOW:
1. INGESTION: DOCX/PPTX files -> doc_parser.py/ppt_parser.py -> Structured JSON (id, name, domain, team_size, duration, technologies, problem, solution, outcomes) -> ChromaDB (embedded via sentence-transformers)
2. QUERY: User types query -> Frontend POST /api/chat -> intent.py parses filters (team_size, duration, domain, tech keywords) -> vector_store.py performs semantic search with metadata filters (top_k=100) -> Python-level tech keyword filtering -> Top 3 results selected
3. GENERATION: Context built from top 3 projects -> Prompt engineered with Mind Map formatting instructions -> Gemini API call (or Groq fallback, or local fallback) -> Structured markdown response -> Frontend renders with marked.js

TECHNOLOGIES USED:
- Python 3.12, FastAPI, Uvicorn
- ChromaDB (vector database), Sentence-Transformers (all-MiniLM-L6-v2)
- Google Gemini 2.5 Flash API, Groq API (Llama 3.3 70B)
- python-docx, python-pptx (document parsing)
- HTML5, CSS3 (glassmorphism, dark theme), Vanilla JavaScript
- marked.js (markdown rendering), Font Awesome (icons)
- dotenv (environment management)
"""


# ══════════════════════════════════════════════════════════════════════════════
# MAIN DOCUMENT GENERATION
# ══════════════════════════════════════════════════════════════════════════════

def generate_document():
    doc = Document()

    # ── Page Setup ────────────────────────────────────────────────────────────
    section = doc.sections[0]
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

    # ══════════════════════════════════════════════════════════════════════════
    # COVER PAGE
    # ══════════════════════════════════════════════════════════════════════════
    doc.add_paragraph()
    doc.add_paragraph()
    title = doc.add_heading('RAG-Powered Project Intelligence Assistant', level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in title.runs:
        run.font.color.rgb = RGBColor(0x1A, 0x23, 0x7E)
        run.font.size = Pt(28)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run('Technical Architecture & Design Documentation')
    run.font.size = Pt(16)
    run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    run.italic = True

    doc.add_paragraph()
    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = meta.add_run('Retrieval-Augmented Generation (RAG) System\nfor Enterprise Project Knowledge Management')
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor(0x77, 0x77, 0x77)

    doc.add_paragraph()
    doc.add_paragraph()
    version_info = doc.add_paragraph()
    version_info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = version_info.add_run('Version 1.0 | June 2026')
    run.font.size = Pt(11)
    run.bold = True

    doc.add_page_break()

    # ══════════════════════════════════════════════════════════════════════════
    # TABLE OF CONTENTS
    # ══════════════════════════════════════════════════════════════════════════
    add_styled_heading(doc, 'Table of Contents', level=1)
    toc_items = [
        "1. Executive Summary",
        "2. System Architecture",
        "   2.1 High-Level Architecture Diagram",
        "   2.2 Component Description",
        "   2.3 Multi-Tier LLM Failover Strategy",
        "3. Project Pipeline",
        "   3.1 Data Ingestion Pipeline",
        "   3.2 Query Processing Pipeline",
        "   3.3 Response Generation Pipeline",
        "4. Workflow",
        "   4.1 End-to-End User Workflow",
        "   4.2 System Startup Workflow",
        "5. Technology Stack & Comparative Selection Rationale",
        "6. Vector Database Design & Ingestion Mechanics (ChromaDB)",
        "7. Advanced AI Integration Strategy",
        "8. Use Case Diagram",
        "9. Sequence Diagram",
        "10. Activity Diagram",
        "11. Directory Structure",
        "12. API Reference",
    ]
    for item in toc_items:
        p = doc.add_paragraph(item)
        p.paragraph_format.space_after = Pt(2)
    doc.add_page_break()

    # ══════════════════════════════════════════════════════════════════════════
    # 1. EXECUTIVE SUMMARY
    # ══════════════════════════════════════════════════════════════════════════
    add_styled_heading(doc, '1. Executive Summary', level=1)

    summary = ask_llm(f"""
{PROJECT_CONTEXT}

Based on the project context above, write a professional 3-paragraph executive summary for this RAG-based Project Intelligence Assistant. Cover:
1. The business problem it solves (managing institutional knowledge of 100 enterprise AI/ML projects)
2. The technical approach (RAG with ChromaDB, intent parsing, multi-tier LLM)
3. The key benefits and outcomes (instant project discovery, mind map navigation, intelligent filtering)

Write in formal technical documentation style. Do NOT use markdown formatting. Plain text only.
""")

    if not summary:
        summary = (
            "The RAG-Powered Project Intelligence Assistant is an enterprise-grade knowledge management system "
            "designed to provide instant, intelligent access to an institutional repository of 100 AI, Machine Learning, "
            "and Data Engineering projects. Organizations face critical challenges in preserving and retrieving project "
            "knowledge scattered across documents, presentations, and reports. This system addresses that gap by providing "
            "a conversational interface backed by advanced retrieval-augmented generation (RAG) technology.\n\n"
            "The system employs a sophisticated multi-layered architecture combining semantic vector search (ChromaDB with "
            "sentence-transformers), natural language intent parsing with regex-based filter extraction, and a multi-tier "
            "LLM failover system (Gemini 2.5 Flash as primary, Groq Llama 3.3 70B as fallback, and local structured "
            "responses as offline safety net). The ingestion pipeline automatically parses DOCX and PPTX documents, "
            "extracts structured metadata, and indexes them for both semantic and filtered retrieval.\n\n"
            "Key benefits include sub-second project discovery across 100 projects, natural language querying with automatic "
            "constraint extraction (team size, duration, domain, technology filters), a hierarchical mind map visualization "
            "organized by project type, and a premium glassmorphism UI with real-time markdown rendering. The system achieves "
            "high retrieval accuracy through a hybrid approach combining vector similarity with deterministic metadata filtering."
        )

    for para_text in summary.strip().split('\n\n'):
        if para_text.strip():
            add_styled_paragraph(doc, para_text.strip(), font_size=11)

    doc.add_page_break()

    # ══════════════════════════════════════════════════════════════════════════
    # 2. SYSTEM ARCHITECTURE
    # ══════════════════════════════════════════════════════════════════════════
    add_styled_heading(doc, '2. System Architecture', level=1)

    add_styled_heading(doc, '2.1 High-Level Architecture Diagram', level=2)
    arch_text = """
+------------------------------------------------------------------+
|                        USER (Browser)                            |
|  +------------------------------------------------------------+ |
|  |  Frontend (HTML5 + CSS3 + Vanilla JS)                       | |
|  |  - Chat Interface with Markdown Rendering (marked.js)       | |
|  |  - Mind Map Project Tree (collapsible, 3 branches)          | |
|  |  - Glassmorphism Dark Theme UI                              | |
|  +------------------------------------------------------------+ |
+------------------------------|-----------------------------------+
                               | HTTP POST /api/chat
                               | HTTP GET  /api/projects
                               v
+------------------------------------------------------------------+
|                   BACKEND (FastAPI + Uvicorn)                     |
|  Port: 9010                                                      |
|  +------------------------------------------------------------+ |
|  |  main.py - Application Entry Point                          | |
|  |  - Startup: Async RAG Pipeline initialization               | |
|  |  - Startup: Auto-ingestion if ChromaDB is empty             | |
|  +------------------------------------------------------------+ |
|                              |                                   |
|  +---------------------------v---------------------------------+ |
|  |  intent.py - NLP Intent Parser                              | |
|  |  - Regex extraction: team_size, duration, domain            | |
|  |  - Technology keyword detection (kafka, azure, etc.)        | |
|  |  - Semantic query cleaning (strip constraints)              | |
|  +------------------------------------------------------------+ |
|                              |                                   |
|  +---------------------------v---------------------------------+ |
|  |  rag_pipeline.py - RAG Orchestration Engine                 | |
|  |  - Context building from top-3 retrieved projects           | |
|  |  - Prompt engineering with Mind Map structure                | |
|  |  - Multi-tier LLM failover (Gemini -> Groq -> Local)       | |
|  +------------------------------------------------------------+ |
|                              |                                   |
|  +---------------------------v---------------------------------+ |
|  |  vector_store.py - ChromaDB Wrapper                         | |
|  |  - Sentence-Transformers (all-MiniLM-L6-v2) embeddings     | |
|  |  - Semantic search with metadata filters (top_k=100)        | |
|  |  - Persistent storage on disk                               | |
|  +------------------------------------------------------------+ |
+------------------------------------------------------------------+
                               |
        +----------------------+----------------------+
        |                      |                      |
        v                      v                      v
+----------------+   +------------------+   +------------------+
| Tier 1: Gemini |   | Tier 2: Groq     |   | Tier 3: Local    |
| 2.5 Flash      |   | Llama 3.3 70B    |   | Metadata Builder |
| (Primary LLM)  |   | (Fallback LLM)   |   | (Offline Safety) |
+----------------+   +------------------+   +------------------+
"""
    add_code_block(doc, arch_text.strip())

    # 2.2 Component Description
    add_styled_heading(doc, '2.2 Component Description', level=2)

    comp_desc = ask_llm(f"""
{PROJECT_CONTEXT}

Write detailed descriptions (3-4 sentences each) for each of these components of the RAG Project Intelligence Assistant.
Format as plain text with component names followed by colon and description. One component per paragraph.

Components:
1. Frontend Layer (HTML/CSS/JS)
2. FastAPI Backend Server
3. NLP Intent Parser (intent.py)
4. RAG Pipeline Engine (rag_pipeline.py)
5. Vector Store (ChromaDB + Sentence-Transformers)
6. Document Ingestion Layer (doc_parser.py, ppt_parser.py)
7. Multi-Tier LLM Failover System

Do NOT use markdown. Plain text only.
""")

    if not comp_desc:
        comp_desc = (
            "Frontend Layer: The frontend is a single-page application built with HTML5, CSS3, and Vanilla JavaScript. "
            "It features a premium glassmorphism dark theme, a real-time chat interface with markdown rendering via marked.js, "
            "and a collapsible mind map sidebar organizing 100 projects into three branches (NLP/GenAI, ML/AI, Data Engineering).\n\n"
            "FastAPI Backend Server: The backend runs on FastAPI with Uvicorn on port 9010. It exposes two main endpoints: "
            "POST /api/chat for query processing and GET /api/projects for the full project list. On startup, it asynchronously "
            "initializes the RAG pipeline and auto-ingests documents if ChromaDB is empty.\n\n"
            "NLP Intent Parser: The intent parser (intent.py) uses regex-based extraction to identify structured constraints "
            "from natural language queries. It detects team size (exact, less than, greater than), duration, domain sectors, "
            "and technology keywords, then builds ChromaDB metadata filters.\n\n"
            "RAG Pipeline Engine: The pipeline (rag_pipeline.py) orchestrates the full retrieval-augmented generation flow. "
            "It calls the intent parser, queries ChromaDB, applies Python-level tech filters, builds context from top-3 results, "
            "engineers the prompt, and calls the LLM with automatic failover.\n\n"
            "Vector Store: ChromaDB serves as the persistent vector database. Documents are embedded using the all-MiniLM-L6-v2 "
            "sentence-transformer model. The store supports semantic similarity search combined with metadata filtering.\n\n"
            "Document Ingestion: The ingestion layer parses DOCX files (doc_parser.py) and PPTX files (ppt_parser.py) to extract "
            "structured project data including ID, name, domain, team size, duration, technologies, problem statements, "
            "solutions, and outcomes. Data is deduplicated across multiple source files.\n\n"
            "Multi-Tier LLM Failover: The system implements a resilient 3-tier LLM strategy. Tier 1 uses Google Gemini 2.5 Flash "
            "as the primary model. If rate-limited or failed, Tier 2 automatically switches to Groq's Llama 3.3 70B. "
            "If both external LLMs fail, Tier 3 provides a local structured metadata response."
        )

    for para_text in comp_desc.strip().split('\n\n'):
        if para_text.strip():
            add_styled_paragraph(doc, para_text.strip(), font_size=11)

    # 2.3 Multi-tier LLM
    add_styled_heading(doc, '2.3 Multi-Tier LLM Failover Strategy', level=2)
    add_table_from_data(doc,
        headers=["Tier", "Provider", "Model", "Trigger Condition", "Indicator"],
        rows=[
            ["Tier 1 (Primary)", "Google Gemini", "gemini-2.5-flash", "Always tried first", "Green Circle"],
            ["Tier 2 (Fallback)", "Groq", "llama-3.3-70b-versatile", "Gemini fails (429, timeout, error)", "Yellow Circle"],
            ["Tier 3 (Offline)", "Local Engine", "Metadata String Builder", "Both LLMs fail", "Red Circle"],
        ]
    )

    doc.add_page_break()

    # ══════════════════════════════════════════════════════════════════════════
    # 3. PROJECT PIPELINE
    # ══════════════════════════════════════════════════════════════════════════
    add_styled_heading(doc, '3. Project Pipeline', level=1)

    add_styled_heading(doc, '3.1 Data Ingestion Pipeline', level=2)
    ingestion_pipeline = """
[DOCX Files] ---> [doc_parser.py] ---> [Structured JSON] ---> [ChromaDB]
                        |                     |                     |
                  Regex parsing          Each project:         Embedded via
                  for P001-P100       - id, name, domain     sentence-transformers
                                      - team_size, duration  (all-MiniLM-L6-v2)
[PPTX Files] ---> [ppt_parser.py]    - technologies[]        Stored with metadata
                        |             - problem, solution     filters for fast
                  Slide-level         - outcomes, slides[]    retrieval
                  extraction          - project_type
"""
    add_code_block(doc, ingestion_pipeline.strip())

    pipeline_desc = ask_llm(f"""
{PROJECT_CONTEXT}

Write a detailed 2-paragraph description of the Data Ingestion Pipeline for this RAG system.
Cover: how DOCX files are parsed with regex to extract 100 projects, how structured data is created,
how embeddings are generated, and how ChromaDB stores them. Mention deduplication across multiple source files.
Plain text only, no markdown.
""")
    if pipeline_desc:
        for p in pipeline_desc.strip().split('\n\n'):
            if p.strip():
                add_styled_paragraph(doc, p.strip())

    add_styled_heading(doc, '3.2 Query Processing Pipeline', level=2)
    query_pipeline = """
[User Query] --> [intent.py] --> [ChromaDB Search] --> [Tech Filter] --> [Top 3]
     |                |                |                    |               |
 "projects       Extracts:        Semantic search     Python-level    Best 3
  with kafka     - team_size       + metadata          keyword         matches
  under 5        - duration        filters             matching        selected
  people"        - domain          (top_k=100)         (case-insens.)
                 - tech_keywords
"""
    add_code_block(doc, query_pipeline.strip())

    add_styled_heading(doc, '3.3 Response Generation Pipeline', level=2)
    response_pipeline = """
[Top 3 Projects] --> [Context Builder] --> [Prompt Engineer] --> [LLM Call] --> [Response]
      |                    |                     |                   |              |
  Metadata +          Structured            Mind Map format      Tier 1/2/3    Markdown
  Document text       context string        instructions         failover      rendered
                      with all fields       injected             chain         in chat UI
"""
    add_code_block(doc, response_pipeline.strip())

    doc.add_page_break()

    # ══════════════════════════════════════════════════════════════════════════
    # 4. WORKFLOW
    # ══════════════════════════════════════════════════════════════════════════
    add_styled_heading(doc, '4. Workflow', level=1)

    add_styled_heading(doc, '4.1 End-to-End User Workflow', level=2)
    workflow = ask_llm(f"""
{PROJECT_CONTEXT}

Write a numbered step-by-step end-to-end user workflow (10-12 steps) describing how a user interacts with this RAG system from opening the browser to receiving a response. Include internal system steps.
Format as numbered plain text list. No markdown.
""")
    if not workflow:
        workflow = (
            "1. User opens http://localhost:9010 in browser.\n"
            "2. Frontend loads with glassmorphism chat UI and collapsible Mind Map sidebar.\n"
            "3. Mind Map tree populates by calling GET /api/projects, organizing 100 projects into 3 branches.\n"
            "4. User types a natural language query (e.g., 'projects using kafka with team under 5').\n"
            "5. Frontend sends POST /api/chat with the query to the backend.\n"
            "6. intent.py parses the query, extracting team_size < 5 and tech_keyword = 'kafka'.\n"
            "7. vector_store.py performs semantic search on ChromaDB with metadata filter team_size < 5 (top_k=100).\n"
            "8. RAG pipeline applies Python-level filtering to keep only results containing 'kafka' in document text.\n"
            "9. Top 3 matching projects are selected and their metadata + document content form the context.\n"
            "10. A prompt is engineered with the context and Mind Map formatting instructions.\n"
            "11. The prompt is sent to Gemini (Tier 1). If rate-limited, auto-failover to Groq (Tier 2) or local (Tier 3).\n"
            "12. The LLM response (formatted markdown with project nodes) is returned to the frontend and rendered in the chat."
        )
    add_styled_paragraph(doc, workflow.strip())

    add_styled_heading(doc, '4.2 System Startup Workflow', level=2)
    startup_steps = (
        "1. python -m backend.main is executed.\n"
        "2. dotenv loads .env file (GEMINI_API_KEY, GROQ_API_KEY).\n"
        "3. FastAPI app initializes and mounts /static for frontend files.\n"
        "4. Async startup event triggers initialize_rag() in background.\n"
        "5. RAGPipeline() constructor initializes:\n"
        "   a. ChromaDB PersistentClient (chroma_db/ directory)\n"
        "   b. Sentence-Transformer model (all-MiniLM-L6-v2)\n"
        "   c. Gemini API client (Tier 1)\n"
        "   d. Groq API client (Tier 2)\n"
        "6. If ChromaDB is empty (count == 0), auto-ingestion triggers:\n"
        "   a. DOCX files from 'Separated Documents/' and 'Word Doc/' are parsed.\n"
        "   b. 100 projects are extracted, deduplicated, and upserted into ChromaDB.\n"
        "7. Server starts accepting requests on http://0.0.0.0:9010."
    )
    add_styled_paragraph(doc, startup_steps)

    doc.add_page_break()

    # ══════════════════════════════════════════════════════════════════════════
    # 5. TECHNOLOGY STACK & COMPARATIVE RATIONALE
    # ══════════════════════════════════════════════════════════════════════════
    add_styled_heading(doc, '5. Technology Stack & Comparative Selection Rationale', level=1)

    add_table_from_data(doc,
        headers=["Category", "Technology", "Version/Details", "Purpose"],
        rows=[
            ["Language", "Python", "3.12", "Backend logic, data processing, API server"],
            ["Web Framework", "FastAPI", "Latest", "REST API server with async support"],
            ["ASGI Server", "Uvicorn", "Latest", "High-performance async server"],
            ["Vector Database", "ChromaDB", "Persistent", "Semantic vector storage and retrieval"],
            ["Embeddings", "Sentence-Transformers", "all-MiniLM-L6-v2", "384-dim text embeddings for semantic search"],
            ["LLM (Primary)", "Google Gemini", "2.5 Flash", "Primary LLM for response generation"],
            ["LLM (Fallback)", "Groq", "Llama 3.3 70B Versatile", "Fallback LLM when Gemini is rate-limited"],
            ["Doc Parsing", "python-docx", "Latest", "DOCX document parsing and extraction"],
            ["PPT Parsing", "python-pptx", "Latest", "PowerPoint slide parsing"],
            ["Frontend", "HTML5 + CSS3 + JS", "Vanilla", "Single-page application, no framework"],
            ["Markdown", "marked.js", "CDN", "Client-side markdown to HTML rendering"],
            ["Icons", "Font Awesome", "CDN", "UI icons for chat and navigation"],
            ["Env Management", "python-dotenv", "Latest", "Environment variable loading from .env"],
            ["UI Design", "Glassmorphism", "Custom CSS", "Premium dark theme with blur effects"],
        ]
    )

    tech_rationale = ask_llm(f"""
{PROJECT_CONTEXT}

Explain in detail why each of these main technologies was chosen for this RAG Project Intelligence Assistant regardless of alternative technologies:
1. Python & FastAPI (compared to Node.js / Express or Django/Flask)
2. ChromaDB (compared to Pinecone, FAISS, or Milvus)
3. Sentence-Transformers all-MiniLM-L6-v2 (compared to OpenAI text-embedding-3-small or Cohere Embed)
4. Google Gemini 2.5 Flash & Groq Llama 3.3 70B (compared to OpenAI GPT-4o or local Ollama Llama 3)
5. Vanilla HTML5/CSS3/JavaScript (compared to React/Next.js and TailwindCSS)

Write in a formal, comprehensive project report style. Do NOT use markdown. Plain text only. Organize into clear paragraphs.
""")

    if not tech_rationale:
        tech_rationale = (
            "Python & FastAPI: Python was selected for its unparalleled ecosystem in machine learning, natural language processing, and data engineering. It enables direct, seamless integration with libraries such as sentence-transformers, docx, and pptx. FastAPI was chosen over traditional frameworks like Django or Flask due to its asynchronous execution capability, automatic OpenAPI documentation, and ultra-high performance matching Node.js. Unlike Node.js, Python does not require complex IPC layers to call machine learning models, offering a unified backend execution context.\n\n"
            "ChromaDB: ChromaDB was selected as the vector store because it is an open-source, developer-friendly, and lightweight database that supports persistent local storage. Unlike Pinecone, which is a hosted SaaS requiring internet connectivity and incurring ongoing usage fees, ChromaDB runs entirely locally, protecting corporate dataset privacy. Compared to FAISS, which lacks structural query filtering, ChromaDB supports metadata-based filtering (such as domain, team size, and duration constraints) natively, enabling the hybrid search required by the intent parser.\n\n"
            "Sentence-Transformers (all-MiniLM-L6-v2): This model was selected for generating text embeddings because it strikes a perfect balance between accuracy, dimension size (384), and local inference speed. Running embeddings locally eliminates network latency and API dependency, which would be present with OpenAI embeddings. It also ensures that the ingestion and retrieval processes are entirely free and zero-cost, regardless of the volume of parsed content.\n\n"
            "Gemini 2.5 Flash & Groq Llama 3.3: Google Gemini 2.5 Flash was chosen as the primary LLM due to its huge context window and state-of-the-art reasoning capabilities. Groq's Llama 3.3 70B was integrated as a fallback to ensure system resilience during rate-limiting or API outages. This multi-tier external LLM approach provides GPT-4 level intelligence and response formatting under a highly economical API structure, while local fallbacks guarantee zero downtime.\n\n"
            "Vanilla HTML5/CSS3/JS: A vanilla frontend was chosen to eliminate build-step complexity (such as Webpack/Vite compilation) and keep the application extremely fast, lightweight, and easily editable. Custom CSS was chosen over Tailwind to enable precise control over glassmorphic designs, gradient meshes, and custom micro-animations, avoiding design uniformity."
        )

    for p in tech_rationale.strip().split('\n\n'):
        if p.strip():
            add_styled_paragraph(doc, p.strip())

    doc.add_page_break()

    # ══════════════════════════════════════════════════════════════════════════
    # 6. VECTOR DATABASE ARCHITECTURE (CHROMADB)
    # ══════════════════════════════════════════════════════════════════════════
    add_styled_heading(doc, '6. Vector Database Design & Ingestion Mechanics', level=1)

    chroma_design = ask_llm(f"""
{PROJECT_CONTEXT}

Explain in detail how ChromaDB is used in this project:
1. Why we created it (local vector search on 100 enterprise projects).
2. The schema and metadata format (id, name, domain, team_size, duration, technologies, problem, solution, outcomes, project_type, slides).
3. The ingestion mechanics: how doc_parser.py parses docx documents using regex, extracts metadata, deduplicates projects across files, and upserts them.
4. How embedding and retrieval works: sentence-transformers model embeddings, semantic query similarity, and metadata filtering.

Write in a formal, comprehensive project report style. Do NOT use markdown. Plain text only.
""")

    if not chroma_design:
        chroma_design = (
            "ChromaDB was chosen as the system vector database to serve as a high-performance local index for the 100 enterprise projects. Traditional relational databases cannot perform semantic query matching, and standard keyword searches fail to associate conceptual queries (e.g., 'healthcare supply chain') with relevant project documentation. ChromaDB stores raw documents paired with dense 384-dimensional vector embeddings, enabling similarity search using cosine distance.\n\n"
            "The data schema is structured to accommodate both semantic content and query constraints. Each record in ChromaDB consists of a document chunk (containing the main project text) and a metadata dictionary. The metadata stores structured fields: id, name, domain, team size, duration in months, technology tags, business problem, technical solution, business outcomes, project type classification, and reference slides. This schema allows the search engine to execute hybrid queries by filtering on numerical attributes (e.g., team_size <= 5) while performing similarity matching on the textual content.\n\n"
            "The document ingestion mechanics are handled by doc_parser.py and ppt_parser.py during server startup. The parser scans the project directories for DOCX and PPTX source files. It uses regular expressions to parse documents, identifying project sections and extracting project IDs (P001 to P100). Metadata fields are parsed, cleaned, and cast to correct datatypes (e.g., team sizes are converted to integers). To handle projects split across multiple documentation files, a deduplication step merges overlapping records by keeping the most complete fields. The final, consolidated list is embedded and upserted into ChromaDB.\n\n"
            "Retrieval is executed in a multi-stage pipeline. When a user submits a query, the intent parser extracts filters (e.g. domain, team size) and technology keywords. ChromaDB executes a semantic search using the embedding generated from the query, applying the extracted metadata filters to limit the search space (returning the top 100 candidate documents). A secondary Python-level filtering step matches technology keywords to eliminate false positives, and the top 3 best-matching projects are selected to build the context for the generative LLM."
        )

    for p in chroma_design.strip().split('\n\n'):
        if p.strip():
            add_styled_paragraph(doc, p.strip())

    doc.add_page_break()

    # ══════════════════════════════════════════════════════════════════════════
    # 7. ADVANCED AI INTEGRATION STRATEGY
    # ══════════════════════════════════════════════════════════════════════════
    add_styled_heading(doc, '7. Advanced AI Integration Strategy', level=1)

    ai_strategy = ask_llm(f"""
{PROJECT_CONTEXT}

Explain in detail how AI is used in different ways across the entire project:
1. Multi-tier failover strategy (Gemini 2.5 Flash as primary LLM, Groq Llama 3.3 70B fallback on API quota limits, Local metadata string builder as offline backup).
2. NLP Intent Parsing (regex-based filter extraction and semantic query isolation).
3. Document Generation fallback mechanism: how generate_docs.py uses Gemini first, falls back to Groq, and gracefully outputs structured sections even in rate-limited environments.
4. Prompt Engineering: how prompt structures inject retrieved context and enforce visual output styles (e.g., hierarchical nodes matching the mind map UI).
5. Token Tracking: how token usage metrics are parsed from Gemini/Groq responses and displayed back to the user to maintain monitoring.

Write in a formal, comprehensive project report style. Do NOT use markdown. Plain text only.
""")

    if not ai_strategy:
        ai_strategy = (
            "AI is integrated in a multi-tier, highly resilient architecture across the RAG pipeline. The primary generative layer uses Google's Gemini 2.5 Flash API (Tier 1) for generating context-enriched natural language answers. To protect the application from rate limits, network timeouts, or quota exhaustion, an automatic failover is programmed in rag_pipeline.py. If Tier 1 fails, the system catches the exception and routes the request to Tier 2 (Groq API using Llama 3.3 70B). If Groq is also unavailable, Tier 3 executes a local fallback engine that constructs a structured text summary from retrieved metadata, ensuring the system remains operational offline.\n\n"
            "In addition to response generation, NLP is applied in intent parsing. Before executing a vector search, intent.py uses regex-based extraction to parse constraints from the user's raw query, isolating numerical team sizes, durations, and specific domain sectors. It also strips these filters to clean the query text, leaving only conceptual semantic phrases for similarity matching in ChromaDB. This hybrid approach combines deterministic parsing with deep semantic vector matching.\n\n"
            "The documentation generation script (generate_docs.py) also employs this multi-tier AI framework. When compiling technical documentation, the script queries the LLMs to write complex paragraphs summarizing system architecture and diagrams. If the Gemini API key hits its free tier limit, the generator catches the error and switches to the Groq Llama model, preventing document compilation failure and ensuring AI-enhanced content is produced under all conditions.\n\n"
            "Prompt engineering enforces absolute structural coherence. The system prompt instructs the LLM to format response texts as nested, hierarchical bullet points that mirror the nomenclature of the visual Mind Map UI (Problem Node, Solution Node, Tech Stack Node, Logistics Node, and Outcome Node). Finally, token tracking parses usage metadata directly from Gemini and Groq HTTP responses and displays the exact token cost in the chat interface, enabling real-time cost and performance monitoring."
        )

    for p in ai_strategy.strip().split('\n\n'):
        if p.strip():
            add_styled_paragraph(doc, p.strip())

    doc.add_page_break()

    # ══════════════════════════════════════════════════════════════════════════
    # 8. USE CASE DIAGRAM
    # ══════════════════════════════════════════════════════════════════════════
    add_styled_heading(doc, '8. Use Case Diagram', level=1)

    use_case_plantuml = """@startuml
left to right direction
skinparam packageStyle rectangle

actor "End User" as User
actor "System Admin" as Admin

rectangle "RAG Project Intelligence Assistant" {
    usecase "Ask Natural Language Query" as UC1
    usecase "Browse Mind Map Tree" as UC2
    usecase "View Project Details" as UC3
    usecase "Filter by Team Size" as UC4
    usecase "Filter by Domain" as UC5
    usecase "Filter by Technology" as UC6
    usecase "Filter by Duration" as UC7
    usecase "Receive Formatted Response" as UC8
    usecase "Ingest DOCX Documents" as UC9
    usecase "Ingest PPTX Presentations" as UC10
    usecase "Configure API Keys" as UC11
    usecase "Monitor Token Usage" as UC12

    User --> UC1
    User --> UC2
    User --> UC3
    UC1 --> UC4 : <<include>>
    UC1 --> UC5 : <<include>>
    UC1 --> UC6 : <<include>>
    UC1 --> UC7 : <<include>>
    UC1 --> UC8 : <<include>>

    Admin --> UC9
    Admin --> UC10
    Admin --> UC11
    Admin --> UC12
}
@enduml"""

    use_case_desc = ask_llm(f"""
{PROJECT_CONTEXT}

Write a 2-paragraph description of the Use Case Diagram for this system.
Describe the two actors (End User and System Admin) and their key use cases.
Plain text only, no markdown.
""")
    if not use_case_desc:
        use_case_desc = (
            "The Use Case Diagram identifies two primary actors: the End User and the System Admin. "
            "The End User interacts with the system through natural language queries, browsing the Mind Map tree, "
            "and viewing detailed project information. Query use cases include filtering by team size, domain, "
            "technology stack, and project duration. Each query results in a formatted markdown response.\n\n"
            "The System Admin manages document ingestion (DOCX and PPTX files), configures API keys for Gemini "
            "and Groq providers, and monitors token usage across the multi-tier LLM system."
        )

    add_diagram_text(doc, "", use_case_plantuml, use_case_desc)

    doc.add_page_break()

    # ══════════════════════════════════════════════════════════════════════════
    # 7. SEQUENCE DIAGRAM
    # ══════════════════════════════════════════════════════════════════════════
    add_styled_heading(doc, '9. Sequence Diagram', level=1)

    sequence_plantuml = """@startuml
actor User
participant "Frontend\\n(Browser)" as FE
participant "FastAPI\\n(main.py)" as API
participant "Intent Parser\\n(intent.py)" as IP
participant "RAG Pipeline\\n(rag_pipeline.py)" as RAG
participant "Vector Store\\n(ChromaDB)" as VS
participant "Gemini API" as GEM
participant "Groq API" as GROQ

User -> FE: Types query
FE -> API: POST /api/chat {query}
API -> RAG: rag.query(user_query)
RAG -> IP: parse_intent(query)
IP --> RAG: (semantic_query, filters, tech_keywords)

RAG -> VS: search(semantic_query, filters, top_k=100)
VS --> RAG: {documents, metadatas} (100 results)

RAG -> RAG: Python-level tech keyword filtering
RAG -> RAG: Select top 3 matches
RAG -> RAG: Build context + prompt

alt Tier 1: Gemini Available
    RAG -> GEM: generate_content(prompt)
    GEM --> RAG: response.text + usage_metadata
else Tier 2: Gemini Failed (429/Error)
    RAG -> GROQ: chat.completions.create(prompt)
    GROQ --> RAG: response + usage
else Tier 3: Both LLMs Failed
    RAG -> RAG: _fallback_answer(metadatas)
end

RAG --> API: {answer, sources}
API --> FE: JSON Response
FE -> FE: Render markdown (marked.js)
FE --> User: Displays formatted response
@enduml"""

    seq_desc = ask_llm(f"""
{PROJECT_CONTEXT}

Write a 2-paragraph description of the Sequence Diagram for a typical user query flow in this RAG system.
Describe the interaction between User, Frontend, FastAPI, Intent Parser, RAG Pipeline, ChromaDB, and the LLM tier.
Plain text only, no markdown.
""")
    if not seq_desc:
        seq_desc = (
            "The Sequence Diagram illustrates the complete request-response lifecycle when a user submits a query. "
            "The user types a natural language question in the chat interface. The frontend sends an HTTP POST to "
            "/api/chat. The FastAPI backend delegates to the RAG Pipeline, which first calls the Intent Parser to "
            "extract structured filters and technology keywords from the query.\n\n"
            "The RAG Pipeline then queries ChromaDB with the semantic query and metadata filters, retrieves up to 100 "
            "candidate results, applies Python-level tech keyword filtering, selects the top 3, and builds a context-rich "
            "prompt. The prompt is sent to Gemini (Tier 1). If Gemini fails, the system automatically retries with Groq "
            "(Tier 2). If both fail, a local structured response is generated. The final answer is returned as JSON and "
            "rendered as formatted markdown in the chat UI."
        )

    add_diagram_text(doc, "", sequence_plantuml, seq_desc)

    doc.add_page_break()

    # ══════════════════════════════════════════════════════════════════════════
    # 8. ACTIVITY DIAGRAM
    # ══════════════════════════════════════════════════════════════════════════
    add_styled_heading(doc, '10. Activity Diagram', level=1)

    activity_plantuml = """@startuml
start

:User opens browser at localhost:9010;
:Frontend loads (HTML/CSS/JS);
:Mind Map sidebar populated via GET /api/projects;

:User types natural language query;
:Frontend sends POST /api/chat;

:Intent Parser extracts filters;
note right
  - team_size (lt/gt/eq)
  - duration (lt/gt/eq)
  - domain sector
  - technology keywords
end note

:ChromaDB semantic search (top_k=100);
:Apply metadata filters (team_size, duration, domain);

:Python-level technology keyword filtering;

if (Matching projects found?) then (yes)
    :Select top 3 results;
    :Build context from metadata + document text;
    :Engineer prompt with Mind Map format;

    :Try Gemini API (Tier 1);
    if (Gemini succeeds?) then (yes)
        :Use Gemini response;
    else (no - rate limited)
        :Try Groq API (Tier 2);
        if (Groq succeeds?) then (yes)
            :Use Groq response;
        else (no - also failed)
            :Generate local fallback response;
        endif
    endif

    :Append token usage info;
else (no)
    :Return "No projects found" message;
endif

:Return JSON {answer, sources};
:Frontend renders markdown response;
:Display in chat with provider indicator;

stop
@enduml"""

    activity_desc = ask_llm(f"""
{PROJECT_CONTEXT}

Write a 2-paragraph description of the Activity Diagram for this RAG system, covering the complete flow
from user opening the browser to receiving the final response. Mention the decision points for project
matching and LLM failover.
Plain text only, no markdown.
""")
    if not activity_desc:
        activity_desc = (
            "The Activity Diagram maps the complete operational flow of the system. It begins when the user opens "
            "the application in their browser, triggering the frontend to load and populate the Mind Map sidebar. "
            "When the user submits a query, the system follows a linear pipeline through intent parsing, "
            "ChromaDB search, tech filtering, and context building.\n\n"
            "Two critical decision points exist: First, whether matching projects were found after all filters are "
            "applied. If no matches exist, a helpful 'no results' message is returned. Second, the LLM failover "
            "decision chain: the system attempts Gemini first, falls back to Groq on failure, and uses the local "
            "metadata builder as a last resort. Each path appends a provider indicator to the response."
        )

    add_diagram_text(doc, "", activity_plantuml, activity_desc)

    doc.add_page_break()

    # ══════════════════════════════════════════════════════════════════════════
    # 9. DIRECTORY STRUCTURE
    # ══════════════════════════════════════════════════════════════════════════
    add_styled_heading(doc, '11. Directory Structure', level=1)

    dir_structure = """
GenAI Ragbot/
|-- .env                          # API keys (GEMINI_API_KEY, GROQ_API_KEY)
|-- backend/
|   |-- main.py                   # FastAPI app, startup, API endpoints
|   |-- core/
|   |   |-- intent.py             # NLP intent parser (regex filters)
|   |   |-- rag_pipeline.py       # RAG orchestration, multi-tier LLM
|   |-- database/
|   |   |-- vector_store.py       # ChromaDB wrapper, embeddings, search
|   |-- ingestion/
|       |-- doc_parser.py         # DOCX document parser
|       |-- ppt_parser.py         # PPTX presentation parser
|-- frontend/
|   |-- index.html                # Main HTML with chat UI + mind map
|   |-- app.js                    # Chat logic, API calls, markdown render
|   |-- styles.css                # Dark theme, glassmorphism, animations
|-- chroma_db/                    # Persistent ChromaDB vector storage
|-- Separated Documents/          # Source DOCX files (project data)
|-- Word Doc (Dataset_project_repository)/  # Additional source documents
|-- parsed_docx_projects.json     # Cached parsed project data
|-- parsed_projects.json          # Cached parsed project data
"""
    add_code_block(doc, dir_structure.strip())

    doc.add_page_break()

    # ══════════════════════════════════════════════════════════════════════════
    # 10. API REFERENCE
    # ══════════════════════════════════════════════════════════════════════════
    add_styled_heading(doc, '12. API Reference', level=1)

    add_styled_heading(doc, 'POST /api/chat', level=2)
    add_styled_paragraph(doc, 'Processes a natural language query and returns a RAG-generated response.', font_size=11)
    add_table_from_data(doc,
        headers=["Field", "Type", "Description"],
        rows=[
            ["Request Body", "JSON", '{"query": "string"}'],
            ["Response: answer", "string", "Markdown-formatted response from LLM or fallback"],
            ["Response: sources", "array", "Array of metadata objects for matched projects"],
        ]
    )

    add_styled_heading(doc, 'GET /api/projects', level=2)
    add_styled_paragraph(doc, 'Returns metadata for all 100 projects stored in ChromaDB.', font_size=11)
    add_table_from_data(doc,
        headers=["Field", "Type", "Description"],
        rows=[
            ["Response: projects", "array", "Array of all project metadata objects"],
            ["Each object", "JSON", "Contains: id, name, domain, team_size, duration, technologies, problem, solution, outcomes, project_type, slides"],
        ]
    )

    add_styled_heading(doc, 'GET /', level=2)
    add_styled_paragraph(doc, 'Serves the frontend index.html file.', font_size=11)

    # ══════════════════════════════════════════════════════════════════════════
    # SAVE
    # ══════════════════════════════════════════════════════════════════════════
    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), OUTPUT_FILE)
    doc.save(output_path)
    print(f"\n{'='*60}")
    print(f"Documentation generated successfully!")
    print(f"Output: {output_path}")
    print(f"{'='*60}")
    return output_path


if __name__ == "__main__":
    generate_document()
