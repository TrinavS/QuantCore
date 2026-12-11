<script lang="ts">
    import Buttonf from "../ui/buttonf.svelte";
    import { api } from "#lib/api.ts";
    import { goto } from "$app/navigation";

    let email = $state("");
    let password = $state("");
    let error = $state("");
    let loading = $state(false);

    async function login() {
        error = "";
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
</script>

<div>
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

    <Buttonf
        title={loading ? "Logging in..." : "Login"}
        onclick={login}
    />
</div>