"use client"

import { useRouter } from 'next/navigation';
import Link from "next/link";
import { useActionState } from "react"
import fetchAPI from "@/lib/api"
import { Button, buttonVariants } from "@/components/ui/button"
import {
    Card,
    CardAction,
    CardContent,
    CardDescription,
    CardFooter,
    CardHeader,
    CardTitle,
} from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"

export default function RegisterPage() {
    return (
        <main className="grid min-h-screen place-items-center">

            <Card className="w-full max-w-lg">
                <CardHeader>
                    <CardTitle className="text-center">Create your account</CardTitle>
                    <CardDescription className="text-center">
                        Enter your details to create your account.
                    </CardDescription>
                </CardHeader>
                <CardContent>
                    <form>
                        <div className="flex flex-col gap-6">
                            <div className="flex flex-col sm:flex-row gap-6 sm:gap-x-2.5">
                                <div className="grid gap-2 w-full">
                                    <Label htmlFor="email">First name</Label>
                                    <Input
                                        id="firstName"
                                        type="text"
                                        placeholder="John"
                                        required
                                    />
                                </div>
                                <div className="grid gap-2 w-full">
                                    <Label htmlFor="email">Last name</Label>
                                    <Input
                                        id="lastName"
                                        type="text"
                                        placeholder="Doe"
                                        required
                                    />
                                </div>
                            </div>
                            <div className="grid gap-2">
                                <Label htmlFor="email">Email</Label>
                                <Input
                                    id="email"
                                    type="email"
                                    placeholder="you@example.com"
                                    required
                                />
                            </div>
                            <div className="grid gap-2">
                                <Label htmlFor="password">Password</Label>
                                <Input id="password" type="password" required />
                            </div>
                            <div className="grid gap-2">
                                <Label htmlFor="password">Confirm password</Label>
                                <Input id="passwordConfirmation" type="password" required />
                            </div>
                        </div>
                    </form>
                </CardContent>
                <CardFooter className="flex-col gap-2">
                    <Button type="submit" className="w-full hover:cursor-pointer">
                        Create account
                    </Button>
                    <CardAction className="w-full">
                        <div className="w-full text-center">
                            You already have an account?
                            <Link href="/login" className={buttonVariants({ variant: "link" })}>
                                Log in
                            </Link>
                        </div>
                    </CardAction>
                </CardFooter>
            </Card>
        </main>
    )
}