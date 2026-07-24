import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { apiClient } from '../api/client';
import { GitPullRequest, Loader2, Zap, Rocket } from 'lucide-react';

const DEMO_PRESETS = [
  {
    label: 'httpx (small Python lib)',
    repo: 'https://github.com/encode/httpx',
    pr: '3045',
  },
  {
    label: 'Starlette (ASGI framework)',
    repo: 'https://github.com/encode/starlette',
    pr: '2600',
  },
];

export default function Analyze() {
  const [repoUrl, setRepoUrl] = useState('');
  const [prNumber, setPrNumber] = useState('');
  const [mode, setMode] = useState<'pr' | 'repo'>('pr');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  const handleAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const endpoint = mode === 'pr' ? '/analyze/pr' : '/analyze/repository';
      const payload = mode === 'pr'
        ? { repo_url: repoUrl, pr_number: parseInt(prNumber, 10) }
        : { repo_url: repoUrl };

      const res = await apiClient.post(endpoint, payload);
      navigate(`/report/${res.data.id}`);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'An error occurred');
      setLoading(false);
    }
  };

  const handleInstantDemo = async () => {
    setLoading(true);
    setError('');
    try {
      const res = await apiClient.post('/analyze/demo');
      navigate(`/report/${res.data.id}`);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Demo failed');
      setLoading(false);
    }
  };

  const applyPreset = (repo: string, pr: string) => {
    setMode('pr');
    setRepoUrl(repo);
    setPrNumber(pr);
  };

  return (
    <div className="max-w-2xl mx-auto mt-12 space-y-6">
      <button
        type="button"
        onClick={handleInstantDemo}
        disabled={loading}
        className="w-full flex items-center justify-center gap-3 p-5 bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-500 hover:to-teal-500 disabled:opacity-50 rounded-2xl shadow-[0_0_25px_rgba(16,185,129,0.4)] transition-all font-bold text-lg"
      >
        {loading ? (
          <Loader2 className="animate-spin w-6 h-6" />
        ) : (
          <Rocket className="w-6 h-6" />
        )}
        Instant Demo — No GitHub Required
      </button>
      <p className="text-center text-sm text-slate-500 -mt-2">
        Perfect for judges: simulates a payment service change and shows blast radius in ~2 seconds.
      </p>

      <div className="bg-slate-900 border border-slate-800 rounded-2xl p-8 shadow-2xl">
        <div className="flex items-center gap-3 mb-6">
          <GitPullRequest className="w-8 h-8 text-slate-300" />
          <h2 className="text-2xl font-bold">Analyze GitHub Repository</h2>
        </div>

        <div className="flex gap-2 mb-6">
          <button
            type="button"
            onClick={() => setMode('pr')}
            className={`flex-1 py-2 rounded-lg text-sm font-semibold transition-colors ${
              mode === 'pr' ? 'bg-blue-600 text-white' : 'bg-slate-800 text-slate-400 hover:bg-slate-700'
            }`}
          >
            Pull Request
          </button>
          <button
            type="button"
            onClick={() => setMode('repo')}
            className={`flex-1 py-2 rounded-lg text-sm font-semibold transition-colors ${
              mode === 'repo' ? 'bg-blue-600 text-white' : 'bg-slate-800 text-slate-400 hover:bg-slate-700'
            }`}
          >
            Latest Commit
          </button>
        </div>

        {mode === 'pr' && (
          <div className="mb-6">
            <p className="text-sm text-slate-400 mb-2 flex items-center gap-1">
              <Zap className="w-4 h-4 text-yellow-400" /> Live GitHub presets (needs GITHUB_TOKEN)
            </p>
            <div className="flex flex-wrap gap-2">
              {DEMO_PRESETS.map((p) => (
                <button
                  key={p.label}
                  type="button"
                  onClick={() => applyPreset(p.repo, p.pr)}
                  className="text-xs px-3 py-1.5 bg-slate-800 hover:bg-slate-700 border border-slate-700 rounded-lg transition-colors"
                >
                  {p.label}
                </button>
              ))}
            </div>
          </div>
        )}

        <form onSubmit={handleAnalyze} className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-slate-400 mb-2">Repository URL</label>
            <input
              type="url"
              required
              value={repoUrl}
              onChange={(e) => setRepoUrl(e.target.value)}
              className="w-full bg-slate-950 border border-slate-700 rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all"
              placeholder="https://github.com/owner/repo"
            />
          </div>
          {mode === 'pr' && (
            <div>
              <label className="block text-sm font-medium text-slate-400 mb-2">Pull Request Number</label>
              <input
                type="number"
                required
                min={1}
                value={prNumber}
                onChange={(e) => setPrNumber(e.target.value)}
                className="w-full bg-slate-950 border border-slate-700 rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all"
                placeholder="e.g. 123"
              />
            </div>
          )}

          {error && (
            <div className="p-4 bg-rose-500/10 border border-rose-500/50 rounded-lg text-rose-400 text-sm">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full bg-gradient-to-r from-blue-500 to-indigo-600 hover:from-blue-600 hover:to-indigo-700 text-white font-semibold py-3 rounded-lg shadow-[0_0_15px_rgba(59,130,246,0.5)] transition-all disabled:opacity-50 disabled:cursor-not-allowed flex justify-center items-center gap-2"
          >
            {loading ? (
              <><Loader2 className="animate-spin" /> Starting Analysis...</>
            ) : mode === 'pr' ? (
              'Analyze PR Impact'
            ) : (
              'Analyze Latest Commit'
            )}
          </button>
        </form>
      </div>
    </div>
  );
}
