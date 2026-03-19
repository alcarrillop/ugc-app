import { useEffect, useRef, useState } from "react";
import {
  Upload,
  Video,
  Mic,
  Camera,
  CheckCircle,
  XCircle,
  Loader2,
  Plus,
  RefreshCw,
} from "lucide-react";
import api from "../lib/api";
import type { CreatorProfile } from "../lib/types";

export default function CreatorSetup() {
  const [profiles, setProfiles] = useState<CreatorProfile[]>([]);
  const [activeProfile, setActiveProfile] = useState<CreatorProfile | null>(null);
  const [showCreate, setShowCreate] = useState(false);
  const [createForm, setCreateForm] = useState({ name: "", physical_description: "" });
  const [uploading, setUploading] = useState<string | null>(null);
  const [training, setTraining] = useState<string | null>(null);
  const [trainingStatus, setTrainingStatus] = useState<Record<string, string> | null>(null);
  const pollingRef = useRef<ReturnType<typeof setInterval> | null>(null);

  useEffect(() => {
    loadProfiles();
    return () => {
      if (pollingRef.current) clearInterval(pollingRef.current);
    };
  }, []);

  const loadProfiles = async () => {
    const { data } = await api.get("/creator-profile/");
    setProfiles(data);
    if (data.length > 0 && !activeProfile) {
      setActiveProfile(data[0]);
    }
  };

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    const { data } = await api.post("/creator-profile/", createForm);
    setProfiles((p) => [...p, data]);
    setActiveProfile(data);
    setShowCreate(false);
    setCreateForm({ name: "", physical_description: "" });
  };

  const uploadFile = async (type: "video" | "audio" | "photos", files: FileList) => {
    if (!activeProfile) return;
    setUploading(type);
    const formData = new FormData();
    if (type === "photos") {
      Array.from(files).forEach((f) => formData.append("files", f));
    } else {
      formData.append("file", files[0]);
    }
    try {
      const endpoint = type === "video" ? "upload-video" : type === "audio" ? "upload-audio" : "upload-photos";
      const { data } = await api.post(`/creator-profile/${activeProfile.id}/${endpoint}`, formData);
      setActiveProfile(data);
      setProfiles((p) => p.map((pr) => (pr.id === data.id ? data : pr)));
    } catch (err: any) {
      alert(err.response?.data?.detail || "Upload failed");
    } finally {
      setUploading(null);
    }
  };

  const startTraining = async (type: "avatar" | "voice" | "lora") => {
    if (!activeProfile) return;
    setTraining(type);
    try {
      const endpoint = type === "avatar" ? "train-avatar" : type === "voice" ? "train-voice" : "train-lora";
      const { data } = await api.post(`/creator-profile/${activeProfile.id}/${endpoint}`);
      setActiveProfile(data);
      setProfiles((p) => p.map((pr) => (pr.id === data.id ? data : pr)));
      startStatusPolling();
    } catch (err: any) {
      alert(err.response?.data?.detail || "Training failed to start");
    } finally {
      setTraining(null);
    }
  };

  const startStatusPolling = () => {
    if (pollingRef.current) clearInterval(pollingRef.current);
    pollingRef.current = setInterval(async () => {
      if (!activeProfile) return;
      try {
        const { data } = await api.get(`/creator-profile/${activeProfile.id}/training-status`);
        setTrainingStatus(data);
        // If nothing is training anymore, stop polling
        if (data.avatar !== "training" && data.voice !== "training" && data.lora !== "training") {
          if (pollingRef.current) clearInterval(pollingRef.current);
          loadProfiles();
        }
      } catch {
        // ignore
      }
    }, 15000);
  };

  const checkStatus = async () => {
    if (!activeProfile) return;
    const { data } = await api.get(`/creator-profile/${activeProfile.id}/training-status`);
    setTrainingStatus(data);
    loadProfiles();
  };

  const p = activeProfile;

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">My Avatar</h1>
        <button
          onClick={() => setShowCreate(!showCreate)}
          className="flex items-center gap-2 px-4 py-2 bg-purple-600 hover:bg-purple-700 rounded-lg"
        >
          <Plus className="w-4 h-4" />
          New Profile
        </button>
      </div>

      {showCreate && (
        <form onSubmit={handleCreate} className="bg-gray-900 border border-gray-800 rounded-xl p-6 mb-6 space-y-4">
          <input
            type="text"
            placeholder="Profile name"
            value={createForm.name}
            onChange={(e) => setCreateForm({ ...createForm, name: e.target.value })}
            required
            className="w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-lg focus:outline-none focus:border-purple-500"
          />
          <textarea
            placeholder="Physical description (used in image generation prompts)"
            value={createForm.physical_description}
            onChange={(e) => setCreateForm({ ...createForm, physical_description: e.target.value })}
            rows={3}
            className="w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-lg focus:outline-none focus:border-purple-500"
          />
          <button type="submit" className="px-6 py-2 bg-purple-600 hover:bg-purple-700 rounded-lg">
            Create Profile
          </button>
        </form>
      )}

      {/* Profile selector */}
      {profiles.length > 1 && (
        <div className="flex gap-2 mb-6">
          {profiles.map((pr) => (
            <button
              key={pr.id}
              onClick={() => setActiveProfile(pr)}
              className={`px-4 py-2 rounded-lg text-sm ${
                activeProfile?.id === pr.id ? "bg-purple-600" : "bg-gray-800 text-gray-400 hover:bg-gray-700"
              }`}
            >
              {pr.name}
            </button>
          ))}
        </div>
      )}

      {p && (
        <div className="space-y-6">
          {/* Profile info */}
          <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold">{p.name}</h2>
              <button onClick={checkStatus} className="text-gray-400 hover:text-white">
                <RefreshCw className="w-4 h-4" />
              </button>
            </div>
            {p.physical_description && (
              <p className="text-gray-400 text-sm mb-4">{p.physical_description}</p>
            )}

            {/* Readiness summary */}
            <div className="flex gap-3">
              <StatusPill label="Avatar" status={trainingStatus?.avatar || p.avatar_training_status} />
              <StatusPill label="Voice" status={trainingStatus?.voice || p.voice_training_status} />
              <StatusPill label="LoRA" status={trainingStatus?.lora || p.lora_training_status} />
            </div>
          </div>

          {/* Avatar training */}
          <TrainingCard
            title="Avatar (HeyGen)"
            description="Upload a 2-5 minute video of the creator talking to camera. Good lighting, clear audio."
            icon={<Video className="w-5 h-5" />}
            status={p.avatar_training_status}
            hasAsset={!!p.training_video_url}
            assetLabel={p.training_video_url ? "Video uploaded" : undefined}
            uploading={uploading === "video"}
            training={training === "avatar"}
            onUpload={(files) => uploadFile("video", files)}
            onTrain={() => startTraining("avatar")}
            accept="video/*"
          />

          {/* Voice clone */}
          <TrainingCard
            title="Voice Clone (HeyGen)"
            description="Upload 1-5 minutes of clear speech audio. Minimal background noise."
            icon={<Mic className="w-5 h-5" />}
            status={p.voice_training_status}
            hasAsset={!!p.training_audio_url}
            assetLabel={p.training_audio_url ? "Audio uploaded" : undefined}
            uploading={uploading === "audio"}
            training={training === "voice"}
            onUpload={(files) => uploadFile("audio", files)}
            onTrain={() => startTraining("voice")}
            accept="audio/*"
          />

          {/* LoRA training */}
          <TrainingCard
            title="Image Model (LoRA)"
            description="Upload 10-20 high-quality photos from different angles. This trains a model to generate images with the creator's likeness."
            icon={<Camera className="w-5 h-5" />}
            status={p.lora_training_status}
            hasAsset={!!p.training_photos_url}
            assetLabel={p.training_photos_url ? "Photos uploaded" : undefined}
            uploading={uploading === "photos"}
            training={training === "lora"}
            onUpload={(files) => uploadFile("photos", files)}
            onTrain={() => startTraining("lora")}
            accept="image/*"
            multiple
          />
        </div>
      )}

      {profiles.length === 0 && !showCreate && (
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-12 text-center">
          <p className="text-gray-400 mb-4">No creator profile yet. Create one to start training your avatar.</p>
          <button
            onClick={() => setShowCreate(true)}
            className="inline-flex items-center gap-2 px-4 py-2 bg-purple-600 rounded-lg hover:bg-purple-700"
          >
            <Plus className="w-4 h-4" />
            Create Profile
          </button>
        </div>
      )}
    </div>
  );
}

function TrainingCard({
  title,
  description,
  icon,
  status,
  hasAsset,
  assetLabel,
  uploading,
  training,
  onUpload,
  onTrain,
  accept,
  multiple,
}: {
  title: string;
  description: string;
  icon: React.ReactNode;
  status: string;
  hasAsset: boolean;
  assetLabel?: string;
  uploading: boolean;
  training: boolean;
  onUpload: (files: FileList) => void;
  onTrain: () => void;
  accept: string;
  multiple?: boolean;
}) {
  const fileRef = useRef<HTMLInputElement>(null);

  return (
    <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
      <div className="flex items-start gap-3 mb-4">
        <div className="text-purple-400 mt-0.5">{icon}</div>
        <div className="flex-1">
          <div className="flex items-center justify-between">
            <h3 className="font-semibold">{title}</h3>
            <StatusPill label="" status={status} />
          </div>
          <p className="text-gray-500 text-sm mt-1">{description}</p>
        </div>
      </div>

      <div className="flex items-center gap-3">
        <input
          ref={fileRef}
          type="file"
          accept={accept}
          multiple={multiple}
          className="hidden"
          onChange={(e) => e.target.files && onUpload(e.target.files)}
        />
        <button
          onClick={() => fileRef.current?.click()}
          disabled={uploading || status === "ready"}
          className="flex items-center gap-2 px-4 py-2 bg-gray-800 hover:bg-gray-700 rounded-lg text-sm disabled:opacity-50"
        >
          {uploading ? (
            <Loader2 className="w-4 h-4 animate-spin" />
          ) : (
            <Upload className="w-4 h-4" />
          )}
          {uploading ? "Uploading..." : "Upload"}
        </button>

        {hasAsset && status !== "ready" && status !== "training" && (
          <button
            onClick={onTrain}
            disabled={training}
            className="flex items-center gap-2 px-4 py-2 bg-purple-600 hover:bg-purple-700 rounded-lg text-sm disabled:opacity-50"
          >
            {training ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : null}
            {training ? "Starting..." : "Start Training"}
          </button>
        )}

        {assetLabel && (
          <span className="text-xs text-gray-500">{assetLabel}</span>
        )}
      </div>
    </div>
  );
}

function StatusPill({ label, status }: { label: string; status: string }) {
  const config: Record<string, { bg: string; icon: React.ReactNode }> = {
    not_started: { bg: "bg-gray-500/20 text-gray-400", icon: null },
    uploading: { bg: "bg-blue-500/20 text-blue-400", icon: <Upload className="w-3 h-3" /> },
    training: { bg: "bg-yellow-500/20 text-yellow-400", icon: <Loader2 className="w-3 h-3 animate-spin" /> },
    ready: { bg: "bg-green-500/20 text-green-400", icon: <CheckCircle className="w-3 h-3" /> },
    failed: { bg: "bg-red-500/20 text-red-400", icon: <XCircle className="w-3 h-3" /> },
  };
  const c = config[status] || config.not_started;
  return (
    <span className={`inline-flex items-center gap-1 px-2 py-1 rounded text-xs font-medium ${c.bg}`}>
      {c.icon}
      {label ? `${label}: ` : ""}{status}
    </span>
  );
}
