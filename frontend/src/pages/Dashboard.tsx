import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Play, Code2, Network, ShieldAlert, Clock, ArrowRight, Loader2 } from 'lucide-react';
import { apiClient } from '../api/client';

interface AnalysisSummary {
  id: string;
  status: string;
  repo_url: string;
  pr_number: number;
  created_at: string;
  risk_score?: { score: number; level: string };
}

export default function Dashboard() {
  const [analyses, setAnalyses] = useState<AnalysisSummary[]>([]);
  const [loadingHistory, setLoadingHistory] = useState(true);

  useEffect(() => {
    apiClient.get('/analyze')
      .then((res) => setAnalyses(res.data))
      .catch(() => setAnalyses([]))
      .finally(() => setLoadingHistory(false));
  }, []);

  const getRiskBadge = (level?: string) => {
    if (level === 'High') return 'bg-rose-500/20 text-rose-400 border-rose-500/30';
    if (level === 'Medium') return 'bg-orange-500/20 text-orange-400 border-orange-500/30';
    if (level === 'Low') return 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30';
    return 'bg-slate-700 text-slate-400 border-slate-600';
  };

  return (
    <div className="space-y-12">
      <div className="flex flex-col items-center text-center py-12">
        <div className="w-20 h-20 bg-blue-500/20 rounded-2xl flex items-center justify-center mb-8 shadow-[0_0_50px_rgba(59,130,246,0.3)]">
          <Network className="w-10 h-10 text-blue-400" />
        </div>
        <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight mb-4">
          If I Change This Code,{' '}
          <span className="text-transparent bg-clip-text bg-gradient-to-r from-red-400 to-orange-400">
            What Breaks?
          </span>
        </h1>
        <p className="text-lg text-slate-400 max-w-2xl mb-8">
          AI-powered Change Impact Analysis. Visualize PR blast radius, risk scores, and team impact before merging.
        </p>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8 max-w-4xl w-full">
          <div className="bg-slate-900 border border-slate-800 p-6 rounded-xl shadow-lg text-left">
            <Code2 className="w-8 h-8 text-indigo-400 mb-4" />
            <h3 className="text-lg font-semibold mb-2">Tree-sitter AST</h3>
            <p className="text-slate-400 text-sm">Deep Python import & dependency parsing.</p>
          </div>
          <div className="bg-slate-900 border border-slate-800 p-6 rounded-xl shadow-lg text-left">
            <Network className="w-8 h-8 text-blue-400 mb-4" />
            <h3 className="text-lg font-semibold mb-2">Blast Radius Graph</h3>
            <p className="text-slate-400 text-sm">NetworkX-powered impact visualization.</p>
          </div>
          <div className="bg-slate-900 border border-slate-800 p-6 rounded-xl shadow-lg text-left">
            <ShieldAlert className="w-8 h-8 text-rose-400 mb-4" />
            <h3 className="text-lg font-semibold mb-2">Risk + Gemini AI</h3>
            <p className="text-slate-400 text-sm">Deterministic scoring with AI explanations.</p>
          </div>
        </div>

        <Link
          to="/analyze"
          className="inline-flex items-center justify-center px-8 py-4 font-bold text-white bg-blue-500 hover:bg-blue-600 rounded-xl shadow-[0_0_20px_rgba(59,130,246,0.6)] transition-all"
        >
          Start Analysis <Play className="w-5 h-5 ml-2" />
        </Link>
        <p className="text-sm text-emerald-400/80 mt-4">
          Tip: Use &quot;Instant Demo&quot; on the Analyze page for a guaranteed 2-second live demo.
        </p>
      </div>

      <div className="max-w-4xl mx-auto">
        <h2 className="text-xl font-bold mb-4 flex items-center gap-2">
          <Clock className="w-5 h-5 text-slate-400" />
          Recent Analyses
        </h2>

        {loadingHistory ? (
          <div className="flex justify-center py-8">
            <Loader2 className="w-8 h-8 animate-spin text-blue-500" />
          </div>
        ) : analyses.length === 0 ? (
          <div className="text-center py-12 bg-slate-900 border border-slate-800 rounded-xl text-slate-500">
            No analyses yet. Run your first PR analysis to see results here.
          </div>
        ) : (
          <div className="space-y-3">
            {analyses.map((a) => (
              <Link
                key={a.id}
                to={`/report/${a.id}`}
                className="flex items-center justify-between p-4 bg-slate-900 border border-slate-800 rounded-xl hover:border-blue-500/50 transition-all group"
              >
                <div>
                  <p className="font-medium text-slate-200">
                    {a.repo_url.replace('https://github.com/', '')} #{a.pr_number}
                  </p>
                  <p className="text-xs text-slate-500 mt-1">
                    {a.created_at ? new Date(a.created_at).toLocaleString() : '—'} · {a.status}
                  </p>
                </div>
                <div className="flex items-center gap-3">
                  {a.risk_score && (
                    <span className={`px-3 py-1 rounded-full text-xs font-bold border ${getRiskBadge(a.risk_score.level)}`}>
                      {a.risk_score.score} · {a.risk_score.level}
                    </span>
                  )}
                  <ArrowRight className="w-4 h-4 text-slate-500 group-hover:text-blue-400 transition-colors" />
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
