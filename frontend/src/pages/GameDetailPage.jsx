import { useState } from 'react'
import { useParams, Link, useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import axios from 'axios'
import { format } from 'date-fns'

const API_BASE = 'http://localhost:8000'

export default function GameDetailPage() {
  const { gameId } = useParams()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [showAddPlayer, setShowAddPlayer] = useState(false)
  const [showGenerateReel, setShowGenerateReel] = useState(false)
  const [uploadingVideo, setUploadingVideo] = useState(false)

  const { data: game, isLoading } = useQuery({
    queryKey: ['game', gameId],
    queryFn: async () => {
      const { data } = await axios.get(`${API_BASE}/games/${gameId}`)
      return data
    },
  })

  const { data: stats } = useQuery({
    queryKey: ['stats', gameId],
    queryFn: async () => {
      const { data } = await axios.get(`${API_BASE}/stats/games/${gameId}`)
      return data
    },
    enabled: !!game?.video_path,
  })

  const handleVideoUpload = async (e) => {
    const file = e.target.files[0]
    if (!file) return

    setUploadingVideo(true)
    const formData = new FormData()
    formData.append('video', file)

    try {
      await axios.post(`${API_BASE}/games/${gameId}/upload-video`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      queryClient.invalidateQueries(['game', gameId])
    } catch (error) {
      alert('Error uploading video: ' + error.message)
    } finally {
      setUploadingVideo(false)
    }
  }

  if (isLoading) {
    return <div className="p-8">Loading...</div>
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="mb-6">
        <Link to="/games" className="btn btn-outline mb-4">
          ← Back to Games
        </Link>
        <h1 className="text-3xl font-bold mb-2">{game.title}</h1>
        <div className="text-lg text-gray-600">
          {game.team1_name} vs {game.team2_name}
        </div>
        <div className="text-sm text-gray-500">
          {format(new Date(game.date), 'MMMM d, yyyy')}
        </div>
      </div>

      {/* Video Upload Section */}
      {!game.video_path && (
        <div className="card mb-6 border-2 border-blue-500">
          <h2 className="text-xl font-bold mb-4">📹 Upload Game Video</h2>
          <p className="text-gray-600 mb-4">
            Upload the game footage to start tagging events
          </p>
          <input
            type="file"
            accept="video/*"
            onChange={handleVideoUpload}
            disabled={uploadingVideo}
            className="mb-2"
          />
          {uploadingVideo && <div className="text-blue-600">Uploading...</div>}
        </div>
      )}

      {/* Action Buttons */}
      {game.video_path && (
        <div className="flex gap-4 mb-6">
          <Link
            to={`/games/${gameId}/tag`}
            className="btn btn-primary"
          >
            🏷️ Tag Events
          </Link>
          <button
            onClick={() => setShowGenerateReel(true)}
            className="btn btn-secondary"
          >
            🎬 Generate Reel
          </button>
          <button
            onClick={() => setShowAddPlayer(true)}
            className="btn btn-outline"
          >
            + Add Player
          </button>
        </div>
      )}

      {showAddPlayer && (
        <AddPlayerForm
          gameId={gameId}
          team1={game.team1_name}
          team2={game.team2_name}
          onClose={() => setShowAddPlayer(false)}
          onSuccess={() => {
            setShowAddPlayer(false)
            queryClient.invalidateQueries(['game', gameId])
          }}
        />
      )}

      {showGenerateReel && (
        <GenerateReelForm
          gameId={gameId}
          players={game.players || []}
          onClose={() => setShowGenerateReel(false)}
        />
      )}

      {/* Stats Section */}
      {stats && (
        <div className="grid md:grid-cols-2 gap-6 mb-6">
          <div className="card">
            <h2 className="text-xl font-bold mb-4">Team Stats</h2>
            <div className="space-y-4">
              {Object.entries(stats.team_stats).map(([team, teamStats]) => (
                <div key={team}>
                  <h3 className="font-semibold text-lg mb-2">{team}</h3>
                  <div className="grid grid-cols-2 gap-2 text-sm">
                    <div>Points: {teamStats.points}</div>
                    <div>Rebounds: {teamStats.rebounds}</div>
                    <div>Assists: {teamStats.assists}</div>
                    <div>Steals: {teamStats.steals}</div>
                    <div>FG%: {teamStats.fg_percentage?.toFixed(1)}%</div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="card">
            <h2 className="text-xl font-bold mb-4">Event Summary</h2>
            <div className="text-lg">
              <div>Total Events: {game.event_count || 0}</div>
              <div>Players: {game.players?.length || 0}</div>
            </div>
          </div>
        </div>
      )}

      {/* Player Stats */}
      {stats?.player_stats && stats.player_stats.length > 0 && (
        <div className="card">
          <h2 className="text-xl font-bold mb-4">Player Statistics</h2>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b">
                  <th className="text-left p-2">Player</th>
                  <th className="text-center p-2">PTS</th>
                  <th className="text-center p-2">REB</th>
                  <th className="text-center p-2">AST</th>
                  <th className="text-center p-2">STL</th>
                  <th className="text-center p-2">BLK</th>
                  <th className="text-center p-2">FG%</th>
                </tr>
              </thead>
              <tbody>
                {stats.player_stats.map((player) => (
                  <tr key={player.player_id} className="border-b hover:bg-gray-50">
                    <td className="p-2">{player.player_name}</td>
                    <td className="text-center p-2">{player.points}</td>
                    <td className="text-center p-2">{player.rebounds}</td>
                    <td className="text-center p-2">{player.assists}</td>
                    <td className="text-center p-2">{player.steals}</td>
                    <td className="text-center p-2">{player.blocks}</td>
                    <td className="text-center p-2">
                      {player.field_goal_percentage.toFixed(1)}%
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}

function AddPlayerForm({ gameId, team1, team2, onClose, onSuccess }) {
  const [formData, setFormData] = useState({
    name: '',
    number: '',
    team_name: team1,
  })

  const mutation = useMutation({
    mutationFn: async (data) => {
      await axios.post(`${API_BASE}/games/${gameId}/players`, data)
    },
    onSuccess,
  })

  return (
    <div className="card mb-6 border-2 border-green-500">
      <h2 className="text-xl font-bold mb-4">Add Player</h2>
      <form
        onSubmit={(e) => {
          e.preventDefault()
          mutation.mutate(formData)
        }}
        className="space-y-4"
      >
        <div className="grid md:grid-cols-2 gap-4">
          <div>
            <label className="label">Player Name</label>
            <input
              type="text"
              className="input"
              value={formData.name}
              onChange={(e) =>
                setFormData({ ...formData, name: e.target.value })
              }
              required
            />
          </div>
          <div>
            <label className="label">Jersey Number</label>
            <input
              type="text"
              className="input"
              value={formData.number}
              onChange={(e) =>
                setFormData({ ...formData, number: e.target.value })
              }
            />
          </div>
        </div>
        <div>
          <label className="label">Team</label>
          <select
            className="input"
            value={formData.team_name}
            onChange={(e) =>
              setFormData({ ...formData, team_name: e.target.value })
            }
          >
            <option value={team1}>{team1}</option>
            <option value={team2}>{team2}</option>
          </select>
        </div>
        <div className="flex gap-2">
          <button type="submit" className="btn btn-primary flex-1">
            Add Player
          </button>
          <button type="button" onClick={onClose} className="btn btn-outline">
            Cancel
          </button>
        </div>
      </form>
    </div>
  )
}

function GenerateReelForm({ gameId, players, onClose }) {
  const navigate = useNavigate()
  const [formData, setFormData] = useState({
    player_name: '',
    aspect_ratio: '9:16',
    max_clips: 10,
  })
  const [generating, setGenerating] = useState(false)

  const handleGenerate = async (e) => {
    e.preventDefault()
    setGenerating(true)

    try {
      await axios.post(`${API_BASE}/reels/generate`, {
        game_id: parseInt(gameId),
        player_name: formData.player_name || null,
        aspect_ratio: formData.aspect_ratio,
        max_clips: parseInt(formData.max_clips),
      })
      alert('Reel generated successfully!')
      navigate('/reels')
    } catch (error) {
      alert('Error generating reel: ' + error.message)
    } finally {
      setGenerating(false)
    }
  }

  return (
    <div className="card mb-6 border-2 border-purple-500">
      <h2 className="text-xl font-bold mb-4">Generate Highlight Reel</h2>
      <form onSubmit={handleGenerate} className="space-y-4">
        <div>
          <label className="label">Player (leave empty for team reel)</label>
          <select
            className="input"
            value={formData.player_name}
            onChange={(e) =>
              setFormData({ ...formData, player_name: e.target.value })
            }
          >
            <option value="">-- Team Reel --</option>
            {players.map((player) => (
              <option key={player.id} value={player.name}>
                {player.name} (#{player.number})
              </option>
            ))}
          </select>
        </div>
        <div>
          <label className="label">Aspect Ratio</label>
          <select
            className="input"
            value={formData.aspect_ratio}
            onChange={(e) =>
              setFormData({ ...formData, aspect_ratio: e.target.value })
            }
          >
            <option value="9:16">9:16 (Instagram/TikTok)</option>
            <option value="16:9">16:9 (YouTube)</option>
            <option value="1:1">1:1 (Square)</option>
          </select>
        </div>
        <div>
          <label className="label">Max Clips</label>
          <input
            type="number"
            className="input"
            value={formData.max_clips}
            onChange={(e) =>
              setFormData({ ...formData, max_clips: e.target.value })
            }
            min="1"
            max="50"
          />
        </div>
        <div className="flex gap-2">
          <button
            type="submit"
            className="btn btn-primary flex-1"
            disabled={generating}
          >
            {generating ? 'Generating...' : '🎬 Generate Reel'}
          </button>
          <button type="button" onClick={onClose} className="btn btn-outline">
            Cancel
          </button>
        </div>
      </form>
    </div>
  )
}
