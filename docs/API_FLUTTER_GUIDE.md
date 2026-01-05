# AI Interviewer 前端接口文档

> 适用于 Flutter 前端项目对接

## 基本信息

| 项目 | 值 |
|-----|---|
| 应用名称 | AI Interviewer |
| 版本 | 0.1.0 |
| Base URL | `http://<host>:8000` |
| API 前缀 | `/interview` |
| 文档地址 | `/docs` (Swagger UI) |

---

## 快速开始

### 推荐对接方式

Flutter 前端推荐使用 **统一聊天接口** (`POST /interview/chat`)，该接口：

- 支持 SSE 流式响应，用户体验更好
- 自动管理面试流程，无需手动调用多个接口
- 支持话题守卫、自动评分、追问机制

### 典型面试流程

```
1. 上传简历 → POST /interview/upload-resume
2. 开始聊天 → POST /interview/chat (首次带 resume_content)
3. 持续对话 → POST /interview/chat (带 session_id)
4. 查看会话 → GET /interview/sessions
5. 恢复会话 → POST /interview/{session_id}/resume
```

---

## 通用接口

### 1. 健康检查

```
GET /health
```

**用途**: 检测服务是否正常运行

**响应**:
```json
{
  "status": "ok"
}
```

**Flutter 示例**:
```dart
Future<bool> checkHealth() async {
  final response = await http.get(Uri.parse('$baseUrl/health'));
  return response.statusCode == 200;
}
```

---

### 2. 上传简历

```
POST /interview/upload-resume
```

**Content-Type**: `multipart/form-data`

**请求参数**:
| 参数 | 类型 | 必填 | 说明 |
|-----|------|-----|------|
| file | File | 是 | 简历文件 (PDF/TXT) |

**响应**:
```json
{
  "success": true,
  "resume_content": "简历文本内容...",
  "filename": "resume.pdf"
}
```

**Flutter 示例**:
```dart
import 'package:http/http.dart' as http;
import 'package:http_parser/http_parser.dart';

Future<Map<String, dynamic>> uploadResume(File file) async {
  var request = http.MultipartRequest(
    'POST',
    Uri.parse('$baseUrl/interview/upload-resume'),
  );

  request.files.add(await http.MultipartFile.fromPath(
    'file',
    file.path,
    contentType: MediaType('application', 'pdf'),
  ));

  final response = await request.send();
  final body = await response.stream.bytesToString();
  return jsonDecode(body);
}
```

---

## 统一聊天接口 (核心接口)

### POST /interview/chat

**Content-Type**: `application/json`
**响应类型**: `text/event-stream` (SSE)

这是最推荐使用的接口，支持完整的面试流程。

**请求参数**:
| 参数 | 类型 | 必填 | 说明 |
|-----|------|-----|------|
| session_id | string | 否 | 会话ID，首次调用时留空，后续必填 |
| message | string | 是 | 用户消息内容 |
| resume_content | string | 条件 | 简历内容，首次调用时必填 |
| job_requirements | string | 否 | 职位要求 |
| candidate_name | string | 否 | 候选人姓名 |

**首次调用示例**:
```json
{
  "message": "你好，我准备好开始面试了",
  "resume_content": "张三，5年Java开发经验...",
  "job_requirements": "Java后端开发工程师",
  "candidate_name": "张三"
}
```

**后续调用示例**:
```json
{
  "session_id": "abc123-def456",
  "message": "我在上一个项目中负责..."
}
```

### SSE 事件类型

#### 1. `status` - 状态更新
```json
{
  "event": "status",
  "data": {
    "stage": "project_qna",
    "stage_display": "项目提问",
    "is_processing": true,
    "session_id": "abc123",
    "progress": 35,
    "remaining_questions": 3
  }
}
```

#### 2. `chunk` - 流式文本片段
```json
{
  "event": "chunk",
  "data": {
    "content": "好的，"
  }
}
```

#### 3. `score` - 评分结果
```json
{
  "event": "score",
  "data": {
    "score": 85,
    "feedback": "回答较为完整，展示了扎实的技术功底"
  }
}
```

#### 4. `result` - 完整结果
```json
{
  "event": "result",
  "data": {
    "next_question": "能详细说说你们的缓存策略吗？",
    "is_followup": true,
    "should_transition": false,
    "next_stage": null
  }
}
```

#### 5. `error` - 错误信息
```json
{
  "event": "error",
  "data": {
    "code": "SESSION_NOT_FOUND",
    "message": "会话不存在"
  }
}
```

#### 6. `done` - 流结束
```json
{
  "event": "done",
  "data": {
    "session_id": "abc123",
    "stage": "project_qna",
    "is_interview_complete": false,
    "is_off_topic": false
  }
}
```

### Flutter SSE 处理示例

```dart
import 'dart:convert';
import 'package:http/http.dart' as http;

class InterviewService {
  final String baseUrl;

  InterviewService(this.baseUrl);

  /// 发送聊天消息并处理SSE流
  Stream<ChatEvent> chat({
    String? sessionId,
    required String message,
    String? resumeContent,
    String? jobRequirements,
    String? candidateName,
  }) async* {
    final request = http.Request(
      'POST',
      Uri.parse('$baseUrl/interview/chat'),
    );

    request.headers['Content-Type'] = 'application/json';
    request.body = jsonEncode({
      if (sessionId != null) 'session_id': sessionId,
      'message': message,
      if (resumeContent != null) 'resume_content': resumeContent,
      if (jobRequirements != null) 'job_requirements': jobRequirements,
      if (candidateName != null) 'candidate_name': candidateName,
    });

    final response = await http.Client().send(request);

    await for (final chunk in response.stream.transform(utf8.decoder)) {
      // 解析SSE格式
      for (final line in chunk.split('\n')) {
        if (line.startsWith('event:')) {
          final eventType = line.substring(6).trim();
          // 等待下一行的data
          continue;
        }
        if (line.startsWith('data:')) {
          final data = line.substring(5).trim();
          if (data.isNotEmpty && data != '[DONE]') {
            yield ChatEvent.fromJson(jsonDecode(data));
          }
        }
      }
    }
  }
}

/// 聊天事件模型
class ChatEvent {
  final String event;
  final Map<String, dynamic> data;

  ChatEvent({required this.event, required this.data});

  factory ChatEvent.fromJson(Map<String, dynamic> json) {
    return ChatEvent(
      event: json['event'] ?? 'unknown',
      data: json['data'] ?? {},
    );
  }

  // 便捷属性
  String? get content => event == 'chunk' ? data['content'] : null;
  String? get sessionId => data['session_id'];
  String? get stage => data['stage'];
  int? get score => data['score'];
  String? get feedback => data['feedback'];
  String? get nextQuestion => data['next_question'];
  bool get isDone => event == 'done';
  bool get isError => event == 'error';
}
```

### 推荐的 Flutter 状态管理

```dart
import 'package:flutter_riverpod/flutter_riverpod.dart';

// 面试状态
class InterviewState {
  final String? sessionId;
  final String stage;
  final String stageDisplay;
  final int progress;
  final List<ChatMessage> messages;
  final bool isLoading;
  final String currentResponse;

  InterviewState({
    this.sessionId,
    this.stage = 'idle',
    this.stageDisplay = '准备中',
    this.progress = 0,
    this.messages = const [],
    this.isLoading = false,
    this.currentResponse = '',
  });

  InterviewState copyWith({...});
}

// 面试消息
class ChatMessage {
  final String role; // 'user' | 'assistant'
  final String content;
  final int? score;
  final String? feedback;
  final DateTime timestamp;

  ChatMessage({...});
}

// 使用 Riverpod 的 StateNotifier
class InterviewNotifier extends StateNotifier<InterviewState> {
  final InterviewService _service;

  InterviewNotifier(this._service) : super(InterviewState());

  Future<void> sendMessage(String message) async {
    // 添加用户消息
    state = state.copyWith(
      messages: [...state.messages, ChatMessage(role: 'user', content: message)],
      isLoading: true,
      currentResponse: '',
    );

    final stream = _service.chat(
      sessionId: state.sessionId,
      message: message,
    );

    await for (final event in stream) {
      switch (event.event) {
        case 'status':
          state = state.copyWith(
            sessionId: event.sessionId ?? state.sessionId,
            stage: event.stage ?? state.stage,
            stageDisplay: event.data['stage_display'] ?? state.stageDisplay,
            progress: event.data['progress'] ?? state.progress,
          );
          break;

        case 'chunk':
          state = state.copyWith(
            currentResponse: state.currentResponse + (event.content ?? ''),
          );
          break;

        case 'score':
          // 更新最后一条助手消息的评分
          break;

        case 'done':
          // 完成流，添加助手消息
          state = state.copyWith(
            messages: [
              ...state.messages,
              ChatMessage(role: 'assistant', content: state.currentResponse),
            ],
            isLoading: false,
            currentResponse: '',
          );
          break;
      }
    }
  }
}
```

---

## 会话管理接口

### 获取会话列表

```
GET /interview/sessions?limit=20&offset=0
```

**查询参数**:
| 参数 | 类型 | 默认值 | 说明 |
|-----|------|-------|------|
| limit | int | 20 | 每页数量 |
| offset | int | 0 | 偏移量 |

**响应**:
```json
{
  "sessions": [
    {
      "session_id": "abc123",
      "candidate_name": "张三",
      "stage": "project_qna",
      "stage_display": "项目提问",
      "progress": 35,
      "last_question": "请介绍一下你最近的项目...",
      "created_at": "2024-01-15T10:30:00",
      "updated_at": "2024-01-15T11:00:00"
    }
  ],
  "total": 5
}
```

**Flutter 示例**:
```dart
Future<SessionListResponse> getSessions({int limit = 20, int offset = 0}) async {
  final response = await http.get(
    Uri.parse('$baseUrl/interview/sessions?limit=$limit&offset=$offset'),
  );
  return SessionListResponse.fromJson(jsonDecode(response.body));
}
```

---

### 恢复面试会话

```
POST /interview/{session_id}/resume
```

**响应类型**: `text/event-stream` (SSE)

**SSE 事件类型**:

#### `history_summary` - 历史摘要
```json
{
  "event": "history_summary",
  "data": {
    "project_questions_done": 2,
    "project_questions_total": 5,
    "technical_questions_done": 0,
    "average_score": 82.5
  }
}
```

#### `current_question` - 当前问题
```json
{
  "event": "current_question",
  "data": {
    "question": "请继续回答：你们的缓存策略是怎样的？",
    "stage": "project_qna"
  }
}
```

#### `resumed` - 恢复完成
```json
{
  "event": "resumed",
  "data": {
    "session_id": "abc123",
    "message": "会话已恢复，请继续回答上述问题"
  }
}
```

---

### 获取会话详情

```
GET /interview/{session_id}/info
```

**响应**:
```json
{
  "session_id": "abc123",
  "candidate_name": "张三",
  "stage": "project_qna",
  "project_questions_count": 2,
  "target_project_questions": 5,
  "technical_questions_count": 0,
  "final_score": null,
  "created_at": "2024-01-15T10:30:00",
  "updated_at": "2024-01-15T11:00:00",
  "last_question": "请介绍一下你的缓存策略",
  "project_questions_pool": ["问题1", "问题2", "问题3"]
}
```

---

## 面试阶段说明

| Stage 值 | 显示名称 | 进度 | 说明 |
|---------|--------|------|------|
| `resume_submitted` | 简历已提交 | 5% | 简历上传完成 |
| `opening` | 开场阶段 | 10% | 面试官开场白 |
| `self_introduction` | 自我介绍 | 20% | 候选人自我介绍 |
| `project_qna` | 项目提问 | 20-50% | 项目经历深挖 |
| `technical_qna` | 技术面试 | 50-90% | 技术问题考察 |
| `concluded` | 已完成 | 100% | 面试结束 |

---

## 问题库管理

### 导入面试题

```
POST /interview/questions/import
```

**Content-Type**: `multipart/form-data`

**响应**:
```json
{
  "success": true,
  "count": 50,
  "message": "成功导入 50 道面试题"
}
```

---

### 搜索面试题

```
POST /interview/questions/search
```

**请求**:
```json
{
  "query": "Java多线程",
  "question_types": ["Java基础", "多线程"],
  "k": 10
}
```

**响应**:
```json
{
  "count": 10,
  "questions": [
    {
      "content": "请解释Java中synchronized和ReentrantLock的区别",
      "metadata": {
        "type": "多线程",
        "difficulty": "中等"
      }
    }
  ]
}
```

---

## 错误处理

### HTTP 状态码

| 状态码 | 说明 |
|-------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 404 | 会话不存在 |
| 422 | 数据验证失败 |
| 500 | 服务器内部错误 |

### 错误响应格式

```json
{
  "detail": "错误描述信息"
}
```

### Flutter 错误处理示例

```dart
class ApiException implements Exception {
  final int statusCode;
  final String message;

  ApiException(this.statusCode, this.message);
}

Future<T> handleResponse<T>(http.Response response, T Function(Map<String, dynamic>) parser) {
  if (response.statusCode >= 200 && response.statusCode < 300) {
    return parser(jsonDecode(response.body));
  }

  final error = jsonDecode(response.body);
  throw ApiException(
    response.statusCode,
    error['detail'] ?? '未知错误',
  );
}
```

---

## 完整 Flutter 服务类示例

```dart
import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:http/http.dart' as http;
import 'package:http_parser/http_parser.dart';

class AIInterviewerService {
  final String baseUrl;
  final http.Client _client;

  AIInterviewerService({
    required this.baseUrl,
    http.Client? client,
  }) : _client = client ?? http.Client();

  /// 健康检查
  Future<bool> healthCheck() async {
    try {
      final response = await _client.get(Uri.parse('$baseUrl/health'));
      return response.statusCode == 200;
    } catch (e) {
      return false;
    }
  }

  /// 上传简历
  Future<ResumeUploadResponse> uploadResume(File file) async {
    var request = http.MultipartRequest(
      'POST',
      Uri.parse('$baseUrl/interview/upload-resume'),
    );

    final ext = file.path.split('.').last.toLowerCase();
    final mimeType = ext == 'pdf' ? 'application/pdf' : 'text/plain';

    request.files.add(await http.MultipartFile.fromPath(
      'file',
      file.path,
      contentType: MediaType.parse(mimeType),
    ));

    final streamedResponse = await request.send();
    final response = await http.Response.fromStream(streamedResponse);

    if (response.statusCode != 200) {
      throw ApiException(response.statusCode, '简历上传失败');
    }

    return ResumeUploadResponse.fromJson(jsonDecode(response.body));
  }

  /// 统一聊天接口 (SSE)
  Stream<ChatEvent> chat({
    String? sessionId,
    required String message,
    String? resumeContent,
    String? jobRequirements,
    String? candidateName,
  }) async* {
    final request = http.Request(
      'POST',
      Uri.parse('$baseUrl/interview/chat'),
    );

    request.headers['Content-Type'] = 'application/json';
    request.headers['Accept'] = 'text/event-stream';

    request.body = jsonEncode({
      if (sessionId != null) 'session_id': sessionId,
      'message': message,
      if (resumeContent != null) 'resume_content': resumeContent,
      if (jobRequirements != null) 'job_requirements': jobRequirements,
      if (candidateName != null) 'candidate_name': candidateName,
    });

    final response = await _client.send(request);

    if (response.statusCode != 200) {
      throw ApiException(response.statusCode, '请求失败');
    }

    String buffer = '';
    String? currentEvent;

    await for (final chunk in response.stream.transform(utf8.decoder)) {
      buffer += chunk;

      while (buffer.contains('\n\n')) {
        final index = buffer.indexOf('\n\n');
        final block = buffer.substring(0, index);
        buffer = buffer.substring(index + 2);

        for (final line in block.split('\n')) {
          if (line.startsWith('event:')) {
            currentEvent = line.substring(6).trim();
          } else if (line.startsWith('data:')) {
            final data = line.substring(5).trim();
            if (data.isNotEmpty && data != '[DONE]') {
              try {
                yield ChatEvent(
                  event: currentEvent ?? 'unknown',
                  data: jsonDecode(data),
                );
              } catch (e) {
                // JSON解析失败，跳过
              }
            }
          }
        }
      }
    }
  }

  /// 获取会话列表
  Future<SessionListResponse> getSessions({
    int limit = 20,
    int offset = 0,
  }) async {
    final response = await _client.get(
      Uri.parse('$baseUrl/interview/sessions?limit=$limit&offset=$offset'),
    );

    if (response.statusCode != 200) {
      throw ApiException(response.statusCode, '获取会话列表失败');
    }

    return SessionListResponse.fromJson(jsonDecode(response.body));
  }

  /// 恢复会话 (SSE)
  Stream<ChatEvent> resumeSession(String sessionId) async* {
    final request = http.Request(
      'POST',
      Uri.parse('$baseUrl/interview/$sessionId/resume'),
    );

    request.headers['Accept'] = 'text/event-stream';

    final response = await _client.send(request);

    if (response.statusCode != 200) {
      throw ApiException(response.statusCode, '恢复会话失败');
    }

    // SSE解析逻辑同上
    yield* _parseSSEStream(response.stream);
  }

  /// 获取会话详情
  Future<SessionInfo> getSessionInfo(String sessionId) async {
    final response = await _client.get(
      Uri.parse('$baseUrl/interview/$sessionId/info'),
    );

    if (response.statusCode != 200) {
      throw ApiException(response.statusCode, '获取会话信息失败');
    }

    return SessionInfo.fromJson(jsonDecode(response.body));
  }

  /// 解析SSE流
  Stream<ChatEvent> _parseSSEStream(Stream<List<int>> stream) async* {
    String buffer = '';
    String? currentEvent;

    await for (final chunk in stream.transform(utf8.decoder)) {
      buffer += chunk;

      while (buffer.contains('\n\n')) {
        final index = buffer.indexOf('\n\n');
        final block = buffer.substring(0, index);
        buffer = buffer.substring(index + 2);

        for (final line in block.split('\n')) {
          if (line.startsWith('event:')) {
            currentEvent = line.substring(6).trim();
          } else if (line.startsWith('data:')) {
            final data = line.substring(5).trim();
            if (data.isNotEmpty && data != '[DONE]') {
              try {
                yield ChatEvent(
                  event: currentEvent ?? 'unknown',
                  data: jsonDecode(data),
                );
              } catch (e) {
                // 跳过
              }
            }
          }
        }
      }
    }
  }

  void dispose() {
    _client.close();
  }
}

// ============ 数据模型 ============

class ApiException implements Exception {
  final int statusCode;
  final String message;

  ApiException(this.statusCode, this.message);

  @override
  String toString() => 'ApiException($statusCode): $message';
}

class ResumeUploadResponse {
  final bool success;
  final String resumeContent;
  final String filename;

  ResumeUploadResponse({
    required this.success,
    required this.resumeContent,
    required this.filename,
  });

  factory ResumeUploadResponse.fromJson(Map<String, dynamic> json) {
    return ResumeUploadResponse(
      success: json['success'] ?? false,
      resumeContent: json['resume_content'] ?? '',
      filename: json['filename'] ?? '',
    );
  }
}

class ChatEvent {
  final String event;
  final Map<String, dynamic> data;

  ChatEvent({required this.event, required this.data});

  // 便捷访问器
  String? get sessionId => data['session_id'];
  String? get stage => data['stage'];
  String? get stageDisplay => data['stage_display'];
  int? get progress => data['progress'];
  String? get content => data['content'];
  int? get score => data['score'];
  String? get feedback => data['feedback'];
  String? get nextQuestion => data['next_question'];
  bool get isFollowup => data['is_followup'] ?? false;
  bool get isDone => event == 'done';
  bool get isError => event == 'error';
  String? get errorMessage => isError ? data['message'] : null;
}

class SessionListResponse {
  final List<SessionItem> sessions;
  final int total;

  SessionListResponse({required this.sessions, required this.total});

  factory SessionListResponse.fromJson(Map<String, dynamic> json) {
    return SessionListResponse(
      sessions: (json['sessions'] as List)
          .map((e) => SessionItem.fromJson(e))
          .toList(),
      total: json['total'] ?? 0,
    );
  }
}

class SessionItem {
  final String sessionId;
  final String? candidateName;
  final String stage;
  final String stageDisplay;
  final int progress;
  final String? lastQuestion;
  final DateTime createdAt;
  final DateTime updatedAt;

  SessionItem({
    required this.sessionId,
    this.candidateName,
    required this.stage,
    required this.stageDisplay,
    required this.progress,
    this.lastQuestion,
    required this.createdAt,
    required this.updatedAt,
  });

  factory SessionItem.fromJson(Map<String, dynamic> json) {
    return SessionItem(
      sessionId: json['session_id'],
      candidateName: json['candidate_name'],
      stage: json['stage'],
      stageDisplay: json['stage_display'] ?? '',
      progress: json['progress'] ?? 0,
      lastQuestion: json['last_question'],
      createdAt: DateTime.parse(json['created_at']),
      updatedAt: DateTime.parse(json['updated_at']),
    );
  }
}

class SessionInfo {
  final String sessionId;
  final String? candidateName;
  final String stage;
  final int projectQuestionsCount;
  final int targetProjectQuestions;
  final int technicalQuestionsCount;
  final int? finalScore;
  final DateTime createdAt;
  final DateTime updatedAt;
  final String? lastQuestion;

  SessionInfo({
    required this.sessionId,
    this.candidateName,
    required this.stage,
    required this.projectQuestionsCount,
    required this.targetProjectQuestions,
    required this.technicalQuestionsCount,
    this.finalScore,
    required this.createdAt,
    required this.updatedAt,
    this.lastQuestion,
  });

  factory SessionInfo.fromJson(Map<String, dynamic> json) {
    return SessionInfo(
      sessionId: json['session_id'],
      candidateName: json['candidate_name'],
      stage: json['stage'],
      projectQuestionsCount: json['project_questions_count'] ?? 0,
      targetProjectQuestions: json['target_project_questions'] ?? 5,
      technicalQuestionsCount: json['technical_questions_count'] ?? 0,
      finalScore: json['final_score'],
      createdAt: DateTime.parse(json['created_at']),
      updatedAt: DateTime.parse(json['updated_at']),
      lastQuestion: json['last_question'],
    );
  }
}
```

---

## 注意事项

1. **SSE 连接管理**: Flutter 中 SSE 连接需要手动管理，建议在页面销毁时取消订阅
2. **超时处理**: 建议设置合理的超时时间（如 60 秒），AI 响应可能较慢
3. **断线重连**: 建议实现 SSE 断线重连机制
4. **本地存储**: 建议将 `session_id` 持久化存储，便于恢复会话
5. **流式 UI**: 利用 `chunk` 事件实现打字机效果，提升用户体验

---

## 联系方式

如有问题，请查看 Swagger 文档: `http://<host>:8000/docs`
