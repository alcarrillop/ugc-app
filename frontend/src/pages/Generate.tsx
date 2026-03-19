import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Sparkles, Loader2, Zap } from "lucide-react";
import api from "../lib/api";
import type { Brand, CreatorProfile, Product } from "../lib/types";

const PLATFORMS = [
  { value: "instagram", label: "Instagram" },
  { value: "tiktok", label: "TikTok" },
  { value: "youtube_shorts", label: "YouTube Shorts" },
  { value: "facebook", label: "Facebook" },
  { value: "twitter", label: "Twitter/X" },
  { value: "general", label: "General" },
];

export default function Generate() {
  const navigate = useNavigate();
  const [brands, setBrands] = useState<Brand[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [profiles, setProfiles] = useState<CreatorProfile[]>([]);
  const [brandId, setBrandId] = useState<number | "">("");
  const [productId, setProductId] = useState<number | "">("");
  const [profileId, setProfileId] = useState<number | "">("");
  const [platform, setPlatform] = useState("instagram");
  const [language, setLanguage] = useState("es");
  const [prompt, setPrompt] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api.get("/brands/").then((r) => setBrands(r.data));
    api.get("/creator-profile/").then((r) => {
      setProfiles(r.data);
      if (r.data.length === 1) setProfileId(r.data[0].id);
    });
  }, []);

  useEffect(() => {
    if (brandId) {
      api.get(`/brands/${brandId}/products/`).then((r) => setProducts(r.data));
    } else {
      setProducts([]);
    }
  }, [brandId]);

  const selectedProfile = profiles.find((p) => p.id === profileId);
  const isProfileReady = selectedProfile?.avatar_training_status === "ready";
  const estimatedCredits = 33; // script(2) + video(20) + 2 images(10) + copy(1)

  const handleGenerate = async () => {
    if (!brandId || !profileId) return;
    setLoading(true);
    try {
      const { data } = await api.post("/campaigns/generate", {
        brand_id: brandId,
        product_id: productId || null,
        creator_profile_id: profileId,
        platform,
        language,
        custom_prompt: prompt || null,
      });
      navigate(`/campaigns/${data.id}`);
    } catch (err: any) {
      alert(err.response?.data?.detail || "Error generating campaign");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h1 className="text-2xl font-bold mb-2">Create Campaign</h1>
      <p className="text-gray-400 mb-6">
        Select a brand and product to generate a full content campaign: script + video + images + copy.
      </p>

      <div className="max-w-xl space-y-4">
        {/* Creator profile */}
        {profiles.length > 0 ? (
          <div>
            <label className="block text-sm text-gray-400 mb-2">Creator Profile</label>
            <div className="space-y-2">
              {profiles.map((p) => (
                <button
                  key={p.id}
                  onClick={() => setProfileId(p.id)}
                  className={`w-full flex items-center justify-between p-4 rounded-lg border text-left transition-colors ${
                    profileId === p.id
                      ? "border-purple-500 bg-purple-500/10"
                      : "border-gray-800 bg-gray-900 hover:border-gray-700"
                  }`}
                >
                  <div>
                    <p className="font-medium">{p.name}</p>
                    {p.physical_description && (
                      <p className="text-xs text-gray-500 mt-1">{p.physical_description}</p>
                    )}
                  </div>
                  <div className="flex gap-2">
                    <StatusDot label="Avatar" ok={p.avatar_training_status === "ready"} />
                    <StatusDot label="Voice" ok={p.voice_training_status === "ready"} />
                    <StatusDot label="LoRA" ok={p.lora_training_status === "ready"} />
                  </div>
                </button>
              ))}
            </div>
          </div>
        ) : (
          <div className="bg-gray-900 border border-gray-800 rounded-xl p-6 text-center">
            <p className="text-gray-400 mb-2">No creator profile found.</p>
            <a href="/avatar" className="text-purple-400 hover:underline text-sm">Set up your avatar first</a>
          </div>
        )}

        {/* Brand */}
        <div>
          <label className="block text-sm text-gray-400 mb-2">Brand</label>
          <select
            value={brandId}
            onChange={(e) => setBrandId(Number(e.target.value) || "")}
            className="w-full px-4 py-3 bg-gray-900 border border-gray-800 rounded-lg focus:outline-none focus:border-purple-500"
          >
            <option value="">Select a brand</option>
            {brands.map((b) => (
              <option key={b.id} value={b.id}>{b.name}</option>
            ))}
          </select>
        </div>

        {/* Product */}
        {products.length > 0 && (
          <div>
            <label className="block text-sm text-gray-400 mb-2">Product</label>
            <select
              value={productId}
              onChange={(e) => setProductId(Number(e.target.value) || "")}
              className="w-full px-4 py-3 bg-gray-900 border border-gray-800 rounded-lg focus:outline-none focus:border-purple-500"
            >
              <option value="">Select a product (optional)</option>
              {products.map((p) => (
                <option key={p.id} value={p.id}>{p.name}</option>
              ))}
            </select>
          </div>
        )}

        {/* Platform */}
        <div>
          <label className="block text-sm text-gray-400 mb-2">Platform</label>
          <select
            value={platform}
            onChange={(e) => setPlatform(e.target.value)}
            className="w-full px-4 py-3 bg-gray-900 border border-gray-800 rounded-lg focus:outline-none focus:border-purple-500"
          >
            {PLATFORMS.map((p) => (
              <option key={p.value} value={p.value}>{p.label}</option>
            ))}
          </select>
        </div>

        {/* Language */}
        <div>
          <label className="block text-sm text-gray-400 mb-2">Language</label>
          <div className="flex gap-2">
            <button
              onClick={() => setLanguage("es")}
              className={`px-4 py-2 rounded-lg text-sm ${language === "es" ? "bg-purple-600" : "bg-gray-800 text-gray-400"}`}
            >
              Spanish
            </button>
            <button
              onClick={() => setLanguage("en")}
              className={`px-4 py-2 rounded-lg text-sm ${language === "en" ? "bg-purple-600" : "bg-gray-800 text-gray-400"}`}
            >
              English
            </button>
          </div>
        </div>

        {/* Custom prompt */}
        <div>
          <label className="block text-sm text-gray-400 mb-2">Custom Instructions (optional)</label>
          <textarea
            placeholder="Additional instructions for the campaign..."
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            rows={3}
            className="w-full px-4 py-3 bg-gray-900 border border-gray-800 rounded-lg focus:outline-none focus:border-purple-500"
          />
        </div>

        {/* Generate button */}
        <div className="pt-2">
          <button
            onClick={handleGenerate}
            disabled={loading || !brandId || !profileId || !isProfileReady}
            className="w-full flex items-center justify-center gap-2 py-4 bg-purple-600 hover:bg-purple-700 rounded-xl font-semibold text-lg disabled:opacity-50 transition-colors"
          >
            {loading ? (
              <>
                <Loader2 className="w-5 h-5 animate-spin" />
                Generating Campaign...
              </>
            ) : (
              <>
                <Sparkles className="w-5 h-5" />
                Generate Campaign
              </>
            )}
          </button>
          <div className="flex items-center justify-center gap-2 mt-2 text-sm text-gray-500">
            <Zap className="w-3 h-3" />
            ~{estimatedCredits} credits (script + video + images + copy)
          </div>
          {profileId && !isProfileReady && (
            <p className="text-center text-yellow-400 text-sm mt-2">
              Avatar training not complete. <a href="/avatar" className="underline">Check status</a>
            </p>
          )}
        </div>
      </div>
    </div>
  );
}

function StatusDot({ label, ok }: { label: string; ok: boolean }) {
  return (
    <span className={`text-xs px-1.5 py-0.5 rounded ${ok ? "bg-green-500/20 text-green-400" : "bg-gray-700 text-gray-500"}`}>
      {label}
    </span>
  );
}
