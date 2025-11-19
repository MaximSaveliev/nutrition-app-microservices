# Supabase Database Schema

```sql
-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users table (extends Supabase auth.users)
CREATE TABLE IF NOT EXISTS public.users (
    id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    email TEXT NOT NULL,
    nickname TEXT,
    dietary_restrictions TEXT[] DEFAULT '{}',
    preferred_cuisines TEXT[] DEFAULT '{}',
    daily_calorie_goal INTEGER DEFAULT 2000,
    daily_protein_goal INTEGER DEFAULT 150,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Scanned dishes table
CREATE TABLE IF NOT EXISTS public.scanned_dishes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
    dish_name TEXT NOT NULL,
    nutrition JSONB NOT NULL,
    meal_type TEXT,
    image_url TEXT,
    confidence_score DECIMAL(3,2),
    scanned_at TIMESTAMPTZ DEFAULT NOW()
);

-- Recipes table
CREATE TABLE IF NOT EXISTS public.recipes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    cuisine TEXT NOT NULL,
    difficulty TEXT NOT NULL,
    prep_time_minutes INTEGER NOT NULL,
    cook_time_minutes INTEGER NOT NULL,
    servings INTEGER NOT NULL,
    ingredients JSONB NOT NULL,
    steps JSONB NOT NULL,
    nutrition_per_serving JSONB NOT NULL,
    tags TEXT[] DEFAULT '{}',
    dietary_restrictions TEXT[] DEFAULT '{}',
    image_url TEXT,
    is_public BOOLEAN DEFAULT true,
    author_id UUID NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create indexes
CREATE INDEX idx_scanned_dishes_user_id ON public.scanned_dishes(user_id);
CREATE INDEX idx_scanned_dishes_scanned_at ON public.scanned_dishes(scanned_at);
CREATE INDEX idx_recipes_author_id ON public.recipes(author_id);
CREATE INDEX idx_recipes_cuisine ON public.recipes(cuisine);
CREATE INDEX idx_recipes_is_public ON public.recipes(is_public);

-- Row Level Security (RLS)
ALTER TABLE public.users ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.scanned_dishes ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.recipes ENABLE ROW LEVEL SECURITY;

-- RLS Policies for users
CREATE POLICY "Users can view own profile" ON public.users
    FOR SELECT USING (auth.uid() = id);

CREATE POLICY "Users can update own profile" ON public.users
    FOR UPDATE USING (auth.uid() = id);

-- RLS Policies for scanned_dishes
CREATE POLICY "Users can view own dishes" ON public.scanned_dishes
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own dishes" ON public.scanned_dishes
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can delete own dishes" ON public.scanned_dishes
    FOR DELETE USING (auth.uid() = user_id);

-- RLS Policies for recipes
CREATE POLICY "Anyone can view public recipes" ON public.recipes
    FOR SELECT USING (is_public = true OR auth.uid() = author_id);

CREATE POLICY "Users can insert own recipes" ON public.recipes
    FOR INSERT WITH CHECK (auth.uid() = author_id);

CREATE POLICY "Users can update own recipes" ON public.recipes
    FOR UPDATE USING (auth.uid() = author_id);

CREATE POLICY "Users can delete own recipes" ON public.recipes
    FOR DELETE USING (auth.uid() = author_id);

-- Create storage buckets (run in Supabase Storage UI or via API)
-- 1. Create bucket: recipe-images (public)
-- 2. Create bucket: dish-images (public)

-- Trigger to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON public.users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_recipes_updated_at BEFORE UPDATE ON public.recipes
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
```

## Storage Buckets

Create these storage buckets in Supabase Dashboard:

1. **recipe-images** (public)
   - Max file size: 5MB
   - Allowed MIME types: image/*

2. **dish-images** (public)
   - Max file size: 5MB
   - Allowed MIME types: image/*
