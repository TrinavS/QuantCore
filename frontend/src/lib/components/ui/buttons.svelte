<script lang="ts">
    let {title, onclick} = $props();
</script>

<button {onclick}>
    {title}
</button>

<style>
button {
    padding: 0.75rem 1.5rem;
    background: #E9ECF5;
    color: #39466F;
    border: 1px solid #D5DAE8;
    border-radius: 8px;
    font-size: 0.95rem;
    font-weight: 600;
    font-family: inherit;
    cursor: pointer;
    transition: all 0.2s ease;

    &:hover {
        background: #DDE2F0;
        border-color: #C4CCE0;
        transform: translateY(-1px);
    }

    &:active {
        background: #D2D9EA;
        transform: translateY(0);
    }

    &:disabled {
        opacity: 0.55;
        cursor: not-allowed;
        transform: none;
    }

    &:focus-visible {
        outline: 3px solid rgba(82, 103, 217, 0.2);
        outline-offset: 3px;
    }
}
</style>