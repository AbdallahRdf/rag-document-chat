type HttpMethod = "GET" | "POST" | "PATCH" | "PUT" | "DELETE"

let accessToken: string | null = null;
let refreshPromise: Promise<boolean> | null = null;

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
    }
    if ((response.code === 200 && path === "/auth/login") || (response.code === 201 && path === "/auth/register")) {
        if (response.data && typeof response.data.access_token === "string") {
            accessToken = response.data.access_token;
        }
    }
    if (response.code === 401 && path !== "/auth/login" && path !== "/auth/register") {
        const refreshResponse = await refreshToken();
        if (refreshResponse) {
            headers["Authorization"] = `Bearer ${accessToken}`;
            response = await request(url, init);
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

export async function refreshToken() {
    const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/auth/refresh`,
        {
            method: "POST",
            credentials: "include"
        }
    )
    if (response.ok) {
        const body: Record<string, unknown> = await response.json();
        if (typeof body.access_token === "string") {
            accessToken = body.access_token;
            return true;
        }
    }
    accessToken = null;
    return false;
}

export async function ensureSession() {
    if (accessToken) {
        return true;
    }

    if (!refreshPromise) {
        refreshPromise = refreshToken().finally(() => {
            refreshPromise = null;
        });
    }

    return refreshPromise;
}