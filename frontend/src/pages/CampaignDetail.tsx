import { useEffect, useRef, useState } from "react";
import { useParams, Link } from "react-router-dom";
import {
  ArrowLeft,
  FileText,
  Image,
  Video,
  Download,
  Loader2,
  CheckCircle,
  XCircle,
  RefreshCw,
} from "lucide-react";
import api from "../lib/api";
import type { Campaign, Content } from "../lib/types";

export default function CampaignDetail() {
  const { id } = useParams();
  const [campaign, setCampaign] = useState<Campaign | null>(null);
  const [polling, setPolling] = useState(false);
  const pollingRef = useRef<ReturnType<typeof setInterval> | null>(null);

  useEffect(() => {
    loadCampaign();
    return () => {
      if (pollingRef.current) clearInterval(pollingRef.current);
    };
  }, [id]);

  const loadCampaign = async () => {
    const { data } = await api.get(`/campaigns/${id}`);
    setCampaign(data);
    if (data.status === "generating" || data.status === "pending") {
      startPolling();
    }
  };

  const startPolling = () => {
    if (pollingRef.current) clearInterval(pollingRef.current);
    pollingRef.current = setInterval(async () => {
      try {
        const { data } = await api.get(`/campaigns/${id}/status`);
        if (data.status !== "generating" && data.status !== "pending") {
          if (pollingRef.current) clearInterval(pollingRef.current);
          loadCampaign();
        }
      } catch {
        // ignore
      }
    }, 10000);
  };

  const checkStatus = async () => {
    setPolling(true);
    try {
      await api.get(`/campaigns/${id}/status`);
      await loadCampaign();
    } finally {
      setPolling(false);
    }
  };

  if (!campaign) {
    return (
      <div className="flex items-center justify-center py-20">
        <Loader2 className="w-6 h-6 animate-spin text-purple-400" />
      </div>
    );
  }

  const script = campaign.contents?.find((c) => c.content_type === "script");
  const videoContent = campaign.contents?.find((c) => c.content_type === "video");
  const images = campaign.contents?.filter((c) => c.content_type === "image") || [];
  const copy = campaign.contents?.find((c) => c.content_type === "copy");

  return (
    <div>
      <div className="flex items-center gap-4 mb-6">
        <Link to="/campaigns" className="text-gray-400 hover:text-white">
          <ArrowLeft className="w-5 h-5" />
        </Link>
        <div className="flex-1">
          <h1 className="text-2xl font-bold">Campaign #{campaign.id}</h1>
          <p className="text-gray-500 text-sm">
            {campaign.platform} &middot; {campaign.language} &middot; {campaign.total_credits_used} credits
          </p>
        </div>
        <CampaignStatusBadge status={campaign.status} />
        <button
          onClick={checkStatus}
          disabled={polling}
          className="text-gray-400 hover:text-white"
        >
          {polling ? <Loader2 className="w-4 h-4 animate-spin" /> : <RefreshCw className="w-4 h-4" />}
        </button>
      </div>

      <div className="grid grid-cols-2 gap-6">
        {/* Script */}
        <ContentCard
          title="Script"
          icon={<FileText className="w-4 h-4" />}
          content={script}
        >
          {script?.generated_text && (
            <div className="bg-gray-800 rounded-lg p-4 whitespace-pre-wrap text-sm leading-relaxed max-h-64 overflow-y-auto">
              {script.generated_text}
            </div>
          )}
        </ContentCard>

        {/* Copy */}
        <ContentCard
          title="Social Copy"
          icon={<FileText className="w-4 h-4" />}
          content={copy}
        >
          {copy?.generated_text && (
            <div className="bg-gray-800 rounded-lg p-4 whitespace-pre-wrap text-sm leading-relaxed max-h-64 overflow-y-auto">
              {copy.generated_text}
            </div>
          )}
        </ContentCard>

        {/* Video */}
        <ContentCard
          title="Avatar Video"
          icon={<Video className="w-4 h-4" />}
          content={videoContent}
          className="col-span-2"
        >
          {videoContent?.status === "generating" && (
            <div className="flex flex-col items-center gap-3 py-8 text-center">
              <Loader2 className="w-8 h-8 animate-spin text-purple-400" />
              <p className="text-gray-400">Generating video...</p>
              <p className="text-gray-600 text-xs">This may take 3-7 minutes</p>
            </div>
          )}
          {videoContent?.status === "completed" && videoContent.asset_url && (
            <div className="space-y-3">
              <video
                src={videoContent.asset_url}
                controls
                className="w-full rounded-lg max-h-[500px]"
              />
              <a
                href={videoContent.asset_url}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-2 px-4 py-2 bg-purple-600 hover:bg-purple-700 rounded-lg text-sm"
              >
                <Download className="w-4 h-4" />
                Download Video
              </a>
            </div>
          )}
          {videoContent?.status === "failed" && (
            <p className="text-red-400 text-sm">Video generation failed.</p>
          )}
        </ContentCard>

        {/* Images */}
        {images.length > 0 && (
          <div className="col-span-2">
            <h3 className="text-lg font-semibold mb-3 flex items-center gap-2">
              <Image className="w-4 h-4 text-purple-400" />
              Generated Images
            </h3>
            <div className="grid grid-cols-2 gap-4">
              {images.map((img) => (
                <div key={img.id} className="bg-gray-900 border border-gray-800 rounded-xl overflow-hidden">
                  {img.status === "completed" && img.asset_url ? (
                    <div>
                      <img src={img.asset_url} alt="Generated" className="w-full rounded-t-xl" />
                      <div className="p-3">
                        <a
                          href={img.asset_url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-2 px-3 py-1.5 bg-purple-600 hover:bg-purple-700 rounded-lg text-sm"
                        >
                          <Download className="w-3 h-3" />
                          Download
                        </a>
                      </div>
                    </div>
                  ) : img.status === "generating" ? (
                    <div className="flex items-center justify-center py-12">
                      <Loader2 className="w-6 h-6 animate-spin text-purple-400" />
                    </div>
                  ) : (
                    <div className="flex items-center justify-center py-12 text-red-400 text-sm">
                      Failed
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

function ContentCard({
  title,
  icon,
  content,
  children,
  className = "",
}: {
  title: string;
  icon: React.ReactNode;
  content: Content | undefined;
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <div className={`bg-gray-900 border border-gray-800 rounded-xl p-5 ${className}`}>
      <div className="flex items-center justify-between mb-3">
        <h3 className="font-semibold flex items-center gap-2">
          <span className="text-purple-400">{icon}</span>
          {title}
        </h3>
        {content && <ItemStatusBadge status={content.status} />}
      </div>
      {content ? children : (
        <p className="text-gray-600 text-sm">Not generated yet</p>
      )}
    </div>
  );
}

function CampaignStatusBadge({ status }: { status: string }) {
  const config: Record<string, { bg: string; icon: React.ReactNode; label: string }> = {
    pending: { bg: "bg-gray-500/20 text-gray-400", icon: null, label: "Pending" },
    generating: { bg: "bg-yellow-500/20 text-yellow-400", icon: <Loader2 className="w-3 h-3 animate-spin" />, label: "Generating" },
    completed: { bg: "bg-green-500/20 text-green-400", icon: <CheckCircle className="w-3 h-3" />, label: "Completed" },
    partial: { bg: "bg-orange-500/20 text-orange-400", icon: <XCircle className="w-3 h-3" />, label: "Partial" },
    failed: { bg: "bg-red-500/20 text-red-400", icon: <XCircle className="w-3 h-3" />, label: "Failed" },
  };
  const c = config[status] || config.pending;
  return (
    <span className={`inline-flex items-center gap-1 px-3 py-1 rounded-lg text-sm font-medium ${c.bg}`}>
      {c.icon}
      {c.label}
    </span>
  );
}

function ItemStatusBadge({ status }: { status: string }) {
  const colors: Record<string, string> = {
    completed: "bg-green-500/20 text-green-400",
    generating: "bg-yellow-500/20 text-yellow-400",
    pending: "bg-gray-500/20 text-gray-400",
    failed: "bg-red-500/20 text-red-400",
  };
  return (
    <span className={`px-2 py-0.5 rounded text-xs ${colors[status] || "bg-gray-700 text-gray-300"}`}>
      {status}
    </span>
  );
}
