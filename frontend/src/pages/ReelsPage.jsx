import { useQuery } from '@tanstack/react-query'
import axios from 'axios'
import { format } from 'date-fns'

const API_BASE = 'http://localhost:8000'

export default function ReelsPage() {
  const { data: reels = [], isLoading } = useQuery({
    queryKey: ['reels'],
    queryFn: async () => {
      const { data } = await axios.get(`${API_BASE}/reels/`)
      return data
    },
  })

  if (isLoading) {
    return <div className="p-8">Loading...</div>
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-8">Generated Reels</h1>

      {reels.length === 0 ? (
        <div className="text-center py-12 card">
          <div className="text-6xl mb-4">🎬</div>
          <h2 className="text-xl font-semibold mb-2">No reels yet</h2>
          <p className="text-gray-600">
            Go to a game and generate your first highlight reel
          </p>
        </div>
      ) : (
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {reels.map((reel) => (
            <div key={reel.id} className="card">
              <div className="flex items-start justify-between mb-3">
                <div>
                  <h3 className="font-semibold text-lg">
                    {reel.player_name || `${reel.team_name} Team`}
                  </h3>
                  <div className="text-sm text-gray-600">
                    {reel.player_name ? 'Player Reel' : 'Team Reel'}
                  </div>
                </div>
                <span className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded">
                  {reel.aspect_ratio}
                </span>
              </div>

              <div className="text-sm text-gray-600 space-y-1 mb-4">
                <div>Duration: {Math.round(reel.duration)}s</div>
                <div>Clips: {reel.clip_count}</div>
                <div className="text-xs text-gray-500">
                  {format(new Date(reel.created_at), 'MMM d, yyyy h:mm a')}
                </div>
              </div>

              <a
                href={`${API_BASE}/reels/${reel.id}/download`}
                download
                className="btn btn-primary w-full text-center"
              >
                ⬇️ Download
              </a>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
