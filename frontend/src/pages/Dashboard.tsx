import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  FileText,
  Image,
  Video,
  Sparkles,
  Plus,
  CheckCircle,
  XCircle,
  Loader2,
} from "lucide-react";
import api from "../lib/api";
import type { Brand, Campaign, CreatorProfile, User } from "../lib/types";

export default function Dashboard({ user }: { user: User }) {
  const [brands, setBrands] = useState<Brand[]>([]);
  const [campaigns, setCampaigns] = useState<Campaign[]>([]);
  const [profile, setProfile] = useState<CreatorProfile | null>(null);

  useEffect(() => {
    api.get("/brands/").then((r) => setBrands(r.data));
    api.get("/campaigns/").then((r) => setCampaigns(r.data));
    api.get("/creator-profile/").then((r) => {
      if (r.data.length > 0) setProfile(r.data[0]);
    });
  }, []);

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold">Hi, {user.full_name}</h1>
          <p className="text-gray-400">{user.credits} credits available</p>
        </div>
        <Link
          to="/generate"
          className="flex items-center gap-2 px-4 py-2 bg-purple-600 hover:bg-purple-700 rounded-lg transition-colors"
        >
          <Sparkles className="w-4 h-4" />
          Create Campaign
        </Link>
      </div>

      {/* Creator profile readiness */}
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-5 mb-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="font-semibold mb-1">Creator Avatar</h2>
            {profile ? (
              <div className="flex items-center gap-3">
                <span className="text-gray-400 text-sm">{profile.name}</span>
                <StatusDot label="Avatar" status={profile.avatar_training_status} />
                <StatusDot label="Voice" status={profile.voice_training_status} />
                <StatusDot label="LoRA" status={profile.lora_training_status} />
              </div>
            ) : (
              <p className="text-gray-500 text-sm">No avatar configured yet</p>
            )}
          </div>
          <Link to="/avatar" className="text-purple-400 hover:underline text-sm">
            {profile ? "Manage" : "Set up"}
          </Link>
        </div>
      </div>

      {/* Brands */}
      <div className="mb-8">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold">Your Brands</h2>
          <Link to="/brands" className="text-purple-400 hover:underline text-sm">
            View all
          </Link>
        </div>
        {brands.length === 0 ? (
          <div className="bg-gray-900 border border-gray-800 rounded-xl p-8 text-center">
            <p className="text-gray-400 mb-4">No brands yet</p>
            <Link
              to="/brands"
              className="inline-flex items-center gap-2 px-4 py-2 bg-purple-600 rounded-lg hover:bg-purple-700"
            >
              <Plus className="w-4 h-4" />
              Create Brand
            </Link>
          </div>
        ) : (
          <div className="grid grid-cols-3 gap-4">
            {brands.slice(0, 3).map((brand) => (
              <div key={brand.id} className="bg-gray-900 border border-gray-800 rounded-xl p-4">
                <h3 className="font-medium">{brand.name}</h3>
                <p className="text-gray-400 text-sm mt-1 line-clamp-2">{brand.description}</p>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Recent campaigns */}
      <div>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold">Recent Campaigns</h2>
          <Link to="/campaigns" className="text-purple-400 hover:underline text-sm">
            View all
          </Link>
        </div>
        {campaigns.length === 0 ? (
          <p className="text-gray-500">No campaigns yet. Create your first one!</p>
        ) : (
          <div className="space-y-2">
            {campaigns.slice(0, 5).map((c) => (
              <Link
                key={c.id}
                to={`/campaigns/${c.id}`}
                className="flex items-center justify-between bg-gray-900 border border-gray-800 rounded-lg p-4 hover:border-gray-700 transition-colors"
              >
                <div className="flex items-center gap-3">
                  <CampaignStatusIcon status={c.status} />
                  <div>
                    <p className="text-sm font-medium">Campaign #{c.id}</p>
                    <p className="text-xs text-gray-500">
                      {c.platform} &middot; {c.total_credits_used} credits &middot;{" "}
                      {new Date(c.created_at).toLocaleDateString()}
                    </p>
                  </div>
                </div>
                <CampaignStatusBadge status={c.status} />
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

function StatusDot({ label, status }: { label: string; status: string }) {
  const ok = status === "ready";
  const training = status === "training";
  return (
    <span
      className={`text-xs px-2 py-0.5 rounded ${
        ok ? "bg-green-500/20 text-green-400" : training ? "bg-yellow-500/20 text-yellow-400" : "bg-gray-700 text-gray-500"
      }`}
    >
      {label}
    </span>
  );
}

function CampaignStatusIcon({ status }: { status: string }) {
  switch (status) {
    case "completed":
      return <CheckCircle className="w-4 h-4 text-green-400" />;
    case "generating":
      return <Loader2 className="w-4 h-4 text-yellow-400 animate-spin" />;
    case "partial":
      return <XCircle className="w-4 h-4 text-orange-400" />;
    case "failed":
      return <XCircle className="w-4 h-4 text-red-400" />;
    default:
      return <div className="w-4 h-4 rounded-full bg-gray-600" />;
  }
}

function CampaignStatusBadge({ status }: { status: string }) {
  const colors: Record<string, string> = {
    completed: "text-green-400",
    generating: "text-yellow-400",
    partial: "text-orange-400",
    failed: "text-red-400",
    pending: "text-gray-400",
  };
  return <span className={`text-xs ${colors[status] || "text-gray-400"}`}>{status}</span>;
}
