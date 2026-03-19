import 'package:flutter/material.dart';

import '../services/api.dart';

class RiskScreen extends StatefulWidget {
  const RiskScreen({super.key});

  @override
  State<RiskScreen> createState() => _RiskScreenState();
}

class _RiskScreenState extends State<RiskScreen> {
  final _api = Api();
  String _industryCode = 'C';
  int _workerCount = 10;
  String _region = '서울';
  RiskResponse? _result;
  bool _loading = false;
  String? _error;

  Future<void> _analyze() async {
    setState(() { _loading = true; _error = null; });
    try {
      final result = await _api.analyzeRisk(
        industryCode: _industryCode,
        workerCount: _workerCount,
        region: _region,
      );
      setState(() => _result = result);
    } catch (e) {
      setState(() => _error = e.toString());
    } finally {
      setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('위험도 분석')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                children: [
                  DropdownButtonFormField<String>(
                    initialValue: _industryCode,
                    decoration: const InputDecoration(labelText: '업종'),
                    items: const [
                      DropdownMenuItem(value: 'C', child: Text('제조업')),
                      DropdownMenuItem(value: 'F', child: Text('건설업')),
                      DropdownMenuItem(value: 'G', child: Text('도소매업')),
                      DropdownMenuItem(value: 'H', child: Text('운수창고업')),
                      DropdownMenuItem(value: 'I', child: Text('숙박음식업')),
                    ],
                    onChanged: (v) => setState(() => _industryCode = v!),
                  ),
                  const SizedBox(height: 12),
                  TextFormField(
                    initialValue: '$_workerCount',
                    decoration: const InputDecoration(labelText: '근로자 수'),
                    keyboardType: TextInputType.number,
                    onChanged: (v) => _workerCount = int.tryParse(v) ?? _workerCount,
                  ),
                  const SizedBox(height: 12),
                  DropdownButtonFormField<String>(
                    initialValue: _region,
                    decoration: const InputDecoration(labelText: '지역'),
                    items: ['서울','경기','인천','부산','대구','광주','대전','울산','세종','강원','충북','충남','전북','전남','경북','경남','제주']
                        .map((r) => DropdownMenuItem(value: r, child: Text(r)))
                        .toList(),
                    onChanged: (v) => setState(() => _region = v!),
                  ),
                  const SizedBox(height: 16),
                  SizedBox(
                    width: double.infinity,
                    child: FilledButton(
                      onPressed: _loading ? null : _analyze,
                      child: _loading
                          ? const SizedBox(width: 20, height: 20, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                          : const Text('분석하기'),
                    ),
                  ),
                ],
              ),
            ),
          ),
          if (_error != null)
            Padding(
              padding: const EdgeInsets.only(top: 16),
              child: Text(_error!, style: const TextStyle(color: Colors.red)),
            ),
          if (_result != null) ...[
            const SizedBox(height: 16),
            Row(
              children: [
                _ScoreCard(label: '위험도', value: _result!.score.toStringAsFixed(1), color: _result!.score >= 70 ? Colors.red : _result!.score >= 40 ? Colors.orange : Colors.green),
                const SizedBox(width: 8),
                _ScoreCard(label: '순위', value: '상위 ${_result!.percentile}%', color: Colors.blueGrey),
                const SizedBox(width: 8),
                _ScoreCard(label: '업종 평균', value: '${_result!.industryAvg}%', color: Colors.blueGrey),
              ],
            ),
            const SizedBox(height: 16),
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('주요 사고유형 예측', style: Theme.of(context).textTheme.titleMedium),
                    const SizedBox(height: 12),
                    ..._result!.topAccidents.map((a) => _AccidentTile(accident: a)),
                  ],
                ),
              ),
            ),
          ],
        ],
      ),
    );
  }
}

class _ScoreCard extends StatelessWidget {
  const _ScoreCard({required this.label, required this.value, required this.color});
  final String label;
  final String value;
  final Color color;

  @override
  Widget build(BuildContext context) {
    return Expanded(
      child: Card(
        child: Padding(
          padding: const EdgeInsets.symmetric(vertical: 16),
          child: Column(
            children: [
              Text(label, style: Theme.of(context).textTheme.bodySmall?.copyWith(color: Colors.grey)),
              const SizedBox(height: 4),
              Text(value, style: Theme.of(context).textTheme.headlineSmall?.copyWith(fontWeight: FontWeight.bold, color: color)),
            ],
          ),
        ),
      ),
    );
  }
}

class _AccidentTile extends StatelessWidget {
  const _AccidentTile({required this.accident});
  final AccidentPrediction accident;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(accident.type, style: const TextStyle(fontWeight: FontWeight.w600)),
              Text('${(accident.probability * 100).toStringAsFixed(1)}%', style: TextStyle(color: Colors.grey[600], fontSize: 13)),
            ],
          ),
          const SizedBox(height: 4),
          ...accident.preventionMeasures.map((m) => Padding(
                padding: const EdgeInsets.only(left: 8, top: 2),
                child: Text('· $m', style: TextStyle(fontSize: 13, color: Colors.grey[700])),
              )),
          const Divider(),
        ],
      ),
    );
  }
}
