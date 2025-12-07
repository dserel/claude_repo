import { Link } from 'react-router-dom'

export default function HomePage() {
  return (
    <div className="max-w-7xl mx-auto px-4 py-12">
      <div className="text-center mb-12">
        <h1 className="text-5xl font-bold text-gray-900 mb-4">
          Basketball Video Analysis
        </h1>
        <p className="text-xl text-gray-600 max-w-3xl mx-auto">
          Analyze game footage, tag player events, generate statistics, and create
          automatic highlight reels for each player.
        </p>
      </div>

      <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
        <div className="card text-center">
          <div className="text-4xl mb-3">📹</div>
          <h3 className="text-lg font-semibold mb-2">Upload Videos</h3>
          <p className="text-sm text-gray-600">
            Upload game footage from any source - phone recordings, broadcasts, or
            overhead cameras
          </p>
        </div>

        <div className="card text-center">
          <div className="text-4xl mb-3">🏷️</div>
          <h3 className="text-lg font-semibold mb-2">Tag Events</h3>
          <p className="text-sm text-gray-600">
            Manually tag shots, rebounds, assists, steals, blocks, and turnovers
          </p>
        </div>

        <div className="card text-center">
          <div className="text-4xl mb-3">📊</div>
          <h3 className="text-lg font-semibold mb-2">Track Stats</h3>
          <p className="text-sm text-gray-600">
            Automatic aggregation of player and team statistics from tagged events
          </p>
        </div>

        <div className="card text-center">
          <div className="text-4xl mb-3">🎬</div>
          <h3 className="text-lg font-semibold mb-2">Generate Reels</h3>
          <p className="text-sm text-gray-600">
            Auto-create highlight reels in 9:16 or 16:9 format with overlays
          </p>
        </div>
      </div>

      <div className="text-center">
        <Link to="/games" className="btn btn-primary text-lg px-8 py-3">
          Get Started →
        </Link>
      </div>

      <div className="mt-16 card bg-blue-50 border border-blue-200">
        <h2 className="text-2xl font-bold mb-4">Phase 1: Manual Tagging MVP</h2>
        <div className="space-y-2 text-gray-700">
          <div className="flex items-start gap-2">
            <span className="text-green-600">✓</span>
            <span>Video upload and storage</span>
          </div>
          <div className="flex items-start gap-2">
            <span className="text-green-600">✓</span>
            <span>Manual event tagging interface</span>
          </div>
          <div className="flex items-start gap-2">
            <span className="text-green-600">✓</span>
            <span>Automatic stats aggregation</span>
          </div>
          <div className="flex items-start gap-2">
            <span className="text-green-600">✓</span>
            <span>Highlight reel generation with overlays</span>
          </div>
        </div>
      </div>
    </div>
  )
}
