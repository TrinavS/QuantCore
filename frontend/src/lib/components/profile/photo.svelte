<script lang="ts">
    let imageExist = $state(true);
    let userImage = $state("/images/user.jpg")
    let userName = $state("user name")
    let userUUID = $state("userUUID")
    let userCompany = $state("Company")
    let userRole = $state("role")
</script>

<div class="topbar">
    <div class="frame">
        {#if imageExist}
            <img src={userImage} alt={userName} onerror={() => imageExist = false} />
        {:else}
            <img src="/images/user.png" alt={userName} onerror={() => imageExist = false} />
        {/if}
    </div>
    <div>
        <h1>{userName}</h1>
        <p>{userUUID}</p>
    </div>
    <div>
        <h4><b>Company:</b> {userCompany}</h4>
        <h4><b>Role:</b> {userRole}</h4>
    </div>
</div>

<style lang="scss">
    @use "../../styles/variables" as *;
    .frame {
        width: 96px;
        height: 96px;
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