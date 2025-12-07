# 🏀 Basketball Video Analysis & Reel Generator

An MVP application that analyzes basketball game videos, extracts player and team statistics, and automatically generates highlight reels for each player.

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Setup](#setup)
- [Usage](#usage)
- [API Documentation](#api-documentation)
- [Roadmap](#roadmap)

## 🎯 Overview

This project helps coaches, players, and analysts:
- Upload and analyze basketball game footage
- Manually tag key events (shots, rebounds, assists, etc.)
- Automatically aggregate player and team statistics
- Generate professional highlight reels with overlays
- Export reels in multiple formats (9:16 for social media, 16:9 for YouTube)

### Phase 1: Manual Tagging MVP (CURRENT)

✅ Video upload and storage
✅ Manual event tagging interface
✅ Automatic stats aggregation
✅ Highlight reel generation with overlays

### Future Phases

- **Phase 2**: AI-assisted tagging (computer vision suggests events, human confirms)
- **Phase 3**: Full automation with minimal human intervention

## ✨ Features

### 📹 Video Processing
- Support for multiple video formats (MP4, MOV, AVI, MKV)
- Phone recordings, broadcast footage, overhead cameras
- Automatic metadata extraction
- Up to 5GB file size support

### 🏷️ Event Tagging
- Intuitive video player interface
- Click-to-tag at current timestamp
- Supported events:
  - 2-point shots (made/missed)
  - 3-point shots (made/missed)
  - Rebounds
  - Assists
  - Steals
  - Blocks
  - Turnovers

### 📊 Statistics Engine
- Automatic aggregation from tagged events
- Per-player stats:
  - Points, FG%, 3P%
  - Rebounds, Assists, Steals, Blocks
  - Turnovers
- Team-level statistics
- Real-time updates as events are tagged

### 🎬 Reel Generator
- Player-specific or team highlight reels
- Multiple aspect ratios:
  - 9:16 (Instagram Reels, TikTok, Stories)
  - 16:9 (YouTube, standard video)
  - 1:1 (Instagram feed)
- Customizable overlay styles:
  - Modern (bold graphics, player badges)
  - Minimal (clean, simple overlays)
  - Classic (sports broadcast style)
- Smart event prioritization (scoring plays first)
- Configurable clip duration and transitions

## 🏗️ Architecture

```
basketball-analysis/
├── backend/                 # Python FastAPI backend
│   ├── app/
│   │   ├── api/            # API endpoints
│   │   │   ├── games.py    # Game management
│   │   │   ├── events.py   # Event tagging
│   │   │   ├── reels.py    # Reel generation
│   │   │   └── stats.py    # Statistics
│   │   ├── core/           # Core configurations
│   │   │   └── database.py # Database setup
│   │   ├── models/         # Data models
│   │   │   ├── schemas.py  # SQLAlchemy models
│   │   │   └── pydantic_models.py # Request/response models
│   │   ├── services/       # Business logic
│   │   │   ├── reel_generator.py   # Video processing
│   │   │   ├── video_processor.py  # Upload handling
│   │   │   └── stats_engine.py     # Stats aggregation
│   │   └── main.py         # FastAPI app
│   └── requirements.txt
│
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/    # Reusable components
│   │   ├── pages/         # Page components
│   │   │   ├── HomePage.jsx
│   │   │   ├── GamesPage.jsx
│   │   │   ├── GameDetailPage.jsx
│   │   │   ├── TaggingInterface.jsx
│   │   │   └── ReelsPage.jsx
│   │   ├── App.jsx        # Main app component
│   │   └── main.jsx       # Entry point
│   └── package.json
│
├── uploads/               # Uploaded videos
├── outputs/              # Generated reels
│   ├── reels/
│   └── thumbnails/
└── README.md
```

### Tech Stack

**Backend:**
- FastAPI (Python web framework)
- SQLAlchemy + SQLite (database)
- MoviePy (video processing)
- OpenCV (video analysis)
- Pillow (image processing)

**Frontend:**
- React 18
- Vite (build tool)
- TailwindCSS (styling)
- React Query (data fetching)
- React Router (navigation)
- Axios (HTTP client)

## 🚀 Setup

### Prerequisites

- Python 3.9 or higher
- Node.js 18 or higher
- FFmpeg (required for video processing)

#### Install FFmpeg

**macOS:**
```bash
brew install ffmpeg
```

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install ffmpeg
```

**Windows:**
Download from [ffmpeg.org](https://ffmpeg.org/download.html) and add to PATH

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the backend server:
```bash
python -m uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`
API documentation: `http://localhost:8000/docs`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## 📖 Usage

### 1. Create a Game

1. Navigate to **Games** page
2. Click **+ New Game**
3. Enter game details:
   - Game title
   - Team names
   - Game date
4. Click **Create Game**

### 2. Upload Video

1. Go to the game detail page
2. Click **Upload Game Video**
3. Select video file (MP4, MOV, AVI, or MKV)
4. Wait for upload to complete

### 3. Add Players

1. On game detail page, click **+ Add Player**
2. Enter player details:
   - Name
   - Jersey number (optional)
   - Team
3. Repeat for all players

### 4. Tag Events

1. Click **🏷️ Tag Events** button
2. Video player interface will open
3. For each play:
   - Play/pause video to find the event
   - Select the player from dropdown
   - Click the event type button
   - Add optional notes
   - Click **Tag Event**
4. Tagged events appear in the sidebar
5. Click any event to jump to that timestamp
6. Delete events by clicking the ✕ button

### 5. View Statistics

1. Return to game detail page
2. View automatically calculated stats:
   - Team totals (points, rebounds, assists, etc.)
   - Individual player statistics
   - Shooting percentages

### 6. Generate Highlight Reel

1. Click **🎬 Generate Reel** button
2. Configure reel settings:
   - Select player (or leave empty for team reel)
   - Choose aspect ratio (9:16, 16:9, or 1:1)
   - Set maximum number of clips
3. Click **Generate Reel**
4. Wait for processing (may take a few minutes)
5. Download from **Reels** page

## 📚 API Documentation

### Games

- `POST /games/` - Create a new game
- `GET /games/` - List all games
- `GET /games/{id}` - Get game details
- `POST /games/{id}/upload-video` - Upload game video
- `POST /games/{id}/players` - Add player to game
- `DELETE /games/{id}` - Delete game

### Events

- `POST /events/` - Create tagged event
- `GET /events/` - List events (filter by game/player)
- `PUT /events/{id}` - Update event
- `DELETE /events/{id}` - Delete event
- `POST /events/bulk` - Create multiple events

### Statistics

- `GET /stats/games/{id}` - Get game statistics
- `GET /stats/players/{id}` - Get player statistics
- `GET /stats/games/{id}/leaderboard` - Get stat leaderboard

### Reels

- `POST /reels/generate` - Generate highlight reel
- `GET /reels/` - List generated reels
- `GET /reels/{id}/download` - Download reel file
- `DELETE /reels/{id}` - Delete reel

Full API documentation available at: `http://localhost:8000/docs` (when backend is running)

## 🎨 Reel Customization

### Aspect Ratios

- **9:16 (Vertical)**: Perfect for Instagram Reels, TikTok, Stories
- **16:9 (Horizontal)**: YouTube, standard video platforms
- **1:1 (Square)**: Instagram feed posts

### Overlay Styles

**Modern**: Bold graphics with background bars, player badges, point callouts
**Minimal**: Clean, simple text overlays
**Classic**: Traditional sports broadcast styling

### Configuration Options

```python
ReelConfig(
    aspect_ratio=AspectRatio.VERTICAL,  # 9:16, 16:9, or 1:1
    clip_duration_before=3.0,  # seconds before event
    clip_duration_after=2.0,   # seconds after event
    overlay_style="modern",     # modern, minimal, or classic
    max_clips=10,              # limit number of clips
    sort_by_importance=True,   # prioritize scoring plays
)
```

## 🗺️ Roadmap

### Phase 2: AI-Assisted Tagging (Future)
- Computer vision for automatic event detection
- Shot detection using pose estimation
- Player tracking and identification
- Human-in-the-loop confirmation workflow

### Phase 3: Full Automation (Future)
- End-to-end automatic analysis
- Advanced ML models for event classification
- Multi-camera angle support
- Real-time processing

### Additional Features
- Video trimming and editing tools
- Custom overlay templates
- Background music for reels
- Advanced analytics and heat maps
- Export to PDF reports
- Mobile app for on-the-go tagging

## 🤝 Contributing

This is currently a Phase 1 MVP. Future phases will include AI-powered features and full automation.

## 📄 License

MIT License - feel free to use this for your basketball analysis needs!

## 🐛 Troubleshooting

### Video won't upload
- Check file size (max 5GB)
- Ensure format is supported (MP4, MOV, AVI, MKV)
- Verify FFmpeg is installed: `ffmpeg -version`

### Reel generation fails
- Ensure all players have tagged events
- Check backend logs for detailed error messages
- Verify video file is accessible

### Database issues
- Delete `basketball_analysis.db` to reset
- Backend will recreate on next startup

## 📞 Support

For issues and questions, please open an issue on GitHub.

---

Built with ❤️ for the basketball community
