import 'package:dio/dio.dart';

class Api {
  Api({String? baseUrl})
      : _dio = Dio(BaseOptions(
          baseUrl: baseUrl ?? 'http://localhost:8000/api',
          connectTimeout: const Duration(seconds: 10),
          receiveTimeout: const Duration(seconds: 30),
          headers: {'Content-Type': 'application/json'},
        ));

  final Dio _dio;

  Future<RiskResponse> analyzeRisk({
    required String industryCode,
    required int workerCount,
    required String region,
  }) async {
    final resp = await _dio.post('/risk/analyze', data: {
      'industry_code': industryCode,
      'worker_count': workerCount,
      'region': region,
    });
    return RiskResponse.fromJson(resp.data);
  }

  Future<FeedResponse> getFeed(String industryCode, {int page = 1}) async {
    final resp = await _dio.get('/feed', queryParameters: {
      'industry_code': industryCode,
      'page': page,
    });
    return FeedResponse.fromJson(resp.data);
  }

  Future<ChatResponse> chat(String message, {
    String? industryCode,
    int? workerCount,
    String? region,
  }) async {
    final resp = await _dio.post('/chat', data: {
      'message': message,
      if (industryCode != null) 'industry_code': industryCode,
      if (workerCount != null) 'worker_count': workerCount,
      if (region != null) 'region': region,
    });
    return ChatResponse.fromJson(resp.data);
  }

  Future<ChecklistResponse> getChecklist(String industryCode, int workerCount) async {
    final resp = await _dio.get('/guide/checklist', queryParameters: {
      'industry_code': industryCode,
      'worker_count': workerCount,
    });
    return ChecklistResponse.fromJson(resp.data);
  }
}

class RiskResponse {
  RiskResponse({
    required this.score,
    required this.percentile,
    required this.industryAvg,
    required this.topAccidents,
    required this.trend,
  });

  factory RiskResponse.fromJson(Map<String, dynamic> json) => RiskResponse(
        score: (json['score'] as num).toDouble(),
        percentile: json['percentile'] as int,
        industryAvg: (json['industry_avg'] as num).toDouble(),
        topAccidents: (json['top_accidents'] as List)
            .map((e) => AccidentPrediction.fromJson(e))
            .toList(),
        trend: (json['trend'] as List).cast<Map<String, dynamic>>(),
      );

  final double score;
  final int percentile;
  final double industryAvg;
  final List<AccidentPrediction> topAccidents;
  final List<Map<String, dynamic>> trend;
}

class AccidentPrediction {
  AccidentPrediction({
    required this.type,
    required this.probability,
    required this.preventionMeasures,
  });

  factory AccidentPrediction.fromJson(Map<String, dynamic> json) =>
      AccidentPrediction(
        type: json['type'] as String,
        probability: (json['probability'] as num).toDouble(),
        preventionMeasures: (json['prevention_measures'] as List).cast<String>(),
      );

  final String type;
  final double probability;
  final List<String> preventionMeasures;
}

class FeedResponse {
  FeedResponse({required this.items, required this.total});

  factory FeedResponse.fromJson(Map<String, dynamic> json) => FeedResponse(
        items: (json['items'] as List).map((e) => FeedItem.fromJson(e)).toList(),
        total: json['total'] as int,
      );

  final List<FeedItem> items;
  final int total;
}

class FeedItem {
  FeedItem({
    required this.id,
    required this.date,
    required this.title,
    required this.summary,
    required this.checkpoints,
  });

  factory FeedItem.fromJson(Map<String, dynamic> json) => FeedItem(
        id: json['id'] as String,
        date: json['date'] as String,
        title: json['title'] as String,
        summary: json['summary'] as String,
        checkpoints: (json['checkpoints'] as List).cast<String>(),
      );

  final String id;
  final String date;
  final String title;
  final String summary;
  final List<String> checkpoints;
}

class ChatResponse {
  ChatResponse({
    required this.answer,
    required this.sources,
    required this.disclaimer,
  });

  factory ChatResponse.fromJson(Map<String, dynamic> json) => ChatResponse(
        answer: json['answer'] as String,
        sources: (json['sources'] as List)
            .map((e) => Source.fromJson(e))
            .toList(),
        disclaimer: json['disclaimer'] as String,
      );

  final String answer;
  final List<Source> sources;
  final String disclaimer;
}

class Source {
  Source({required this.lawName, required this.article, required this.url});

  factory Source.fromJson(Map<String, dynamic> json) => Source(
        lawName: json['law_name'] as String,
        article: json['article'] as String,
        url: json['url'] as String,
      );

  final String lawName;
  final String article;
  final String url;
}

class ChecklistResponse {
  ChecklistResponse({
    required this.steps,
    required this.complianceScore,
    required this.deadlines,
    required this.applicableLaws,
  });

  factory ChecklistResponse.fromJson(Map<String, dynamic> json) =>
      ChecklistResponse(
        steps: (json['steps'] as List)
            .map((e) => ChecklistStep.fromJson(e))
            .toList(),
        complianceScore: json['compliance_score'] as int,
        deadlines: (json['deadlines'] as List).cast<Map<String, dynamic>>(),
        applicableLaws: (json['applicable_laws'] as List).cast<String>(),
      );

  final List<ChecklistStep> steps;
  final int complianceScore;
  final List<Map<String, dynamic>> deadlines;
  final List<String> applicableLaws;
}

class ChecklistStep {
  ChecklistStep({
    required this.step,
    required this.title,
    required this.description,
    required this.required_,
    required this.details,
  });

  factory ChecklistStep.fromJson(Map<String, dynamic> json) => ChecklistStep(
        step: json['step'] as int,
        title: json['title'] as String,
        description: json['description'] as String,
        required_: json['required'] as bool,
        details: (json['details'] as List).cast<String>(),
      );

  final int step;
  final String title;
  final String description;
  final bool required_;
  final List<String> details;
}
