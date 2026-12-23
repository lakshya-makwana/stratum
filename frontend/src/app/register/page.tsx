import { cookies } from "next/headers";
import { AuthForm } from "@/features/auth/auth-form";

export default async function Register() {
  return (
    <AuthForm
      mode="register"
      theme={(await cookies()).get("stratum_theme")?.value ?? "system"}
    />
  );
}
