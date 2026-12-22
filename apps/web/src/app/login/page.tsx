import { cookies } from "next/headers";
import { AuthForm } from "@/features/auth/auth-form";

export default async function Login() {
  return (
    <AuthForm
      mode="login"
      theme={(await cookies()).get("stratum_theme")?.value ?? "system"}
    />
  );
}
