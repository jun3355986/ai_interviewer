# Flutter 和 iOS 开发环境安装指南（macOS）

本指南将帮助你从零开始安装和配置 Flutter 和 iOS 开发环境。

## 📋 目录

- [前置要求](#前置要求)
- [第一步：安装 Xcode](#第一步安装-xcodeios-开发必需)
- [第二步：安装 Flutter](#第二步安装-flutter)
- [第三步：验证 Flutter 安装](#第三步验证-flutter-安装)
- [第四步：安装 IDE](#第四步安装-ide选择其中一个)
- [第五步：创建第一个 Flutter 项目](#第五步创建第一个-flutter-项目)
- [第六步：配置 iOS 开发证书](#第六步配置-ios-开发证书用于真机测试)
- [常见问题排查](#常见问题排查)
- [验证安装完成](#验证安装完成)

---

## 前置要求

- ✅ macOS 操作系统（必须）
- ✅ 至少 2.8 GB 可用磁盘空间
- ✅ 网络连接（用于下载）

---

## 第一步：安装 Xcode（iOS 开发必需）

### 1. 从 App Store 安装 Xcode

- 打开 **App Store**
- 搜索 "**Xcode**"
- 点击"获取"或"安装"（约 12-15 GB，下载时间较长）
- 等待下载和安装完成

### 2. 安装 Xcode 命令行工具

```bash
# 打开终端，运行以下命令
xcode-select --install
```

- 会弹出对话框，点击"安装"
- 等待安装完成（约 5-10 分钟）

### 3. 接受 Xcode 许可协议

```bash
# 打开 Xcode 一次，接受许可协议
# 或者直接在终端运行：
sudo xcodebuild -license accept
```

### 4. 安装 CocoaPods（iOS 依赖管理工具）

```bash
# 使用 Ruby 的 gem 安装
sudo gem install cocoapods

# 如果遇到权限问题，可以使用 Homebrew 安装 Ruby
brew install ruby
# 然后重新安装 CocoaPods
gem install cocoapods
```

### 5. 验证 Xcode 安装

```bash
# 检查 Xcode 版本
xcodebuild -version

# 应该显示类似：
# Xcode 15.0
# Build version 15A240d
```

---

## 第二步：安装 Flutter

### 方法 1：使用 Flutter 官方安装包（推荐）

#### 1. 下载 Flutter SDK

```bash
# 进入你想要安装的目录（例如用户主目录）
cd ~

# 下载 Flutter SDK（使用 Git）
git clone https://github.com/flutter/flutter.git -b stable

# 或者直接下载 ZIP 文件：
# 访问 https://flutter.dev/docs/get-started/install/macos
# 下载最新的 stable 版本 ZIP 文件
# 解压到 ~/flutter 目录
```

#### 2. 将 Flutter 添加到 PATH

```bash
# 编辑 shell 配置文件（如果使用 zsh，编辑 ~/.zshrc；如果使用 bash，编辑 ~/.bash_profile）
# 对于 zsh（macOS 默认）：
nano ~/.zshrc

# 在文件末尾添加以下行：
export PATH="$PATH:$HOME/flutter/bin"

# 保存文件（Ctrl+O，然后 Enter，然后 Ctrl+X）

# 重新加载配置
source ~/.zshrc
```

### 方法 2：使用 Homebrew 安装（更简单）

```bash
# 安装 Homebrew（如果还没有安装）
# 访问 https://brew.sh/ 或运行：
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 使用 Homebrew 安装 Flutter
brew install --cask flutter
```

---

## 第三步：验证 Flutter 安装

### 1. 运行 Flutter 医生检查

```bash
flutter doctor
```

### 2. 查看检查结果

你应该看到类似以下的输出：

```
Doctor summary (to see all details, run flutter doctor -v):
[✓] Flutter (Channel stable, 3.x.x, on macOS 14.x)
[✓] Android toolchain - develop for Android devices
[✓] Xcode - develop for iOS and macOS
[✓] Chrome - develop for the web
[✓] Android Studio (version 2023.x)
[✓] VS Code (version 1.x.x)
[✓] Connected device (2 available)
[✓] Network resources

• No issues found!
```

### 常见问题修复

#### 问题 1：Xcode 未安装或未配置

```
[!] Xcode - develop for iOS and macOS
    ✗ Xcode not installed; this is necessary for iOS development.
```

**解决方案：**
- 确保已从 App Store 安装 Xcode
- 运行 `sudo xcodebuild -license accept`
- 运行 `sudo xcode-select --switch /Applications/Xcode.app/Contents/Developer`

#### 问题 2：CocoaPods 未安装

```
[!] CocoaPods not installed.
```

**解决方案：**
```bash
sudo gem install cocoapods
```

#### 问题 3：Android 工具链问题（如果不需要 Android 开发，可以忽略）

```
[!] Android toolchain - develop for Android devices
    ✗ Android licenses not accepted.
```

**解决方案：**
```bash
flutter doctor --android-licenses
# 然后输入 'y' 接受所有许可
```

---

## 第四步：安装 IDE（选择其中一个）

### 选项 1：VS Code（推荐，轻量级）

#### 1. 安装 VS Code

- 访问 https://code.visualstudio.com/
- 下载并安装 macOS 版本

#### 2. 安装 Flutter 扩展

- 打开 VS Code
- 按 `Cmd+Shift+X` 打开扩展市场
- 搜索 "**Flutter**"
- 点击"安装"（会自动安装 Dart 扩展）

#### 3. 验证安装

- 按 `Cmd+Shift+P` 打开命令面板
- 输入 "Flutter: New Project"
- 如果能看到 Flutter 命令，说明安装成功

### 选项 2：Android Studio（功能更全面）

#### 1. 安装 Android Studio

- 访问 https://developer.android.com/studio
- 下载并安装 macOS 版本

#### 2. 安装 Flutter 和 Dart 插件

- 打开 Android Studio
- 进入 `Preferences` > `Plugins`
- 搜索 "**Flutter**" 并安装
- 会自动安装 Dart 插件

#### 3. 配置 Flutter SDK 路径

- 进入 `Preferences` > `Languages & Frameworks` > `Flutter`
- 设置 Flutter SDK 路径（通常是 `~/flutter`）

---

## 第五步：创建第一个 Flutter 项目

### 1. 创建项目

```bash
# 使用命令行创建项目
flutter create my_first_app

# 进入项目目录
cd my_first_app
```

### 2. 运行项目（iOS 模拟器）

#### 方法 A：使用命令行

```bash
# 列出可用的设备
flutter devices

# 启动 iOS 模拟器（如果没有运行）
open -a Simulator

# 运行 Flutter 应用
flutter run
```

#### 方法 B：使用 VS Code

- 打开项目文件夹
- 按 `F5` 或点击右上角的"运行"按钮
- 选择 iOS 模拟器

#### 方法 C：使用 Android Studio

- 打开项目
- 点击右上角的设备选择器
- 选择 iOS 模拟器
- 点击运行按钮

---

## 第六步：配置 iOS 开发证书（用于真机测试）

### 1. 注册 Apple Developer 账号（可选，真机测试需要）

- 访问 https://developer.apple.com/
- 注册账号（免费账号也可以进行真机测试，但功能有限）

### 2. 在 Xcode 中配置账号

- 打开 Xcode
- 进入 `Preferences` > `Accounts`
- 点击 "+" 添加 Apple ID
- 登录你的 Apple ID

### 3. 配置项目签名

- 在 Xcode 中打开项目：`open ios/Runner.xcworkspace`
- 选择 `Runner` 项目
- 进入 `Signing & Capabilities`
- 选择你的 Team（你的 Apple ID）
- Xcode 会自动生成开发证书

---

## 常见问题排查

### 问题 1：Flutter 命令未找到

```bash
# 检查 PATH 配置
echo $PATH

# 应该包含 Flutter 的 bin 目录
# 如果没有，重新配置 PATH（见第二步）
```

### 问题 2：iOS 模拟器无法启动

```bash
# 检查模拟器是否安装
xcrun simctl list devices

# 如果列表为空，需要安装模拟器
# 打开 Xcode > Preferences > Components
# 下载 iOS 模拟器
```

### 问题 3：CocoaPods 安装失败

```bash
# 如果遇到权限问题，使用 Homebrew 安装 Ruby
brew install ruby

# 然后使用新的 Ruby 安装 CocoaPods
gem install cocoapods

# 或者使用 Homebrew 直接安装 CocoaPods
brew install cocoapods
```

### 问题 4：网络问题（在中国大陆）

```bash
# 配置 Flutter 使用国内镜像
export PUB_HOSTED_URL=https://pub.flutter-io.cn
export FLUTTER_STORAGE_BASE_URL=https://storage.flutter-io.cn

# 将这两行添加到 ~/.zshrc 文件中，永久生效
```

---

## 验证安装完成

运行以下命令，确保所有检查都通过：

```bash
flutter doctor -v
```

**理想状态应该是：**
- ✅ Flutter 已安装
- ✅ Xcode 已安装并配置
- ✅ CocoaPods 已安装
- ✅ iOS 工具链正常
- ✅ IDE 已配置（VS Code 或 Android Studio）

---

## 下一步

安装完成后，你可以：
1. 阅读 [Flutter 官方文档](https://flutter.dev/docs)
2. 完成 [Flutter Codelabs](https://flutter.dev/docs/codelabs)
3. 开始开发你的 AI 面试官 iOS 应用！

---

## 相关文档

- [iOS 前端开发方案推荐指南](./IOS_DEVELOPMENT_GUIDE.md)
- [Flutter 学习计划](./FLUTTER_LEARNING_PLAN.md)

