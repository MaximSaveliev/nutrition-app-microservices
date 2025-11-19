"use client";

import { AppHeader } from "@/components/app-header";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useAuth } from "@/contexts/auth-context";
import { useEffect, useState } from "react";
import { Loader2, TrendingUp } from "lucide-react";
import { getDailyLog, getWeeklyStats } from "@/lib/api-client";

export default function StatisticsPage() {
  const { user, loading } = useAuth();
  const [dailyData, setDailyData] = useState<any>(null);
  const [weeklyData, setWeeklyData] = useState<any[]>([]);
  const [dataLoading, setDataLoading] = useState(true);

  useEffect(() => {
    if (!user) return;

    const token = localStorage.getItem("access_token");
    if (!token) return;

    const today = new Date().toISOString().split("T")[0];

    Promise.all([
      getDailyLog(today, token),
      getWeeklyStats(token, 7)
    ])
      .then(([daily, weekly]) => {
        setDailyData(daily);
        setWeeklyData(weekly);
      })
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

  if (!user) return null;

  return (
    <div className="min-h-screen flex flex-col">
      <AppHeader />
      
      <main className="flex-1 container mx-auto px-4 py-8">
        <div className="max-w-6xl mx-auto space-y-6">
          <div>
            <h1 className="text-3xl font-bold mb-2">Nutrition Statistics</h1>
            <p className="text-muted-foreground">
              Track your daily nutrition intake and progress
            </p>
          </div>

          {dataLoading ? (
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
              {[1, 2, 3, 4].map((i) => (
                <Card key={i}>
                  <CardHeader className="pb-3">
                    <div className="h-4 w-24 bg-muted animate-pulse rounded" />
                  </CardHeader>
                  <CardContent>
                    <div className="h-8 w-16 bg-muted animate-pulse rounded mb-2" />
                    <div className="h-3 w-20 bg-muted animate-pulse rounded" />
                  </CardContent>
                </Card>
              ))}
            </div>
          ) : (
            <>
              <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
                <Card>
                  <CardHeader className="pb-3">
                    <CardTitle className="text-sm font-medium">🔥 Calories</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold">
                      {dailyData ? Math.round(dailyData.total_calories) : 0}
                    </div>
                    <p className="text-xs text-muted-foreground mt-1">
                      of {user?.daily_calorie_goal || 2000} goal
                    </p>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader className="pb-3">
                    <CardTitle className="text-sm font-medium">🥩 Protein</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold">
                      {dailyData ? Math.round(dailyData.total_protein_g) : 0}g
                    </div>
                    <p className="text-xs text-muted-foreground mt-1">
                      of {user?.daily_protein_goal || 150}g goal
                    </p>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader className="pb-3">
                    <CardTitle className="text-sm font-medium">🧈 Fat</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold">
                      {dailyData ? Math.round(dailyData.total_fat_g) : 0}g
                    </div>
                    <p className="text-xs text-muted-foreground mt-1">Total fat</p>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader className="pb-3">
                    <CardTitle className="text-sm font-medium">🌾 Carbs</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold">
                      {dailyData ? Math.round(dailyData.total_carbs_g) : 0}g
                    </div>
                    <p className="text-xs text-muted-foreground mt-1">Total carbs</p>
                  </CardContent>
                </Card>
              </div>

              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <TrendingUp className="h-5 w-5" />
                    7-Day Trend
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  {weeklyData.length > 0 ? (
                    <div className="space-y-2">
                      {weeklyData.map((day, idx) => (
                        <div key={idx} className="flex items-center justify-between p-3 bg-muted rounded-lg">
                          <span className="text-sm font-medium">
                            {new Date(day.date).toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' })}
                          </span>
                          <div className="flex gap-4 text-sm">
                            <span>{Math.round(day.total_calories)} cal</span>
                            <span>{Math.round(day.total_protein_g)}g protein</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-center text-muted-foreground py-8">
                      No data yet. Start logging meals to see your trends!
                    </p>
                  )}
                </CardContent>
              </Card>
            </>
          )}
        </div>
      </main>
    </div>
  );
}
