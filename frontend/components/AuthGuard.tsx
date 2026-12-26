"use client";

import { ensureSession } from "@/lib/api";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { Spinner } from "@/components/ui/spinner"

export default function AuthGuard({ children, mode }: { children: React.ReactNode, mode: "protected" | "guest" }) {
    const router = useRouter();
    const [status, setStatus] = useState<"checking" | "allowed" | "denied" | "error">("checking");
    const [attempt, setAttempt] = useState(0);

    const retry = () => {
        setStatus("checking");
        setAttempt((n) => n + 1);
    };

    useEffect(() => {
        let cancelled = false;

        async function handleAuthGuard() {
            const authStatus = await ensureSession();
            if (cancelled) return;

            if (authStatus === "ok") {
                if (mode === "guest") {
                    router.replace("/");
                    setStatus("denied");
                } else {
                    setStatus("allowed");
                }
            } else if (authStatus === "unauthenticated") {
                if (mode === "protected") {
                    router.replace("/login");
                    setStatus("denied");
                } else {
                    setStatus("allowed")
                }
            } else {
                setStatus("error");
            }
        }

        handleAuthGuard();

        return () => {
            cancelled = true;
        };
    }, [mode, router, attempt])

    if (status === "checking" || status === "denied") {
        return (
            <div className="w-full h-full bg-neutral-900 fixed inset-0 z-50 flex justify-center items-center">
                <Spinner />
            </div>
        );
    }

    if (status === "error") {
        return (
            <main className="grid min-h-screen place-items-center bg-neutral-950 text-neutral-100 p-6">
                <div className="max-w-md w-full rounded-lg border border-neutral-800 bg-neutral-900 p-6 text-center space-y-4">
                    <h1 className="text-lg font-semibold">Unable to verify your session</h1>
                    <p className="text-sm text-neutral-400">
                        The authentication service is unreachable or returned a server error.
                    </p>
                    <button
                        type="button"
                        onClick={retry}
                        className="rounded-md bg-neutral-100 px-4 py-2 text-sm font-medium text-neutral-900"
                    >
                        Try again
                    </button>
                </div>
            </main>
        );
    }

    return <>{children}</>;
}