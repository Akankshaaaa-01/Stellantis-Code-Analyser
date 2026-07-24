import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { apiClient } from '../api/client';
import DependencyGraph from '../components/DependencyGraph';
import RiskCard from '../components/RiskCard';
import {
  AlertTriangle, Users, TestTube2, MessageSquare, Loader2,
  GitCommit, Send, CheckCircle2,
} from 'lucide-react';

export default function Report() {
  const { id } = useParams();
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [posting, setPosting] = useState(false);
  const [commentStatus, setCommentStatus] = useState<'idle' | 'success' | 'error'>('idle');
  const [commentError, setCommentError] = useState('');

  useEffect(() => {
    let cancelled = false;

    const fetchReport = async () => {
      try {
        const res = await apiClient.get(`/analyze/${id}`);
        if (cancelled) return;
        setData(res.data);
        if (res.data.status === 'completed' || res.data.status === 'failed') {
          setLoading(false);
        } else {
          setTimeout(fetchReport, 2000);
        }
      } catch (err) {
        console.error(err);
        if (!cancelled) setLoading(false);
      }
    };

    fetchReport();
    return () => { cancelled = true; };
  }, [id]);

  const handlePostComment = async () => {
    if (!data) return;
    setPosting(true);
    setCommentStatus('idle');
    setCommentError('');
    try {
      await apiClient.post('/github/comment', {
        analysis_id: data.id,
        repo_url: data.repo_url,
        pr_number: data.pr_number,
      });
      setCommentStatus('success');
    } catch (err: any) {
      setCommentStatus('error');
      setCommentError(err.response?.data?.detail || 'Failed to post comment');
    } finally {
      setPosting(false);
    }
  };

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center h-[60vh]">
        <div className="relative">
          <div className="absolute inset-0 bg-blue-500 blur-xl opacity-20 rounded-full animate-pulse" />
          <Loader2 className="w-16 h-16 text-blue-500 animate-spin relative" />
        </div>
        <p className="mt-6 text-slate-400 text-lg animate-pulse">
          Cloning repository, parsing AST, calculating blast radius...
        </p>
      </div>
    );
  }

  if (!data || data.status === 'failed') {
    return (
      <div className="text-center mt-20">
        <div className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-rose-500/20 mb-4">
          <AlertTriangle className="w-8 h-8 text-rose-500" />
        </div>
        <h2 className="text-2xl font-bold">Analysis Failed</h2>
        <p className="text-slate-400 mt-2">
          Could not complete the impact analysis. Ensure GITHUB_TOKEN is set and the PR is valid.
        </p>
      </div>
    );
  }

  const {
    risk_score, blast_radius, team_impact, ai_summary,
    recommended_tests, graph_data, changed_files,
  } = data;

  const affectedOnly = (blast_radius?.files || []).filter(
    (f: string) => !(changed_files || []).includes(f)
  );

  const isDemo = data.repo_url?.startsWith('demo://');

  return (
    <div className="max-w-6xl mx-auto space-y-8">
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-6 p-6 bg-slate-900 border border-slate-800 rounded-2xl shadow-lg">
        <div>
          <div className="flex items-center gap-2 text-slate-400 mb-2">
            <GitCommit className="w-4 h-4" />
            <span>PR Analysis Report</span>
          </div>
          <h1 className="text-2xl md:text-3xl font-bold flex flex-wrap items-center gap-3">
            {isDemo ? 'Demo: Checkout API' : data.repo_url.replace('https://github.com/', '')}
            {!isDemo && data.pr_number ? (
              <span className="text-blue-400">#{data.pr_number}</span>
            ) : isDemo ? (
              <span className="text-emerald-400 text-lg">Instant Demo</span>
            ) : null}
          </h1>
          {changed_files?.length > 0 && (
            <p className="text-sm text-slate-500 mt-2">
              {changed_files.length} file(s) changed in this PR
            </p>
          )}
        </div>
        <div className="flex flex-col gap-3 w-full md:w-auto">
          <RiskCard riskScore={risk_score} />
          {!isDemo && data.pr_number > 0 && (
            <>
              <button
                onClick={handlePostComment}
                disabled={posting || commentStatus === 'success'}
                className="flex items-center justify-center gap-2 px-4 py-2.5 bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white rounded-lg text-sm font-semibold transition-all"
              >
                {posting ? (
                  <><Loader2 className="w-4 h-4 animate-spin" /> Posting...</>
                ) : commentStatus === 'success' ? (
                  <><CheckCircle2 className="w-4 h-4" /> Posted to PR</>
                ) : (
                  <><Send className="w-4 h-4" /> Post Comment to GitHub PR</>
                )}
              </button>
              {commentStatus === 'error' && (
                <p className="text-xs text-rose-400">{commentError}</p>
              )}
            </>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-1 space-y-8">
          <div className="bg-slate-900 border border-slate-800 p-6 rounded-2xl shadow-lg relative overflow-hidden">
            <div className="absolute top-0 right-0 w-32 h-32 bg-blue-500/10 blur-3xl rounded-full" />
            <h3 className="text-xl font-bold mb-4 flex items-center gap-2">
              <MessageSquare className="w-5 h-5 text-blue-400" />
              AI Impact Summary
            </h3>
            {ai_summary ? (
              <div className="space-y-4 text-slate-300 relative z-10">
                <p>{ai_summary.impact_summary}</p>
                <div className="p-4 bg-slate-950 rounded-lg border border-slate-800">
                  <span className="text-xs text-slate-500 uppercase font-semibold block mb-1">Recommendation</span>
                  <span className="font-medium text-emerald-400">{ai_summary.deployment_recommendation}</span>
                </div>
                <div>
                  <span className="text-xs text-slate-500 uppercase font-semibold block mb-1">Explanation</span>
                  <p className="text-sm">{ai_summary.explanation}</p>
                </div>
                {ai_summary.reviewer_summary && (
                  <div>
                    <span className="text-xs text-slate-500 uppercase font-semibold block mb-1">Reviewer Focus</span>
                    <p className="text-sm">{ai_summary.reviewer_summary}</p>
                  </div>
                )}
              </div>
            ) : (
              <p className="text-slate-500 italic">No AI summary generated.</p>
            )}
          </div>

          <div className="bg-slate-900 border border-slate-800 p-6 rounded-2xl shadow-lg">
            <h3 className="text-xl font-bold mb-4">Blast Radius</h3>
            <div className="grid grid-cols-2 gap-4">
              <div className="bg-slate-950 p-4 rounded-xl border border-slate-800 text-center">
                <span className="block text-3xl font-bold text-indigo-400">{blast_radius?.files?.length || 0}</span>
                <span className="text-xs text-slate-500 uppercase tracking-wider">Files Affected</span>
              </div>
              <div className="bg-slate-950 p-4 rounded-xl border border-slate-800 text-center">
                <span className="block text-3xl font-bold text-fuchsia-400">{blast_radius?.modules?.length || 0}</span>
                <span className="text-xs text-slate-500 uppercase tracking-wider">Modules Affected</span>
              </div>
            </div>
            {changed_files?.length > 0 && (
              <div className="mt-4">
                <span className="text-xs text-slate-500 uppercase font-semibold">Changed in PR</span>
                <div className="mt-2 flex flex-wrap gap-1">
                  {changed_files.slice(0, 8).map((f: string) => (
                    <span key={f} className="text-xs px-2 py-1 bg-rose-500/20 text-rose-300 rounded border border-rose-500/30">{f}</span>
                  ))}
                </div>
              </div>
            )}
          </div>

          <div className="bg-slate-900 border border-slate-800 p-6 rounded-2xl shadow-lg">
            <h3 className="text-xl font-bold mb-4 flex items-center gap-2">
              <Users className="w-5 h-5 text-indigo-400" /> Team Impact
            </h3>
            <div className="space-y-4">
              <div>
                <span className="text-sm text-slate-400 block mb-2">Affected Teams</span>
                <div className="flex flex-wrap gap-2">
                  {team_impact?.affected_teams?.map((team: string, i: number) => (
                    <span key={i} className="px-3 py-1 bg-indigo-500/20 text-indigo-300 rounded-full text-sm border border-indigo-500/30">{team}</span>
                  ))}
                </div>
              </div>
              <div>
                <span className="text-sm text-slate-400 block mb-2">Suggested Reviewers</span>
                <div className="flex flex-wrap gap-2">
                  {team_impact?.suggested_reviewers?.map((rev: string, i: number) => (
                    <span key={i} className="px-3 py-1 bg-slate-800 text-slate-300 rounded-full text-sm border border-slate-700">{rev}</span>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </div>

        <div className="lg:col-span-2 space-y-8">
          <div className="bg-slate-900 border border-slate-800 p-6 rounded-2xl shadow-lg h-[500px] flex flex-col">
            <div className="flex justify-between items-center mb-4">
              <h3 className="text-xl font-bold">Impact Dependency Graph</h3>
              <div className="flex gap-3 text-xs">
                <span className="flex items-center gap-1"><span className="w-3 h-3 rounded bg-rose-500" /> Changed</span>
                <span className="flex items-center gap-1"><span className="w-3 h-3 rounded bg-violet-600" /> Affected</span>
              </div>
            </div>
            <div className="flex-1 bg-slate-950 rounded-xl border border-slate-800 overflow-hidden">
              {graph_data ? (
                <DependencyGraph
                  graphData={graph_data}
                  changedFiles={changed_files || []}
                  affectedFiles={affectedOnly}
                />
              ) : (
                <div className="w-full h-full flex items-center justify-center text-slate-500">Graph data unavailable</div>
              )}
            </div>
          </div>

          <div className="bg-slate-900 border border-slate-800 p-6 rounded-2xl shadow-lg">
            <h3 className="text-xl font-bold mb-4 flex items-center gap-2">
              <TestTube2 className="w-5 h-5 text-emerald-400" /> Recommended Tests
            </h3>
            <div className="space-y-4">
              {recommended_tests?.map((rec: any, idx: number) => (
                <div key={idx} className="bg-slate-950 p-4 rounded-xl border border-slate-800">
                  <span className="font-semibold text-emerald-400">{rec.category}</span>
                  <p className="text-sm text-slate-400 mb-3 mt-1">{rec.reason}</p>
                  <div className="flex flex-wrap gap-2">
                    {rec.tests.map((t: string, i: number) => (
                      <span key={i} className="font-mono text-xs px-2 py-1 bg-slate-800 rounded text-slate-300">{t}</span>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
