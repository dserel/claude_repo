"""
API endpoints for event tagging
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from ..core.database import get_db
from ..models.schemas import Event, Game, Player, EventType
from ..models.pydantic_models import EventCreate, EventResponse
from ..services.stats_engine import StatsEngine
from ..services.video_processor import VideoProcessor

router = APIRouter(prefix="/events", tags=["events"])
video_processor = VideoProcessor()


@router.post("/", response_model=EventResponse, status_code=201)
async def create_event(event_data: EventCreate, db: Session = Depends(get_db)):
    """Create a new tagged event"""

    # Validate player exists
    player = db.query(Player).filter(Player.id == event_data.player_id).first()
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")

    # Validate timestamp
    game = db.query(Game).filter(Game.id == player.game_id).first()
    if game.video_duration and event_data.timestamp > game.video_duration:
        raise HTTPException(
            status_code=400,
            detail=f"Timestamp {event_data.timestamp}s exceeds video duration {game.video_duration}s"
        )

    # Auto-calculate points for made shots
    points = event_data.points
    if event_data.event_type == "2pt_made" and points == 0:
        points = 2
    elif event_data.event_type == "3pt_made" and points == 0:
        points = 3

    event = Event(
        game_id=player.game_id,
        player_id=event_data.player_id,
        timestamp=event_data.timestamp,
        event_type=EventType(event_data.event_type),
        points=points,
        notes=event_data.notes,
    )

    db.add(event)
    db.commit()
    db.refresh(event)

    # Update player stats
    stats_engine = StatsEngine(db)
    stats_engine.calculate_player_stats(player.id)

    return event


@router.get("/", response_model=List[EventResponse])
async def list_events(
    game_id: Optional[int] = None,
    player_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 1000,
    db: Session = Depends(get_db)
):
    """List events with optional filters"""

    query = db.query(Event)

    if game_id:
        query = query.filter(Event.game_id == game_id)
    if player_id:
        query = query.filter(Event.player_id == player_id)

    events = query.order_by(Event.timestamp).offset(skip).limit(limit).all()
    return events


@router.get("/{event_id}", response_model=EventResponse)
async def get_event(event_id: int, db: Session = Depends(get_db)):
    """Get a specific event"""

    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    return event


@router.put("/{event_id}", response_model=EventResponse)
async def update_event(
    event_id: int,
    event_data: EventCreate,
    db: Session = Depends(get_db)
):
    """Update an existing event"""

    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    # Update fields
    event.player_id = event_data.player_id
    event.timestamp = event_data.timestamp
    event.event_type = EventType(event_data.event_type)
    event.points = event_data.points
    event.notes = event_data.notes

    db.commit()
    db.refresh(event)

    # Recalculate stats
    stats_engine = StatsEngine(db)
    stats_engine.calculate_player_stats(event.player_id)

    return event


@router.delete("/{event_id}", status_code=204)
async def delete_event(event_id: int, db: Session = Depends(get_db)):
    """Delete an event"""

    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    player_id = event.player_id
    db.delete(event)
    db.commit()

    # Recalculate stats
    stats_engine = StatsEngine(db)
    stats_engine.calculate_player_stats(player_id)

    return None


@router.post("/bulk", response_model=List[EventResponse], status_code=201)
async def create_bulk_events(
    events_data: List[EventCreate],
    db: Session = Depends(get_db)
):
    """Create multiple events at once"""

    events = []
    player_ids = set()

    for event_data in events_data:
        # Validate player
        player = db.query(Player).filter(Player.id == event_data.player_id).first()
        if not player:
            raise HTTPException(
                status_code=404,
                detail=f"Player {event_data.player_id} not found"
            )

        # Auto-calculate points
        points = event_data.points
        if event_data.event_type == "2pt_made" and points == 0:
            points = 2
        elif event_data.event_type == "3pt_made" and points == 0:
            points = 3

        event = Event(
            game_id=player.game_id,
            player_id=event_data.player_id,
            timestamp=event_data.timestamp,
            event_type=EventType(event_data.event_type),
            points=points,
            notes=event_data.notes,
        )

        db.add(event)
        events.append(event)
        player_ids.add(player.id)

    db.commit()

    # Refresh all events
    for event in events:
        db.refresh(event)

    # Update stats for all affected players
    stats_engine = StatsEngine(db)
    for player_id in player_ids:
        stats_engine.calculate_player_stats(player_id)

    return events
