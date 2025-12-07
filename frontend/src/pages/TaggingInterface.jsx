import { useState, useRef, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import axios from 'axios'

const API_BASE = 'http://localhost:8000'

const EVENT_TYPES = [
  { value: '2pt_made', label: '2PT Made', color: 'bg-green-500' },
  { value: '3pt_made', label: '3PT Made', color: 'bg-green-600' },
  { value: '2pt_missed', label: '2PT Missed', color: 'bg-red-400' },
  { value: '3pt_missed', label: '3PT Missed', color: 'bg-red-500' },
  { value: 'rebound', label: 'Rebound', color: 'bg-blue-500' },
  { value: 'assist', label: 'Assist', color: 'bg-purple-500' },
  { value: 'steal', label: 'Steal', color: 'bg-orange-500' },
  { value: 'block', label: 'Block', color: 'bg-indigo-500' },
  { value: 'turnover', label: 'Turnover', color: 'bg-gray-500' },
]

export default function TaggingInterface() {
  const { gameId } = useParams()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const videoRef = useRef(null)

  const [currentTime, setCurrentTime] = useState(0)
  const [selectedPlayer, setSelectedPlayer] = useState('')
  const [selectedEvent, setSelectedEvent] = useState('')
  const [notes, setNotes] = useState('')

  // Fetch game details
  const { data: game } = useQuery({
    queryKey: ['game', gameId],
    queryFn: async () => {
      const { data } = await axios.get(`${API_BASE}/games/${gameId}`)
      return data
    },
  })

  // Fetch players
  const { data: players = [] } = useQuery({
    queryKey: ['players', gameId],
    queryFn: async () => {
      const { data } = await axios.get(`${API_BASE}/games/${gameId}/players`)
      return data
    },
  })

  // Fetch events
  const { data: events = [] } = useQuery({
    queryKey: ['events', gameId],
    queryFn: async () => {
      const { data } = await axios.get(`${API_BASE}/events`, {
        params: { game_id: gameId },
      })
      return data
    },
  })

  // Create event mutation
  const createEventMutation = useMutation({
    mutationFn: async (eventData) => {
      const { data } = await axios.post(`${API_BASE}/events/`, eventData)
      return data
    },
    onSuccess: () => {
      queryClient.invalidateQueries(['events', gameId])
      setSelectedEvent('')
      setNotes('')
    },
  })

  // Delete event mutation
  const deleteEventMutation = useMutation({
    mutationFn: async (eventId) => {
      await axios.delete(`${API_BASE}/events/${eventId}`)
    },
    onSuccess: () => {
      queryClient.invalidateQueries(['events', gameId])
    },
  })

  useEffect(() => {
    const video = videoRef.current
    if (!video) return

    const updateTime = () => {
      setCurrentTime(video.currentTime)
    }

    video.addEventListener('timeupdate', updateTime)
    return () => video.removeEventListener('timeupdate', updateTime)
  }, [])

  const handleTagEvent = () => {
    if (!selectedPlayer || !selectedEvent) {
      alert('Please select both a player and an event type')
      return
    }

    createEventMutation.mutate({
      player_id: parseInt(selectedPlayer),
      timestamp: currentTime,
      event_type: selectedEvent,
      notes: notes || null,
    })
  }

  const handleJumpToEvent = (timestamp) => {
    if (videoRef.current) {
      videoRef.current.currentTime = timestamp
      videoRef.current.play()
    }
  }

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60)
    const secs = Math.floor(seconds % 60)
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  const getEventColor = (eventType) => {
    const event = EVENT_TYPES.find((e) => e.value === eventType)
    return event?.color || 'bg-gray-500'
  }

  const getEventLabel = (eventType) => {
    const event = EVENT_TYPES.find((e) => e.value === eventType)
    return event?.label || eventType
  }

  const getPlayerName = (playerId) => {
    const player = players.find((p) => p.id === playerId)
    return player ? `#${player.number || '?'} ${player.name}` : 'Unknown'
  }

  if (!game) {
    return <div className="p-8">Loading...</div>
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="mb-6">
        <button
          onClick={() => navigate(`/games/${gameId}`)}
          className="btn btn-outline mb-4"
        >
          ← Back to Game
        </button>
        <h1 className="text-3xl font-bold text-gray-900">{game.title}</h1>
        <p className="text-gray-600">
          {game.team1_name} vs {game.team2_name}
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Video Player */}
        <div className="lg:col-span-2">
          <div className="card">
            <video
              ref={videoRef}
              controls
              className="w-full rounded-lg bg-black"
              src={`${API_BASE}/${game.video_path}`}
            >
              Your browser does not support the video tag.
            </video>

            <div className="mt-4 text-center text-lg font-semibold">
              Current Time: {formatTime(currentTime)}
            </div>

            {/* Tagging Controls */}
            <div className="mt-6 space-y-4">
              <div>
                <label className="label">Select Player</label>
                <select
                  className="input"
                  value={selectedPlayer}
                  onChange={(e) => setSelectedPlayer(e.target.value)}
                >
                  <option value="">-- Select Player --</option>
                  {players.map((player) => (
                    <option key={player.id} value={player.id}>
                      {player.team_name} - #{player.number || '?'} {player.name}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="label">Event Type</label>
                <div className="grid grid-cols-3 gap-2">
                  {EVENT_TYPES.map((event) => (
                    <button
                      key={event.value}
                      onClick={() => setSelectedEvent(event.value)}
                      className={`p-3 rounded-lg font-medium text-white transition ${
                        selectedEvent === event.value
                          ? event.color + ' ring-4 ring-blue-300'
                          : event.color + ' opacity-70 hover:opacity-100'
                      }`}
                    >
                      {event.label}
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <label className="label">Notes (optional)</label>
                <input
                  type="text"
                  className="input"
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  placeholder="Add any additional notes..."
                />
              </div>

              <button
                onClick={handleTagEvent}
                disabled={!selectedPlayer || !selectedEvent}
                className="btn btn-primary w-full text-lg"
              >
                🏷️ Tag Event at {formatTime(currentTime)}
              </button>
            </div>
          </div>
        </div>

        {/* Events List */}
        <div className="lg:col-span-1">
          <div className="card">
            <h2 className="text-xl font-bold mb-4">
              Tagged Events ({events.length})
            </h2>

            <div className="space-y-2 max-h-[600px] overflow-y-auto">
              {events
                .sort((a, b) => b.timestamp - a.timestamp)
                .map((event) => (
                  <div
                    key={event.id}
                    className="p-3 bg-gray-50 rounded-lg hover:bg-gray-100 cursor-pointer"
                    onClick={() => handleJumpToEvent(event.timestamp)}
                  >
                    <div className="flex justify-between items-start">
                      <div className="flex-1">
                        <div className="font-semibold text-sm">
                          {getPlayerName(event.player_id)}
                        </div>
                        <div className="flex items-center gap-2 mt-1">
                          <span
                            className={`inline-block px-2 py-1 rounded text-xs text-white ${getEventColor(
                              event.event_type
                            )}`}
                          >
                            {getEventLabel(event.event_type)}
                          </span>
                          <span className="text-xs text-gray-500">
                            {formatTime(event.timestamp)}
                          </span>
                        </div>
                        {event.notes && (
                          <div className="text-xs text-gray-600 mt-1">
                            {event.notes}
                          </div>
                        )}
                      </div>
                      <button
                        onClick={(e) => {
                          e.stopPropagation()
                          if (confirm('Delete this event?')) {
                            deleteEventMutation.mutate(event.id)
                          }
                        }}
                        className="text-red-500 hover:text-red-700 text-sm"
                      >
                        ✕
                      </button>
                    </div>
                  </div>
                ))}

              {events.length === 0 && (
                <div className="text-center text-gray-500 py-8">
                  No events tagged yet. Start tagging events using the controls on
                  the left.
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
