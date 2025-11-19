"use client";

import { AppHeader } from "@/components/app-header";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { useAuth } from "@/contexts/auth-context";
import { useEffect, useState } from "react";
import { Clock, Users, Flame, Beef, Droplet, Wheat, Loader2, Plus } from "lucide-react";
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

export default function RecipesPage() {
  const { user, loading } = useAuth();
  const [recipes, setRecipes] = useState<Recipe[]>([]);
  const [dataLoading, setDataLoading] = useState(true);

  useEffect(() => {
    if (!user) return;

    const token = localStorage.getItem("access_token");
    if (!token) return;

    fetch(`${API_URL}/recipes?limit=20`, {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then((res) => res.json())
      .then(setRecipes)
      .catch(() => {})
      .finally(() => setDataLoading(false));
  }, [user]);

  if (loading) {
    return (
      <div className="min-h-screen flex flex-col">
        <AppHeader />
        <main className="flex-1 flex items-center justify-center">
          <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
        </main>
      </div>
    );
  }

  const difficultyColors: Record<string, string> = {
    easy: "bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-300",
    medium: "bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-300",
    hard: "bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-300",
  };

  return (
    <div className="min-h-screen flex flex-col">
      <AppHeader />
      
      <main className="flex-1 container mx-auto px-4 py-8">
        <div className="max-w-6xl mx-auto space-y-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold mb-2">My Recipes</h1>
              <p className="text-muted-foreground">Your collection of recipes</p>
            </div>
            <Button asChild>
              <Link href="/generate-recipe">
                <Plus className="h-4 w-4 mr-2" />
                Generate New Recipe
              </Link>
            </Button>
          </div>

          {dataLoading ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {[1, 2, 3, 4, 5, 6].map((i) => (
                <Card key={i} className="overflow-hidden">
                  <div className="h-48 bg-muted animate-pulse" />
                  <CardHeader>
                    <div className="h-6 bg-muted animate-pulse rounded w-3/4" />
                    <div className="h-4 bg-muted animate-pulse rounded w-full mt-2" />
                  </CardHeader>
                </Card>
              ))}
            </div>
          ) : recipes.length === 0 ? (
            <Card className="text-center py-16">
              <CardHeader>
                <CardTitle className="text-2xl">No recipes yet</CardTitle>
                <CardDescription>
                  Generate your first recipe using AI!
                </CardDescription>
                <div className="pt-4">
                  <Button asChild>
                    <Link href="/generate-recipe">
                      <Plus className="h-4 w-4 mr-2" />
                      Generate Recipe
                    </Link>
                  </Button>
                </div>
              </CardHeader>
            </Card>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {recipes.map((recipe) => (
                <Card key={recipe.id} className="overflow-hidden hover:shadow-lg transition-shadow">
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
                    <CardTitle className="line-clamp-1">{recipe.title}</CardTitle>
                    {recipe.description && (
                      <CardDescription className="line-clamp-2">{recipe.description}</CardDescription>
                    )}
                  </CardHeader>
                  <CardContent className="space-y-3">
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
                        <div className="flex items-center justify-center gap-1 text-orange-600">
                          <Flame className="h-3 w-3" />
                          <span className="font-semibold">{Math.round(recipe.nutrition.calories_per_serving)}</span>
                        </div>
                        <div className="text-muted-foreground">cal</div>
                      </div>
                      <div>
                        <div className="flex items-center justify-center gap-1 text-red-600">
                          <Beef className="h-3 w-3" />
                          <span className="font-semibold">{Math.round(recipe.nutrition.protein_g)}g</span>
                        </div>
                        <div className="text-muted-foreground">protein</div>
                      </div>
                      <div>
                        <div className="flex items-center justify-center gap-1 text-blue-600">
                          <Droplet className="h-3 w-3" />
                          <span className="font-semibold">{Math.round(recipe.nutrition.fat_g)}g</span>
                        </div>
                        <div className="text-muted-foreground">fat</div>
                      </div>
                      <div>
                        <div className="flex items-center justify-center gap-1 text-green-600">
                          <Wheat className="h-3 w-3" />
                          <span className="font-semibold">{Math.round(recipe.nutrition.carbs_g)}g</span>
                        </div>
                        <div className="text-muted-foreground">carbs</div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
