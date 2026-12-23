"use client";

import { ensureSession } from "@/lib/api";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { Spinner } from "@/components/ui/spinner"

export default function AuthGuard({ children, mode }: { children: React.ReactNode, mode: "protected" | "guest" }) {
    const router = useRouter();
    const [status, setStatus] = useState<"checking" | "allowed" | "denied">("checking");

    useEffect(() => {
        let cancelled = false;

        async function handleAuthGuard() {
            const isAuthenticated = await ensureSession();
            if (cancelled) return;

            if (isAuthenticated && mode === "guest") {
                router.replace("/");
                setStatus("denied");
            } else if (!isAuthenticated && mode === "protected") {
                router.replace("/login");
                setStatus("denied");
            } else {
                setStatus("allowed");
            }
        }

        handleAuthGuard();

        return () => {
            cancelled = true;
        };
    }, [mode, router])

    return (
        <>
            {
                status !== "allowed"
                &&
                <div className="w-full h-full bg-neutral-900 fixed inset-0 z-50 flex justify-center items-center">
                    <Spinner />
                </div>
            }
            {children}
        </>
    )
}