import 'package:flutter/material.dart';

class GuideScreen extends StatelessWidget {
  const GuideScreen({super.key});

  static const _steps = [
    _Step('사전 준비', '위험성평가 실시 계획 수립 및 팀 구성', [
      '위험성평가 실시 규정 마련',
      '평가 대상 작업 목록 작성',
      '평가 팀 구성 (사업주 + 근로자 대표 참여 필수)',
      '과거 재해사례 및 아차사고 자료 수집',
    ]),
    _Step('유해·위험요인 파악', '작업 공정별 유해·위험 요인 도출', [
      '작업 공정별 유해·위험요인 목록 작성',
      '사용 기계·기구·설비 목록 및 위험성 확인',
      '화학물질 사용 현황 파악 (MSDS 확인)',
      '근로자 의견 청취 (설문, 면담 등)',
    ]),
    _Step('위험성 추정·결정', '빈도와 강도를 기반으로 위험성 크기 판단', [
      '위험성 추정 (빈도 × 강도)',
      '허용 가능한 위험성 수준 설정',
      '허용 불가능한 위험성 목록 작성',
    ]),
    _Step('감소대책 수립·실행', '위험성 감소를 위한 대책 수립 및 이행', [
      '위험성 감소 대책 수립 (제거 > 대체 > 공학적 > 관리적 > 보호구)',
      '대책 실행 일정 및 담당자 지정',
      '대책 이행 후 잔류 위험성 재평가',
    ]),
    _Step('기록·공유', '평가 결과 문서화 및 근로자 공유', [
      '위험성평가 결과 기록 작성',
      '기록 보존 (5년간 의무 보존)',
      '근로자에게 결과 공유 (게시, 교육 등)',
      '정기 재평가 일정 수립 (연 1회 이상)',
    ]),
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('위험성평가 가이드')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Container(
            width: double.infinity,
            padding: const EdgeInsets.all(14),
            decoration: BoxDecoration(
              color: Colors.red[50],
              borderRadius: BorderRadius.circular(12),
              border: Border.all(color: Colors.red.shade200),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('2027년부터 위험성평가 미실시 시 과태료 최대 1,000만원',
                    style: TextStyle(fontWeight: FontWeight.w600, color: Colors.red[800], fontSize: 14)),
                const SizedBox(height: 4),
                Text('근로자 참여 미보장 최대 500만원 · 결과 미공유 최대 500만원',
                    style: TextStyle(color: Colors.red[600], fontSize: 12)),
              ],
            ),
          ),
          const SizedBox(height: 20),
          ...List.generate(_steps.length, (i) {
            final step = _steps[i];
            return Card(
              margin: const EdgeInsets.only(bottom: 10),
              child: Padding(
                padding: const EdgeInsets.all(14),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    CircleAvatar(
                      radius: 16,
                      backgroundColor: Theme.of(context).colorScheme.primary,
                      child: Text('${i + 1}', style: const TextStyle(color: Colors.white, fontWeight: FontWeight.bold, fontSize: 14)),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(step.title, style: const TextStyle(fontWeight: FontWeight.w600)),
                          const SizedBox(height: 2),
                          Text(step.description, style: TextStyle(fontSize: 13, color: Colors.grey[600])),
                          const SizedBox(height: 8),
                          ...step.details.map((d) => Padding(
                                padding: const EdgeInsets.only(bottom: 3),
                                child: Row(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Text('· ', style: TextStyle(color: Colors.grey[500])),
                                    Expanded(child: Text(d, style: TextStyle(fontSize: 13, color: Colors.grey[700]))),
                                  ],
                                ),
                              )),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
            );
          }),
        ],
      ),
    );
  }
}

class _Step {
  const _Step(this.title, this.description, this.details);
  final String title;
  final String description;
  final List<String> details;
}
