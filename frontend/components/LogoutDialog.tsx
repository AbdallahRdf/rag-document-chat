"use client"

import { useRouter } from "next/navigation";
import { fetchAPI } from "@/lib/api";
import {
    Dialog,
    DialogContent,
    DialogDescription,
    DialogHeader,
    DialogTitle,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Spinner } from "@/components/ui/spinner";
import { useState } from "react";

type LogoutDialogProps = {
    open: boolean;
    onOpenChange: (open: boolean) => void;
};

export default function LogoutDialog({ open, onOpenChange }: LogoutDialogProps) {
    const router = useRouter();
    const [isLoggingOut, setIsLoggingOut] = useState(false);
    const [error, setError] = useState<string | null>(null);

    async function handleLogout() {
        setIsLoggingOut(true);
        setError(null);

        try {
            const response = await fetchAPI("POST", "/auth/logout");

            if (response.code === 204) {
                onOpenChange(false);
                router.replace("/login");
                router.refresh();
                return;
            }

            setError("Could not log out. Please try again.");
        } finally {
            setIsLoggingOut(false);
        }
    }

    return (
        <Dialog
            open={open}
            onOpenChange={(open) => {
                if (!isLoggingOut) onOpenChange(open);
            }}
        >
            <DialogContent>
                <DialogHeader>
                    <DialogTitle>Log out?</DialogTitle>
                    <DialogDescription>
                        You will need to sign in again to access your account.
                    </DialogDescription>
                </DialogHeader>
                {error && <p className="text-sm text-red-400">{error}</p>}
                <div className="mt-2 flex justify-end gap-x-2">
                    <Button
                        type="button"
                        variant="outline"
                        disabled={isLoggingOut}
                        onClick={() => onOpenChange(false)}
                    >
                        Cancel
                    </Button>
                    <Button
                        type="button"
                        variant="destructive"
                        disabled={isLoggingOut}
                        onClick={handleLogout}
                    >
                        {isLoggingOut ? <Spinner /> : "Logout"}
                    </Button>
                </div>
            </DialogContent>
        </Dialog>
    )
}