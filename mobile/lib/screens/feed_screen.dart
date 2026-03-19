import 'package:flutter/material.dart';

import '../services/api.dart';

class FeedScreen extends StatefulWidget {
  const FeedScreen({super.key});

  @override
  State<FeedScreen> createState() => _FeedScreenState();
}

class _FeedScreenState extends State<FeedScreen> {
  final _api = Api();
  String _industryCode = 'C';
  List<FeedItem> _items = [];
  bool _loading = false;

  Future<void> _load() async {
    setState(() => _loading = true);
    try {
      final resp = await _api.getFeed(_industryCode);
      setState(() => _items = resp.items);
    } catch (_) {
      setState(() => _items = []);
    } finally {
      setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('사고 피드')),
      body: Column(
        children: [
          Padding(
            padding: const EdgeInsets.all(12),
            child: Row(
              children: [
                Expanded(
                  child: DropdownButtonFormField<String>(
                    initialValue: _industryCode,
                    decoration: const InputDecoration(border: OutlineInputBorder(), contentPadding: EdgeInsets.symmetric(horizontal: 12)),
                    items: const [
                      DropdownMenuItem(value: 'C', child: Text('제조업')),
                      DropdownMenuItem(value: 'F', child: Text('건설업')),
                      DropdownMenuItem(value: 'G', child: Text('도소매업')),
                      DropdownMenuItem(value: 'H', child: Text('운수창고업')),
                    ],
                    onChanged: (v) => setState(() => _industryCode = v!),
                  ),
                ),
                const SizedBox(width: 8),
                FilledButton(onPressed: _loading ? null : _load, child: const Text('조회')),
              ],
            ),
          ),
          Expanded(
            child: _items.isEmpty
                ? Center(child: Text('업종을 선택하고 조회하세요', style: TextStyle(color: Colors.grey[400])))
                : ListView.builder(
                    padding: const EdgeInsets.symmetric(horizontal: 12),
                    itemCount: _items.length,
                    itemBuilder: (_, i) => _FeedCard(item: _items[i]),
                  ),
          ),
        ],
      ),
    );
  }
}

class _FeedCard extends StatelessWidget {
  const _FeedCard({required this.item});
  final FeedItem item;

  @override
  Widget build(BuildContext context) {
    return Card(
      margin: const EdgeInsets.only(bottom: 8),
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(item.title, style: const TextStyle(fontWeight: FontWeight.w600)),
            if (item.summary.isNotEmpty) ...[
              const SizedBox(height: 6),
              Text(item.summary, style: TextStyle(fontSize: 13, color: Colors.grey[700])),
            ],
            if (item.checkpoints.isNotEmpty) ...[
              const SizedBox(height: 8),
              Container(
                width: double.infinity,
                padding: const EdgeInsets.all(10),
                decoration: BoxDecoration(
                  color: Colors.amber[50],
                  borderRadius: BorderRadius.circular(8),
                  border: Border.all(color: Colors.amber.shade200),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('확인 체크포인트', style: TextStyle(fontSize: 11, fontWeight: FontWeight.w600, color: Colors.amber[900])),
                    ...item.checkpoints.map((c) => Padding(
                          padding: const EdgeInsets.only(top: 3),
                          child: Text('· $c', style: TextStyle(fontSize: 12, color: Colors.amber[800])),
                        )),
                  ],
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }
}
