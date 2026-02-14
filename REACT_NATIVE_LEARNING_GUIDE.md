# React Native 开发学习指南

## 📋 当前情况

### 个人背景
- **开发经验**：10 年 Java 开发经验
- **前端经验**：懂一些 Web 前端技术
- **React Native 经验**：零基础
- **学习目标**：掌握 React Native 开发，能独立开发跨平台移动应用

### 项目背景
- **后端项目**：AI 面试官（基于 FastAPI + LangChain + DeepSeek）
- **后端 API 地址**：`http://localhost:8000`（开发环境）
- **目标平台**：iOS 和 Android

### 学习方式
- **边学边做**：通过实际开发项目来学习 React Native
- **快速入门**：希望尽快上手，能够开发出可用的应用

---

## 🎯 学习目标

### 短期目标（1个月内）
- [ ] 掌握 React Native 基础开发
- [ ] 完成移动端客户端核心功能开发
- [ ] 应用能在 iOS 和 Android 真机上运行

### 长期目标（3个月内）
- [ ] 优化应用性能和用户体验
- [ ] 完善所有功能细节
- [ ] 掌握 React Native 最佳实践

---

## 📚 React Native 学习实践计划

### 阶段一：环境搭建与基础（第1-3天）

#### 学习任务
- [ ] 理解 React Native 核心概念
  - React Native 是什么
  - 与 React Web 的区别
  - 原理：Bridge 架构
  - 新架构：Fabric + TurboModules
- [ ] 安装开发环境（使用 Expo）
  - 安装 Node.js（v18+）
  - 安装 Expo CLI：`npm install -g expo-cli`
  - 安装 Expo Go 应用（手机上）
  - 验证环境：`expo --version`
- [ ] JavaScript/TypeScript 基础复习
  - ES6+ 特性（箭头函数、解构、展开运算符）
  - Promise 和 async/await
  - TypeScript 基础（类型、接口、泛型）
- [ ] React 基础复习
  - 组件（函数组件、类组件）
  - JSX 语法
  - Props 和 State
  - Hooks（useState, useEffect, useCallback, useMemo）
  - 生命周期

#### 实践任务
- [ ] 创建第一个 React Native 项目
  ```bash
  npx create-expo-app@latest interview-app
  cd interview-app
  npm start
  ```
- [ ] 修改 App.tsx，显示 "Hello, React Native"
- [ ] 理解项目结构
  - `App.tsx`：主入口文件
  - `package.json`：依赖管理
  - `app.json`：应用配置
  - `assets/`：静态资源
- [ ] 在手机上运行应用（扫描二维码）
- [ ] 体验热重载（Fast Refresh）

**检查点**：应用能在手机上运行，修改代码能立即看到效果

---

### 阶段二：核心组件与布局（第4-7天）

#### 学习任务
- [ ] 学习核心组件
  - **View**：容器组件（类似 HTML 的 div）
  - **Text**：文本组件（所有文本必须用 Text 包裹）
  - **Image**：图片组件
  - **ScrollView**：滚动容器
  - **FlatList**：高性能列表（虚拟化）
  - **TextInput**：输入框
  - **Button**：按钮
  - **TouchableOpacity**：可触摸组件
  - **Pressable**：新的触摸组件
- [ ] 学习样式系统
  - **StyleSheet**：样式表 API
  - **Flexbox 布局**：主轴、交叉轴、对齐方式
  - **尺寸和定位**：width, height, position
  - **颜色和边框**：backgroundColor, borderWidth
  - **文本样式**：fontSize, fontWeight, color
- [ ] 学习响应式设计
  - **Dimensions API**：获取屏幕尺寸
  - **Platform API**：区分 iOS 和 Android
  - **百分比布局**：使用百分比
  - **flexWrap**：换行布局

#### 实践任务
- [ ] 创建一个用户卡片组件
  ```tsx
  // components/UserCard.tsx
  import { View, Text, Image, StyleSheet } from 'react-native';
  
  export function UserCard({ name, avatar }) {
    return (
      <View style={styles.card}>
        <Image source={{ uri: avatar }} style={styles.avatar} />
        <Text style={styles.name}>{name}</Text>
      </View>
    );
  }
  
  const styles = StyleSheet.create({
    card: {
      flexDirection: 'row',
      padding: 16,
      backgroundColor: '#fff',
      borderRadius: 8,
    },
    avatar: {
      width: 50,
      height: 50,
      borderRadius: 25,
    },
    name: {
      marginLeft: 12,
      fontSize: 16,
      fontWeight: 'bold',
    },
  });
  ```
- [ ] 使用 FlatList 显示用户列表
- [ ] 创建一个简单的表单（输入框 + 按钮）
- [ ] 实现响应式布局（适配不同屏幕）

**检查点**：能创建基础 UI 组件，理解 Flexbox 布局

---

### 阶段三：导航系统（第8-10天）

#### 学习任务
- [ ] 安装 React Navigation
  ```bash
  npm install @react-navigation/native
  npm install @react-navigation/native-stack
  npm install react-native-screens react-native-safe-area-context
  ```
- [ ] 学习导航类型
  - **Stack Navigator**：堆栈导航（页面切换）
  - **Tab Navigator**：底部标签导航
  - **Drawer Navigator**：侧边栏导航
- [ ] 学习导航操作
  - `navigation.navigate()`：跳转页面
  - `navigation.goBack()`：返回
  - `navigation.push()`：压栈
  - `navigation.replace()`：替换
  - 传递参数：`navigation.navigate('Detail', { id: 123 })`
  - 获取参数：`route.params`
- [ ] 学习导航配置
  - 标题栏配置
  - 返回按钮配置
  - 转场动画配置

#### 实践任务
- [ ] 创建多个页面
  ```tsx
  // App.tsx
  import { NavigationContainer } from '@react-navigation/native';
  import { createNativeStackNavigator } from '@react-navigation/native-stack';
  
  const Stack = createNativeStackNavigator();
  
  export default function App() {
    return (
      <NavigationContainer>
        <Stack.Navigator>
          <Stack.Screen name="Home" component={HomeScreen} />
          <Stack.Screen name="Detail" component={DetailScreen} />
        </Stack.Navigator>
      </NavigationContainer>
    );
  }
  ```
- [ ] 实现页面跳转和参数传递
- [ ] 添加底部 Tab 导航
  ```bash
  npm install @react-navigation/bottom-tabs
  ```
- [ ] 配置导航标题和样式

**检查点**：能实现多页面应用，页面间能正常跳转

---

### 阶段四：状态管理（第11-14天）

#### 学习任务
- [ ] 学习 React Context API
  - 创建 Context：`React.createContext()`
  - 提供数据：`<Context.Provider>`
  - 使用数据：`useContext()`
- [ ] 学习全局状态管理方案选择
  - **Context API**：适合中小型应用（推荐开始使用）
  - **Zustand**：轻量级，API 简洁（推荐）
  - **Redux Toolkit**：适合大型应用
- [ ] 使用 Zustand（推荐）
  ```bash
  npm install zustand
  ```
  ```tsx
  // store/useUserStore.ts
  import { create } from 'zustand';
  
  interface UserState {
    user: User | null;
    setUser: (user: User) => void;
    logout: () => void;
  }
  
  export const useUserStore = create<UserState>((set) => ({
    user: null,
    setUser: (user) => set({ user }),
    logout: () => set({ user: null }),
  }));
  
  // 使用
  const { user, setUser } = useUserStore();
  ```

#### 实践任务
- [ ] 创建用户状态管理
  - 用户信息
  - 登录状态
  - Token 管理
- [ ] 创建面试状态管理
  - 当前 session_id
  - 面试阶段
  - 问答历史
- [ ] 实现状态持久化
  ```bash
  npm install @react-native-async-storage/async-storage
  ```
  ```tsx
  import AsyncStorage from '@react-native-async-storage/async-storage';
  
  // 保存数据
  await AsyncStorage.setItem('user', JSON.stringify(user));
  
  // 读取数据
  const userData = await AsyncStorage.getItem('user');
  const user = JSON.parse(userData);
  ```

**检查点**：能实现全局状态管理，数据能持久化

---

### 阶段五：网络请求与 API 对接（第15-18天）

#### 学习任务
- [ ] 学习 Axios
  ```bash
  npm install axios
  ```
- [ ] 创建 HTTP 客户端
  ```tsx
  // api/client.ts
  import axios from 'axios';
  
  const client = axios.create({
    baseURL: 'http://localhost:8000',
    timeout: 10000,
    headers: {
      'Content-Type': 'application/json',
    },
  });
  
  // 请求拦截器（添加 token）
  client.interceptors.request.use((config) => {
    const token = useUserStore.getState().token;
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  });
  
  // 响应拦截器（错误处理）
  client.interceptors.response.use(
    (response) => response,
    (error) => {
      // 处理错误
      return Promise.reject(error);
    }
  );
  
  export default client;
  ```
- [ ] 使用 React Query（推荐）
  ```bash
  npm install @tanstack/react-query
  ```
  ```tsx
  // 使用 useQuery
  const { data, isLoading, error } = useQuery({
    queryKey: ['interview', sessionId],
    queryFn: () => getInterviewInfo(sessionId),
  });
  
  // 使用 useMutation
  const mutation = useMutation({
    mutationFn: (answer) => submitAnswer(sessionId, answer),
    onSuccess: () => {
      // 刷新数据
      queryClient.invalidateQueries(['interview', sessionId]);
    },
  });
  ```

#### 实践任务
- [ ] 创建 API 服务层
  ```tsx
  // api/interview.ts
  import client from './client';
  
  export const interviewAPI = {
    // 上传简历
    uploadResume: async (file: File) => {
      const formData = new FormData();
      formData.append('file', file);
      const { data } = await client.post('/interview/upload-resume', formData);
      return data;
    },
    
    // 开始面试
    startInterview: async (params: StartInterviewParams) => {
      const { data } = await client.post('/interview/start', params);
      return data;
    },
    
    // 提交自我介绍
    submitSelfIntroduction: async (sessionId: string, answer: string) => {
      const { data } = await client.post(
        `/interview/${sessionId}/self-introduction`,
        { answer }
      );
      return data;
    },
    
    // 其他 API...
  };
  ```
- [ ] 实现 API 调用和错误处理
- [ ] 实现加载状态和错误提示
- [ ] 测试所有 API 接口

**检查点**：能成功调用后端 API，并正确处理响应

---

### 阶段六：功能实现 - 文件上传（第19-21天）

#### 学习任务
- [ ] 学习文件选择
  ```bash
  npm install expo-document-picker
  ```
  ```tsx
  import * as DocumentPicker from 'expo-document-picker';
  
  const pickDocument = async () => {
    const result = await DocumentPicker.getDocumentAsync({
      type: 'application/pdf',
    });
    
    if (!result.canceled) {
      const file = result.assets[0];
      console.log(file.uri, file.name, file.size);
    }
  };
  ```
- [ ] 学习文件上传
  ```tsx
  const uploadFile = async (uri: string, name: string) => {
    const formData = new FormData();
    formData.append('file', {
      uri,
      name,
      type: 'application/pdf',
    } as any);
    
    const { data } = await axios.post('/interview/upload-resume', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      onUploadProgress: (progressEvent) => {
        const percent = Math.round(
          (progressEvent.loaded * 100) / progressEvent.total
        );
        console.log(percent);
      },
    });
    
    return data;
  };
  ```

#### 实践任务
- [ ] 创建文件上传页面
  - 选择文件按钮
  - 显示选中的文件名
  - 显示上传进度
  - 上传成功/失败提示
- [ ] 实现文件上传功能
- [ ] 实现上传进度显示
- [ ] 保存上传的简历内容到状态中

**检查点**：能选择 PDF 文件并成功上传到后端

---

### 阶段七：功能实现 - 聊天界面（第22-28天）

#### 学习任务
- [ ] 学习聊天 UI 设计
  - 消息气泡（左右对齐）
  - 滚动到底部
  - 输入框固定在底部
  - 键盘弹出处理
- [ ] 使用聊天 UI 库（可选）
  ```bash
  npm install react-native-gifted-chat
  ```
  或自己实现

#### 实践任务
- [ ] 创建聊天页面 UI
  ```tsx
  // screens/InterviewScreen.tsx
  import { View, FlatList, TextInput, Button, KeyboardAvoidingView } from 'react-native';
  
  function InterviewScreen() {
    const [messages, setMessages] = useState([]);
    const [inputText, setInputText] = useState('');
    
    const sendMessage = async () => {
      // 添加用户消息
      const userMessage = {
        id: Date.now(),
        text: inputText,
        sender: 'user',
        timestamp: new Date(),
      };
      setMessages([...messages, userMessage]);
      setInputText('');
      
      // 调用 API 获取 AI 回复
      const response = await interviewAPI.submitAnswer(sessionId, inputText);
      
      // 添加 AI 消息
      const aiMessage = {
        id: Date.now() + 1,
        text: response.question,
        sender: 'ai',
        timestamp: new Date(),
      };
      setMessages([...messages, userMessage, aiMessage]);
    };
    
    return (
      <KeyboardAvoidingView style={{ flex: 1 }}>
        <FlatList
          data={messages}
          renderItem={({ item }) => <MessageBubble message={item} />}
        />
        <View style={styles.inputContainer}>
          <TextInput
            value={inputText}
            onChangeText={setInputText}
            placeholder="输入你的回答..."
          />
          <Button title="发送" onPress={sendMessage} />
        </View>
      </KeyboardAvoidingView>
    );
  }
  ```
- [ ] 实现消息气泡组件
  ```tsx
  // components/MessageBubble.tsx
  function MessageBubble({ message }) {
    const isUser = message.sender === 'user';
    
    return (
      <View style={[
        styles.bubble,
        isUser ? styles.userBubble : styles.aiBubble,
      ]}>
        <Text style={styles.text}>{message.text}</Text>
        {message.score && (
          <Text style={styles.score}>评分：{message.score}</Text>
        )}
      </View>
    );
  }
  ```
- [ ] 实现完整面试流程
  - 开始面试
  - 自我介绍环节
  - 项目问题环节
  - 技术问题环节
  - 面试总结
- [ ] 实现自动滚动到底部
  ```tsx
  const flatListRef = useRef(null);
  
  useEffect(() => {
    flatListRef.current?.scrollToEnd({ animated: true });
  }, [messages]);
  ```
- [ ] 实现键盘弹出时的布局调整
  ```tsx
  <KeyboardAvoidingView
    behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
    style={{ flex: 1 }}
  >
  ```

**检查点**：能完成完整的面试对话流程

---

### 阶段八：功能实现 - 历史记录（第29-32天）

#### 学习任务
- [ ] 学习本地数据库
  ```bash
  npm install expo-sqlite
  ```
  或使用 AsyncStorage 存储 JSON

#### 实践任务
- [ ] 设计历史记录数据结构
  ```typescript
  interface InterviewHistory {
    id: string;
    sessionId: string;
    candidateName: string;
    createdAt: Date;
    finalScore?: number;
    stage: string;
  }
  ```
- [ ] 创建历史记录列表页面
  ```tsx
  // screens/HistoryScreen.tsx
  function HistoryScreen() {
    const [histories, setHistories] = useState([]);
    
    useEffect(() => {
      // 从本地数据库加载历史记录
      loadHistories().then(setHistories);
    }, []);
    
    return (
      <FlatList
        data={histories}
        renderItem={({ item }) => (
          <TouchableOpacity onPress={() => navigation.navigate('Detail', { id: item.id })}>
            <HistoryCard history={item} />
          </TouchableOpacity>
        )}
      />
    );
  }
  ```
- [ ] 创建历史记录详情页面
  - 调用 `GET /interview/{session_id}/info` 获取详情
  - 显示完整对话历史
  - 显示最终评分和反馈
- [ ] 实现历史记录存储
  - 面试结束时保存记录
  - 使用 AsyncStorage 或 SQLite

**检查点**：能保存和查看面试历史记录

---

### 阶段九：UI/UX 优化（第33-35天）

#### 学习任务
- [ ] 使用 UI 组件库（推荐）
  ```bash
  npm install react-native-paper
  # 或
  npm install @ui-kitten/components
  # 或
  npm install native-base
  ```
- [ ] 学习动画
  ```tsx
  import { Animated } from 'react-native';
  
  const fadeAnim = useRef(new Animated.Value(0)).current;
  
  Animated.timing(fadeAnim, {
    toValue: 1,
    duration: 500,
    useNativeDriver: true,
  }).start();
  ```
- [ ] 使用 React Native Reanimated（高性能动画）
  ```bash
  npm install react-native-reanimated
  ```

#### 实践任务
- [ ] 优化 UI 设计
  - 统一颜色主题
  - 统一字体大小
  - 统一间距和圆角
- [ ] 添加加载状态
  - Loading 指示器
  - Skeleton 加载
- [ ] 添加错误处理
  - 网络错误提示
  - 重试机制
- [ ] 添加空状态
  - 无历史记录时的提示
  - 无网络时的提示
- [ ] 添加动画效果
  - 页面切换动画
  - 消息出现动画
  - 按钮点击反馈

**检查点**：应用 UI 美观，用户体验良好

---

### 阶段十：打包与发布（第36-40天）

#### 学习任务
- [ ] 学习 Expo 打包
  ```bash
  # EAS Build（推荐）
  npm install -g eas-cli
  eas login
  eas build:configure
  
  # iOS 打包
  eas build --platform ios
  
  # Android 打包
  eas build --platform android
  ```
- [ ] 学习应用配置
  - 应用名称和图标
  - 启动页（Splash Screen）
  - 应用版本号
  - 权限配置
- [ ] 学习发布流程
  - iOS: App Store Connect
  - Android: Google Play Console

#### 实践任务
- [ ] 配置应用信息（app.json）
  ```json
  {
    "expo": {
      "name": "AI面试官",
      "slug": "interview-app",
      "version": "1.0.0",
      "icon": "./assets/icon.png",
      "splash": {
        "image": "./assets/splash.png",
        "backgroundColor": "#ffffff"
      },
      "ios": {
        "bundleIdentifier": "com.yourcompany.interview"
      },
      "android": {
        "package": "com.yourcompany.interview"
      }
    }
  }
  ```
- [ ] 准备应用图标和启动页
  - 图标：1024x1024 PNG
  - 启动页：根据屏幕尺寸准备多个版本
- [ ] 打包 iOS 应用
  ```bash
  eas build --platform ios --profile production
  ```
- [ ] 打包 Android 应用
  ```bash
  eas build --platform android --profile production
  ```
- [ ] 在真机上测试
  - iOS: TestFlight
  - Android: 直接安装 APK

**检查点**：应用能在真机上正常运行，所有功能正常

---

## 📚 学习资源

### 必看资源
1. **React Native 官方文档**
   - [https://reactnative.dev/](https://reactnative.dev/)
   - [中文文档](https://www.reactnative.cn/)

2. **Expo 官方文档**
   - [https://docs.expo.dev/](https://docs.expo.dev/)
   - 包含大量实用 API 和示例

3. **React Navigation 文档**
   - [https://reactnavigation.org/](https://reactnavigation.org/)
   - 导航系统必读

### 视频教程
- **YouTube**: "React Native Tutorial for Beginners"
- **B站**: 搜索"React Native 教程"

### 推荐书籍
- 《React Native 开发实战》
- 《Learning React Native》

### 社区资源
- **GitHub**: [awesome-react-native](https://github.com/jondot/awesome-react-native)
- **论坛**: [React Native Community](https://www.reactnative.cn/discuss)
- **Stack Overflow**: 搜索 react-native 标签

---

## ⏰ 每日学习建议

### 时间分配（每天 2-3 小时）
- **30 分钟**：看文档/教程
- **90-120 分钟**：动手实践
- **30 分钟**：调试和解决问题

### 学习方法
1. **先看后做**：先看官方文档的基础部分，再动手实践
2. **遇到问题先查文档**：遇到问题先查官方文档，再搜索解决方案
3. **及时测试**：每完成一个功能就测试，不要堆积问题
4. **版本控制**：使用 Git 保存代码，方便回退和对比

---

## 🎯 关键里程碑检查点

- [ ] **第 7 天**：掌握 React Native 基础组件和布局
- [ ] **第 14 天**：能使用导航和状态管理
- [ ] **第 21 天**：能成功调用后端 API
- [ ] **第 28 天**：能完成聊天界面和面试流程
- [ ] **第 35 天**：完成所有功能，UI 美观
- [ ] **第 40 天**：应用能在真机上运行

---

## 💡 常见问题与解决方案

### 1. 网络请求失败
**问题**：无法连接到 localhost:8000

**解决**：
- iOS 模拟器：使用 `http://localhost:8000`
- Android 模拟器：使用 `http://10.0.2.2:8000`
- 真机：使用电脑的局域网 IP，如 `http://192.168.1.100:8000`

### 2. 应用崩溃
**问题**：应用运行时崩溃

**解决**：
- 查看 Metro bundler 日志
- 使用 React Native Debugger
- 检查是否有未捕获的错误

### 3. 样式不生效
**问题**：样式没有按预期显示

**解决**：
- 检查是否使用了 Web 样式（如 `display: flex`）
- React Native 默认是 Flexbox 布局
- 使用 `style={[style1, style2]}` 合并样式

### 4. 文件上传失败
**问题**：无法上传文件

**解决**：
- 检查后端是否支持 `multipart/form-data`
- 检查文件路径是否正确
- 使用 Axios 的 `onUploadProgress` 监控上传进度

---

## 🔧 开发工具推荐

### 必备工具
1. **VS Code**
   - 安装扩展：React Native Tools
   - 安装扩展：ES7+ React/Redux/React-Native snippets
   - 安装扩展：Prettier

2. **React Native Debugger**
   - 下载：[https://github.com/jhen0409/react-native-debugger](https://github.com/jhen0409/react-native-debugger)
   - 功能：调试、查看 Network、Redux

3. **Flipper**（可选）
   - Meta 官方调试工具
   - 功能更强大，但配置复杂

### 辅助工具
- **Postman**：测试 API
- **Figma**：UI 设计
- **Expo Go**：快速预览

---

## 🎨 UI 组件库推荐

### 1. React Native Paper（推荐）
- Material Design 风格
- 组件丰富，文档完善
- [https://reactnativepaper.com/](https://reactnativepaper.com/)

### 2. Native Base
- 可定制主题
- 跨平台一致性
- [https://nativebase.io/](https://nativebase.io/)

### 3. React Native Elements
- 简单易用
- 高度可定制
- [https://reactnativeelements.com/](https://reactnativeelements.com/)

---

## 📝 技术栈总结

### 核心技术
- **语言**：TypeScript
- **框架**：React Native + Expo
- **导航**：React Navigation
- **状态管理**：Zustand
- **网络请求**：Axios + React Query
- **UI 组件**：React Native Paper

### 项目结构
```
interview-app/
├── App.tsx                    # 主入口
├── src/
│   ├── api/                   # API 调用
│   │   ├── client.ts          # HTTP 客户端
│   │   └── interview.ts       # 面试相关 API
│   ├── screens/               # 页面
│   │   ├── HomeScreen.tsx
│   │   ├── InterviewScreen.tsx
│   │   ├── HistoryScreen.tsx
│   │   └── DetailScreen.tsx
│   ├── components/            # 组件
│   │   ├── MessageBubble.tsx
│   │   ├── UserCard.tsx
│   │   └── FileUploader.tsx
│   ├── store/                 # 状态管理
│   │   ├── useUserStore.ts
│   │   └── useInterviewStore.ts
│   ├── types/                 # TypeScript 类型
│   │   └── index.ts
│   └── utils/                 # 工具函数
│       └── format.ts
├── assets/                    # 静态资源
├── package.json
└── app.json
```

---

## 🚀 快速开始

### 安装步骤
```bash
# 1. 安装 Node.js（v18+）
# 从 https://nodejs.org/ 下载安装

# 2. 安装 Expo CLI
npm install -g expo-cli

# 3. 创建项目
npx create-expo-app@latest interview-app
cd interview-app

# 4. 安装依赖
npm install axios zustand
npm install @react-navigation/native @react-navigation/native-stack @react-navigation/bottom-tabs
npm install react-native-screens react-native-safe-area-context
npm install @react-native-async-storage/async-storage
npm install expo-document-picker
npm install @tanstack/react-query
npm install react-native-paper react-native-vector-icons

# 5. 启动开发服务器
npm start

# 6. 扫描二维码在手机上运行
# 或按 'i' 启动 iOS 模拟器
# 或按 'a' 启动 Android 模拟器
```

---

## ⚠️ 注意事项

1. **网络配置**
   - 开发时确保手机和电脑在同一局域网
   - 后端 API 需要使用局域网 IP，不能用 localhost

2. **权限配置**
   - iOS: 需要在 `Info.plist` 配置权限
   - Android: 需要在 `AndroidManifest.xml` 配置权限
   - Expo 会自动处理大部分权限，但上线前需要检查

3. **性能优化**
   - 使用 FlatList 代替 ScrollView（大列表）
   - 避免在渲染方法中创建新对象
   - 使用 React.memo 优化组件渲染
   - 使用 useCallback 和 useMemo

4. **调试技巧**
   - 使用 `console.log()` 调试（会显示在 Metro bundler）
   - 使用 React Native Debugger
   - 使用 `__DEV__` 区分开发和生产环境

---

## 🔄 后续扩展计划

### 功能扩展
- [ ] 语音输入功能
- [ ] 面试结果导出（PDF/Excel）
- [ ] 推送通知
- [ ] 深色模式
- [ ] 多语言支持
- [ ] 分享功能

### 技术优化
- [ ] 性能优化（列表虚拟化、图片缓存等）
- [ ] 代码重构和架构优化
- [ ] 单元测试和集成测试
- [ ] CI/CD 配置
- [ ] 错误监控（Sentry）
- [ ] 分析统计（Google Analytics）

---

## 📊 学习进度记录

### 已完成阶段
- [ ] 阶段一：环境搭建与基础
- [ ] 阶段二：核心组件与布局
- [ ] 阶段三：导航系统
- [ ] 阶段四：状态管理
- [ ] 阶段五：网络请求与 API 对接
- [ ] 阶段六：文件上传
- [ ] 阶段七：聊天界面
- [ ] 阶段八：历史记录
- [ ] 阶段九：UI/UX 优化
- [ ] 阶段十：打包与发布

### 遇到的问题
（记录学习过程中遇到的问题和解决方案）

### 学习心得
（记录学习过程中的心得体会）

---

## 💼 就业市场分析

### React Native 开发者需求
- **市场需求**：高（⭐⭐⭐⭐⭐）
- **薪资水平**：10k-40k（根据经验）
- **公司类型**：创业公司、中小企业、大厂
- **竞争激烈度**：中等（⭐⭐⭐）

### 职业发展路径
1. **初级开发者**（0-2年）
   - 掌握 React Native 基础
   - 能独立开发简单应用
   - 薪资：10-18k

2. **中级开发者**（2-5年）
   - 熟悉状态管理、性能优化
   - 能独立开发复杂应用
   - 薪资：18-30k

3. **高级开发者**（5年+）
   - 精通 React Native 原理
   - 能解决复杂技术问题
   - 能指导团队
   - 薪资：30-45k

4. **架构师/技术专家**
   - 设计系统架构
   - 技术选型和决策
   - 薪资：45k+

---

## 🎯 总结

React Native 是一个优秀的跨平台移动开发框架：

✅ **学习曲线低**：有 JavaScript 基础即可快速上手  
✅ **开发效率高**：一套代码支持 iOS 和 Android  
✅ **社区成熟**：大量开源库和解决方案  
✅ **性能良好**：接近原生应用的性能  
✅ **就业前景好**：市场需求大，薪资水平高

**建议学习路径**：
1. 前 2 周：学习基础（组件、布局、导航、状态）
2. 第 3-4 周：实现核心功能（API、文件上传、聊天）
3. 第 5-6 周：优化和完善（UI、性能、测试）

**开始学习吧！记住：最好的学习方式是在实际项目中应用这些知识。** 🚀
