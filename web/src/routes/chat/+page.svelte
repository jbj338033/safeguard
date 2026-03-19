<script lang="ts">
	import { api, type ChatResponse } from '$lib/api';

	interface Message {
		role: 'user' | 'assistant';
		content: string;
		sources?: ChatResponse['sources'];
	}

	let messages: Message[] = $state([]);
	let input = $state('');
	let loading = $state(false);

	async function send() {
		if (!input.trim() || loading) return;
		const userMessage = input.trim();
		input = '';
		messages = [...messages, { role: 'user', content: userMessage }];
		loading = true;

		try {
			const res = await api.chat({ message: userMessage });
			messages = [
				...messages,
				{ role: 'assistant', content: res.answer, sources: res.sources }
			];
		} catch {
			messages = [...messages, { role: 'assistant', content: '오류가 발생했습니다. 다시 시도해주세요.' }];
		} finally {
			loading = false;
		}
	}
</script>

<svelte:head>
	<title>AI 법규 안내 - SafeGuard</title>
</svelte:head>

<div class="min-h-screen bg-slate-50 flex flex-col">
	<header class="bg-white border-b border-slate-200">
		<div class="mx-auto max-w-3xl px-6 py-4">
			<a href="/" class="text-sm text-slate-500 hover:text-slate-700">&larr; 홈</a>
			<h1 class="text-xl font-bold text-slate-900 mt-1">AI 법규 안내</h1>
			<p class="text-xs text-slate-400 mt-1">산업안전보건법·중대재해처벌법 관련 법령 정보를 안내합니다</p>
		</div>
	</header>

	<main class="flex-1 mx-auto max-w-3xl w-full px-6 py-6 flex flex-col">
		<div class="flex-1 space-y-4 overflow-y-auto mb-4">
			{#if messages.length === 0}
				<div class="text-center text-slate-400 py-20">
					<p class="text-lg mb-2">산업안전 관련 법령을 물어보세요</p>
					<p class="text-sm">예: "30인 제조업인데 안전관리자 선임해야 하나요?"</p>
				</div>
			{/if}

			{#each messages as msg}
				<div class="flex" class:justify-end={msg.role === 'user'}>
					<div
						class="max-w-[80%] rounded-xl px-4 py-3 text-sm"
						class:bg-blue-600={msg.role === 'user'}
						class:text-white={msg.role === 'user'}
						class:bg-white={msg.role === 'assistant'}
						class:text-slate-900={msg.role === 'assistant'}
						class:border={msg.role === 'assistant'}
						class:border-slate-200={msg.role === 'assistant'}
					>
						<p class="whitespace-pre-wrap">{msg.content}</p>
						{#if msg.sources?.length}
							<div class="mt-3 pt-3 border-t border-slate-100">
								<p class="text-xs text-slate-400 mb-1">참고 법령</p>
								{#each msg.sources as source}
									<p class="text-xs text-blue-500">{source.law_name} {source.article}</p>
								{/each}
							</div>
						{/if}
					</div>
				</div>
			{/each}

			{#if loading}
				<div class="flex">
					<div class="bg-white border border-slate-200 rounded-xl px-4 py-3 text-sm text-slate-400">
						답변 생성 중...
					</div>
				</div>
			{/if}
		</div>

		<form onsubmit={send} class="flex gap-2">
			<input
				bind:value={input}
				placeholder="질문을 입력하세요..."
				class="flex-1 rounded-xl border border-slate-300 px-4 py-3 text-sm focus:outline-none focus:border-blue-400"
			/>
			<button
				type="submit"
				disabled={loading || !input.trim()}
				class="px-6 py-3 bg-blue-600 text-white rounded-xl text-sm font-medium hover:bg-blue-700 disabled:opacity-50"
			>
				전송
			</button>
		</form>

		<p class="text-xs text-slate-400 text-center mt-3">
			본 서비스는 법률 자문이 아닌 법령 정보 안내이며, 구체적 사안은 전문가와 상담하세요.
		</p>
	</main>
</div>
