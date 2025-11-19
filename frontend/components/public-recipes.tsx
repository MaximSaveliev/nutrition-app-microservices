"use client";

import { useEffect, useState } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Clock, Users, Flame, Beef, Apple as AppleIcon, Droplet, Wheat, Loader2 } from "lucide-react";
import Link from "next/link";
import { API_URL } from "@/lib/config";

interface Recipe {
  id: string;
  title: string;
  description?: string;
  image_url?: string;
  prep_time_minutes: number;
  cook_time_minutes: number;
  servings: number;
  difficulty: string;
  cuisine_type?: string;
  dietary_restrictions?: string[];
  nutrition: {
    calories_per_serving: number;
    protein_g: number;
    fat_g: number;
    carbs_g: number;
  };
}

const RECIPES_PER_BATCH = 6;

export function PublicRecipes() {
  const [allRecipes, setAllRecipes] = useState<Recipe[]>([]);
  const [displayedRecipes, setDisplayedRecipes] = useState<Recipe[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [hasMore, setHasMore] = useState(false);

  useEffect(() => {
    fetchPublicRecipes();
  }, []);

  async function fetchPublicRecipes() {
    try {
      const res = await fetch(`${API_URL}/recipes?is_public=true&limit=50`);
      if (!res.ok) throw new Error("Failed to fetch recipes");
      
      const data = await res.json();
      setAllRecipes(data);
      setDisplayedRecipes(data.slice(0, RECIPES_PER_BATCH));
      setHasMore(data.length > RECIPES_PER_BATCH);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function loadMore() {
    const currentLength = displayedRecipes.length;
    const nextBatch = allRecipes.slice(currentLength, currentLength + RECIPES_PER_BATCH);
    setDisplayedRecipes([...displayedRecipes, ...nextBatch]);
    setHasMore(currentLength + RECIPES_PER_BATCH < allRecipes.length);
  }

  const difficultyColors: Record<string, string> = {
    easy: "bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-300",
    medium: "bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-300",
    hard: "bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-300",
  };

  if (loading) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {[1, 2, 3, 4, 5, 6].map((i) => (
          <Card key={i} className="animate-pulse">
            <div className="h-48 bg-muted rounded-t-lg" />
            <CardHeader>
              <div className="h-6 bg-muted rounded w-3/4" />
              <div className="h-4 bg-muted rounded w-full mt-2" />
            </CardHeader>
          </Card>
        ))}
      </div>
    );
  }

  if (error) {
    return (
      <Card className="text-center py-12">
        <CardHeader>
          <AppleIcon className="h-12 w-12 mx-auto text-destructive mb-4" />
          <CardTitle>Failed to Load Recipes</CardTitle>
          <CardDescription>
            {error}. Please try again later.
          </CardDescription>
        </CardHeader>
      </Card>
    );
  }

  if (allRecipes.length === 0) {
    return (
      <Card className="text-center py-12">
        <CardHeader>
          <AppleIcon className="h-12 w-12 mx-auto text-muted-foreground mb-4" />
          <CardTitle>No Public Recipes Yet</CardTitle>
          <CardDescription>
            Be the first to create and share a recipe with the community!
          </CardDescription>
        </CardHeader>
      </Card>
    );
  }

  return (
    <div className="space-y-8">
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {displayedRecipes.map((recipe) => (
          <Link key={recipe.id} href={`/recipes?id=${recipe.id}`}>
            <Card className="overflow-hidden hover:shadow-lg transition-shadow cursor-pointer h-full">
              {recipe.image_url && (
                <div className="h-48 overflow-hidden bg-muted">
                  <img
                    src={recipe.image_url}
                    alt={recipe.title}
                    className="w-full h-full object-cover"
                  />
                </div>
              )}
              <CardHeader>
                <div className="flex items-start justify-between gap-2">
                  <CardTitle className="line-clamp-2">{recipe.title}</CardTitle>
                </div>
                {recipe.description && (
                  <CardDescription className="line-clamp-2">{recipe.description}</CardDescription>
                )}
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex flex-wrap gap-2 text-sm text-muted-foreground">
                  <div className="flex items-center gap-1">
                    <Clock className="h-3 w-3" />
                    <span>{recipe.prep_time_minutes + recipe.cook_time_minutes} min</span>
                  </div>
                  <div className="flex items-center gap-1">
                    <Users className="h-3 w-3" />
                    <span>{recipe.servings} servings</span>
                  </div>
                  {recipe.difficulty && (
                    <Badge variant="secondary" className={`capitalize text-xs ${difficultyColors[recipe.difficulty] || ""}`}>
                      {recipe.difficulty}
                    </Badge>
                  )}
                </div>

                <div className="grid grid-cols-4 gap-2 text-center text-xs">
                  <div>
                    <div className="flex items-center justify-center gap-1 text-orange-600 dark:text-orange-400">
                      <Flame className="h-3 w-3" />
                      <span className="font-semibold">{Math.round(recipe.nutrition.calories_per_serving)}</span>
                    </div>
                    <div className="text-muted-foreground">cal</div>
                  </div>
                  <div>
                    <div className="flex items-center justify-center gap-1 text-red-600 dark:text-red-400">
                      <Beef className="h-3 w-3" />
                      <span className="font-semibold">{Math.round(recipe.nutrition.protein_g)}g</span>
                    </div>
                    <div className="text-muted-foreground">protein</div>
                  </div>
                  <div>
                    <div className="flex items-center justify-center gap-1 text-blue-600 dark:text-blue-400">
                      <Droplet className="h-3 w-3" />
                      <span className="font-semibold">{Math.round(recipe.nutrition.fat_g)}g</span>
                    </div>
                    <div className="text-muted-foreground">fat</div>
                  </div>
                  <div>
                    <div className="flex items-center justify-center gap-1 text-green-600 dark:text-green-400">
                      <Wheat className="h-3 w-3" />
                      <span className="font-semibold">{Math.round(recipe.nutrition.carbs_g)}g</span>
                    </div>
                    <div className="text-muted-foreground">carbs</div>
                  </div>
                </div>

                {recipe.dietary_restrictions && recipe.dietary_restrictions.length > 0 && (
                  <div className="flex flex-wrap gap-1 pt-2">
                    {recipe.dietary_restrictions.slice(0, 3).map((restriction, idx) => (
                      <Badge key={idx} variant="outline" className="text-xs capitalize">
                        {restriction.replace(/_/g, " ")}
                      </Badge>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          </Link>
        ))}
      </div>

      {hasMore && (
        <div className="text-center">
          <Button onClick={loadMore} variant="outline" size="lg">
            <Loader2 className="mr-2 h-4 w-4" />
            Load More Recipes
          </Button>
        </div>
      )}
    </div>
  );
}
