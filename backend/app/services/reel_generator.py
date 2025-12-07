"""
Basketball Reel Generator
Automatically creates highlight reels from tagged game events
"""

import os
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import numpy as np
from moviepy.editor import (
    VideoFileClip,
    CompositeVideoClip,
    TextClip,
    concatenate_videoclips,
    ColorClip,
)
from moviepy.video.fx.resize import resize
from moviepy.video.fx.crop import crop
import cv2


class AspectRatio(Enum):
    """Supported output aspect ratios"""
    VERTICAL = "9:16"  # Instagram Reels, TikTok, Stories
    HORIZONTAL = "16:9"  # YouTube, standard video
    SQUARE = "1:1"  # Instagram feed


class EventType(Enum):
    """Basketball event types"""
    SHOT_MADE_2PT = "2pt made"
    SHOT_MADE_3PT = "3pt made"
    SHOT_MISSED_2PT = "2pt missed"
    SHOT_MISSED_3PT = "3pt missed"
    REBOUND = "rebound"
    ASSIST = "assist"
    STEAL = "steal"
    BLOCK = "block"
    TURNOVER = "turnover"


@dataclass
class TaggedEvent:
    """Represents a tagged basketball event"""
    timestamp: float  # seconds from start
    player_name: str
    player_number: Optional[str]
    event_type: EventType
    points: int = 0  # points scored on this play
    team_name: Optional[str] = None


@dataclass
class ReelConfig:
    """Configuration for reel generation"""
    aspect_ratio: AspectRatio = AspectRatio.VERTICAL
    clip_duration_before: float = 3.0  # seconds before event
    clip_duration_after: float = 2.0  # seconds after event
    include_transitions: bool = True
    transition_duration: float = 0.3
    overlay_style: str = "modern"  # modern, minimal, classic
    background_music: Optional[str] = None
    max_clips: Optional[int] = None  # limit number of clips
    sort_by_importance: bool = True  # prioritize scoring plays


class ReelGenerator:
    """Generates basketball highlight reels from tagged events"""

    def __init__(self, output_dir: str = "outputs/reels"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def generate_player_reel(
        self,
        video_path: str,
        player_name: str,
        events: List[TaggedEvent],
        config: ReelConfig = ReelConfig(),
        output_filename: Optional[str] = None
    ) -> str:
        """
        Generate a highlight reel for a specific player

        Args:
            video_path: Path to source video file
            player_name: Name of player for the reel
            events: List of tagged events for this player
            config: Configuration for reel generation
            output_filename: Optional custom output filename

        Returns:
            Path to generated reel file
        """
        # Filter events for this player
        player_events = [e for e in events if e.player_name == player_name]

        if not player_events:
            raise ValueError(f"No events found for player: {player_name}")

        # Sort by importance if configured
        if config.sort_by_importance:
            player_events = self._sort_events_by_importance(player_events)

        # Limit number of clips if specified
        if config.max_clips:
            player_events = player_events[:config.max_clips]

        # Load source video
        source_video = VideoFileClip(video_path)

        # Extract and process clips
        clips = []
        for event in player_events:
            clip = self._extract_event_clip(
                source_video, event, config
            )
            if clip:
                clips.append(clip)

        if not clips:
            source_video.close()
            raise ValueError("No valid clips could be extracted")

        # Concatenate clips
        final_reel = concatenate_videoclips(
            clips,
            method="compose" if config.include_transitions else "chain"
        )

        # Generate output filename
        if not output_filename:
            safe_name = player_name.replace(" ", "_").lower()
            output_filename = f"{safe_name}_highlights_{config.aspect_ratio.value.replace(':', 'x')}.mp4"

        output_path = os.path.join(self.output_dir, output_filename)

        # Write final video
        final_reel.write_videofile(
            output_path,
            codec='libx264',
            audio_codec='aac',
            temp_audiofile='temp-audio.m4a',
            remove_temp=True,
            fps=30,
            preset='medium'
        )

        # Cleanup
        final_reel.close()
        source_video.close()
        for clip in clips:
            clip.close()

        return output_path

    def generate_team_reel(
        self,
        video_path: str,
        team_name: str,
        events: List[TaggedEvent],
        config: ReelConfig = ReelConfig(),
        output_filename: Optional[str] = None
    ) -> str:
        """
        Generate a highlight reel for an entire team

        Args:
            video_path: Path to source video file
            team_name: Name of team for the reel
            events: List of all tagged events
            config: Configuration for reel generation
            output_filename: Optional custom output filename

        Returns:
            Path to generated reel file
        """
        # Filter events for this team
        team_events = [e for e in events if e.team_name == team_name]

        if not team_events:
            raise ValueError(f"No events found for team: {team_name}")

        # Sort by importance
        if config.sort_by_importance:
            team_events = self._sort_events_by_importance(team_events)

        # Limit clips
        if config.max_clips:
            team_events = team_events[:config.max_clips]

        # Generate reel (similar to player reel)
        source_video = VideoFileClip(video_path)
        clips = []

        for event in team_events:
            clip = self._extract_event_clip(source_video, event, config)
            if clip:
                clips.append(clip)

        if not clips:
            source_video.close()
            raise ValueError("No valid clips could be extracted")

        final_reel = concatenate_videoclips(clips, method="compose")

        if not output_filename:
            safe_name = team_name.replace(" ", "_").lower()
            output_filename = f"{safe_name}_highlights_{config.aspect_ratio.value.replace(':', 'x')}.mp4"

        output_path = os.path.join(self.output_dir, output_filename)

        final_reel.write_videofile(
            output_path,
            codec='libx264',
            audio_codec='aac',
            fps=30,
            preset='medium'
        )

        # Cleanup
        final_reel.close()
        source_video.close()
        for clip in clips:
            clip.close()

        return output_path

    def _extract_event_clip(
        self,
        source_video: VideoFileClip,
        event: TaggedEvent,
        config: ReelConfig
    ) -> Optional[VideoFileClip]:
        """Extract and process a single event clip"""

        # Calculate clip boundaries
        start_time = max(0, event.timestamp - config.clip_duration_before)
        end_time = min(
            source_video.duration,
            event.timestamp + config.clip_duration_after
        )

        # Extract subclip
        clip = source_video.subclip(start_time, end_time)

        # Resize/crop to target aspect ratio
        clip = self._adjust_aspect_ratio(clip, config.aspect_ratio)

        # Add overlays
        clip = self._add_overlays(clip, event, config)

        return clip

    def _adjust_aspect_ratio(
        self,
        clip: VideoFileClip,
        target_ratio: AspectRatio
    ) -> VideoFileClip:
        """Adjust video to target aspect ratio"""

        w, h = clip.size
        current_ratio = w / h

        if target_ratio == AspectRatio.VERTICAL:  # 9:16
            target_ratio_value = 9 / 16
        elif target_ratio == AspectRatio.HORIZONTAL:  # 16:9
            target_ratio_value = 16 / 9
        else:  # 1:1
            target_ratio_value = 1.0

        if abs(current_ratio - target_ratio_value) < 0.01:
            return clip

        # Determine crop dimensions
        if current_ratio > target_ratio_value:
            # Video is too wide, crop width
            new_width = int(h * target_ratio_value)
            new_height = h
            x_center = w // 2
            y_center = h // 2
            x1 = x_center - new_width // 2
            y1 = 0
        else:
            # Video is too tall, crop height
            new_width = w
            new_height = int(w / target_ratio_value)
            x_center = w // 2
            y_center = h // 2
            x1 = 0
            y1 = y_center - new_height // 2

        # Crop the video
        cropped_clip = crop(
            clip,
            x1=x1,
            y1=y1,
            width=new_width,
            height=new_height
        )

        return cropped_clip

    def _add_overlays(
        self,
        clip: VideoFileClip,
        event: TaggedEvent,
        config: ReelConfig
    ) -> CompositeVideoClip:
        """Add text and graphic overlays to clip"""

        w, h = clip.size

        overlays = [clip]

        # Create overlay text based on style
        if config.overlay_style == "modern":
            overlays.extend(self._create_modern_overlays(clip, event, w, h))
        elif config.overlay_style == "minimal":
            overlays.extend(self._create_minimal_overlays(clip, event, w, h))
        else:  # classic
            overlays.extend(self._create_classic_overlays(clip, event, w, h))

        return CompositeVideoClip(overlays)

    def _create_modern_overlays(
        self,
        clip: VideoFileClip,
        event: TaggedEvent,
        width: int,
        height: int
    ) -> List:
        """Create modern style overlays"""

        overlays = []

        # Player name with background bar
        player_text = f"{event.player_name}"
        if event.player_number:
            player_text = f"#{event.player_number} {player_text}"

        # Background bar for player name
        bar_height = 80
        bar = ColorClip(
            size=(width, bar_height),
            color=(0, 0, 0)
        ).set_opacity(0.7).set_duration(clip.duration).set_position(('center', height - bar_height - 20))
        overlays.append(bar)

        # Player name text
        player_txt = TextClip(
            player_text,
            fontsize=36,
            color='white',
            font='Arial-Bold',
            stroke_color='black',
            stroke_width=2
        ).set_duration(clip.duration).set_position(('center', height - bar_height + 10))
        overlays.append(player_txt)

        # Event type badge
        event_text = event.event_type.value.upper()
        event_txt = TextClip(
            event_text,
            fontsize=28,
            color='#FFD700',
            font='Arial-Bold',
            stroke_color='black',
            stroke_width=2
        ).set_duration(clip.duration).set_position((20, 20))
        overlays.append(event_txt)

        # Points badge (if scoring play)
        if event.points > 0:
            points_text = f"+{event.points}"
            points_txt = TextClip(
                points_text,
                fontsize=48,
                color='#00FF00',
                font='Arial-Bold',
                stroke_color='black',
                stroke_width=3
            ).set_duration(1.5).set_position((width - 100, 20)).crossfadein(0.3).crossfadeout(0.3)
            overlays.append(points_txt)

        return overlays

    def _create_minimal_overlays(
        self,
        clip: VideoFileClip,
        event: TaggedEvent,
        width: int,
        height: int
    ) -> List:
        """Create minimal style overlays"""

        overlays = []

        # Simple player name at bottom
        player_text = event.player_name
        player_txt = TextClip(
            player_text,
            fontsize=32,
            color='white',
            font='Arial',
            stroke_color='black',
            stroke_width=1
        ).set_duration(clip.duration).set_position(('center', height - 60))
        overlays.append(player_txt)

        return overlays

    def _create_classic_overlays(
        self,
        clip: VideoFileClip,
        event: TaggedEvent,
        width: int,
        height: int
    ) -> List:
        """Create classic sports broadcast style overlays"""

        overlays = []

        # Top bar with player info
        info_text = f"{event.player_name} - {event.event_type.value}"
        info_txt = TextClip(
            info_text,
            fontsize=30,
            color='white',
            font='Arial-Bold',
            bg_color='blue',
            method='caption',
            size=(width - 40, None)
        ).set_duration(clip.duration).set_position((20, 20))
        overlays.append(info_txt)

        return overlays

    def _sort_events_by_importance(
        self,
        events: List[TaggedEvent]
    ) -> List[TaggedEvent]:
        """Sort events by importance (scoring plays first)"""

        def importance_score(event: TaggedEvent) -> int:
            # Higher score = more important
            if event.event_type == EventType.SHOT_MADE_3PT:
                return 100
            elif event.event_type == EventType.SHOT_MADE_2PT:
                return 90
            elif event.event_type == EventType.BLOCK:
                return 80
            elif event.event_type == EventType.STEAL:
                return 70
            elif event.event_type == EventType.ASSIST:
                return 60
            elif event.event_type == EventType.REBOUND:
                return 50
            else:
                return 30

        return sorted(events, key=importance_score, reverse=True)

    def generate_thumbnail(
        self,
        video_path: str,
        timestamp: float,
        output_path: Optional[str] = None
    ) -> str:
        """Generate a thumbnail from video at specific timestamp"""

        clip = VideoFileClip(video_path)
        frame = clip.get_frame(timestamp)

        if not output_path:
            video_name = os.path.splitext(os.path.basename(video_path))[0]
            output_path = os.path.join(
                "outputs/thumbnails",
                f"{video_name}_thumb.jpg"
            )

        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        # Save frame as image
        from PIL import Image
        img = Image.fromarray(frame)
        img.save(output_path, quality=95)

        clip.close()

        return output_path
