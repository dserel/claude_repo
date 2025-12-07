"""
Stats aggregation engine for basketball analytics
"""

from typing import List, Dict
from sqlalchemy.orm import Session
from ..models.schemas import Event, Player, PlayerStats, EventType


class StatsEngine:
    """Aggregates tagged events into player and team statistics"""

    def __init__(self, db: Session):
        self.db = db

    def calculate_player_stats(self, player_id: int) -> PlayerStats:
        """
        Calculate and update statistics for a player

        Args:
            player_id: ID of the player

        Returns:
            Updated PlayerStats object
        """
        # Get all events for this player
        events = self.db.query(Event).filter(Event.player_id == player_id).all()

        # Get or create stats record
        stats = self.db.query(PlayerStats).filter(
            PlayerStats.player_id == player_id
        ).first()

        player = self.db.query(Player).filter(Player.id == player_id).first()

        if not stats:
            stats = PlayerStats(
                player_id=player_id,
                game_id=player.game_id
            )
            self.db.add(stats)

        # Reset counts
        stats.points = 0
        stats.shots_made_2pt = 0
        stats.shots_missed_2pt = 0
        stats.shots_made_3pt = 0
        stats.shots_missed_3pt = 0
        stats.rebounds = 0
        stats.assists = 0
        stats.steals = 0
        stats.blocks = 0
        stats.turnovers = 0

        # Aggregate events
        for event in events:
            if event.event_type == EventType.SHOT_MADE_2PT:
                stats.shots_made_2pt += 1
                stats.points += 2
            elif event.event_type == EventType.SHOT_MADE_3PT:
                stats.shots_made_3pt += 1
                stats.points += 3
            elif event.event_type == EventType.SHOT_MISSED_2PT:
                stats.shots_missed_2pt += 1
            elif event.event_type == EventType.SHOT_MISSED_3PT:
                stats.shots_missed_3pt += 1
            elif event.event_type == EventType.REBOUND:
                stats.rebounds += 1
            elif event.event_type == EventType.ASSIST:
                stats.assists += 1
            elif event.event_type == EventType.STEAL:
                stats.steals += 1
            elif event.event_type == EventType.BLOCK:
                stats.blocks += 1
            elif event.event_type == EventType.TURNOVER:
                stats.turnovers += 1

        # Calculate percentages
        total_fg = stats.shots_made_2pt + stats.shots_made_3pt
        total_fg_attempts = (
            stats.shots_made_2pt + stats.shots_missed_2pt +
            stats.shots_made_3pt + stats.shots_missed_3pt
        )

        if total_fg_attempts > 0:
            stats.field_goal_percentage = (total_fg / total_fg_attempts) * 100
        else:
            stats.field_goal_percentage = 0.0

        total_3pt_attempts = stats.shots_made_3pt + stats.shots_missed_3pt
        if total_3pt_attempts > 0:
            stats.three_point_percentage = (
                stats.shots_made_3pt / total_3pt_attempts
            ) * 100
        else:
            stats.three_point_percentage = 0.0

        self.db.commit()
        self.db.refresh(stats)

        return stats

    def calculate_game_stats(self, game_id: int) -> Dict:
        """
        Calculate statistics for all players in a game

        Args:
            game_id: ID of the game

        Returns:
            Dict with player stats and team totals
        """
        # Get all players in game
        players = self.db.query(Player).filter(Player.game_id == game_id).all()

        player_stats_list = []
        team_stats = {}

        for player in players:
            stats = self.calculate_player_stats(player.id)

            player_stats_list.append({
                'player_id': player.id,
                'player_name': player.name,
                'player_number': player.number,
                'team_name': player.team_name,
                'points': stats.points,
                'shots_made_2pt': stats.shots_made_2pt,
                'shots_missed_2pt': stats.shots_missed_2pt,
                'shots_made_3pt': stats.shots_made_3pt,
                'shots_missed_3pt': stats.shots_missed_3pt,
                'rebounds': stats.rebounds,
                'assists': stats.assists,
                'steals': stats.steals,
                'blocks': stats.blocks,
                'turnovers': stats.turnovers,
                'field_goal_percentage': stats.field_goal_percentage,
                'three_point_percentage': stats.three_point_percentage,
            })

            # Aggregate team stats
            if player.team_name not in team_stats:
                team_stats[player.team_name] = {
                    'points': 0,
                    'rebounds': 0,
                    'assists': 0,
                    'steals': 0,
                    'blocks': 0,
                    'turnovers': 0,
                    'fg_made': 0,
                    'fg_attempts': 0,
                }

            team = team_stats[player.team_name]
            team['points'] += stats.points
            team['rebounds'] += stats.rebounds
            team['assists'] += stats.assists
            team['steals'] += stats.steals
            team['blocks'] += stats.blocks
            team['turnovers'] += stats.turnovers
            team['fg_made'] += stats.shots_made_2pt + stats.shots_made_3pt
            team['fg_attempts'] += (
                stats.shots_made_2pt + stats.shots_missed_2pt +
                stats.shots_made_3pt + stats.shots_missed_3pt
            )

        # Calculate team percentages
        for team_name, team in team_stats.items():
            if team['fg_attempts'] > 0:
                team['fg_percentage'] = (
                    team['fg_made'] / team['fg_attempts']
                ) * 100
            else:
                team['fg_percentage'] = 0.0

        return {
            'game_id': game_id,
            'player_stats': player_stats_list,
            'team_stats': team_stats,
        }

    def get_player_highlights(
        self,
        player_id: int,
        event_types: List[EventType] = None
    ) -> List[Event]:
        """
        Get highlight-worthy events for a player

        Args:
            player_id: ID of the player
            event_types: Optional filter for specific event types

        Returns:
            List of events sorted by importance
        """
        query = self.db.query(Event).filter(Event.player_id == player_id)

        if event_types:
            query = query.filter(Event.event_type.in_(event_types))

        events = query.all()

        # Sort by importance
        def importance_score(event: Event) -> int:
            scores = {
                EventType.SHOT_MADE_3PT: 100,
                EventType.SHOT_MADE_2PT: 90,
                EventType.BLOCK: 80,
                EventType.STEAL: 70,
                EventType.ASSIST: 60,
                EventType.REBOUND: 50,
                EventType.SHOT_MISSED_2PT: 20,
                EventType.SHOT_MISSED_3PT: 20,
                EventType.TURNOVER: 10,
            }
            return scores.get(event.event_type, 0)

        return sorted(events, key=importance_score, reverse=True)

    def get_team_highlights(
        self,
        game_id: int,
        team_name: str,
        max_events: int = 20
    ) -> List[Event]:
        """
        Get highlight-worthy events for a team

        Args:
            game_id: ID of the game
            team_name: Name of the team
            max_events: Maximum number of events to return

        Returns:
            List of top events for the team
        """
        # Get all players on team
        players = self.db.query(Player).filter(
            Player.game_id == game_id,
            Player.team_name == team_name
        ).all()

        player_ids = [p.id for p in players]

        # Get all events for team players
        events = self.db.query(Event).filter(
            Event.game_id == game_id,
            Event.player_id.in_(player_ids)
        ).all()

        # Sort by importance
        def importance_score(event: Event) -> int:
            scores = {
                EventType.SHOT_MADE_3PT: 100,
                EventType.SHOT_MADE_2PT: 90,
                EventType.BLOCK: 80,
                EventType.STEAL: 70,
                EventType.ASSIST: 60,
                EventType.REBOUND: 50,
                EventType.SHOT_MISSED_2PT: 20,
                EventType.SHOT_MISSED_3PT: 20,
                EventType.TURNOVER: 10,
            }
            return scores.get(event.event_type, 0)

        sorted_events = sorted(events, key=importance_score, reverse=True)

        return sorted_events[:max_events]

    def get_leaderboard(self, game_id: int, stat_type: str = "points") -> List[Dict]:
        """
        Get player leaderboard for a specific stat

        Args:
            game_id: ID of the game
            stat_type: Type of stat to rank by (points, rebounds, assists, etc.)

        Returns:
            List of players sorted by stat
        """
        players = self.db.query(Player).filter(Player.game_id == game_id).all()
        leaderboard = []

        for player in players:
            stats = self.db.query(PlayerStats).filter(
                PlayerStats.player_id == player.id
            ).first()

            if stats:
                stat_value = getattr(stats, stat_type, 0)
                leaderboard.append({
                    'player_name': player.name,
                    'player_number': player.number,
                    'team_name': player.team_name,
                    stat_type: stat_value
                })

        return sorted(leaderboard, key=lambda x: x[stat_type], reverse=True)
