export interface User {
  id: number;
  email: string;
  full_name: string;
  company_name: string | null;
  plan: string;
  credits: number;
}

export interface Brand {
  id: number;
  name: string;
  description: string | null;
  website: string | null;
  tone: string | null;
  target_audience: string | null;
  logo_url: string | null;
}

export interface Product {
  id: number;
  brand_id: number;
  name: string;
  description: string | null;
  category: string | null;
  key_features: string | null;
  image_urls: string[] | null;
}

export interface CreatorProfile {
  id: number;
  user_id: number;
  name: string;
  physical_description: string | null;

  heygen_avatar_id: string | null;
  avatar_training_status: string;
  training_video_url: string | null;

  voice_id: string | null;
  voice_provider: string | null;
  voice_training_status: string;
  training_audio_url: string | null;

  lora_model_id: string | null;
  lora_trigger_word: string | null;
  lora_training_status: string;
  training_photos_url: string | null;

  created_at: string;
  updated_at: string;
}

export interface Campaign {
  id: number;
  brand_id: number;
  product_id: number | null;
  creator_profile_id: number;
  platform: string;
  language: string;
  status: "pending" | "generating" | "completed" | "partial" | "failed";
  custom_prompt: string | null;
  total_credits_used: number;
  created_at: string;
  completed_at: string | null;
  contents?: Content[];
}

export interface Content {
  id: number;
  brand_id: number;
  creator_profile_id: number | null;
  product_id: number | null;
  campaign_id: number | null;
  content_type: "copy" | "image" | "video" | "script";
  platform: string;
  status: "pending" | "generating" | "completed" | "failed";
  prompt: string | null;
  generated_text: string | null;
  asset_url: string | null;
  thumbnail_url: string | null;
  credits_used: number;
  created_at: string;
  completed_at: string | null;
}
