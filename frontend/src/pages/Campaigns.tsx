import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Sparkles,
  CheckCircle,
  Loader2,
  XCircle,
  RefreshCw,
} from "lucide-react";
import api from "../lib/api";
import type { Campaign } from "../lib/types";

export default function Campaigns() {
  const [campaigns, setCampaigns] = useState<Campaign[]>([]);

  useEffect(() => {
    loadCampaigns();
  }, []);

  const loadCampaigns = () => {
    api.get("/campaigns/").then((r) => setCampaigns(r.data));
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Campaigns</h1>
        <div className="flex items-center gap-3">
          <button onClick={loadCampaigns} className="text-gray-400 hover:text-white">
            <RefreshCw className="w-4 h-4" />
          </button>
          <Link
            to="/generate"
            className="flex items-center gap-2 px-4 py-2 bg-purple-600 hover:bg-purple-700 rounded-lg"
          >
            <Sparkles className="w-4 h-4" />
            New Campaign
          </Link>
        </div>
      </div>

      <div className="space-y-3">
        {campaigns.map((c) => (
          <Link
            key={c.id}
            to={`/campaigns/${c.id}`}
            className="flex items-center justify-between bg-gray-900 border border-gray-800 rounded-xl p-5 hover:border-gray-700 transition-colors"
          >
            <div className="flex items-center gap-4">
              <StatusIcon status={c.status} />
              <div>
                <p className="font-medium">Campaign #{c.id}</p>
                <p className="text-sm text-gray-500 mt-1">
                  {c.platform} &middot; {c.language} &middot; {c.total_credits_used} credits
                </p>
                <p className="text-xs text-gray-600 mt-1">
                  {new Date(c.created_at).toLocaleString()}
                </p>
              </div>
            </div>
            <StatusBadge status={c.status} />
          </Link>
        ))}
        {campaigns.length === 0 && (
          <div className="bg-gray-900 border border-gray-800 rounded-xl p-12 text-center">
            <p className="text-gray-400 mb-4">No campaigns yet</p>
            <Link
              to="/generate"
              className="inline-flex items-center gap-2 px-4 py-2 bg-purple-600 rounded-lg hover:bg-purple-700"
            >
              <Sparkles className="w-4 h-4" />
              Create your first campaign
            </Link>
          </div>
        )}
      </div>
    </div>
  );
}

function StatusIcon({ status }: { status: string }) {
  switch (status) {
    case "completed":
      return <CheckCircle className="w-5 h-5 text-green-400" />;
    case "generating":
      return <Loader2 className="w-5 h-5 text-yellow-400 animate-spin" />;
    case "partial":
      return <XCircle className="w-5 h-5 text-orange-400" />;
    case "failed":
      return <XCircle className="w-5 h-5 text-red-400" />;
    default:
      return <div className="w-5 h-5 rounded-full bg-gray-600" />;
  }
}

function StatusBadge({ status }: { status: string }) {
  const config: Record<string, string> = {
    completed: "bg-green-500/20 text-green-400",
    generating: "bg-yellow-500/20 text-yellow-400",
    partial: "bg-orange-500/20 text-orange-400",
    failed: "bg-red-500/20 text-red-400",
    pending: "bg-gray-500/20 text-gray-400",
  };
  return (
    <span className={`px-3 py-1 rounded-lg text-xs font-medium ${config[status] || config.pending}`}>
      {status}
    </span>
  );
}
