"""
API endpoints for game management
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from ..core.database import get_db
from ..models.schemas import Game, Player
from ..models.pydantic_models import (
    GameCreate,
    GameResponse,
    GameDetailResponse,
    PlayerCreate,
    PlayerResponse,
    VideoUploadResponse,
)
from ..services.video_processor import VideoProcessor

router = APIRouter(prefix="/games", tags=["games"])
video_processor = VideoProcessor()


@router.post("/", response_model=GameResponse, status_code=201)
async def create_game(game_data: GameCreate, db: Session = Depends(get_db)):
    """Create a new game record"""

    game = Game(
        title=game_data.title,
        date=game_data.date,
        team1_name=game_data.team1_name,
        team2_name=game_data.team2_name,
        video_path="",  # Will be set on video upload
    )

    db.add(game)
    db.commit()
    db.refresh(game)

    return game


@router.get("/", response_model=List[GameResponse])
async def list_games(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all games"""

    games = db.query(Game).offset(skip).limit(limit).all()
    return games


@router.get("/{game_id}", response_model=GameDetailResponse)
async def get_game(game_id: int, db: Session = Depends(get_db)):
    """Get detailed information about a game"""

    game = db.query(Game).filter(Game.id == game_id).first()
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    players = db.query(Player).filter(Player.game_id == game_id).all()
    event_count = len(game.events)

    return {
        **game.__dict__,
        "players": players,
        "event_count": event_count,
    }


@router.post("/{game_id}/upload-video", response_model=VideoUploadResponse)
async def upload_game_video(
    game_id: int,
    video: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload video file for a game"""

    game = db.query(Game).filter(Game.id == game_id).first()
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    if game.video_path and game.video_path != "":
        raise HTTPException(
            status_code=400,
            detail="Game already has a video. Delete the existing video first."
        )

    # Read and process video
    content = await video.read()
    metadata = await video_processor.process_upload(content, video.filename)

    # Update game with video metadata
    game.video_path = metadata['file_path']
    game.video_duration = metadata['duration']
    game.video_width = metadata['width']
    game.video_height = metadata['height']
    game.video_fps = metadata['fps']

    db.commit()
    db.refresh(game)

    return metadata


@router.post("/{game_id}/players", response_model=PlayerResponse, status_code=201)
async def add_player_to_game(
    game_id: int,
    player_data: PlayerCreate,
    db: Session = Depends(get_db)
):
    """Add a player to a game"""

    game = db.query(Game).filter(Game.id == game_id).first()
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    # Verify team name is valid
    if player_data.team_name not in [game.team1_name, game.team2_name]:
        raise HTTPException(
            status_code=400,
            detail=f"Team name must be either '{game.team1_name}' or '{game.team2_name}'"
        )

    player = Player(
        game_id=game_id,
        name=player_data.name,
        number=player_data.number,
        team_name=player_data.team_name,
    )

    db.add(player)
    db.commit()
    db.refresh(player)

    return player


@router.get("/{game_id}/players", response_model=List[PlayerResponse])
async def list_game_players(game_id: int, db: Session = Depends(get_db)):
    """List all players in a game"""

    game = db.query(Game).filter(Game.id == game_id).first()
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    players = db.query(Player).filter(Player.game_id == game_id).all()
    return players


@router.delete("/{game_id}", status_code=204)
async def delete_game(game_id: int, db: Session = Depends(get_db)):
    """Delete a game and all associated data"""

    game = db.query(Game).filter(Game.id == game_id).first()
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    # Delete associated video file if exists
    import os
    if game.video_path and os.path.exists(game.video_path):
        os.remove(game.video_path)

    db.delete(game)
    db.commit()

    return None
