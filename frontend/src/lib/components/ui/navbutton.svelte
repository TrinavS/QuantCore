<script lang="ts">
    let { title }: { title: string } = $props()
</script>

<div>
    <button>
        {title}
    </button>
</div>

<style lang="scss">
    @use "../../styles/variables" as *;
    button{
        color: $secondary;
    }
</style>