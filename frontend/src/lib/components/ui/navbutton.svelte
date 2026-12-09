<script lang="ts">
    import { goto } from "$app/navigation";

    let { title, href }: { title: string, href: string } = $props()
</script>

<div>
    <button onclick={() => goto(href)}>
        {title}
    </button>
</div>

<style lang="scss">
    @use "../../styles/variables" as *;

    button {
        background: transparent;
        border: none;
        color: $secondary;

        padding: 10px 16px;
        border-radius: 8px;

        font-size: 14px;
        font-weight: 500;
        letter-spacing: 0.2px;

        cursor: pointer;
        transition: all 0.2s ease;

        &:hover {
            color: $tertiary;
            background: $secondary;
        }

        &:focus-visible {
            outline: 2px solid $secondary;
            outline-offset: 3px;
        }
    }
</style>