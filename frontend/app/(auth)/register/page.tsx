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
import { Spinner } from "@/components/ui/spinner"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Alert, AlertDescription } from "@/components/ui/alert";
import { AlertCircleIcon } from "lucide-react"
import { FieldErrors, validateRegisterInput } from './validation';


export type RegisterValues = {
    firstName: string;
    lastName: string;
    email: string;
};

export type RegisterState = {
    errors?: FieldErrors;
    formError?: string;
    values?: RegisterValues;
} | null;

export default function RegisterPage() {
    const router = useRouter();

    const [state, formAction, isPending] = useActionState(async (prevState: RegisterState, formData: FormData) => {
        const values: RegisterValues = {
            firstName: formData.get("firstName")?.toString().trim() ?? "",
            lastName: formData.get("lastName")?.toString().trim() ?? "",
            email: formData.get("email")?.toString().trim() ?? "",
        };
        const password = formData.get("password")?.toString() ?? "";
        const passwordConfirmation = formData.get("passwordConfirmation")?.toString() ?? "";

        const errors: FieldErrors = validateRegisterInput({
            ...values,
            password,
            passwordConfirmation,
        });

        if (Object.keys(errors).length > 0) {
            return { errors, values };
        }

        const payload = {
            first_name: values.firstName,
            last_name: values.lastName,
            email: values.email,
            password,
            password_confirmation: passwordConfirmation,
        };
        const response = await fetchAPI('POST', '/auth/register', payload);

        if (response.code === 201) {
            router.push('/');
            return null;
        }

        if (response.code === 422) {
            const details = Array.isArray(response.error?.detail)
                ? (response.error.detail as Array<{ loc?: unknown[]; msg?: string }>)
                : [];

            for (const detail of details) {
                const field = detail.loc?.[1];
                const msg = detail.msg ?? "Invalid value.";
                if (field === "first_name") errors.firstName = msg;
                else if (field === "last_name") errors.lastName = msg;
                else if (field === "email") errors.email = msg;
                else if (field === "password") errors.password = msg;
                else if (field === "password_confirmation") errors.passwordConfirmation = msg;
            }
            return { errors, values };
        }

        if (response.code === 400) {
            const detail = response.error?.detail;
            errors.email = typeof detail === "string" ? detail : "Email already registered.";
            return { errors, values };
        }

        // 500 or null
        return {
            formError: "An error occurred. Please try again later.",
            values
        }
    }, null);

    return (
        <main className="grid min-h-screen place-items-center">

            <Card className="w-full max-w-lg">
                {
                    state?.formError
                    &&
                    (<Alert variant="destructive" className="flex justify-center">
                        <AlertCircleIcon />
                        <AlertDescription>{state.formError}</AlertDescription>
                    </Alert>)
                }
                <CardHeader>
                    <CardTitle className="text-center">Create your account</CardTitle>
                    <CardDescription className="text-center">
                        Enter your details to create your account.
                    </CardDescription>
                </CardHeader>
                <CardContent>
                    <form action={formAction}>
                        <div className="flex flex-col gap-6">
                            <div className="flex flex-col items-start sm:flex-row gap-6 sm:gap-x-2.5">
                                <div className="grid gap-2 w-full">
                                    <Label htmlFor="firstName">First name</Label>
                                    <Input
                                        id="firstName"
                                        type="text"
                                        name="firstName"
                                        placeholder="John"
                                        defaultValue={state?.values?.firstName ?? ""}
                                    // required
                                    />
                                    {state?.errors?.firstName && <p className='text-xs text-red-400'>{state.errors.firstName}</p>}
                                </div>
                                <div className="grid gap-2 w-full">
                                    <Label htmlFor="lastName">Last name</Label>
                                    <Input
                                        id="lastName"
                                        type="text"
                                        name="lastName"
                                        placeholder="Doe"
                                        defaultValue={state?.values?.lastName ?? ""}
                                    // required
                                    />
                                    {state?.errors?.lastName && <p className='text-xs text-red-400'>{state.errors.lastName}</p>}
                                </div>
                            </div>
                            <div className="grid gap-2">
                                <Label htmlFor="email">Email</Label>
                                <Input
                                    id="email"
                                    type="email"
                                    name="email"
                                    placeholder="you@example.com"
                                    autoComplete='email'
                                    defaultValue={state?.values?.email ?? ""}
                                // required
                                />
                                {state?.errors?.email && <p className='text-xs text-red-400'>{state.errors.email}</p>}
                            </div>
                            <div className="grid gap-2">
                                <Label htmlFor="password">Password</Label>
                                <Input
                                    id="password"
                                    type="password"
                                    name="password"
                                // required
                                />
                                {state?.errors?.password && <p className='text-xs text-red-400'>{state.errors.password}</p>}
                            </div>
                            <div className="grid gap-2">
                                <Label htmlFor="passwordConfirmation">Confirm password</Label>
                                <Input
                                    id="passwordConfirmation"
                                    type="password"
                                    name="passwordConfirmation"
                                // required
                                />
                                {state?.errors?.passwordConfirmation && <p className='text-xs text-red-400'>{state.errors.passwordConfirmation}</p>}
                            </div>
                            <div className="flex-col gap-2">
                                <Button type="submit" disabled={isPending} className="w-full">
                                    {isPending ? <Spinner /> : 'Create account'}
                                </Button>
                                <CardAction className="w-full">
                                    <div className="w-full text-center">
                                        You already have an account?
                                        <Link href="/login" className={buttonVariants({ variant: "link" })}>
                                            Log in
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