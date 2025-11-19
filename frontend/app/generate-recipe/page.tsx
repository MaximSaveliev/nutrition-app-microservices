"use client";

import { AppHeader } from "@/components/app-header";
import { RecipeGenerator } from "@/components/recipe-generator";
import { useAuth } from "@/contexts/auth-context";
import { Loader2 } from "lucide-react";

export default function GenerateRecipePage() {
  const { loading } = useAuth();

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

  return (
    <div className="min-h-screen flex flex-col">
      <AppHeader />
      
      <main className="flex-1 container mx-auto px-4 py-8">
        <div className="max-w-2xl mx-auto">
          <RecipeGenerator />
        </div>
      </main>
    </div>
  );
}
