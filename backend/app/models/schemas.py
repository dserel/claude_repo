"""
Database models for basketball video analysis
"""

from datetime import datetime
from typing import Optional, List
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship, declarative_base
import enum

Base = declarative_base()


class EventType(str, enum.Enum):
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


class Game(Base):
    """Represents a basketball game"""
    __tablename__ = "games"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    date = Column(DateTime, nullable=False)
    team1_name = Column(String, nullable=False)
    team2_name = Column(String, nullable=False)
    video_path = Column(String, nullable=False, unique=True)
    video_duration = Column(Float)  # seconds
    video_width = Column(Integer)
    video_height = Column(Integer)
    video_fps = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    players = relationship("Player", back_populates="game")
    events = relationship("Event", back_populates="game")
    reels = relationship("Reel", back_populates="game")


class Player(Base):
    """Represents a player in a game"""
    __tablename__ = "players"

    id = Column(Integer, primary_key=True, index=True)
    game_id = Column(Integer, ForeignKey("games.id"), nullable=False)
    name = Column(String, nullable=False)
    number = Column(String, nullable=True)
    team_name = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    game = relationship("Game", back_populates="players")
    events = relationship("Event", back_populates="player")
    stats = relationship("PlayerStats", back_populates="player", uselist=False)


class Event(Base):
    """Represents a tagged basketball event"""
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    game_id = Column(Integer, ForeignKey("games.id"), nullable=False)
    player_id = Column(Integer, ForeignKey("players.id"), nullable=False)
    timestamp = Column(Float, nullable=False)  # seconds from video start
    event_type = Column(SQLEnum(EventType), nullable=False)
    points = Column(Integer, default=0)
    notes = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    game = relationship("Game", back_populates="events")
    player = relationship("Player", back_populates="events")


class PlayerStats(Base):
    """Aggregated statistics for a player in a game"""
    __tablename__ = "player_stats"

    id = Column(Integer, primary_key=True, index=True)
    player_id = Column(Integer, ForeignKey("players.id"), nullable=False, unique=True)
    game_id = Column(Integer, ForeignKey("games.id"), nullable=False)

    # Scoring
    points = Column(Integer, default=0)
    shots_made_2pt = Column(Integer, default=0)
    shots_missed_2pt = Column(Integer, default=0)
    shots_made_3pt = Column(Integer, default=0)
    shots_missed_3pt = Column(Integer, default=0)

    # Other stats
    rebounds = Column(Integer, default=0)
    assists = Column(Integer, default=0)
    steals = Column(Integer, default=0)
    blocks = Column(Integer, default=0)
    turnovers = Column(Integer, default=0)

    # Calculated fields
    field_goal_percentage = Column(Float, default=0.0)
    three_point_percentage = Column(Float, default=0.0)

    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    player = relationship("Player", back_populates="stats")


class Reel(Base):
    """Represents a generated highlight reel"""
    __tablename__ = "reels"

    id = Column(Integer, primary_key=True, index=True)
    game_id = Column(Integer, ForeignKey("games.id"), nullable=False)
    player_name = Column(String, nullable=True)  # None if team reel
    team_name = Column(String, nullable=True)
    file_path = Column(String, nullable=False)
    aspect_ratio = Column(String, nullable=False)  # "9:16", "16:9", etc.
    duration = Column(Float)
    clip_count = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    game = relationship("Game", back_populates="reels")
