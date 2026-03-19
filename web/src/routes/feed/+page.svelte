<script lang="ts">
	import { api, type FeedItem } from '$lib/api';

	let industryCode = $state('C');
	let items: FeedItem[] = $state([]);
	let loading = $state(false);

	async function load() {
		loading = true;
		try {
			const res = await api.getFeed(industryCode);
			items = res.items;
		} catch {
			items = [];
		} finally {
			loading = false;
		}
	}
</script>

<svelte:head>
	<title>사고 피드 - SafeGuard</title>
</svelte:head>

<div class="min-h-screen bg-slate-50">
	<header class="bg-white border-b border-slate-200">
		<div class="mx-auto max-w-4xl px-6 py-4">
			<a href="/" class="text-sm text-slate-500 hover:text-slate-700">&larr; 홈</a>
			<h1 class="text-xl font-bold text-slate-900 mt-1">동종업종 사고 피드</h1>
		</div>
	</header>

	<main class="mx-auto max-w-4xl px-6 py-8">
		<div class="flex gap-3 mb-6">
			<select bind:value={industryCode} class="rounded-lg border border-slate-300 px-3 py-2 text-sm">
				<option value="C">제조업</option>
				<option value="F">건설업</option>
				<option value="G">도소매업</option>
				<option value="H">운수창고업</option>
				<option value="I">숙박음식업</option>
			</select>
			<button onclick={load} disabled={loading} class="px-4 py-2 bg-blue-600 text-white rounded-lg text-sm hover:bg-blue-700 disabled:opacity-50">
				{loading ? '로딩...' : '조회'}
			</button>
		</div>

		<div class="space-y-4">
			{#each items as item}
				<article class="bg-white rounded-xl border border-slate-200 p-5">
					<div class="flex items-center gap-2 mb-2">
						<span class="text-xs text-slate-400">{item.date}</span>
					</div>
					<h3 class="font-medium text-slate-900 mb-2">{item.title}</h3>
					<p class="text-sm text-slate-600 mb-3">{item.summary}</p>
					{#if item.checkpoints.length > 0}
						<div class="bg-amber-50 border border-amber-200 rounded-lg p-3">
							<p class="text-xs font-medium text-amber-800 mb-1">확인 체크포인트</p>
							<ul class="text-sm text-amber-700 space-y-1">
								{#each item.checkpoints as cp}
									<li>· {cp}</li>
								{/each}
							</ul>
						</div>
					{/if}
				</article>
			{:else}
				<p class="text-center text-slate-400 py-12">업종을 선택하고 조회하세요</p>
			{/each}
		</div>
	</main>
</div>
