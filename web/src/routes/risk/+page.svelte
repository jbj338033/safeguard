<script lang="ts">
	import { api, type RiskResponse } from '$lib/api';

	let industryCode = $state('');
	let workerCount = $state(10);
	let region = $state('');
	let result: RiskResponse | null = $state(null);
	let loading = $state(false);
	let error: string | null = $state(null);

	async function analyze() {
		loading = true;
		error = null;
		try {
			result = await api.analyzeRisk({
				industry_code: industryCode,
				worker_count: workerCount,
				region
			});
		} catch (e) {
			error = e instanceof Error ? e.message : 'unknown error';
		} finally {
			loading = false;
		}
	}
</script>

<svelte:head>
	<title>위험도 분석 - SafeGuard</title>
</svelte:head>

<div class="min-h-screen bg-slate-50">
	<header class="bg-white border-b border-slate-200">
		<div class="mx-auto max-w-6xl px-6 py-4">
			<a href="/" class="text-sm text-slate-500 hover:text-slate-700">&larr; 홈</a>
			<h1 class="text-xl font-bold text-slate-900 mt-1">위험도 분석</h1>
		</div>
	</header>

	<main class="mx-auto max-w-6xl px-6 py-8">
		<form onsubmit={analyze} class="bg-white rounded-xl border border-slate-200 p-6 mb-8">
			<div class="grid grid-cols-1 md:grid-cols-3 gap-4">
				<div>
					<label for="industry" class="block text-sm font-medium text-slate-700 mb-1">업종</label>
					<select id="industry" bind:value={industryCode} class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm">
						<option value="">선택하세요</option>
						<option value="C">제조업</option>
						<option value="F">건설업</option>
						<option value="G">도소매업</option>
						<option value="H">운수창고업</option>
						<option value="I">숙박음식업</option>
					</select>
				</div>
				<div>
					<label for="workers" class="block text-sm font-medium text-slate-700 mb-1">근로자 수</label>
					<input id="workers" type="number" bind:value={workerCount} min="5" max="50" class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
				</div>
				<div>
					<label for="region" class="block text-sm font-medium text-slate-700 mb-1">지역</label>
					<select id="region" bind:value={region} class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm">
						<option value="">선택하세요</option>
						<option value="서울">서울</option>
						<option value="경기">경기</option>
						<option value="인천">인천</option>
						<option value="부산">부산</option>
						<option value="대구">대구</option>
						<option value="광주">광주</option>
						<option value="대전">대전</option>
						<option value="울산">울산</option>
						<option value="세종">세종</option>
						<option value="강원">강원</option>
						<option value="충북">충북</option>
						<option value="충남">충남</option>
						<option value="전북">전북</option>
						<option value="전남">전남</option>
						<option value="경북">경북</option>
						<option value="경남">경남</option>
						<option value="제주">제주</option>
					</select>
				</div>
			</div>
			<button
				type="submit"
				disabled={loading || !industryCode || !region}
				class="mt-4 px-6 py-2 bg-blue-600 text-white rounded-lg text-sm font-medium hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
			>
				{loading ? '분석 중...' : '분석하기'}
			</button>
		</form>

		{#if error}
			<div class="bg-red-50 border border-red-200 rounded-xl p-4 text-sm text-red-700">{error}</div>
		{/if}

		{#if result}
			<div class="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
				<div class="bg-white rounded-xl border border-slate-200 p-6 text-center">
					<p class="text-sm text-slate-500 mb-1">위험도 점수</p>
					<p class="text-4xl font-bold" class:text-red-600={result.score >= 70} class:text-yellow-600={result.score >= 40 && result.score < 70} class:text-green-600={result.score < 40}>
						{result.score.toFixed(1)}
					</p>
				</div>
				<div class="bg-white rounded-xl border border-slate-200 p-6 text-center">
					<p class="text-sm text-slate-500 mb-1">동종업종 내 순위</p>
					<p class="text-4xl font-bold text-slate-900">상위 {result.percentile}%</p>
				</div>
				<div class="bg-white rounded-xl border border-slate-200 p-6 text-center">
					<p class="text-sm text-slate-500 mb-1">업종 평균 재해율</p>
					<p class="text-4xl font-bold text-slate-900">{result.industry_avg.toFixed(2)}%</p>
				</div>
			</div>

			<div class="bg-white rounded-xl border border-slate-200 p-6">
				<h2 class="text-lg font-semibold text-slate-900 mb-4">주요 사고유형 예측</h2>
				<div class="space-y-4">
					{#each result.top_accidents as accident, i}
						<div class="border-l-4 pl-4" class:border-red-500={i === 0} class:border-yellow-500={i === 1} class:border-blue-500={i === 2}>
							<div class="flex items-center justify-between mb-1">
								<span class="font-medium text-slate-900">{accident.type}</span>
								<span class="text-sm text-slate-500">{(accident.probability * 100).toFixed(1)}%</span>
							</div>
							<ul class="text-sm text-slate-600 space-y-1">
								{#each accident.prevention_measures as measure}
									<li>· {measure}</li>
								{/each}
							</ul>
						</div>
					{/each}
				</div>
			</div>
		{/if}
	</main>
</div>
