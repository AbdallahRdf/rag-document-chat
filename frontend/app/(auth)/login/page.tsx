"use client"

import { useRouter } from 'next/navigation';
import Link from "next/link";
import { useActionState } from "react"
import { fetchAPI } from "@/lib/api"
import { Button, buttonVariants } from "@/components/ui/button"
import {
    Card,
    CardAction,
    CardContent,
    CardDescription,
    CardHeader,
    CardTitle,
} from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Spinner } from "@/components/ui/spinner"
import { Alert, AlertDescription } from "@/components/ui/alert";
import { AlertCircleIcon } from "lucide-react"


type LoginState = { error: string } | null

export default function LoginPage() {
    const router = useRouter();

    const [state, formAction, isPending] = useActionState(async (prevState: LoginState, formData: FormData) => {
        const email = formData.get('email')?.toString().trim();
        const password = formData.get('password');

        if (!email || !password) {
            return { error: "Please check your email and password format." }
        }

        const response = await fetchAPI('POST', '/auth/login', { email, password });

        if (response.code === 200) {
            router.push('/');
            return null;
        }
        let error = null;
        switch (response.code) {
            case 401:
                error = "Invalid email or password.";
                break;
            case 422:
                error = "Please check your email and password format.";
                break;
            default: // 500 or null
                error = "An error occurred. Please try again later.";
                break;
        }
        return { error };
    }, null);

    return (
        <main className="grid min-h-screen place-items-center">

            <Card className="w-full max-w-sm">
                {
                    state?.error !== null && state?.error !== undefined
                    &&
                    (<Alert variant="destructive" className="flex justify-center">
                        <AlertCircleIcon />
                        <AlertDescription>{state?.error}</AlertDescription>
                    </Alert>)
                }
                <CardHeader>
                    <CardTitle className="text-center">Login to your account</CardTitle>
                    <CardDescription className="text-center">
                        Enter your email below to login to your account
                    </CardDescription>
                </CardHeader>
                <CardContent>
                    <form action={formAction}>
                        <div className="flex flex-col gap-6">
                            <div className="grid gap-2">
                                <Label htmlFor="email">Email</Label>
                                <Input
                                    id="email"
                                    type="email"
                                    name="email"
                                    placeholder="you@example.com"
                                    autoComplete='email'
                                    required
                                />
                            </div>
                            <div className="grid gap-2">
                                <div className="flex items-center">
                                    <Label htmlFor="password">Password</Label>
                                    {/* <a
                                        href="#"
                                        className="ml-auto inline-block text-sm underline-offset-4 hover:underline"
                                    >
                                        Forgot your password?
                                    </a> */}
                                </div>
                                <Input
                                    id="password"
                                    type="password"
                                    name="password"
                                    autoComplete="current-password"
                                    required
                                />
                            </div>
                            <div className="flex-col gap-2">
                                <Button type="submit" disabled={isPending} className="w-full">
                                    {isPending ? <Spinner /> : 'Login'}
                                </Button>
                                <CardAction className="w-full">
                                    <div className="w-full text-center">
                                        You don't have an account yet?
                                        <Link href="/register" className={buttonVariants({ variant: "link" })}>
                                            Sign Up
                                        </Link>
                                    </div>
                                </CardAction>
                            </div>
                        </div>
                    </form>
                </CardContent>
            </Card>
        </main>
    )
}