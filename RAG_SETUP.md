# RAG Integration Setup Guide

## ✅ What's Done

1. ✅ RAG system files copied to `backend/rag_integration/rag_system/`
2. ✅ All Python dependencies installed
3. ✅ RAG wrapper created
4. ✅ Integration with LLM engine
5. ✅ API endpoints for file uploads
6. ✅ Configuration added to `.env`

## 🐳 Starting Required Services

The RAG system needs **Neo4j** (knowledge graph) and **Qdrant** (vector database) running.

### Option 1: Using Docker (Easiest)

1. **Start Docker Desktop** on your Mac

2. **Start services:**
   ```bash
   cd /Users/devanshthakkar/voice_agent
   docker-compose up -d
   ```

3. **Wait for services to start** (about 30 seconds):
   ```bash
   docker ps  # Should show neo4j and qdrant containers
   ```

4. **Verify services:**
   - Neo4j: http://localhost:7474 (username: neo4j, password: multimodal_rag_2024)
   - Qdrant: http://localhost:6333

### Option 2: Install Services Manually

See your original RAG project README for manual installation.

## 📝 Configuration

Your `.env` file now has:
- Neo4j: `bolt://localhost:7687` (user: neo4j, password: multimodal_rag_2024)
- Qdrant: `localhost:6333`

## 🧪 Testing

After starting Docker services:

```bash
# Restart backend
cd /Users/devanshthakkar/voice_agent/backend
source ../venv/bin/activate
python main.py

# Check RAG status
curl http://localhost:8000/rag/status

# Upload a file
curl -X POST http://localhost:8000/rag/upload \
  -F "file=@document.pdf"
```

## 🎯 How It Works

1. **Upload files** → Ingested into RAG system
2. **Ask questions via voice** → RAG retrieves relevant context
3. **LLM generates response** → Uses both conversation + RAG context

## ⚠️ If Services Aren't Running

The voice agent will work **perfectly fine** without RAG - it just won't have access to uploaded documents. RAG is optional!

---

**Next Step:** Start Docker Desktop and run `docker-compose up -d` in the voice_agent directory!








