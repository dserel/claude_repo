"""
Pydantic models for API request/response validation
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from enum import Enum


class EventTypeEnum(str, Enum):
    """Basketball event types"""
    SHOT_MADE_2PT = "2pt_made"
    SHOT_MADE_3PT = "3pt_made"
    SHOT_MISSED_2PT = "2pt_missed"
    SHOT_MISSED_3PT = "3pt_missed"
    REBOUND = "rebound"
    ASSIST = "assist"
    STEAL = "steal"
    BLOCK = "block"
    TURNOVER = "turnover"


class AspectRatioEnum(str, Enum):
    """Supported aspect ratios"""
    VERTICAL = "9:16"
    HORIZONTAL = "16:9"
    SQUARE = "1:1"


# === Request Models ===

class GameCreate(BaseModel):
    """Request model for creating a game"""
    title: str = Field(..., min_length=1, max_length=200)
    date: datetime
    team1_name: str = Field(..., min_length=1, max_length=100)
    team2_name: str = Field(..., min_length=1, max_length=100)


class PlayerCreate(BaseModel):
    """Request model for creating a player"""
    name: str = Field(..., min_length=1, max_length=100)
    number: Optional[str] = Field(None, max_length=10)
    team_name: str = Field(..., min_length=1, max_length=100)


class EventCreate(BaseModel):
    """Request model for creating an event"""
    player_id: int
    timestamp: float = Field(..., ge=0)
    event_type: EventTypeEnum
    points: int = Field(default=0, ge=0)
    notes: Optional[str] = None


class ReelGenerateRequest(BaseModel):
    """Request model for generating a reel"""
    game_id: int
    player_name: Optional[str] = None  # None for team reel
    team_name: Optional[str] = None
    aspect_ratio: AspectRatioEnum = AspectRatioEnum.VERTICAL
    max_clips: Optional[int] = Field(None, ge=1, le=50)
    clip_duration_before: float = Field(default=3.0, ge=0.5, le=10.0)
    clip_duration_after: float = Field(default=2.0, ge=0.5, le=10.0)
    overlay_style: str = Field(default="modern", pattern="^(modern|minimal|classic)$")


# === Response Models ===

class PlayerResponse(BaseModel):
    """Response model for player data"""
    id: int
    game_id: int
    name: str
    number: Optional[str]
    team_name: str
    created_at: datetime

    class Config:
        from_attributes = True


class EventResponse(BaseModel):
    """Response model for event data"""
    id: int
    game_id: int
    player_id: int
    timestamp: float
    event_type: EventTypeEnum
    points: int
    notes: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class PlayerStatsResponse(BaseModel):
    """Response model for player statistics"""
    player_id: int
    player_name: str
    points: int
    shots_made_2pt: int
    shots_missed_2pt: int
    shots_made_3pt: int
    shots_missed_3pt: int
    rebounds: int
    assists: int
    steals: int
    blocks: int
    turnovers: int
    field_goal_percentage: float
    three_point_percentage: float

    class Config:
        from_attributes = True


class GameResponse(BaseModel):
    """Response model for game data"""
    id: int
    title: str
    date: datetime
    team1_name: str
    team2_name: str
    video_path: str
    video_duration: Optional[float]
    video_width: Optional[int]
    video_height: Optional[int]
    video_fps: Optional[float]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class GameDetailResponse(GameResponse):
    """Detailed game response with players and events"""
    players: List[PlayerResponse]
    event_count: int


class ReelResponse(BaseModel):
    """Response model for reel data"""
    id: int
    game_id: int
    player_name: Optional[str]
    team_name: Optional[str]
    file_path: str
    aspect_ratio: str
    duration: Optional[float]
    clip_count: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True


class VideoUploadResponse(BaseModel):
    """Response model for video upload"""
    file_path: str
    original_filename: str
    file_size: int
    duration: float
    width: int
    height: int
    fps: float
    aspect_ratio: str


class StatsAggregateResponse(BaseModel):
    """Aggregated stats for entire game"""
    game_id: int
    team_stats: dict
    player_stats: List[PlayerStatsResponse]
