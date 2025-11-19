"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { getUser } from "@/lib/api-client";
import { DishAnalyzer } from "@/components/dish-analyzer";
import { RecipeGenerator } from "@/components/recipe-generator";
import { NutritionDashboard } from "@/components/nutrition-dashboard";
import { AppHeader } from "@/components/app-header";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Loader2 } from "lucide-react";
import { useGoalNotifications } from "@/hooks/use-goal-notifications";

export default function Dashboard() {
  const router = useRouter();
  const [user, setUser] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useGoalNotifications(!!user);

  useEffect(() => {
    const token = localStorage.getItem("access_token");
    if (!token) {
      router.push("/auth/sign-in");
      return;
    }

    getUser(token)
      .then(setUser)
      .catch(() => {
        localStorage.removeItem("access_token");
        router.push("/auth/sign-in");
      })
      .finally(() => setLoading(false));
  }, [router]);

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

  if (!user) return null;

  return (
    <div className="min-h-screen flex flex-col">
      <AppHeader />
      
      <div className="border-b">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <h1 className="text-2xl font-bold">Dashboard</h1>
          <p className="text-sm text-muted-foreground">Welcome back, {user.email}</p>
        </div>
      </div>

      <div className="max-w-7xl mx-auto p-4 w-full">
        <Tabs defaultValue="analyze" className="space-y-4">
          <TabsList className="grid w-full grid-cols-3">
            <TabsTrigger value="analyze">📸 Analyze Dish</TabsTrigger>
            <TabsTrigger value="generate">🥗 Generate Recipe</TabsTrigger>
            <TabsTrigger value="stats">📊 My Stats</TabsTrigger>
          </TabsList>

          <TabsContent value="analyze">
            <DishAnalyzer />
          </TabsContent>

          <TabsContent value="generate">
            <RecipeGenerator />
          </TabsContent>

          <TabsContent value="stats">
            <NutritionDashboard />
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
}
