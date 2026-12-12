<script lang="ts">
    import Buttonf from "#lib/components/ui/buttonf.svelte";
    import { api } from "#lib/api.ts";
    import { goto } from "$app/navigation";

    let isRegister = $state(false);

    let email = $state("");
    let password = $state("");
    let organisationName = $state("");

    let error = $state("");
    let success = $state("");
    let loading = $state(false);

    async function login() {
        error = "";
        success = "";
        loading = true;

        try {
            const response = await api.post("/api/auth/login", {
                email,
                password
            });

            console.log(response.message);

            await api.get("/api/auth/me");
            await goto("/market");

        } catch (err) {
            error = err instanceof Error ? err.message : "Login failed";
        } finally {
            loading = false;
        }
    }

    async function register() {
        error = "";
        success = "";
        loading = true;

        try {
            const response = await api.post("/api/auth/register", {
                organisation_name: organisationName,
                email,
                password
            });

            success = response.message || "Registration successful. Please log in.";
            isRegister = false;
            password = "";
            organisationName = "";

        } catch (err) {
            error = err instanceof Error ? err.message : "Registration failed";
        } finally {
            loading = false;
        }
    }
</script>

<div>
    {#if isRegister}
        <h2>Create an account</h2>

        <div>
            <h4>Organisation Name:</h4>
            <input type="text" bind:value={organisationName} />
        </div>
    {:else}
        <h2>Welcome back</h2>
    {/if}

    <div>
        <h4>Email:</h4>
        <input type="email" bind:value={email} />
    </div>

    <div>
        <h4>Password:</h4>
        <input type="password" bind:value={password} />
    </div>

    {#if error}
        <p class="error">{error}</p>
    {/if}

    {#if success}
        <p class="success">{success}</p>
    {/if}

    {#if isRegister}
        <Buttonf
            title={loading ? "Creating account..." : "Register"}
            onclick={register}
        />

        <p>
            Already have an account?
            <button type="button" onclick={() => {
                isRegister = false;
                error = "";
                success = "";
            }}>
                Login
            </button>
        </p>
    {:else}
        <Buttonf
            title={loading ? "Logging in..." : "Login"}
            onclick={login}
        />

        <p>
            Don't have an account?
            <button type="button" onclick={() => {
                isRegister = true;
                error = "";
                success = "";
            }}>
                Register
            </button>
        </p>
    {/if}
</div>
<style lang="scss">
    div {
        box-sizing: border-box;
    }

    div:has(> h2) {
        width: 100%;
        max-width: 420px;
        margin: 4rem auto;
        padding: 2.5rem;
        background: #FFFFFF;
        border: 1px solid #E3E7F0;
        border-radius: 16px;
        box-shadow: 0 8px 30px rgba(35, 48, 80, 0.06);
    }

    h2 {
        color: #263452;
        font-size: 1.7rem;
        font-weight: 700;
        margin: 0 0 2rem;
    }

    h4 {
        color: #485675;
        font-size: 0.9rem;
        font-weight: 600;
        margin: 1.2rem 0 0.5rem;
    }

    input {
        width: 100%;
        padding: 0.85rem 1rem;
        border: 1px solid #D9DFEB;
        border-radius: 8px;
        background: #F8F9FC;
        color: #263452;
        font: inherit;
        outline: none;
        transition: 0.2s ease;

        &:focus {
            border-color: #5267D9;
            background: #FFFFFF;
            box-shadow: 0 0 0 3px rgba(82, 103, 217, 0.12);
        }
    }

    p {
        margin-top: 1.5rem;
        color: #69758F;
        font-size: 0.9rem;
    }

    p.error {
        color: #D14343;
        margin-bottom: 0;
    }

    p.success {
        color: #21865B;
        margin-bottom: 0;
    }

    p button {
        border: none;
        background: transparent;
        color: #5267D9;
        font: inherit;
        font-weight: 600;
        cursor: pointer;
        padding: 0;

        &:hover {
            color: #394EBB;
            text-decoration: underline;
        }
    }

    :global(button) {
        margin-top: 1.5rem;
    }

    @media (max-width: 480px) {
        div:has(> h2) {
            margin: 2rem auto;
            padding: 1.5rem;
        }
    }
</style>