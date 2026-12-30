type HttpMethod = "GET" | "POST" | "PATCH" | "PUT" | "DELETE"

type User = {
    id: string,
    first_name: string,
    last_name: string,
    email: string
}

export type RefreshResult = "ok" | "unauthenticated" | "error";

let refreshPromise: Promise<RefreshResult> | null = null;
let accessToken: string | null = null;
let currentUser: User | null = null;

function isUser(value: unknown): value is User {
    if (typeof value === "object" && value !== null) {
        const obj = value as Record<string, unknown>;
        return (
            typeof obj.id === "string" &&
            typeof obj.first_name === "string" &&
            typeof obj.last_name === "string" &&
            typeof obj.email === "string"
        );
    }
    return false;
}

export function getCurrentUser() {
    if (!currentUser) return null;
    return {
        id: currentUser.id,
        firstName: currentUser.first_name,
        lastName: currentUser.last_name,
        email: currentUser.email,
    }
}

export async function fetchAPI(
    method: HttpMethod,
    path: string,
    payload?: Record<string, unknown>,
) {
    const url = `${process.env.NEXT_PUBLIC_API_URL}${path}`;

    const headers: Record<string, string> = {
        "Content-Type": "application/json",
    }
    if (accessToken) {
        headers["Authorization"] = `Bearer ${accessToken}`;
    }

    const init: RequestInit = {
        method,
        headers,
        credentials: "include",
    }
    if (payload && method !== "GET" && method !== "DELETE") {
        init["body"] = JSON.stringify(payload);
    }

    let response = await request(url, init);

    if (response.code === 204 && path === "/auth/logout") {
        accessToken = null;
        currentUser = null;
    }
    else if ((response.code === 200 && path === "/auth/login") || (response.code === 201 && path === "/auth/register")) {
        if (response.data && typeof response.data.access_token === "string") {
            accessToken = response.data.access_token;
        }
        if (response.data && isUser(response.data.user)) {
            currentUser = response.data.user;
        }
    }
    else if (response.code === 401 && path !== "/auth/login" && path !== "/auth/register") {
        const refreshResponse = await refreshToken();

        if (refreshResponse === "ok") {
            if (accessToken) {
                headers["Authorization"] = `Bearer ${accessToken}`;
            }
            response = await request(url, init);
        } else if (refreshResponse === "error") {
            return {
                code: response.code,
                data: null,
                error: response.error ?? { detail: "Session refresh failed due to a server or network error." },
            };
        }
    }
    return response;
}

async function request(url: string, init: RequestInit) {
    try {
        const response = await fetch(url, init);
        let body: Record<string, unknown> | null = null;
        if (response.status !== 204) {
            body = await response.json();
        }
        return {
            code: response.status,
            data: response.ok ? body : null,
            error: response.ok ? null : body
        };
    } catch (error) {
        if (error instanceof Error) {
            console.error("Error message:", error.message);
        } else {
            console.error("Unknown error:", error);
        }
        return {
            code: null,
            data: null,
            error: error
        };
    }
}

export async function refreshToken(): Promise<RefreshResult> {
    try {
        const response = await fetch(
            `${process.env.NEXT_PUBLIC_API_URL}/auth/refresh`,
            {
                method: "POST",
                credentials: "include"
            }
        );

        if (response.ok) {
            const body: Record<string, unknown> = await response.json();
            if (typeof body.access_token === "string") {
                accessToken = body.access_token;
                if (isUser(body.user)) {
                    currentUser = body.user;
                } else {
                    currentUser = null;
                }
                return "ok";
            }
            accessToken = null;
            currentUser = null;
            return "error";
        }

        if (response.status === 401 || response.status === 403) {
            accessToken = null;
            currentUser = null;
            return "unauthenticated";
        }
        // 5xx or other unexpected status
        return "error";
    } catch {
        // Network down / CORS / aborted fetch
        return "error";
    }
}

export async function ensureSession(): Promise<RefreshResult> {
    if (accessToken) {
        return "ok";
    }

    if (!refreshPromise) {
        refreshPromise = refreshToken().finally(() => {
            refreshPromise = null;
        });
    }

    return refreshPromise;
}