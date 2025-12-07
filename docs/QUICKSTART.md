# Quick Start Guide

## Prerequisites Check

Before starting, ensure you have:

```bash
# Check Python version (need 3.9+)
python --version

# Check Node.js version (need 18+)
node --version

# Check FFmpeg installation
ffmpeg -version
```

If FFmpeg is not installed:
- **macOS**: `brew install ffmpeg`
- **Ubuntu**: `sudo apt install ffmpeg`
- **Windows**: Download from ffmpeg.org

## 5-Minute Setup

### Terminal 1: Backend

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
source venv/bin/activate  # macOS/Linux
# OR
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Start server
python -m uvicorn app.main:app --reload
```

Backend running at: http://localhost:8000
API docs at: http://localhost:8000/docs

### Terminal 2: Frontend

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

Frontend running at: http://localhost:3000

## First Use Workflow

### 1. Create Your First Game (1 min)

1. Open http://localhost:3000
2. Click **Games** in navigation
3. Click **+ New Game**
4. Fill in:
   - Title: "Championship Game"
   - Team 1: "Lakers"
   - Team 2: "Warriors"
   - Date: Today's date
5. Click **Create Game**

### 2. Upload Video (2 min)

1. Click on your game
2. Click **Upload Game Video**
3. Select a basketball game video
4. Wait for upload to complete

### 3. Add Players (2 min)

1. Click **+ Add Player** for each player
2. Example:
   - Name: "LeBron James"
   - Number: "23"
   - Team: "Lakers"
3. Repeat for all players (at least 2-3 for testing)

### 4. Tag Events (5 min)

1. Click **🏷️ Tag Events**
2. Video player opens
3. For each play:
   - Play video, pause at the event moment
   - Select player from dropdown
   - Click event type (e.g., "2PT Made")
   - Click **Tag Event**
4. Tag at least 5-10 events

### 5. View Stats (1 min)

1. Go back to game detail page
2. See automatically calculated:
   - Team scores
   - Player statistics
   - Shooting percentages

### 6. Generate Reel (3 min)

1. Click **🎬 Generate Reel**
2. Select:
   - Player: Choose a player
   - Aspect Ratio: "9:16"
   - Max Clips: 5
3. Click **Generate Reel**
4. Wait for processing
5. Go to **Reels** page
6. Click **Download**

## Example Test Data

Use these for testing:

**Game:**
- Title: "Summer League Final"
- Team 1: "Red Dragons"
- Team 2: "Blue Eagles"

**Players (Team 1):**
- #10 Michael Chen
- #23 Sarah Johnson
- #7 David Kim

**Players (Team 2):**
- #15 Emma Wilson
- #32 James Brown
- #8 Lisa Garcia

**Tag some events:**
- 0:30 - Michael Chen - 2PT Made
- 1:15 - Sarah Johnson - 3PT Made
- 2:00 - Emma Wilson - Rebound
- 2:30 - David Kim - Assist
- 3:00 - James Brown - Block

Then generate a reel for any player!

## Common Issues

**"Module not found" errors:**
```bash
# Backend
pip install -r requirements.txt

# Frontend
npm install
```

**Database errors:**
```bash
# Reset database
rm basketball_analysis.db
# Restart backend - it will recreate
```

**Video won't play:**
- Check FFmpeg is installed: `ffmpeg -version`
- Ensure video format is MP4, MOV, AVI, or MKV
- Try converting: `ffmpeg -i input.mov output.mp4`

**Port already in use:**
```bash
# Backend: Change port
uvicorn app.main:app --reload --port 8001

# Frontend: Change in vite.config.js
server: { port: 3001 }
```

## Next Steps

- Read full [README.md](../README.md) for detailed documentation
- Explore API docs at http://localhost:8000/docs
- Customize reel overlays in `backend/app/services/reel_generator.py`
- Add your own styling in `frontend/src/index.css`

Happy analyzing! 🏀
