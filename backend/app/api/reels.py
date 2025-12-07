"""
API endpoints for reel generation
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List
import os

from ..core.database import get_db
from ..models.schemas import Game, Player, Event, Reel
from ..models.pydantic_models import ReelGenerateRequest, ReelResponse
from ..services.reel_generator import (
    ReelGenerator,
    ReelConfig,
    AspectRatio,
    TaggedEvent,
    EventType as ReelEventType,
)
from ..services.stats_engine import StatsEngine

router = APIRouter(prefix="/reels", tags=["reels"])
reel_generator = ReelGenerator()


def convert_event_type(db_event_type: str) -> ReelEventType:
    """Convert database event type to reel generator event type"""
    mapping = {
        "2pt_made": ReelEventType.SHOT_MADE_2PT,
        "3pt_made": ReelEventType.SHOT_MADE_3PT,
        "2pt_missed": ReelEventType.SHOT_MISSED_2PT,
        "3pt_missed": ReelEventType.SHOT_MISSED_3PT,
        "rebound": ReelEventType.REBOUND,
        "assist": ReelEventType.ASSIST,
        "steal": ReelEventType.STEAL,
        "block": ReelEventType.BLOCK,
        "turnover": ReelEventType.TURNOVER,
    }
    return mapping.get(db_event_type, ReelEventType.REBOUND)


@router.post("/generate", response_model=ReelResponse, status_code=201)
async def generate_reel(
    request: ReelGenerateRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Generate a highlight reel for a player or team"""

    # Validate game exists
    game = db.query(Game).filter(Game.id == request.game_id).first()
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    if not game.video_path or not os.path.exists(game.video_path):
        raise HTTPException(status_code=400, detail="Game video not found")

    # Determine if player or team reel
    if request.player_name and not request.team_name:
        # Player reel
        player = db.query(Player).filter(
            Player.game_id == request.game_id,
            Player.name == request.player_name
        ).first()

        if not player:
            raise HTTPException(status_code=404, detail="Player not found")

        # Get player events
        stats_engine = StatsEngine(db)
        db_events = stats_engine.get_player_highlights(player.id)

        team_name = player.team_name

    elif request.team_name and not request.player_name:
        # Team reel
        stats_engine = StatsEngine(db)
        db_events = stats_engine.get_team_highlights(
            request.game_id,
            request.team_name,
            max_events=request.max_clips or 20
        )
        team_name = request.team_name

    else:
        raise HTTPException(
            status_code=400,
            detail="Must specify either player_name or team_name, not both"
        )

    if not db_events:
        raise HTTPException(
            status_code=400,
            detail="No events found for reel generation"
        )

    # Convert events to TaggedEvent format
    tagged_events = []
    for event in db_events:
        player = db.query(Player).filter(Player.id == event.player_id).first()
        tagged_events.append(
            TaggedEvent(
                timestamp=event.timestamp,
                player_name=player.name,
                player_number=player.number,
                event_type=convert_event_type(event.event_type.value),
                points=event.points,
                team_name=player.team_name,
            )
        )

    # Create reel config
    aspect_ratio_map = {
        "9:16": AspectRatio.VERTICAL,
        "16:9": AspectRatio.HORIZONTAL,
        "1:1": AspectRatio.SQUARE,
    }

    config = ReelConfig(
        aspect_ratio=aspect_ratio_map[request.aspect_ratio],
        clip_duration_before=request.clip_duration_before,
        clip_duration_after=request.clip_duration_after,
        overlay_style=request.overlay_style,
        max_clips=request.max_clips,
    )

    # Generate reel
    try:
        if request.player_name:
            output_path = reel_generator.generate_player_reel(
                video_path=game.video_path,
                player_name=request.player_name,
                events=tagged_events,
                config=config,
            )
        else:
            output_path = reel_generator.generate_team_reel(
                video_path=game.video_path,
                team_name=request.team_name,
                events=tagged_events,
                config=config,
            )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Reel generation failed: {str(e)}"
        )

    # Extract metadata from generated reel
    from moviepy.editor import VideoFileClip
    with VideoFileClip(output_path) as clip:
        duration = clip.duration

    # Save reel record to database
    reel = Reel(
        game_id=request.game_id,
        player_name=request.player_name,
        team_name=team_name,
        file_path=output_path,
        aspect_ratio=request.aspect_ratio,
        duration=duration,
        clip_count=len(tagged_events[:request.max_clips]) if request.max_clips else len(tagged_events),
    )

    db.add(reel)
    db.commit()
    db.refresh(reel)

    return reel


@router.get("/", response_model=List[ReelResponse])
async def list_reels(
    game_id: int = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List generated reels"""

    query = db.query(Reel)

    if game_id:
        query = query.filter(Reel.game_id == game_id)

    reels = query.order_by(Reel.created_at.desc()).offset(skip).limit(limit).all()
    return reels


@router.get("/{reel_id}", response_model=ReelResponse)
async def get_reel(reel_id: int, db: Session = Depends(get_db)):
    """Get reel details"""

    reel = db.query(Reel).filter(Reel.id == reel_id).first()
    if not reel:
        raise HTTPException(status_code=404, detail="Reel not found")

    return reel


@router.get("/{reel_id}/download")
async def download_reel(reel_id: int, db: Session = Depends(get_db)):
    """Download reel video file"""

    reel = db.query(Reel).filter(Reel.id == reel_id).first()
    if not reel:
        raise HTTPException(status_code=404, detail="Reel not found")

    if not os.path.exists(reel.file_path):
        raise HTTPException(status_code=404, detail="Reel file not found")

    filename = os.path.basename(reel.file_path)
    return FileResponse(
        path=reel.file_path,
        media_type="video/mp4",
        filename=filename
    )


@router.delete("/{reel_id}", status_code=204)
async def delete_reel(reel_id: int, db: Session = Depends(get_db)):
    """Delete a reel"""

    reel = db.query(Reel).filter(Reel.id == reel_id).first()
    if not reel:
        raise HTTPException(status_code=404, detail="Reel not found")

    # Delete file
    if os.path.exists(reel.file_path):
        os.remove(reel.file_path)

    db.delete(reel)
    db.commit()

    return None
