<script lang="ts">
	let industryCode = $state('');
	let workerCount = $state(10);

	const steps = [
		{ title: '사전 준비', description: '위험성평가 팀 구성, 평가 대상 선정, 자료 수집' },
		{ title: '유해위험요인 파악', description: '작업 공정별 유해·위험 요인 도출' },
		{ title: '위험성 추정·결정', description: '빈도와 강도를 기반으로 위험성 크기 판단' },
		{ title: '감소대책 수립·실행', description: '위험성 감소를 위한 구체적 대책 수립 및 실행' },
		{ title: '기록·공유', description: '평가 결과 기록 보존(5년) 및 근로자 공유' }
	];
</script>

<svelte:head>
	<title>위험성평가 가이드 - SafeGuard</title>
</svelte:head>

<div class="min-h-screen bg-slate-50">
	<header class="bg-white border-b border-slate-200">
		<div class="mx-auto max-w-4xl px-6 py-4">
			<a href="/" class="text-sm text-slate-500 hover:text-slate-700">&larr; 홈</a>
			<h1 class="text-xl font-bold text-slate-900 mt-1">위험성평가 가이드</h1>
		</div>
	</header>

	<main class="mx-auto max-w-4xl px-6 py-8">
		<div class="bg-red-50 border border-red-200 rounded-xl p-4 mb-8">
			<p class="text-sm font-medium text-red-800">2027년부터 위험성평가 미실시 시 과태료 최대 1,000만원</p>
			<p class="text-xs text-red-600 mt-1">근로자 참여 미보장 시 최대 500만원 · 결과 미공유 시 최대 500만원</p>
		</div>

		<div class="space-y-4">
			{#each steps as step, i}
				<div class="bg-white rounded-xl border border-slate-200 p-5">
					<div class="flex items-start gap-4">
						<div class="w-8 h-8 rounded-full bg-blue-100 text-blue-700 flex items-center justify-center text-sm font-bold shrink-0">
							{i + 1}
						</div>
						<div>
							<h3 class="font-medium text-slate-900">{step.title}</h3>
							<p class="text-sm text-slate-500 mt-1">{step.description}</p>
						</div>
					</div>
				</div>
			{/each}
		</div>
	</main>
</div>
