<script lang="ts">
    import { Plot, GridY, AreaY, Dot } from 'svelteplot';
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
    let profit = $derived(profitInCurr > 0);
    // this as well has to be dynamic just getting the views right
</script>

<div class="overview">
    <div class="naming">
        <h1>{name}</h1>
        <h2>{currPrice}</h2>
        <p class:succ={profitInCurr > 0} class:fail={profitInCurr <= 0}>
            {profitInCurr} at {profitInPer}%
        </p>    
    </div>
    <div>
        <Plot /* ... */  class="chart">
            <GridY strokeDasharray="2,1" strokeOpacity={0.3} />
            <AreaY
                data={prices}
                x="time"
                y="price"
                opacity={0.3}
                fill={profit ? "green" : "red"}
                />
            <Dot
                data={prices}
                x="time"
                y="price"
                fill
                // sort={{ channel: '-x' }} />
                />
        </Plot>
    </div>
</div>

<style lang="scss">
    @use "../../styles/variables" as *;
    .succ {
        color: $success;
    }
    .fail{
        color: $failure;
    }
</style>