import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import Dashboard from './pages/Dashboard';
import Analyze from './pages/Analyze';
import Report from './pages/Report';
import { Activity } from 'lucide-react';

function App() {
  return (
    <Router>
      <div className="min-h-screen flex flex-col bg-slate-950 text-slate-200">
        <header className="border-b border-slate-800 bg-slate-900/50 backdrop-blur-md sticky top-0 z-50">
          <div className="container mx-auto px-4 h-16 flex items-center justify-between">
            <Link to="/" className="flex items-center gap-2 text-xl font-bold bg-gradient-to-r from-blue-400 to-indigo-400 bg-clip-text text-transparent">
              <Activity className="w-6 h-6 text-blue-400" />
              IGNITE Insight
            </Link>
            <nav className="flex gap-6 text-sm font-medium">
              <Link to="/" className="hover:text-blue-400 transition-colors">Dashboard</Link>
              <Link to="/analyze" className="px-4 py-2 bg-blue-500 hover:bg-blue-600 text-white rounded-md shadow-[0_0_15px_rgba(59,130,246,0.5)] transition-all">
                New Analysis
              </Link>
            </nav>
          </div>
        </header>

        <main className="flex-1 container mx-auto px-4 py-8">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/analyze" element={<Analyze />} />
            <Route path="/report/:id" element={<Report />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
