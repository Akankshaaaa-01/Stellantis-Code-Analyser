import { ShieldAlert } from 'lucide-react';

interface RiskScore {
  score: number;
  level: string;
  reasons?: string[];
}

interface RiskCardProps {
  riskScore: RiskScore | null;
}

export default function RiskCard({ riskScore }: RiskCardProps) {
  if (!riskScore) return null;

  const getRiskColor = (level: string) => {
    if (level === 'High') return 'text-rose-500 bg-rose-500/10 border-rose-500/50';
    if (level === 'Medium') return 'text-orange-400 bg-orange-400/10 border-orange-400/50';
    return 'text-emerald-400 bg-emerald-400/10 border-emerald-400/50';
  };

  return (
    <div className={`px-6 py-4 rounded-xl border flex flex-col shadow-lg ${getRiskColor(riskScore.level)}`}>
      <div className="flex items-center gap-2 mb-2">
        <ShieldAlert className="w-5 h-5" />
        <span className="text-sm font-semibold uppercase tracking-wider">Risk Score</span>
      </div>
      <div className="flex items-baseline gap-2 mb-3">
        <span className="text-4xl font-extrabold">{riskScore.score}</span>
        <span className="text-lg opacity-80">/ 100</span>
        <span className="ml-2 px-2 py-0.5 rounded text-xs font-bold uppercase">{riskScore.level}</span>
      </div>
      {riskScore.reasons && riskScore.reasons.length > 0 && (
        <ul className="text-sm space-y-1 opacity-90">
          {riskScore.reasons.map((reason, i) => (
            <li key={i} className="flex items-start gap-2">
              <span className="mt-1.5 w-1.5 h-1.5 rounded-full bg-current shrink-0" />
              {reason}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
