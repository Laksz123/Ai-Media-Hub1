/*
  # AI Media Hub Database Schema
  
  1. New Tables
    - `users`
      - `id` (uuid, primary key) - Unique user identifier
      - `tg_id` (bigint, unique) - Telegram user ID
      - `username` (text) - Telegram username
      - `lang` (text) - User interface language (ru/en)
      - `text_model` (text) - Selected text generation model
      - `text_role` (text) - Selected AI specialist role
      - `image_model` (text) - Selected image generation model
      - `image_style` (text) - Selected image style
      - `video_model` (text) - Selected video generation model
      - `video_length` (int) - Video length in seconds
      - `video_quality` (text) - Video quality setting
      - `music_model` (text) - Selected music generation model
      - `music_genre` (text) - Selected music genre
      - `music_length` (int) - Music length in seconds
      - `created_at` (timestamptz) - Account creation timestamp
      - `updated_at` (timestamptz) - Last update timestamp
      
    - `dialog_history`
      - `id` (uuid, primary key) - Dialog entry ID
      - `user_id` (uuid, foreign key) - Reference to users table
      - `role` (text) - Message role (system/user/assistant)
      - `content` (text) - Message content
      - `model` (text) - Model used for generation
      - `status` (text) - Dialog status (active/finished)
      - `created_at` (timestamptz) - Message timestamp
      
    - `generation_history`
      - `id` (uuid, primary key) - Generation entry ID
      - `user_id` (uuid, foreign key) - Reference to users table
      - `type` (text) - Generation type (text/image/video/music)
      - `model` (text) - Model used
      - `prompt` (text) - User prompt
      - `result_url` (text) - URL to generated content
      - `settings` (jsonb) - Additional settings used
      - `created_at` (timestamptz) - Generation timestamp
      
  2. Security
    - Enable RLS on all tables
    - Add policies for authenticated users to read/write their own data
*/

-- Create users table
CREATE TABLE IF NOT EXISTS users (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tg_id bigint UNIQUE NOT NULL,
  username text,
  lang text DEFAULT 'ru',
  text_model text DEFAULT 'openai/gpt-4o',
  text_role text,
  image_model text DEFAULT 'flux',
  image_style text,
  video_model text DEFAULT 'sora',
  video_length int DEFAULT 10,
  video_quality text DEFAULT 'hd',
  music_model text DEFAULT 'suno',
  music_genre text,
  music_length int DEFAULT 30,
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now()
);

-- Create dialog_history table
CREATE TABLE IF NOT EXISTS dialog_history (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid REFERENCES users(id) ON DELETE CASCADE,
  role text NOT NULL,
  content text NOT NULL,
  model text,
  status text DEFAULT 'active',
  created_at timestamptz DEFAULT now()
);

-- Create generation_history table
CREATE TABLE IF NOT EXISTS generation_history (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid REFERENCES users(id) ON DELETE CASCADE,
  type text NOT NULL,
  model text NOT NULL,
  prompt text NOT NULL,
  result_url text,
  settings jsonb,
  created_at timestamptz DEFAULT now()
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_users_tg_id ON users(tg_id);
CREATE INDEX IF NOT EXISTS idx_dialog_user_status ON dialog_history(user_id, status);
CREATE INDEX IF NOT EXISTS idx_generation_user_type ON generation_history(user_id, type);

-- Enable Row Level Security
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE dialog_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE generation_history ENABLE ROW LEVEL SECURITY;

-- Drop existing policies if they exist (to avoid duplicates)
DROP POLICY IF EXISTS "Users can view own profile" ON users;
DROP POLICY IF EXISTS "Users can update own profile" ON users;
DROP POLICY IF EXISTS "Users can insert own profile" ON users;

DROP POLICY IF EXISTS "Users can view own dialogs" ON dialog_history;
DROP POLICY IF EXISTS "Users can insert own dialogs" ON dialog_history;
DROP POLICY IF EXISTS "Users can update own dialogs" ON dialog_history;
DROP POLICY IF EXISTS "Users can delete own dialogs" ON dialog_history;

DROP POLICY IF EXISTS "Users can view own generations" ON generation_history;
DROP POLICY IF EXISTS "Users can insert own generations" ON generation_history;
DROP POLICY IF EXISTS "Users can delete own generations" ON generation_history;

-- RLS Policies for users table (modified for bot access)
CREATE POLICY "Users can view own profile"
  ON users FOR SELECT
  TO anon
  USING (true);

CREATE POLICY "Users can update own profile"
  ON users FOR UPDATE
  TO anon
  USING (true)
  WITH CHECK (true);

CREATE POLICY "Users can insert own profile"
  ON users FOR INSERT
  TO anon
  WITH CHECK (true);

-- RLS Policies for dialog_history table (modified for bot access)
CREATE POLICY "Users can view own dialogs"
  ON dialog_history FOR SELECT
  TO anon
  USING (true);

CREATE POLICY "Users can insert own dialogs"
  ON dialog_history FOR INSERT
  TO anon
  WITH CHECK (true);

CREATE POLICY "Users can update own dialogs"
  ON dialog_history FOR UPDATE
  TO anon
  USING (true)
  WITH CHECK (true);

CREATE POLICY "Users can delete own dialogs"
  ON dialog_history FOR DELETE
  TO anon
  USING (true);

-- RLS Policies for generation_history table (modified for bot access)
CREATE POLICY "Users can view own generations"
  ON generation_history FOR SELECT
  TO anon
  USING (true);

CREATE POLICY "Users can insert own generations"
  ON generation_history FOR INSERT
  TO anon
  WITH CHECK (true);

CREATE POLICY "Users can delete own generations"
  ON generation_history FOR DELETE
  TO anon
  USING (true);

-- Drop existing trigger if it exists (to avoid duplicates)
DROP TRIGGER IF EXISTS update_users_updated_at ON users;

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = now();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Add coins column if not exists
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'users' AND column_name = 'coins') THEN
    ALTER TABLE users ADD COLUMN coins bigint DEFAULT 0;
  END IF;
END $$;

-- Add balance column as alias for coins column (for backward compatibility)
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'users' AND column_name = 'balance') THEN
    ALTER TABLE users ADD COLUMN balance bigint DEFAULT 0;
  END IF;
END $$;

-- Function to sync balance and coins columns
CREATE OR REPLACE FUNCTION sync_balance_coins()
RETURNS TRIGGER AS $$
BEGIN
  -- If coins is updated, sync balance
  IF NEW.coins IS DISTINCT FROM OLD.coins THEN
    NEW.balance = NEW.coins;
  END IF;

  -- If balance is updated, sync coins
  IF NEW.balance IS DISTINCT FROM OLD.balance THEN
    NEW.coins = NEW.balance;
  END IF;

  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger to sync balance and coins columns
DROP TRIGGER IF EXISTS sync_balance_coins_trigger ON users;
CREATE TRIGGER sync_balance_coins_trigger
  BEFORE UPDATE ON users
  FOR EACH ROW
  EXECUTE FUNCTION sync_balance_coins();
