<script lang="ts">
    import { Plot, GridY, Line, Dot } from 'svelteplot';
    let name = $state("Jindal steel");
    let currPrice = $state(1679);
    let prices = [
        { time: "12:30", price: 1600 },
        { time: "12:45", price: 1620 },
        { time: "1:00", price: 1650 },
        { time: "1:15", price: 1670 },
        { time: "1:30", price: 1675 }
    ];
    let profitInCurr = $state(42);
    let profitInPer = $state(1.3);
    // this as well has to be dynamic just getting the views right
</script>

<h1>{name}</h1>
<h2>{currPrice}</h2>
<p>{profitInCurr} at {profitInPer}%</p>
{#if profitInCurr < 0}
    <style>
        p{ color: red;}
    </style>
{:else}
    <style>
        p{ color: green;}
    </style>
{/if}
<Plot /* ... */ >
    <GridY strokeDasharray="1,2" strokeOpacity={0.3} />
    <Line
        data={prices}
        x="time"
        y="price"
        opacity={0.5}/>
    <Dot
        data={prices}
        x="time"
        y="price"
        fill
        // sort={{ channel: '-x' }} />
        />
</Plot>