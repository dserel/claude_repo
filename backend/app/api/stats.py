"""
API endpoints for statistics
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from ..core.database import get_db
from ..models.schemas import Game, Player, PlayerStats
from ..models.pydantic_models import PlayerStatsResponse, StatsAggregateResponse
from ..services.stats_engine import StatsEngine

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/games/{game_id}", response_model=StatsAggregateResponse)
async def get_game_stats(game_id: int, db: Session = Depends(get_db)):
    """Get aggregated statistics for a game"""

    game = db.query(Game).filter(Game.id == game_id).first()
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    stats_engine = StatsEngine(db)
    stats = stats_engine.calculate_game_stats(game_id)

    # Convert to response format
    player_stats = []
    for ps in stats['player_stats']:
        player_stats.append(PlayerStatsResponse(**ps))

    return StatsAggregateResponse(
        game_id=game_id,
        team_stats=stats['team_stats'],
        player_stats=player_stats
    )


@router.get("/players/{player_id}", response_model=PlayerStatsResponse)
async def get_player_stats(player_id: int, db: Session = Depends(get_db)):
    """Get statistics for a specific player"""

    player = db.query(Player).filter(Player.id == player_id).first()
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")

    stats_engine = StatsEngine(db)
    stats = stats_engine.calculate_player_stats(player_id)

    return PlayerStatsResponse(
        player_id=player.id,
        player_name=player.name,
        points=stats.points,
        shots_made_2pt=stats.shots_made_2pt,
        shots_missed_2pt=stats.shots_missed_2pt,
        shots_made_3pt=stats.shots_made_3pt,
        shots_missed_3pt=stats.shots_missed_3pt,
        rebounds=stats.rebounds,
        assists=stats.assists,
        steals=stats.steals,
        blocks=stats.blocks,
        turnovers=stats.turnovers,
        field_goal_percentage=stats.field_goal_percentage,
        three_point_percentage=stats.three_point_percentage,
    )


@router.get("/games/{game_id}/leaderboard")
async def get_leaderboard(
    game_id: int,
    stat_type: str = "points",
    db: Session = Depends(get_db)
):
    """Get player leaderboard for a specific stat"""

    game = db.query(Game).filter(Game.id == game_id).first()
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    valid_stats = [
        "points", "rebounds", "assists", "steals", "blocks",
        "field_goal_percentage", "three_point_percentage"
    ]

    if stat_type not in valid_stats:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid stat_type. Must be one of: {', '.join(valid_stats)}"
        )

    stats_engine = StatsEngine(db)
    leaderboard = stats_engine.get_leaderboard(game_id, stat_type)

    return {
        "game_id": game_id,
        "stat_type": stat_type,
        "leaderboard": leaderboard
    }


@router.post("/players/{player_id}/recalculate")
async def recalculate_player_stats(player_id: int, db: Session = Depends(get_db)):
    """Manually trigger stats recalculation for a player"""

    player = db.query(Player).filter(Player.id == player_id).first()
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")

    stats_engine = StatsEngine(db)
    stats = stats_engine.calculate_player_stats(player_id)

    return {
        "message": "Stats recalculated successfully",
        "player_id": player_id,
        "points": stats.points
    }


@router.post("/games/{game_id}/recalculate")
async def recalculate_game_stats(game_id: int, db: Session = Depends(get_db)):
    """Manually trigger stats recalculation for entire game"""

    game = db.query(Game).filter(Game.id == game_id).first()
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    stats_engine = StatsEngine(db)
    stats = stats_engine.calculate_game_stats(game_id)

    return {
        "message": "Game stats recalculated successfully",
        "game_id": game_id,
        "player_count": len(stats['player_stats']),
        "team_stats": stats['team_stats']
    }
