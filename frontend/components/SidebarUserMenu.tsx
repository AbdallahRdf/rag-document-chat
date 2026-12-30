"use client";

import { useState } from "react";
import { ChevronsUpDown, LogOut, User } from "lucide-react";
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from "./ui/dropdown-menu";
import { SidebarFooter, SidebarMenu, SidebarMenuButton, SidebarMenuItem } from "./ui/sidebar";
import { useRouter } from "next/navigation";
import { getCurrentUser } from "@/lib/api";

type SidebarUserMenuProps = {
    onRequestLogout: () => void;
};

export default function SidebarUserMenu({ onRequestLogout }: SidebarUserMenuProps) {
    const router = useRouter();
    const [menuOpen, setMenuOpen] = useState(false);

    const user = getCurrentUser();

    return (
        <SidebarFooter>
            <SidebarMenu>
                <SidebarMenuItem>
                    <DropdownMenu open={menuOpen} onOpenChange={setMenuOpen}>
                        <DropdownMenuTrigger
                            render={
                                <SidebarMenuButton size="lg">
                                    <User className="size-4" />
                                    <span className="truncate">{user ? `${user.firstName} ${user.lastName}` : "Account"}</span>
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
                                        onRequestLogout();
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
    )
}