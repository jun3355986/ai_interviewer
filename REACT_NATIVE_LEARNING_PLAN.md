# React Native iOS 客户端开发学习计划

## 📋 当前情况

### 个人背景
- **开发经验**：10 年 Java 开发经验
- **前端经验**：懂一些 Web 前端技术
- **iOS 开发经验**：零基础，没有做过 iOS 开发
- **学习目标**：开发 iOS 客户端，对接现有的 AI 面试官后端

### 项目背景
- **后端项目**：AI 面试官（基于 FastAPI + LangChain + DeepSeek）
- **后端 API 地址**：`http://localhost:8000`（开发环境）
- **后端主要接口**：
  - `POST /interview/upload-resume` - 上传简历文件
  - `POST /interview/start` - 开始面试
  - `POST /interview/{session_id}/opening-response` - 进入自我介绍环节
  - `POST /interview/{session_id}/self-introduction` - 提交自我介绍
  - `POST /interview/{session_id}/project-answer` - 回答项目问题
  - `POST /interview/{session_id}/technical-answer` - 回答技术问题
  - `POST /interview/{session_id}/conclude` - 面试总结
  - `GET /interview/{session_id}/info` - 获取会话信息

### 需要实现的功能
1. **用户注册登录** - 用户认证功能
2. **文字对话聊天** - 面试对话界面，支持问答交互
3. **上传 PDF 文件** - 简历上传功能
4. **面试历史记录** - 保存和查看历史面试记录

### 学习方式
- **边学边做**：通过实际开发项目来学习 React Native
- **快速入门**：希望尽快上手，能够开发出可用的应用

---

## 🎯 学习目标

### 短期目标（1个月内）
- [ ] 掌握 React Native 基础开发
- [ ] 完成 iOS 客户端核心功能开发
- [ ] 应用能在 iOS 真机上运行

### 长期目标（3个月内）
- [ ] 优化应用性能和用户体验
- [ ] 完善所有功能细节
- [ ] 准备发布到 App Store（可选）

---

## 📚 React Native iOS 客户端学习实践计划

### 阶段一：环境搭建与基础（第1-2天）

#### 学习任务
- [ ] 安装 React Native 开发环境
  - 安装 Node.js（推荐使用 nvm 管理版本）
  - 安装 React Native CLI：`npm install -g react-native-cli`
  - 安装 Xcode（如果还没有）
  - 安装 CocoaPods：`sudo gem install cocoapods`
  - 运行 `react-native doctor` 检查环境
- [ ] 创建第一个 React Native 项目并运行在 iOS 模拟器
  - 使用 `npx react-native init ProjectName` 创建项目
  - 理解项目结构（iOS、Android、src 目录）
  - 运行到 iOS 模拟器：`npx react-native run-ios`
- [ ] 学习 JavaScript/TypeScript 基础（如果还不熟悉）
  - ES6+ 语法（箭头函数、解构、模板字符串）
  - 异步编程（Promise、async/await）
  - 模块导入导出（import/export）
- [ ] 理解 React 基础概念（组件、Props、State）
  - 函数组件和类组件
  - Props 传递
  - State 管理（useState Hook）
  - 生命周期（useEffect Hook）

#### 实践任务
- [ ] 创建一个简单的 "Hello World" 应用
- [ ] 修改应用，显示你的名字和欢迎信息
- [ ] 添加一个按钮，点击后显示不同内容
- [ ] 使用 useState 管理按钮点击状态

**检查点**：应用能在 iOS 模拟器上运行，并能响应按钮点击

---

### 阶段二：UI 基础与布局（第3-4天）

#### 学习任务
- [ ] 学习 React Native 核心组件
  - `View`：容器组件（类似 div）
  - `Text`：文本组件
  - `TextInput`：输入框组件
  - `Button`、`TouchableOpacity`：按钮组件
  - `ScrollView`、`FlatList`：滚动列表组件
- [ ] 学习样式设置（StyleSheet）
  - 创建样式对象
  - 样式继承和组合
  - Flexbox 布局（React Native 默认使用 Flexbox）
  - 常用样式属性（颜色、字体、间距、边框）
- [ ] 学习页面导航（React Navigation）
  - 安装 `@react-navigation/native` 和 `@react-navigation/stack`
  - 配置导航器
  - 页面跳转（navigation.navigate）
  - 路由传参

#### 实践任务
- [ ] 创建登录页面 UI（输入框、按钮，暂不实现功能）
  - 用户名输入框（TextInput）
  - 密码输入框（TextInput，secureTextEntry）
  - 登录按钮（TouchableOpacity）
  - 注册链接（Text）
- [ ] 创建主页面 UI（底部导航栏或侧边栏）
  - 使用 `@react-navigation/bottom-tabs` 创建底部导航
  - 或使用 `@react-navigation/drawer` 创建侧边栏
  - 创建多个标签页（首页、历史、设置）
- [ ] 实现页面间的跳转（登录页 → 主页）
  - 配置 Stack Navigator
  - 实现登录后跳转

**检查点**：能创建多个页面，并能实现页面跳转

---

### 阶段三：网络请求与状态管理（第5-7天）

#### 学习任务
- [ ] 学习网络请求（`fetch` 或 `axios`）
  - 使用 fetch API（React Native 内置）
  - 或安装 axios：`npm install axios`
  - GET/POST 请求
  - 请求头和参数设置
  - 错误处理
- [ ] 学习 JSON 数据处理
  - JSON.parse 和 JSON.stringify
  - 创建数据模型接口（TypeScript）
  - 类型定义
- [ ] 学习状态管理（Context API 或 Redux）
  - Context API 基础概念
  - 创建 Context 和 Provider
  - 使用 useContext Hook
  - 或学习 Redux Toolkit（更复杂但更强大）
- [ ] 学习异步编程和加载状态
  - async/await 处理异步请求
  - 错误处理（try-catch）
  - Loading 状态管理
  - 错误状态管理

#### 实践任务
- [ ] 创建 API 服务类，封装 HTTP 请求
  - 创建 `api/service.ts` 或 `api/service.js`
  - 封装基础请求方法（get、post）
  - 设置 base URL 和超时
  - 统一错误处理
- [ ] 实现测试接口调用（如 `/health` 或自定义测试接口）
  - 调用后端健康检查接口
  - 显示返回结果
- [ ] 创建全局状态管理（用户信息、API 配置）
  - 创建 UserContext
  - 创建 ApiConfigContext
  - 使用 Provider 包裹应用
- [ ] 实现错误处理和加载状态显示
  - Loading 组件
  - Error 提示组件
  - 在请求时显示加载状态

**检查点**：能成功调用后端 API，并能显示返回的数据

---

### 阶段四：功能一 - 用户注册登录（第8-10天）

#### 学习任务
- [ ] 学习本地存储（`@react-native-async-storage/async-storage`）
  - 安装 AsyncStorage 包
  - 保存和读取数据（setItem、getItem）
  - 删除数据（removeItem）
  - 清空数据（clear）
- [ ] 学习表单验证
  - 输入验证逻辑
  - 错误提示显示
  - 表单提交处理
- [ ] 学习 Token 管理
  - 保存 Token 到 AsyncStorage
  - 读取 Token
  - Token 过期处理
  - 自动登录逻辑

#### 实践任务
- [ ] 实现注册页面（用户名、密码输入）
  - 注册表单 UI
  - 表单验证（用户名、密码格式）
  - 注册逻辑（如果后端有接口）
  - 注册成功提示
- [ ] 实现登录页面（用户名、密码输入）
  - 登录表单 UI
  - 表单验证
  - 登录逻辑（调用后端 API）
  - 登录成功保存 Token
- [ ] 实现本地 Token 存储（登录后保存）
  - 登录成功后保存 Token 到 AsyncStorage
  - 保存用户信息
- [ ] 实现自动登录（启动时检查 Token）
  - 应用启动时检查 Token（在 App.tsx 或入口文件）
  - 如果有 Token，自动跳转到主页
  - 如果没有 Token，跳转到登录页
- [ ] 实现登录状态管理（Context）
  - 创建 AuthContext
  - 管理登录状态（isLoggedIn）
  - 登出功能（清除 Token 和状态）

**注意**：如果后端暂无注册登录接口，可先实现：
- 本地模拟登录（用户名密码存本地）
- 或等待后端接口，先做 UI 和状态管理

**检查点**：能实现登录流程，并能保存和读取登录状态

---

### 阶段五：功能二 - 文字对话聊天（第11-15天）

#### 学习任务
- [ ] 学习聊天界面布局（消息气泡、输入框）
  - 消息气泡设计（区分用户和 AI）
  - 输入框和发送按钮
  - 键盘弹出处理（KeyboardAvoidingView）
- [ ] 学习列表滚动和自动滚动到底部
  - FlatList 组件使用
  - 滚动到底部（scrollToEnd）
  - 键盘弹出时自动滚动
- [ ] 学习消息模型设计
  - 消息数据模型（TypeScript 接口）
  - 消息类型（用户消息、AI 消息）
  - 时间戳显示

#### 实践任务
- [ ] 创建聊天页面 UI（消息列表、输入框、发送按钮）
  - 消息列表（FlatList）
  - 消息气泡（区分用户和 AI，不同样式）
  - 输入框和发送按钮
  - 时间显示
  - 键盘避免视图（KeyboardAvoidingView）
- [ ] 实现消息模型（问题、回答、时间戳）
  - 创建 Message 接口/类型
  - 消息类型枚举（USER、AI）
- [ ] 对接后端面试流程 API：
  - [ ] `POST /interview/start` - 开始面试
    - 需要参数：resume_content, job_requirements, candidate_name
    - 返回：session_id, opening, stage
  - [ ] `POST /interview/{session_id}/opening-response` - 进入自我介绍
    - 返回：question, stage
  - [ ] `POST /interview/{session_id}/self-introduction` - 提交自我介绍
    - 需要参数：answer
    - 返回：question, stage, message
  - [ ] `POST /interview/{session_id}/project-answer` - 回答项目问题
    - 需要参数：answer
    - 返回：question, stage, score, feedback, message
  - [ ] `POST /interview/{session_id}/start-technical` - 开始技术面试
    - 需要参数：question_types, counts
    - 返回：question, stage, remaining_questions
  - [ ] `POST /interview/{session_id}/technical-answer` - 回答技术问题
    - 需要参数：answer
    - 返回：question, stage, score, feedback, message
  - [ ] `POST /interview/{session_id}/conclude` - 面试总结
    - 返回：final_score, feedback, summary
- [ ] 实现消息发送和接收显示
  - 发送用户消息（添加到消息列表）
  - 接收 AI 消息（添加到消息列表）
  - 显示评分和反馈（如果有）
- [ ] 实现面试流程状态管理（当前阶段、问题计数等）
  - 创建 InterviewContext
  - 管理面试状态（stage、session_id）
  - 管理问题计数
  - 管理评分
- [ ] 显示评分和反馈（如果有）
  - 在消息中显示评分（卡片或标签）
  - 显示反馈内容
  - 显示面试进度（当前阶段）

**检查点**：能完成一次完整的面试对话流程，包括开始面试、问答、结束面试

---

### 阶段六：功能三 - 上传 PDF 文件（第16-18天）

#### 学习任务
- [ ] 学习文件选择（`react-native-document-picker` 或 `expo-document-picker`）
  - 安装文档选择器包
  - 选择文件（pick）
  - 获取文件信息（名称、类型、URI）
- [ ] 学习文件上传（FormData）
  - FormData 创建
  - 文件上传（multipart/form-data）
  - 上传进度监听（可选）
- [ ] 学习文件权限处理（iOS 权限配置）
  - Info.plist 配置（如果需要）
  - 权限请求

#### 实践任务
- [ ] 实现文件选择功能（选择 PDF 文件）
  - 添加文件选择按钮
  - 选择 PDF 文件
  - 显示选中的文件名
  - 显示文件大小
- [ ] 对接后端 `POST /interview/upload-resume` 接口
  - 创建 FormData
  - 上传文件（使用 fetch 或 axios）
  - 处理返回结果（resume_content）
- [ ] 实现上传进度显示（可选）
  - 显示上传进度条（使用第三方库或自定义）
  - 显示上传百分比
- [ ] 实现上传成功/失败提示
  - 成功提示（使用 Alert 或 Toast）
  - 失败提示和错误信息
- [ ] 将上传的简历内容保存到状态中，用于开始面试
  - 保存到 InterviewContext
  - 在开始面试时使用

**检查点**：能选择 PDF 文件并成功上传到后端，获得简历内容

---

### 阶段七：功能四 - 面试历史记录（第19-22天）

#### 学习任务
- [ ] 学习本地数据库（`@react-native-async-storage/async-storage` 或 `react-native-sqlite-storage`）
  - 使用 AsyncStorage 存储简单数据（推荐先使用）
  - 或使用 SQLite 存储复杂数据（如果需要）
  - 增删改查操作
- [ ] 学习列表展示和搜索
  - 历史记录列表（FlatList）
  - 搜索功能（TextInput + 过滤）
  - 筛选功能（按时间、评分等）
- [ ] 学习详情页面设计
  - 详情页布局
  - 数据展示
  - 滚动查看

#### 实践任务
- [ ] 设计历史记录数据模型（session_id、时间、评分等）
  - 创建 InterviewHistory 接口/类型
  - 字段：session_id, candidate_name, created_at, final_score, stage
- [ ] 实现历史记录本地存储（每次面试结束保存）
  - 面试结束时保存记录
  - 保存到 AsyncStorage（JSON 序列化）
  - 或保存到 SQLite 数据库
- [ ] 创建历史记录列表页面
  - 显示历史记录列表（FlatList）
  - 显示基本信息（时间、评分、候选人姓名）
  - 点击进入详情
  - 下拉刷新（RefreshControl）
- [ ] 对接后端 `GET /interview/{session_id}/info` 获取详情
  - 调用接口获取会话信息
  - 解析返回数据
  - 显示完整对话历史
- [ ] 实现历史记录详情页面（显示完整对话、评分、反馈）
  - 显示会话信息（标题、时间、评分）
  - 显示完整对话历史（FlatList）
  - 显示最终评分和反馈
  - 返回按钮
- [ ] 实现历史记录搜索和筛选
  - 按时间筛选（日期选择器）
  - 按评分筛选（范围选择）
  - 搜索功能（按候选人姓名搜索）

**检查点**：能保存面试记录，并能查看历史记录详情

---

### 阶段八：整合与优化（第23-25天）

#### 实践任务
- [ ] 整合所有功能，实现完整流程：
  - 登录 → 上传简历 → 开始面试 → 对话 → 查看历史
- [ ] 优化 UI/UX（加载状态、错误提示、空状态）
  - 加载状态显示（ActivityIndicator）
  - 错误提示优化（Alert、Toast）
  - 空状态页面（无历史记录等）
  - 网络错误处理
- [ ] 实现面试流程引导（提示用户当前步骤）
  - 显示当前面试阶段（顶部提示栏）
  - 提示下一步操作
  - 进度指示器（ProgressBar 或自定义）
- [ ] 添加面试总结页面（显示最终评分和反馈）
  - 总结页面 UI（卡片式设计）
  - 显示最终评分（大号数字 + 星级）
  - 显示详细反馈（可滚动文本）
  - 返回主页或查看历史按钮
- [ ] 测试所有功能，修复 bug
  - 功能测试（每个功能点）
  - 边界情况测试（网络断开、空数据等）
  - Bug 修复
  - 性能优化（列表优化、图片优化等）

**检查点**：所有功能能正常工作，用户体验良好

---

### 阶段九：iOS 打包与发布（第26-28天）

#### 学习任务
- [ ] 学习 iOS 应用配置（Info.plist、权限配置）
  - Info.plist 配置（应用名称、版本号等）
  - 权限配置（网络、文件访问等）
  - 应用图标和启动页
- [ ] 学习应用图标和启动页设置
  - 准备图标资源（不同尺寸）
  - 设置启动页（LaunchScreen.storyboard）
- [ ] 学习 React Native 打包 iOS 应用
  - Debug 打包（开发测试）
  - Release 打包（生产环境）
  - 真机测试配置

#### 实践任务
- [ ] 配置应用信息（名称、图标、版本号）
  - 修改应用名称（Info.plist 中的 CFBundleDisplayName）
  - 设置应用图标（Assets.xcassets）
  - 设置版本号（Info.plist 中的 CFBundleShortVersionString）
- [ ] 配置网络权限和文件访问权限
  - Info.plist 配置网络权限（App Transport Security）
  - 配置文件访问权限（如果需要）
- [ ] 打包 iOS 应用（Debug 和 Release）
  - Debug 打包测试（Xcode 中运行）
  - Release 打包（Archive）
  - 生成 IPA 文件
- [ ] 在真机上测试
  - 连接真机（USB 或无线）
  - 配置开发者证书和描述文件
  - 安装应用
  - 测试所有功能
- [ ] 准备发布到 App Store（可选）
  - 准备应用截图（不同尺寸）
  - 准备应用描述
  - 了解发布流程（App Store Connect）
  - 提交审核

**检查点**：应用能在 iOS 真机上正常运行

---

## 📚 学习资源优先级

### 必看资源
1. [React Native 官方文档](https://reactnative.dev/docs/getting-started) - 官方入门指南
2. [React 官方文档](https://react.dev/) - React 基础（如果还不熟悉）
3. [React Native 中文网](https://www.react-native.cn/) - 中文教程和文档

### 按需查阅
- `react-navigation` 文档 - 导航库
- `axios` 或 `fetch` 文档 - 网络请求
- `@react-native-async-storage/async-storage` 文档 - 本地存储
- `react-native-document-picker` 文档 - 文件选择

### 推荐教程
- [React Native 官方教程](https://reactnative.dev/docs/tutorial) - 官方教程
- [React Native 实战教程](https://www.react-native.cn/docs/tutorial) - 中文实战教程

---

## ⏰ 每日学习建议

### 时间分配（每天 2-3 小时）
- **30 分钟**：看文档/教程
- **90-120 分钟**：动手实践
- **30 分钟**：调试和解决问题

### 学习方法
1. **先看后做**：先看官方文档的基础部分，再动手实践
2. **遇到问题先查文档**：遇到问题先查官方文档，再搜索解决方案（Stack Overflow、GitHub Issues）
3. **及时测试**：每完成一个功能就测试，不要堆积问题
4. **版本控制**：使用 Git 保存代码，方便回退和对比
5. **参考示例**：多看官方示例代码和开源项目

---

## 🎯 关键里程碑检查点

- [ ] **第 7 天**：能成功调用后端 API 并显示数据
- [ ] **第 15 天**：能完成一次完整的面试对话流程
- [ ] **第 22 天**：所有核心功能都能正常工作
- [ ] **第 28 天**：应用能在 iOS 真机上运行

---

## ⚠️ 注意事项

1. **后端接口确认**：确认后端 API 地址和接口格式，确保能正常访问（注意 iOS 模拟器访问 localhost 需要使用电脑 IP 地址）
2. **用户认证**：如果后端暂无注册登录接口，可以先做 UI 和本地模拟登录
3. **错误处理**：每个网络请求都要处理错误情况，给用户友好的提示
4. **测试**：每完成一个功能就在模拟器和真机上测试，确保兼容性
5. **性能优化**：注意列表性能（使用 FlatList 的优化属性）、内存管理，避免应用卡顿
6. **iOS 模拟器访问 localhost**：iOS 模拟器访问 `localhost` 需要使用电脑的实际 IP 地址，或使用 `127.0.0.1`，或配置代理

---

## 📝 学习进度记录

### 已完成
- [ ] 阶段一：环境搭建与基础
- [ ] 阶段二：UI 基础与布局
- [ ] 阶段三：网络请求与状态管理
- [ ] 阶段四：用户注册登录
- [ ] 阶段五：文字对话聊天
- [ ] 阶段六：上传 PDF 文件
- [ ] 阶段七：面试历史记录
- [ ] 阶段八：整合与优化
- [ ] 阶段九：iOS 打包与发布

### 遇到的问题
（记录学习过程中遇到的问题和解决方案）

### 学习心得
（记录学习过程中的心得体会）

---

## 🔄 后续扩展计划

### 功能扩展
- [ ] 语音输入功能（使用 `react-native-voice`）
- [ ] 面试结果导出（PDF/Excel）
- [ ] 面试数据统计分析
- [ ] 多语言支持（i18n）
- [ ] 深色模式（Dark Mode）
- [ ] 推送通知（本地通知或远程推送）

### 技术优化
- [ ] 性能优化（列表虚拟化、图片缓存、代码分割等）
- [ ] 代码重构和架构优化（组件化、模块化）
- [ ] 单元测试和集成测试（Jest、React Native Testing Library）
- [ ] TypeScript 迁移（如果使用 JavaScript）
- [ ] CI/CD 配置（GitHub Actions、Fastlane）

### 发布准备
- [ ] App Store 发布
- [ ] 用户反馈收集
- [ ] 版本迭代计划
- [ ] 错误监控（Sentry、Bugsnag）

---

## 🆚 React Native vs Flutter 对比（参考）

如果你也在考虑 Flutter，这里是一些对比：

### React Native 优势
- **JavaScript/TypeScript**：如果你熟悉 Web 前端，学习曲线更平缓
- **生态丰富**：大量第三方库和社区支持
- **热重载**：快速开发迭代
- **跨平台**：一套代码同时支持 iOS 和 Android

### React Native 劣势
- **性能**：相比原生应用和 Flutter，性能略低（但通常足够用）
- **原生模块**：某些复杂功能可能需要编写原生代码
- **版本更新**：版本更新可能带来兼容性问题

### 选择建议
- 如果你熟悉 JavaScript/TypeScript 和 React，选择 React Native
- 如果你想要更好的性能和更统一的 UI，可以考虑 Flutter
- 对于这个项目，React Native 完全够用

---

**开始学习吧！记住：最好的学习方式是在实际项目中应用这些知识。** 🚀
