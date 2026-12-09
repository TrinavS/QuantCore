<script lang="ts">
	import favicon from '#lib/assets/favicon.svg';
	import "#lib/styles/globals.scss";
	import type { LayoutProps } from './$types';

	import Navbar from '#lib/components/ui/navbar.svelte';

	let { children }: LayoutProps = $props();
</script>

<svelte:head>
	<link rel="icon" href={favicon} />
</svelte:head>
<Navbar />
{@render children()}
