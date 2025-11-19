"use client";

import { useState, useEffect } from "react";
import { getDailyLog } from "@/lib/api-client";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";

export function NutritionDashboard() {
  const [dailyLog, setDailyLog] = useState<any>(null);
  const [goals, setGoals] = useState({ calories: 2000, protein: 150 });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem("access_token");
    if (!token) return;

    const today = new Date().toISOString().split("T")[0];
    getDailyLog(today, token)
      .then((data) => {
        setDailyLog(data);
        if (data.user_goals) {
          setGoals({
            calories: data.user_goals.daily_calorie_goal || 2000,
            protein: data.user_goals.daily_protein_goal || 150,
          });
        }
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  if (loading || !dailyLog) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>📊 Today's Nutrition</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <div className="h-16 bg-muted animate-pulse rounded" />
            <div className="h-16 bg-muted animate-pulse rounded" />
          </div>
        </CardContent>
      </Card>
    );
  }

  const getProgress = (current: number, goal: number) => {
    return Math.min((current / goal) * 100, 100);
  };

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>📊 Today's Nutrition</CardTitle>
          <CardDescription>{new Date(dailyLog.date).toLocaleDateString()}</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <div className="flex justify-between mb-2">
              <span className="text-sm font-medium">Calories</span>
              <span className="text-sm text-muted-foreground">
                {Math.round(dailyLog.total_calories)} / {goals.calories} kcal
              </span>
            </div>
            <Progress value={getProgress(dailyLog.total_calories, goals.calories)} className="h-2" />
          </div>

          <div>
            <div className="flex justify-between mb-2">
              <span className="text-sm font-medium">Protein</span>
              <span className="text-sm text-muted-foreground">
                {Math.round(dailyLog.total_protein_g)} / {goals.protein}g
              </span>
            </div>
            <Progress value={getProgress(dailyLog.total_protein_g, goals.protein)} className="h-2" />
          </div>

          <div className="grid grid-cols-2 gap-4 pt-4">
            <div className="text-center p-4 bg-muted rounded-lg">
              <div className="text-2xl font-bold text-blue-600">{Math.round(dailyLog.total_fat_g)}g</div>
              <div className="text-xs text-muted-foreground">Fat</div>
            </div>
            <div className="text-center p-4 bg-muted rounded-lg">
              <div className="text-2xl font-bold text-green-600">{Math.round(dailyLog.total_carbs_g)}g</div>
              <div className="text-xs text-muted-foreground">Carbs</div>
            </div>
          </div>
        </CardContent>
      </Card>

      {dailyLog.meals && dailyLog.meals.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Today's Meals ({dailyLog.meals.length})</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {dailyLog.meals.map((meal: any, idx: number) => (
                <div key={idx} className="flex items-center gap-3 p-3 bg-muted rounded-lg">
                  <div className="flex-1">
                    <div className="font-medium">{meal.dish_name}</div>
                    <div className="text-xs text-muted-foreground capitalize">{meal.meal_type}</div>
                  </div>
                  <div className="text-right text-sm">
                    <div className="font-semibold">{Math.round(meal.nutrition.calories)} cal</div>
                    <div className="text-xs text-muted-foreground">{Math.round(meal.nutrition.protein_g)}g protein</div>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
