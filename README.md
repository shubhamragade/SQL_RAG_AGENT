# AI Data Tooling MVP

A full-stack AI-powered data tooling application with **RAG Agent** (document-based Q&A) and **SQL Agent** (natural language database queries). Built with React + TypeScript frontend and FastAPI backend.

## 🚀 Features

- **Unified Chat Interface**: Ask questions in natural language
- **RAG Agent**: Query uploaded documents (PDF, TXT, DOCX) using FAISS vector search
- **SQL Agent**: Generate and execute SQL queries against MySQL
- **Smart Routing**: Automatically routes queries to the appropriate agent
- **Multiple Output Formats**: Text, tables, and interactive charts
- **Document Ingestion**: Upload documents directly through the UI
- **Read-Only Safety**: SQL queries are validated to prevent destructive operations

## 📋 Technology Stack

### Backend
- **Framework**: FastAPI
- **LLM**: Azure OpenAI (GPT-4/GPT-3.5)
- **Vector Store**: FAISS (local)
- **Database**: MySQL
- **LangChain**: For RAG orchestration

### Frontend
- **Framework**: React 18 + Vite
- **Language**: TypeScript
- **Charts**: Recharts
- **Styling**: CSS Modules

## 🏗️ Project Structure

```
SQL_RAG_AGENT/
├── Backend/
│   ├── app/
│   │   ├── agents/
│   │   │   ├── rag_agent.py          # RAG implementation
│   │   │   ├── sql_agent.py          # SQL generation & execution
│   │   │   ├── document_processor.py # Document chunking
│   │   │   └── sql_validator.py      # SQL safety checks
│   │   ├── routers/
│   │   │   ├── query_router.py       # Unified query endpoint
│   │   │   ├── rag_router.py         # Document upload
│   │   │   └── sql_router.py         # Schema introspection
│   │   ├── config.py                 # Settings management
│   │   ├── database.py               # MySQL connection
│   │   ├── llm_client.py             # Azure OpenAI client
│   │   └── schemas.py                # Pydantic models
│   ├── main.py                       # FastAPI app entry
│   ├── requirements.txt
│   ├── setup_db.sql                  # Sample database schema
│   └── .env
├── Frontend/
│   ├── src/
│   │   ├── api/
│   │   │   └── api.ts                # API client
│   │   ├── components/
│   │   │   ├── ChatInput.tsx
│   │   │   ├── ResultRenderer.tsx
│   │   │   ├── TextResult.tsx
│   │   │   ├── TableResult.tsx
│   │   │   └── ChartResult.tsx
│   │   ├── pages/
│   │   │   └── ChatPage.tsx          # Main chat UI
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── vite.config.ts
└── README.md
```

## 📦 Prerequisites

1. **Python 3.11+**
2. **Node.js 18+** and npm
3. **MySQL 8.0+** (running locally or remotely)
4. **Azure OpenAI account** with API access

## ⚙️ Setup Instructions

### 1. MySQL Setup

See [MYSQL_SETUP.md](MYSQL_SETUP.md) for detailed instructions.

Quick start:
1. Install MySQL Server.
2. Create specific user or use root.
3. Use the Python setup script (see step 2 below) to create the database and schema.

### 2. Backend Setup

```bash
cd Backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run Database Setup
python setup_database.py
```

### 3. Configure Environment Variables

The `.env` file is already configured with your Azure OpenAI credentials. Update MySQL settings if needed:

```env
# MySQL Configuration (update if needed)
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_DB=ai_tooling
MYSQL_USER=root
MYSQL_PASSWORD=your_password_here
```

### 4. Frontend Setup

```bash
cd Frontend

# Install dependencies
npm install
```

## 🚀 Running the Application

### Terminal 1: Start Backend

```bash
cd Backend
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

python main.py
```

Backend will run on: `http://localhost:8000`
API Documentation: `http://localhost:8000/docs`

### Terminal 2: Start Frontend

```bash
cd Frontend

npm run dev
```

Frontend will run on: `http://localhost:5173`

## 📖 Usage Guide

### 1. Upload Documents (RAG Agent)

1. Click **"📄 Upload Document"** button
2. Select a PDF, TXT, or DOCX file
3. Wait for ingestion confirmation

### 2. Ask Questions

Type queries in the chat input. The system automatically routes to the right agent:

**RAG Agent Examples:**
- "Summarize the uploaded document"
- "What does the document say about X?"
- "Explain the key points in the file"

**SQL Agent Examples:**
- "Show me all users"
- "List the top 5 products by price"
- "How many orders are pending?"
- "Show total sales by product as a chart"

### 3. View Results

- **Text**: Markdown-formatted answers
- **Table**: Sortable, paginated data tables
- **Chart**: Interactive bar, line, or pie charts

## 🔌 API Endpoints

### Unified Query
```http
POST /api/query
Content-Type: application/json

{
  "query": "Show me all users",
  "output_format": "table"  // optional: "text", "table", "chart"
}
```

### Document Ingestion
```http
POST /api/rag/ingest
Content-Type: multipart/form-data

file: <PDF/TXT/DOCX file>
```

### Database Schema
```http
GET /api/sql/schema
```

### Health Check
```http
GET /api/health
```

## 🧪 Testing the MVP

### Test RAG Agent

1. Upload a sample document (e.g., a PDF about a topic)
2. Ask: "What is the main topic of this document?"
3. Verify: Response includes information from the document

### Test SQL Agent

1. Ask: "Show me all users"
2. Verify: Returns table with user data
3. Ask: "Show product sales as a bar chart"
4. Verify: Returns interactive chart

### Test Safety

1. Try: "DELETE all users"
2. Verify: Query is blocked with error message

## 🛠️ Troubleshooting

### Database Connection Error

```
Error: Database unavailable
```

**Solution**:
- Verify MySQL is running
- Check credentials in `.env`
- Run `python setup_database.py` again to verify connections

### FAISS Index Error

```
Error: No documents have been ingested
```

**Solution**: Upload a document first using the "Upload Document" button

### Azure OpenAI Error

```
401 Unauthorized
```

**Solution**:
- Verify `AZURE_OPENAI_API_KEY` in `.env`
- Check endpoint and deployment name

### Frontend Cannot Connect

```
Network Error
```

**Solution**:
- Ensure backend is running on port 8000
- Check CORS settings in `Backend/main.py`

## 📊 Architecture Diagram

```
┌─────────────────┐
│  React Frontend │
│  (Port 5173)    │
└────────┬────────┘
         │ HTTP
         ▼
┌─────────────────────────────────┐
│      FastAPI Backend            │
│      (Port 8000)                │
│                                 │
│  ┌──────────────────────────┐  │
│  │   Query Router           │  │
│  │   (Keyword-based)        │  │
│  └─────────┬────────────────┘  │
│            │                    │
│     ┌──────┴──────┐            │
│     ▼             ▼             │
│  ┌────────┐  ┌──────────┐     │
│  │  RAG   │  │   SQL    │     │
│  │ Agent  │  │  Agent   │     │
│  └───┬────┘  └────┬─────┘     │
│      │            │            │
│      ▼            ▼            │
│  ┌────────┐  ┌──────────┐     │
│  │ FAISS  │  │  MySQL   │     │
│  │ Vector │  │ Database │     │
│  │ Store  │  │          │     │
│  └────────┘  └──────────┘     │
│         ▲                      │
│         │                      │
│    ┌────┴─────────┐           │
│    │ Azure OpenAI │           │
│    │   (GPT-4)    │           │
│    └──────────────┘           │
└─────────────────────────────────┘
```

## 🎯 Phase 2 Enhancements (Future)

- [ ] LLM-based query routing (instead of keywords)
- [ ] Chat history persistence
- [ ] User authentication
- [ ] Advanced SQL features (JOINs, aggregations)
- [ ] Document management (list, delete)
- [ ] Export results (CSV, JSON)
- [ ] Streaming responses
- [ ] Cost monitoring

## 📝 Notes

- **Vector Store**: FAISS index is stored in `Backend/data/faiss_index/`
- **Documents**: Uploaded files are processed and chunked (not stored permanently)
- **SQL Safety**: Only SELECT queries are allowed by default
- **Embeddings**: Uses Azure OpenAI `text-embedding-ada-002`

## 🤝 Contributing

This is an MVP. For production use, consider:
- Adding authentication
- Implementing rate limiting
- Using a production vector database (Pinecone, Weaviate)
- Adding comprehensive error handling
- Implementing logging and monitoring

## 📄 License

MIT License - feel free to use and modify!

---

**Built with** ❤️ **using React, FastAPI, LangChain, and Azure OpenAI**
