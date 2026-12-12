<script lang="ts">
    let imageExist = $state(true);
    let userImage = $state("/images/user.jpg")
    let userName = $state("user name")
    let userUUID = $state("userUUID")
    let userCompany = $state("Company")
    let userRole = $state("role")
    import { onMount } from "svelte";
    import { api } from "#lib/api.ts";

    let user = $state<any>(null);
    let profile = $state<any>(null);
    let loading = $state(true);

    onMount(async () => {
        try {
            user = await api.get("/api/auth/me");
            profile = await api.get("/api/profile/");
        } catch (error) {
            console.error("Failed to load profile:", error);
        } finally {
            loading = false;
        }
    });
</script>

{#if profile && profile.status}
<div class="topbar">
    <div class="frame">
        {#if imageExist}
            <img src={userImage} alt={profile.email} onerror={() => imageExist = false} />
        {:else}
            <img src="/images/user.png" alt={profile.email} onerror={() => imageExist = false} />
        {/if}
    </div>
    <div>
        <h1>{profile.email}</h1>
        <p>{profile.UUID}</p>
    </div>
    <div>
        <h4><b>Company:</b> {profile.company}</h4>
        <h4><b>Role:</b> {profile.role}</h4>
    </div>
</div>
{:else}
<div>
    <h1>Failed to fetch profile</h1>
</div>
{/if}

<style lang="scss">
    @use "../../styles/variables" as *;
    .frame {
        width: 96px;
        height: 96px;
        border-radius: 50%;
        overflow: hidden;
        border: 2px solid $success;
        // justify-self: bet

        img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
        }
    }
</style>