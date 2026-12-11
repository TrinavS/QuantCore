<script lang="ts">
    let {title, onclick} = $props();
</script>

<button {onclick}>
    {title}
</button>

<style>
button {
    padding: 0.75rem 1.5rem;
    background: #5267D9;
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
    font-size: 0.95rem;
    font-weight: 600;
    font-family: inherit;
    cursor: pointer;
    transition: all 0.2s ease;

    &:hover {
        background: #4055C5;
        box-shadow: 0 4px 12px rgba(82, 103, 217, 0.25);
        transform: translateY(-1px);
    }

    &:active {
        transform: translateY(0);
        box-shadow: none;
    }

    &:disabled {
        opacity: 0.55;
        cursor: not-allowed;
        transform: none;
        box-shadow: none;
    }

    &:focus-visible {
        outline: 3px solid rgba(82, 103, 217, 0.3);
        outline-offset: 3px;
    }
}
</style>