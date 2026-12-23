"use client";

import Link from "next/link";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { ArrowRight, Layers2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ThemeToggle } from "@/components/theme-toggle";
import { credentialsSchema, type Credentials } from "./schema";
import { useAuth } from "./use-auth";

export function AuthForm({
  mode,
  theme,
}: {
  mode: "login" | "register";
  theme: string;
}) {
  const registration = mode === "register";
  const auth = useAuth(mode);
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<Credentials>({ resolver: zodResolver(credentialsSchema) });
  return (
    <main className="auth-page">
      <header className="auth-header">
        <Link href="/login" className="brand">
          <Layers2 size={22} />
          stratum<span className="brand-dot">.</span>
        </Link>
        <ThemeToggle initialTheme={theme} />
      </header>
      <section className="auth-layout">
        <div className="auth-intro">
          <p className="eyebrow">BUSINESS / DECISION INTELLIGENCE</p>
          <h1>
            Clarity before
            <br />
            the next decision.
          </h1>
          <p>Understand the business. Simulate decisions. Optimise outcomes.</p>
          <div className="auth-principle">
            <span className="small-rule" />
            <p>
              Transparent calculations.
              <br />
              Evidence you can trace.
            </p>
          </div>
        </div>
        <div className="auth-form-panel">
          <p className="eyebrow">YOUR WORKSPACE</p>
          <h2>{registration ? "Create an account" : "Sign in to Stratum"}</h2>
          <p className="muted">
            {registration
              ? "Start with a private workspace for your analysis."
              : "Access your workspace and continue your analysis."}
          </p>
          <form
            onSubmit={handleSubmit((values) => auth.mutate(values))}
            noValidate
          >
            <div className="field">
              <label htmlFor="email">Email address</label>
              <Input
                id="email"
                type="email"
                autoComplete="email"
                {...register("email")}
                aria-invalid={!!errors.email}
                aria-describedby={errors.email ? "email-error" : undefined}
              />
              {errors.email && (
                <p className="field-error" id="email-error">
                  {errors.email.message}
                </p>
              )}
            </div>
            <div className="field">
              <label htmlFor="password">Password</label>
              <Input
                id="password"
                type="password"
                autoComplete={
                  registration ? "new-password" : "current-password"
                }
                {...register("password")}
                aria-invalid={!!errors.password}
                aria-describedby="password-help"
              />
              <p
                id="password-help"
                className={errors.password ? "field-error" : "field-hint"}
              >
                {errors.password?.message ?? "At least 12 characters."}
              </p>
            </div>
            {auth.isError && (
              <div role="alert" className="error-message">
                {auth.error.message}
              </div>
            )}
            <Button
              type="submit"
              disabled={auth.isPending}
              className="auth-submit"
            >
              {auth.isPending
                ? "Please wait…"
                : registration
                  ? "Create account"
                  : "Sign in"}
              <ArrowRight size={16} />
            </Button>
          </form>
          <p className="auth-alternative">
            {registration ? "Already have an account?" : "New to Stratum?"}{" "}
            <Link href={registration ? "/login" : "/register"}>
              {registration ? "Sign in" : "Create an account"}
            </Link>
          </p>
          <p className="auth-alternative">
            <Link href="/demo">Explore the read-only demo</Link>
          </p>
        </div>
      </section>
      <footer className="auth-footer">
        <span>STRATUM</span>
        <span>Understand. Simulate. Optimise.</span>
      </footer>
    </main>
  );
}
