import { Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import HomePage from './pages/HomePage'
import GamesPage from './pages/GamesPage'
import GameDetailPage from './pages/GameDetailPage'
import TaggingInterface from './pages/TaggingInterface'
import ReelsPage from './pages/ReelsPage'

function App() {
  return (
    <Routes>
      <Route path="/" element={<Layout />}>
        <Route index element={<HomePage />} />
        <Route path="games" element={<GamesPage />} />
        <Route path="games/:gameId" element={<GameDetailPage />} />
        <Route path="games/:gameId/tag" element={<TaggingInterface />} />
        <Route path="reels" element={<ReelsPage />} />
      </Route>
    </Routes>
  )
}

export default App
