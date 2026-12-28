"use client";

import { useState } from "react";
import {
    Sidebar,
    SidebarHeader
} from "@/components/ui/sidebar";
import ChatHistoryList from "./ChatHistoryList";
import SidebarUserMenu from "./SidebarUserMenu";
import LogoutDialog from "./LogoutDialog";

export default function AppSidebar() {
    const [confirmOpen, setConfirmOpen] = useState(false);

    return (
        <>
            <Sidebar>
                <SidebarHeader />
                <ChatHistoryList />
                <SidebarUserMenu onRequestLogout={() => setConfirmOpen(true)} />
            </Sidebar>
            <LogoutDialog open={confirmOpen} onOpenChange={setConfirmOpen} />
        </>
    )
}