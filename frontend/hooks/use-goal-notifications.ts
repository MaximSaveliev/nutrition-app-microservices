"use client";

import { useEffect, useState, useCallback } from "react";
import { getDailyStats } from "@/lib/api-client";

export function useGoalNotifications(enabled: boolean) {
  const [hasShownNotification, setHasShownNotification] = useState(false);

  const checkGoals = useCallback(async () => {
    if (!enabled || hasShownNotification) return;

    const token = localStorage.getItem("access_token");
    if (!token) return;

    try {
      const today = new Date().toISOString().split("T")[0];
      const stats = await getDailyStats(today, token);

      // Check if goals are reached
      if (stats.calories_remaining <= 0 && stats.protein_remaining <= 0) {
        // Goal reached notification
        if ("Notification" in window && Notification.permission === "granted") {
          new Notification("🎉 Daily Goals Achieved!", {
            body: "Congratulations! You've reached your nutrition goals for today!",
            icon: "/icon.png",
          });
        }
        setHasShownNotification(true);
      }
    } catch (error) {
      // Silently fail
    }
  }, [enabled, hasShownNotification]);

  useEffect(() => {
    if (!enabled) return;

    // Request notification permission
    if ("Notification" in window && Notification.permission === "default") {
      Notification.requestPermission();
    }

    // Check goals periodically
    const interval = setInterval(checkGoals, 60000); // Every minute
    checkGoals(); // Initial check

    return () => clearInterval(interval);
  }, [enabled, checkGoals]);
}
