# 🚀 Setup Guide

## Quick Start (Recommended)

### macOS/Linux:
```bash
cd voice_agent
./start.sh
```

### Manual Setup:

### 1. Backend Setup

```bash
# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

**Important Notes:**
- First run will download Whisper model (~150MB for 'base' model)
- Make sure you have internet connection for initial setup
- On macOS, you might need: `brew install portaudio` (for pyaudio)

### 2. Frontend Setup

```bash
cd frontend
npm install
```

### 3. (Optional) OpenAI API Key

For full AI capabilities:

1. Get free credits at https://platform.openai.com
2. Copy `.env.example` to `.env`
3. Add your API key:
   ```
   OPENAI_API_KEY=sk-your-key-here
   ```

**The agent works without API key** - it will use local Whisper and a simple fallback for responses.

### 4. Run

**Terminal 1 - Backend:**
```bash
cd backend
python main.py
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

Then open: http://localhost:3000

## Troubleshooting

### "portaudio not found" (macOS)
```bash
brew install portaudio
pip install pyaudio
```

### "Whisper model download failed"
- Check internet connection
- Try smaller model: Edit `backend/stt_engine.py` and change `model_size="tiny"`

### "Microphone permission denied"
- Grant microphone access in browser settings
- Make sure you're using HTTPS or localhost (required for getUserMedia)

### "Module not found"
- Make sure virtual environment is activated
- Run `pip install -r requirements.txt` again

## System Requirements

- **Python**: 3.9 or higher
- **Node.js**: 16 or higher
- **RAM**: At least 2GB (for Whisper model)
- **Storage**: ~500MB for dependencies + models








