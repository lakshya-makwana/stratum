"use client";

import { Moon, Sun } from "lucide-react";
import { useState } from "react";
import { Button } from "./ui/button";

export function ThemeToggle({ initialTheme }: { initialTheme: string }) {
  const [theme, setTheme] = useState(initialTheme);
  function toggle() {
    const isDark =
      document.documentElement.dataset.theme === "dark" ||
      (theme === "system" &&
        matchMedia("(prefers-color-scheme: dark)").matches);
    const next = isDark ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    document.cookie = `stratum_theme=${next}; Path=/; Max-Age=31536000; SameSite=Lax`;
    setTheme(next);
  }
  return (
    <Button variant="ghost" onClick={toggle} aria-label="Toggle colour theme">
      <Sun className="theme-sun" size={16} />
      <Moon className="theme-moon" size={16} />
      <span>Theme</span>
    </Button>
  );
}
