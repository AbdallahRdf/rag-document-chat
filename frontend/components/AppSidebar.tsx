"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { ChevronsUpDown, LogOut, User } from "lucide-react";
import { fetchAPI } from "@/lib/api";
import {
    Sidebar,
    SidebarContent,
    SidebarFooter,
    SidebarGroup,
    SidebarHeader,
    SidebarMenu,
    SidebarMenuButton,
    SidebarMenuItem,
} from "@/components/ui/sidebar";
import {
    DropdownMenu,
    DropdownMenuContent,
    DropdownMenuItem,
    DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import {
    Dialog,
    DialogContent,
    DialogDescription,
    DialogHeader,
    DialogTitle,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Spinner } from "@/components/ui/spinner";

export default function AppSidebar() {
    const router = useRouter();
    const [menuOpen, setMenuOpen] = useState(false);
    const [confirmOpen, setConfirmOpen] = useState(false);
    const [isLoggingOut, setIsLoggingOut] = useState(false);
    const [error, setError] = useState<string | null>(null);

    async function handleLogout() {
        setIsLoggingOut(true);
        setError(null);

        try {
            const response = await fetchAPI("POST", "/auth/logout");

            if (response.code === 204 || response.code === 200) {
                setConfirmOpen(false);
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
        <>
            <Sidebar>
                <SidebarHeader />
                <SidebarContent>
                    <SidebarGroup />
                    <SidebarGroup />
                </SidebarContent>
                <SidebarFooter>
                    <SidebarMenu>
                        <SidebarMenuItem>
                            <DropdownMenu open={menuOpen} onOpenChange={setMenuOpen}>
                                <DropdownMenuTrigger
                                    render={
                                        <SidebarMenuButton size="lg">
                                            <User className="size-4" />
                                            <span className="truncate">John Doe</span>
                                            <ChevronsUpDown className="ml-auto size-4 opacity-70" />
                                        </SidebarMenuButton>
                                    }
                                />
                                <DropdownMenuContent side="top" align="start" className="w-56">
                                    <DropdownMenuItem onClick={() => router.push("/profile")}>
                                        <User className="mr-2 size-4" />
                                        Profile
                                    </DropdownMenuItem>
                                    <DropdownMenuItem
                                        onClick={(e) => {
                                            e.preventDefault();
                                            setMenuOpen(false);
                                            requestAnimationFrame(() => {
                                                setError(null);
                                                setConfirmOpen(true);
                                            });
                                        }}
                                    >
                                        <LogOut className="mr-2 size-4" />
                                        Logout
                                    </DropdownMenuItem>
                                </DropdownMenuContent>
                            </DropdownMenu>
                        </SidebarMenuItem>
                    </SidebarMenu>
                </SidebarFooter>
            </Sidebar>
            <Dialog
                open={confirmOpen}
                onOpenChange={(open) => {
                    if (!isLoggingOut) setConfirmOpen(open);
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
                            onClick={() => setConfirmOpen(false)}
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
        </>
    )
}