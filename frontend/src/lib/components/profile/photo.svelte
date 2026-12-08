<script lang="ts">
    let imageExist = $state(true);
    let userImage = $state("/images/user.jpg")
    let userName = $state("user name")
</script>

<div class="frame">
    {#if imageExist}
        <img src={userImage} alt={userName} onerror={() => imageExist = false} />
    {:else}
        <img src="/images/user.png" alt={userName} onerror={() => imageExist = false} />
    {/if}
</div>

<style lang="scss">
    @use "../../styles/variables" as *;
    .frame {
        width: 48px;
        height: 48px;
        border-radius: 50%;
        overflow: hidden;
        border: 2px solid $success;

        img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
        }
    }
</style>