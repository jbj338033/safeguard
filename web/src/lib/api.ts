const BASE = '/api';

async function request<T>(path: string, init?: RequestInit): Promise<T> {
	const res = await fetch(`${BASE}${path}`, {
		headers: { 'Content-Type': 'application/json' },
		...init
	});
	if (!res.ok) {
		const body = await res.text();
		throw new Error(`${res.status}: ${body}`);
	}
	return res.json();
}

export interface RiskRequest {
	industry_code: string;
	worker_count: number;
	region: string;
}

export interface AccidentPrediction {
	type: string;
	probability: number;
	prevention_measures: string[];
}

export interface RiskResponse {
	score: number;
	percentile: number;
	industry_avg: number;
	top_accidents: AccidentPrediction[];
	seasonal_risk: Record<string, number>;
	trend: Record<string, unknown>[];
}

export interface FeedItem {
	id: string;
	date: string;
	title: string;
	summary: string;
	checkpoints: string[];
}

export interface ChatMessage {
	message: string;
	industry_code?: string;
	worker_count?: number;
	region?: string;
}

export interface ChatResponse {
	answer: string;
	sources: { law_name: string; article: string; url: string }[];
	disclaimer: string;
}

export const api = {
	analyzeRisk: (data: RiskRequest) =>
		request<RiskResponse>('/risk/analyze', { method: 'POST', body: JSON.stringify(data) }),

	getFeed: (industryCode: string, page = 1) =>
		request<{ items: FeedItem[]; total: number }>(`/feed?industry_code=${industryCode}&page=${page}`),

	chat: (data: ChatMessage) =>
		request<ChatResponse>('/chat', { method: 'POST', body: JSON.stringify(data) }),

	getChecklist: (industryCode: string, workerCount: number) =>
		request<Record<string, unknown>>(
			`/guide/checklist?industry_code=${industryCode}&worker_count=${workerCount}`
		)
};
