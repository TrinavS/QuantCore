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
