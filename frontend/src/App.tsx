import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { Sidebar } from './components/Sidebar'
import { CommandCenter } from './pages/CommandCenter'
import { OpponentIntelligence } from './pages/OpponentIntelligence'
import { PlayerProfiles } from './pages/PlayerProfiles'
import { ForesightEngine } from './pages/ForesightEngine'
import { CounterStrategyLab } from './pages/CounterStrategyLab'
import { CoachCopilot } from './pages/CoachCopilot'
import { DataManagement } from './pages/DataManagement'

export default function App() {
  return (
    <BrowserRouter>
      <div className="flex min-h-screen">
        <Sidebar />
        <main className="flex-1 overflow-y-auto">
          <Routes>
            <Route path="/" element={<CommandCenter />} />
            <Route path="/teams" element={<OpponentIntelligence />} />
            <Route path="/players" element={<PlayerProfiles />} />
            <Route path="/players/:playerId" element={<PlayerProfiles />} />
            <Route path="/foresight" element={<ForesightEngine />} />
            <Route path="/counter-plan" element={<CounterStrategyLab />} />
            <Route path="/copilot" element={<CoachCopilot />} />
            <Route path="/data" element={<DataManagement />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  )
}
