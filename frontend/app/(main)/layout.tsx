import type { ReactNode } from "react";
import { SidebarProvider, SidebarTrigger } from "@/components/ui/sidebar";
import AppSidebar from "@/components/AppSidebar";
import AuthGuard from "@/components/AuthGuard";

export default function MainLayout({ children }: { children: ReactNode }) {
    return (
        <AuthGuard mode="protected">
            <SidebarProvider>
                <AppSidebar />
                <main className="flex flex-row w-full">
                    <SidebarTrigger />
                    {children}
                </main>
            </SidebarProvider>
        </AuthGuard>
    );
}
