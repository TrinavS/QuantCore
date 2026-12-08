<script lang="ts">
    // use this site for technical knowledge 
    // https://www.moneycontrol.com/india/stockpricequote/ironsteel/jindalsteel/JSP
    let prices = [
        { title: "Open",            value: 1600 },
        { title: "Previous Close",  value: 1620 },
        { title: "Volume",          value: 1650 },
        { title: "VWAP",            value: 1670 },
        { title: "Beta",            value: 1675 }
    ]; // this is sample table 
    // use api calls once upstox api is in place
</script>
<table>
    <tbody>
        {#each prices as item}
            <tr>
                <td>{item.title}</td>
                <td>{item.value}</td>
            </tr>
        {/each}
    </tbody>
</table>