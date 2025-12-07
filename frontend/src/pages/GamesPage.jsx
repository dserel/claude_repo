import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import axios from 'axios'
import { format } from 'date-fns'

const API_BASE = 'http://localhost:8000'

export default function GamesPage() {
  const queryClient = useQueryClient()
  const [showCreateForm, setShowCreateForm] = useState(false)

  const { data: games = [], isLoading } = useQuery({
    queryKey: ['games'],
    queryFn: async () => {
      const { data } = await axios.get(`${API_BASE}/games/`)
      return data
    },
  })

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-3xl font-bold">Games</h1>
        <button
          onClick={() => setShowCreateForm(true)}
          className="btn btn-primary"
        >
          + New Game
        </button>
      </div>

      {showCreateForm && (
        <CreateGameForm
          onClose={() => setShowCreateForm(false)}
          onSuccess={() => {
            setShowCreateForm(false)
            queryClient.invalidateQueries(['games'])
          }}
        />
      )}

      {isLoading ? (
        <div className="text-center py-12">Loading...</div>
      ) : games.length === 0 ? (
        <div className="text-center py-12 card">
          <div className="text-6xl mb-4">🏀</div>
          <h2 className="text-xl font-semibold mb-2">No games yet</h2>
          <p className="text-gray-600 mb-4">
            Create your first game to get started
          </p>
          <button
            onClick={() => setShowCreateForm(true)}
            className="btn btn-primary"
          >
            Create Game
          </button>
        </div>
      ) : (
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {games.map((game) => (
            <Link
              key={game.id}
              to={`/games/${game.id}`}
              className="card hover:shadow-lg transition"
            >
              <h3 className="text-lg font-semibold mb-2">{game.title}</h3>
              <div className="text-sm text-gray-600 space-y-1">
                <div className="flex justify-between">
                  <span>{game.team1_name}</span>
                  <span>vs</span>
                  <span>{game.team2_name}</span>
                </div>
                <div className="text-xs text-gray-500">
                  {format(new Date(game.date), 'MMM d, yyyy')}
                </div>
                {game.video_duration && (
                  <div className="text-xs text-blue-600 mt-2">
                    ✓ Video uploaded ({Math.round(game.video_duration / 60)}min)
                  </div>
                )}
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  )
}

function CreateGameForm({ onClose, onSuccess }) {
  const [formData, setFormData] = useState({
    title: '',
    team1_name: '',
    team2_name: '',
    date: new Date().toISOString().split('T')[0],
  })

  const createGameMutation = useMutation({
    mutationFn: async (data) => {
      const { data: result } = await axios.post(`${API_BASE}/games/`, {
        ...data,
        date: new Date(data.date).toISOString(),
      })
      return result
    },
    onSuccess,
  })

  const handleSubmit = (e) => {
    e.preventDefault()
    createGameMutation.mutate(formData)
  }

  return (
    <div className="card mb-6 border-2 border-blue-500">
      <h2 className="text-xl font-bold mb-4">Create New Game</h2>
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="label">Game Title</label>
          <input
            type="text"
            className="input"
            value={formData.title}
            onChange={(e) =>
              setFormData({ ...formData, title: e.target.value })
            }
            placeholder="e.g., Championship Game, Practice Match"
            required
          />
        </div>

        <div className="grid md:grid-cols-2 gap-4">
          <div>
            <label className="label">Team 1</label>
            <input
              type="text"
              className="input"
              value={formData.team1_name}
              onChange={(e) =>
                setFormData({ ...formData, team1_name: e.target.value })
              }
              placeholder="Home team"
              required
            />
          </div>
          <div>
            <label className="label">Team 2</label>
            <input
              type="text"
              className="input"
              value={formData.team2_name}
              onChange={(e) =>
                setFormData({ ...formData, team2_name: e.target.value })
              }
              placeholder="Away team"
              required
            />
          </div>
        </div>

        <div>
          <label className="label">Date</label>
          <input
            type="date"
            className="input"
            value={formData.date}
            onChange={(e) => setFormData({ ...formData, date: e.target.value })}
            required
          />
        </div>

        <div className="flex gap-2">
          <button type="submit" className="btn btn-primary flex-1">
            Create Game
          </button>
          <button
            type="button"
            onClick={onClose}
            className="btn btn-outline"
          >
            Cancel
          </button>
        </div>
      </form>
    </div>
  )
}
