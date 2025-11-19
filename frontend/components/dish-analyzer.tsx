"use client";

import { useState, useRef } from "react";
import { analyzeAndLogDish } from "@/lib/api-client";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Camera, X, Loader2 } from "lucide-react";

const MEAL_TYPES = ["breakfast", "lunch", "dinner", "snack"];

export function DishAnalyzer() {
  const [selectedImage, setSelectedImage] = useState<File | null>(null);
  const [preview, setPreview] = useState<string>("");
  const [mealType, setMealType] = useState("lunch");
  const [analyzing, setAnalyzing] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState("");
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleImageSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setSelectedImage(file);
      setPreview(URL.createObjectURL(file));
      setResult(null);
      setError("");
    }
  };

  const handleAnalyze = async () => {
    if (!selectedImage) return;

    setAnalyzing(true);
    setError("");

    const token = localStorage.getItem("access_token");
    if (!token) {
      setError("Please login first");
      setAnalyzing(false);
      return;
    }

    try {
      const data = await analyzeAndLogDish(selectedImage, mealType, token);
      setResult(data);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setAnalyzing(false);
    }
  };

  const clearImage = () => {
    setSelectedImage(null);
    setPreview("");
    setResult(null);
    setError("");
    if (fileInputRef.current) fileInputRef.current.value = "";
  };

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Camera className="h-5 w-5" />
            Analyze Food
          </CardTitle>
          <CardDescription>Upload a photo to get instant nutrition information</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <Label>Meal Type</Label>
            <div className="flex gap-2 mt-2">
              {MEAL_TYPES.map((type) => (
                <Badge
                  key={type}
                  variant={mealType === type ? "default" : "outline"}
                  className="cursor-pointer capitalize"
                  onClick={() => setMealType(type)}
                >
                  {type}
                </Badge>
              ))}
            </div>
          </div>

          {!preview ? (
            <div
              onClick={() => fileInputRef.current?.click()}
              className="border-2 border-dashed rounded-lg p-12 text-center cursor-pointer hover:bg-muted/50 transition-colors"
            >
              <Camera className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
              <p className="text-sm text-muted-foreground">Click to upload food photo</p>
              <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                className="hidden"
                onChange={handleImageSelect}
              />
            </div>
          ) : (
            <div className="relative">
              <img src={preview} alt="Preview" className="w-full h-64 object-cover rounded-lg" />
              <Button
                variant="destructive"
                size="icon"
                className="absolute top-2 right-2"
                onClick={clearImage}
              >
                <X className="h-4 w-4" />
              </Button>
            </div>
          )}

          {error && (
            <div className="p-3 bg-destructive/10 border border-destructive/30 rounded-md text-sm text-destructive">
              {error}
            </div>
          )}

          <Button
            onClick={handleAnalyze}
            disabled={!selectedImage || analyzing}
            className="w-full"
            size="lg"
          >
            {analyzing ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                Analyzing...
              </>
            ) : (
              "Analyze & Log Meal"
            )}
          </Button>
        </CardContent>
      </Card>

      {result && (
        <Card>
          <CardHeader>
            <CardTitle>📊 {result.dish_name}</CardTitle>
            <CardDescription>Nutrition Information</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 gap-4">
              <div className="p-4 bg-orange-50 dark:bg-orange-950 rounded-lg">
                <div className="text-3xl font-bold text-orange-600">{Math.round(result.nutrition.calories)}</div>
                <div className="text-sm text-muted-foreground">Calories</div>
              </div>
              <div className="p-4 bg-red-50 dark:bg-red-950 rounded-lg">
                <div className="text-3xl font-bold text-red-600">{Math.round(result.nutrition.protein_g)}g</div>
                <div className="text-sm text-muted-foreground">Protein</div>
              </div>
              <div className="p-4 bg-blue-50 dark:bg-blue-950 rounded-lg">
                <div className="text-3xl font-bold text-blue-600">{Math.round(result.nutrition.fat_g)}g</div>
                <div className="text-sm text-muted-foreground">Fat</div>
              </div>
              <div className="p-4 bg-green-50 dark:bg-green-950 rounded-lg">
                <div className="text-3xl font-bold text-green-600">{Math.round(result.nutrition.carbs_g)}g</div>
                <div className="text-sm text-muted-foreground">Carbs</div>
              </div>
            </div>
            <div className="mt-4 p-3 bg-green-100 dark:bg-green-900 rounded-md text-sm text-green-800 dark:text-green-200">
              ✅ Meal logged successfully!
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
