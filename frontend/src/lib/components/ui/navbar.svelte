<script lang="ts">
import Navbutton from "./navbutton.svelte";
</script>

<div>
    <h1>Quant Core</h1>

    <Navbutton title="Home" href="/stock-info"/>
    <Navbutton title="Markets" href="/market"/>
    <Navbutton title="Portfolio" href="/portfolio"/>
</div>

<style lang="scss">
    @use "../../styles/variables" as *;

    div {
        display: flex;
        align-items: center;
        gap: 12px;
        position: sticky;

        padding: 16px 32px;

        background: $tertiary;
        border-bottom: 1px solid $secondary;

        h1 {
            color: #f4f4f6;
            font-size: 20px;
            font-weight: 700;
            letter-spacing: -0.5px;

            margin-right: 40px;
        }
    }
</style>