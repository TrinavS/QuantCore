<script lang="ts">
    // This will basically be the strip
    // to search like what goes where
    let data = $state([
        {name: "Jindal", currPrice: 1234, changeINR: 12.36, changePer: 1.34},
        {name: "Adani Ports", currPrice: 4321, changeINR: 12.36, changePer: 1.34},
        {name: "Jio Platforms", currPrice: 2222, changeINR: 12.36, changePer: 1.34},
        {name: "Tata Motors PV", currPrice: 4444, changeINR: 12.36, changePer: 1.34},
        ])
    </script>

<div class="stock-list" >
    {#each data as item}
        <div class="stock-row">
            <h3>{item.name}</h3>

            <div class="stock-values">
                <h3>₹{item.currPrice}</h3>
                <p class:succ={item.changeINR >= 0} class:fail={item.changeINR < 0}>
                    {item.changeINR > 0 ? "+" : ""}{item.changeINR}
                </p>
                <p class:succ={item.changePer >= 0} class:fail={item.changePer < 0}>
                    {item.changePer > 0 ? "+" : ""}{item.changePer}%
                </p>
            </div>
        </div>
    {/each}
</div>

<style lang="scss">
    @use "../../styles/variables" as *;
    .stock-list {
        display: flex;
        flex-direction: column;
        width: 100%;
        gap: 10px;

        .stock-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 18px 24px;
            border-radius: 10px;
            background: $surface;
            border: 1px solid $border;

            h3 {
                margin: 0;
                font-size: 16px;
            }

            .stock-values {
                display: flex;
                align-items: center;
                gap: 32px;

                p {
                    margin: 0;
                    min-width: 65px;
                    text-align: right;
                }
            }
        }
    }

    .succ {
        color: $success;
    }

    .fail {
        color: $failure;
    }
</style>