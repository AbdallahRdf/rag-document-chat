import type { ReactNode } from "react";
import AuthGuard from "@/components/AuthGuard";

export default function AuthLayout({ children }: { children: ReactNode }) {
    return (
        <AuthGuard mode="guest">
            {children}
        </AuthGuard>
    );
}
