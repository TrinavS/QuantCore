const API_URL = import.meta.env.VITE_API_URL || "http://localhost:6050";

interface ApiResponse<T = unknown> {
    status: boolean;
    message: string;
    data?: T;
}

async function request<T = unknown>(
    endpoint: string,
    options: RequestInit = {}
): Promise<ApiResponse<T>> {

    const response = await fetch(`${API_URL}${endpoint}`, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            ...options.headers
        },
        credentials: "include"
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.message || "Something went wrong");
    }

    return data;
}

export const api = {
    get: <T = unknown>(endpoint: string) =>
        request<T>(endpoint, { method: "GET" }),

    post: <T = unknown>(endpoint: string, body?: unknown) =>
        request<T>(endpoint, {
            method: "POST",
            body: JSON.stringify(body)
        }),

    put: <T = unknown>(endpoint: string, body?: unknown) =>
        request<T>(endpoint, {
            method: "PUT",
            body: JSON.stringify(body)
        }),

    delete: <T = unknown>(endpoint: string) =>
        request<T>(endpoint, { method: "DELETE" })
};