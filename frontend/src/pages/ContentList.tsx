import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { FileText, Image, Video, Download, Loader2, RefreshCw } from "lucide-react";
import api from "../lib/api";
import type { Content } from "../lib/types";

export default function ContentList() {
  const [contents, setContents] = useState<Content[]>([]);
  const [filter, setFilter] = useState<string>("");
  const [expandedId, setExpandedId] = useState<number | null>(null);
  const [videoUrls, setVideoUrls] = useState<Record<number, string>>({});
  const [polling, setPolling] = useState<Record<number, boolean>>({});

  useEffect(() => {
    loadContent();
  }, [filter]);

  const loadContent = () => {
    const params = filter ? `?content_type=${filter}` : "";
    api.get(`/content/${params}`).then((r) => setContents(r.data));
  };

  const checkVideoStatus = async (contentId: number) => {
    setPolling((p) => ({ ...p, [contentId]: true }));
    try {
      const { data } = await api.get(`/content/${contentId}/video-status`);
      if (data.status === "completed" && data.video_url) {
        setVideoUrls((v) => ({ ...v, [contentId]: data.video_url }));
        loadContent();
      } else if (data.status === "failed") {
        loadContent();
      }
    } catch {
      // ignore
    } finally {
      setPolling((p) => ({ ...p, [contentId]: false }));
    }
  };

  const typeIcon = (type: string) => {
    switch (type) {
      case "copy": return <FileText className="w-4 h-4" />;
      case "script": return <FileText className="w-4 h-4" />;
      case "image": return <Image className="w-4 h-4" />;
      case "video": return <Video className="w-4 h-4" />;
      default: return <FileText className="w-4 h-4" />;
    }
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Content</h1>
        <button onClick={loadContent} className="text-gray-400 hover:text-white">
          <RefreshCw className="w-4 h-4" />
        </button>
      </div>

      <div className="flex gap-2 mb-6">
        {["", "copy", "script", "image", "video"].map((f) => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            className={`px-3 py-1.5 rounded-lg text-sm ${
              filter === f ? "bg-purple-600" : "bg-gray-800 text-gray-400 hover:bg-gray-700"
            }`}
          >
            {f || "All"}
          </button>
        ))}
      </div>

      <div className="space-y-3">
        {contents.map((content) => (
          <div key={content.id} className="bg-gray-900 border border-gray-800 rounded-xl overflow-hidden">
            {/* Header */}
            <div
              className="flex items-start justify-between p-5 cursor-pointer hover:bg-gray-800/50"
              onClick={() => setExpandedId(expandedId === content.id ? null : content.id)}
            >
              <div className="flex items-start gap-3 flex-1">
                <div className="mt-1 text-gray-400">{typeIcon(content.content_type)}</div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1">
                    <TypeBadge type={content.content_type} />
                    <span className="text-gray-500 text-xs">{content.platform}</span>
                    <StatusBadge status={content.status} />
                    {content.campaign_id && (
                      <Link
                        to={`/campaigns/${content.campaign_id}`}
                        onClick={(e) => e.stopPropagation()}
                        className="text-xs text-purple-400 hover:underline"
                      >
                        Campaign #{content.campaign_id}
                      </Link>
                    )}
                  </div>
                  <p className="text-sm text-gray-300 truncate">
                    {content.generated_text?.slice(0, 100) || content.prompt?.slice(0, 100) || "No text"}
                  </p>
                  <p className="text-xs text-gray-600 mt-1">
                    {new Date(content.created_at).toLocaleString()}
                  </p>
                </div>
              </div>
              <span className="text-xs text-gray-500 ml-2">{content.credits_used} cr</span>
            </div>

            {/* Expanded content */}
            {expandedId === content.id && (
              <div className="px-5 pb-5 border-t border-gray-800 pt-4">
                {content.generated_text && (
                  <div className="bg-gray-800 rounded-lg p-4 whitespace-pre-wrap text-sm leading-relaxed max-h-64 overflow-y-auto mb-4">
                    {content.generated_text}
                  </div>
                )}

                {content.content_type === "video" && (
                  <div>
                    {(content.status === "completed" && content.asset_url?.startsWith("http")) || videoUrls[content.id] ? (
                      <div className="space-y-3">
                        <video
                          src={videoUrls[content.id] || content.asset_url!}
                          controls
                          className="w-full rounded-lg"
                          style={{ maxHeight: "400px" }}
                        />
                        <a
                          href={videoUrls[content.id] || content.asset_url!}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-2 px-3 py-1.5 bg-purple-600 hover:bg-purple-700 rounded-lg text-sm"
                        >
                          <Download className="w-3 h-3" />
                          Download
                        </a>
                      </div>
                    ) : content.status === "generating" ? (
                      <button
                        onClick={(e) => { e.stopPropagation(); checkVideoStatus(content.id); }}
                        disabled={polling[content.id]}
                        className="flex items-center gap-2 px-3 py-1.5 bg-yellow-600/20 text-yellow-400 rounded-lg text-sm hover:bg-yellow-600/30"
                      >
                        {polling[content.id] ? (
                          <Loader2 className="w-3 h-3 animate-spin" />
                        ) : (
                          <RefreshCw className="w-3 h-3" />
                        )}
                        Check video status
                      </button>
                    ) : null}
                  </div>
                )}

                {content.content_type === "image" && content.asset_url && (
                  <div>
                    <img src={content.asset_url} alt="Generated" className="rounded-lg max-w-full max-h-80" />
                    <a
                      href={content.asset_url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-2 mt-2 px-3 py-1.5 bg-purple-600 hover:bg-purple-700 rounded-lg text-sm"
                    >
                      <Download className="w-3 h-3" />
                      Download
                    </a>
                  </div>
                )}
              </div>
            )}
          </div>
        ))}
        {contents.length === 0 && (
          <p className="text-gray-500 text-center py-8">No content generated yet</p>
        )}
      </div>
    </div>
  );
}

function TypeBadge({ type }: { type: string }) {
  const colors: Record<string, string> = {
    copy: "bg-blue-500/20 text-blue-400",
    script: "bg-green-500/20 text-green-400",
    image: "bg-purple-500/20 text-purple-400",
    video: "bg-red-500/20 text-red-400",
  };
  return (
    <span className={`px-2 py-0.5 rounded text-xs font-medium ${colors[type] || "bg-gray-700 text-gray-300"}`}>
      {type}
    </span>
  );
}

function StatusBadge({ status }: { status: string }) {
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
