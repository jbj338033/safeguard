<script lang="ts">
	const features = [
		{ title: '위험도 분석', description: '업종·규모·지역 기반 AI 위험도 진단', href: '/risk', icon: '📊' },
		{ title: '사고 피드', description: '동종업종 실시간 재해사례 알림', href: '/feed', icon: '🔔' },
		{ title: 'AI 법규 안내', description: '산안법·중대재해법 RAG 기반 Q&A', href: '/chat', icon: '💬' },
		{
			title: '위험성평가 가이드',
			description: '2027 과태료 대비 체크리스트',
			href: '/guide',
			icon: '✅'
		}
	];
</script>

<svelte:head>
	<title>SafeGuard - AI 산재 예방 플랫폼</title>
</svelte:head>

<div class="min-h-screen bg-slate-50">
	<header class="bg-white border-b border-slate-200">
		<div class="mx-auto max-w-6xl px-6 py-4 flex items-center justify-between">
			<h1 class="text-xl font-bold text-slate-900">SafeGuard</h1>
			<p class="text-sm text-slate-500">5~50인 중소사업장 AI 산재 예방</p>
		</div>
	</header>

	<main class="mx-auto max-w-6xl px-6 py-12">
		<section class="text-center mb-16">
			<h2 class="text-3xl font-bold text-slate-900 mb-4">
				공공데이터와 AI로<br />산업재해를 미리 막습니다
			</h2>
			<p class="text-slate-600 max-w-2xl mx-auto">
				전문 안전관리자가 없는 중소사업장을 위한 맞춤형 산재 예방 플랫폼
			</p>
		</section>

		<div class="grid grid-cols-1 md:grid-cols-2 gap-6">
			{#each features as feature}
				<a
					href={feature.href}
					class="block p-6 bg-white rounded-xl border border-slate-200 hover:border-blue-300 hover:shadow-md transition-all"
				>
					<div class="text-3xl mb-3">{feature.icon}</div>
					<h3 class="text-lg font-semibold text-slate-900 mb-1">{feature.title}</h3>
					<p class="text-sm text-slate-500">{feature.description}</p>
				</a>
			{/each}
		</div>
	</main>
</div>
