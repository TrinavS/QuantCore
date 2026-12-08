<script lang="ts">
    let name = $state("Jindal steel");
    let profitInCurr = $state(42);
    let profitInPer = $state(1.3);
</script>

<h1>{name}</h1>
{#if profitInCurr < 0}
    <p>{profitInCurr} at {profitInPer}%</p>
    <style>
        p{ color: red;}
    </style>
{:else}
    <p>{profitInCurr} at {profitInPer}%</p>    
    <style>
        p{ color: green;}
    </style>
{/if}