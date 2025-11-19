"use client";

import { useState, useRef } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Checkbox } from "@/components/ui/checkbox";
import { Badge } from "@/components/ui/badge";
import { Camera, X, Loader2, Sparkles } from "lucide-react";
import { API_URL } from "@/lib/config";
import { useRouter } from "next/navigation";

const DIETARY_RESTRICTIONS = [
  { value: "vegetarian", label: "Vegetarian" },
  { value: "vegan", label: "Vegan" },
  { value: "gluten_free", label: "Gluten Free" },
  { value: "dairy_free", label: "Dairy Free" },
  { value: "nut_free", label: "Nut Free" },
];

export function RecipeGenerator() {
  const router = useRouter();
  const [mode, setMode] = useState<"text" | "image">("text");
  const [ingredients, setIngredients] = useState("");
  const [selectedImage, setSelectedImage] = useState<File | null>(null);
  const [preview, setPreview] = useState("");
  const [servings, setServings] = useState(4);
  const [cookTime, setCookTime] = useState(30);
  const [dietary, setDietary] = useState<string[]>([]);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState("");
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleImageSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setSelectedImage(file);
      setPreview(URL.createObjectURL(file));
      setError("");
    }
  };

  const clearImage = () => {
    setSelectedImage(null);
    setPreview("");
    if (fileInputRef.current) fileInputRef.current.value = "";
  };

  const handleGenerate = async () => {
    const token = localStorage.getItem("access_token");
    if (!token) {
      setError("Please login first");
      return;
    }

    if (mode === "text" && !ingredients.trim()) {
      setError("Please enter ingredients");
      return;
    }

    if (mode === "image" && !selectedImage) {
      setError("Please select an image");
      return;
    }

    setGenerating(true);
    setError("");

    try {
      let formData = new FormData();
      
      if (mode === "image" && selectedImage) {
        formData.append("image", selectedImage);
      } else {
        formData.append("ingredients_text", ingredients);
      }
      
      formData.append("servings", servings.toString());
      formData.append("max_cook_time_minutes", cookTime.toString());
      formData.append("dietary_restrictions", JSON.stringify(dietary));

      const res = await fetch(`${API_URL}/recipes/generate-and-save`, {
        method: "POST",
        headers: { Authorization: `Bearer ${token}` },
        body: formData,
      });

      if (!res.ok) throw new Error("Recipe generation failed");

      const data = await res.json();
      router.push(`/recipes?id=${data.recipe_id}`);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setGenerating(false);
    }
  };

  const toggleDietary = (value: string) => {
    setDietary((prev) =>
      prev.includes(value) ? prev.filter((v) => v !== value) : [...prev, value]
    );
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Sparkles className="h-5 w-5" />
          Generate Recipe with AI
        </CardTitle>
        <CardDescription>
          Upload ingredient photo OR type them - AI will create a recipe
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <div>
          <Label>Input Method</Label>
          <div className="flex gap-2 mt-2">
            <Badge
              variant={mode === "text" ? "default" : "outline"}
              className="cursor-pointer"
              onClick={() => setMode("text")}
            >
              Type Ingredients
            </Badge>
            <Badge
              variant={mode === "image" ? "default" : "outline"}
              className="cursor-pointer"
              onClick={() => setMode("image")}
            >
              Upload Photo
            </Badge>
          </div>
        </div>

        {mode === "text" ? (
          <div>
            <Label htmlFor="ingredients">Ingredients</Label>
            <Textarea
              id="ingredients"
              placeholder="e.g., chicken breast, tomatoes, garlic, pasta..."
              value={ingredients}
              onChange={(e) => setIngredients(e.target.value)}
              rows={4}
              className="mt-2"
            />
          </div>
        ) : (
          <div>
            <Label>Ingredient Photo</Label>
            {!preview ? (
              <div
                onClick={() => fileInputRef.current?.click()}
                className="mt-2 border-2 border-dashed rounded-lg p-8 text-center cursor-pointer hover:bg-muted/50 transition-colors"
              >
                <Camera className="h-10 w-10 mx-auto mb-3 text-muted-foreground" />
                <p className="text-sm text-muted-foreground">Click to upload ingredients photo</p>
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="image/*"
                  className="hidden"
                  onChange={handleImageSelect}
                />
              </div>
            ) : (
              <div className="relative mt-2">
                <img src={preview} alt="Preview" className="w-full h-48 object-cover rounded-lg" />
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
          </div>
        )}

        <div className="grid grid-cols-2 gap-4">
          <div>
            <Label htmlFor="servings">Servings</Label>
            <Input
              id="servings"
              type="number"
              min="1"
              max="12"
              value={servings}
              onChange={(e) => setServings(Number(e.target.value))}
              className="mt-2"
            />
          </div>
          <div>
            <Label htmlFor="cooktime">Max Cook Time (min)</Label>
            <Input
              id="cooktime"
              type="number"
              min="10"
              max="180"
              value={cookTime}
              onChange={(e) => setCookTime(Number(e.target.value))}
              className="mt-2"
            />
          </div>
        </div>

        <div>
          <Label>Dietary Restrictions</Label>
          <div className="grid grid-cols-2 gap-3 mt-2">
            {DIETARY_RESTRICTIONS.map((item) => (
              <div key={item.value} className="flex items-center space-x-2">
                <Checkbox
                  id={item.value}
                  checked={dietary.includes(item.value)}
                  onCheckedChange={() => toggleDietary(item.value)}
                />
                <label
                  htmlFor={item.value}
                  className="text-sm font-medium leading-none peer-disabled:cursor-not-allowed peer-disabled:opacity-70 cursor-pointer"
                >
                  {item.label}
                </label>
              </div>
            ))}
          </div>
        </div>

        {error && (
          <div className="p-3 bg-destructive/10 border border-destructive/30 rounded-md text-sm text-destructive">
            {error}
          </div>
        )}

        <Button onClick={handleGenerate} disabled={generating} className="w-full" size="lg">
          {generating ? (
            <>
              <Loader2 className="mr-2 h-4 w-4 animate-spin" />
              Generating Recipe...
            </>
          ) : (
            <>
              <Sparkles className="mr-2 h-4 w-4" />
              Generate Recipe
            </>
          )}
        </Button>
      </CardContent>
    </Card>
  );
}
