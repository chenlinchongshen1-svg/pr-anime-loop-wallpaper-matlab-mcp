# pr-anime-loop-wallpaper-matlab-mcp

> PR 动漫循环视频无缝壁纸全自动化工作流 —— 基于 MCP 协议打通 VS Code AI 与 MATLAB，全自动批量帧相似度匹配，无需人工逐帧对比。

## 解决什么问题？

WeTab 等浏览器动态壁纸在循环播放时，首尾帧不重合会产生**肉眼可见的闪烁跳变**。传统做法是人工逐帧对比找到循环点，一部 10 秒 60fps 的动漫片段有 600 帧，手动比对极其耗时。

本项目将整条链路自动化：

```
PR 帧导出 → VS Code AI 操控 MATLAB 匹配 → 输出时间码 → PR 裁剪 → 壁纸导出
```

## 工作流全景

```
┌──────────────────────────────────────────────────────────────┐
│  ① Premiere Pro                                              │
│     导出区间 PNG 序列帧 + 单张基准参考帧                        │
│                          ↓                                    │
│  ② VS Code (Copilot / Cline)                                 │
│     AI Agent 读取 ai_prompt.txt，生成 MATLAB 匹配脚本          │
│                          ↓                                    │
│  ③ MCP 双服务器                                              │
│     ┌─ matlab (官方) ──── 代码检查 + 脚本执行                  │
│     └─ matlab-custom ─── 变量读取 + 图表保存 + 工作区清理       │
│                          ↓                                    │
│  ④ MATLAB R2025b                                              │
│     MSE 初筛 → SSIM 二次校验 → ORB 可视化 → 输出最优帧序号       │
│                          ↓                                    │
│  ⑤ Premiere Pro                                              │
│     帧序号→时间码换算 → 裁剪冗余循环段                          │
│                          ↓                                    │
│  ⑥ H.264 无音频壁纸导出 → WeTab 无缝循环播放                    │
└──────────────────────────────────────────────────────────────┘
```

## 目录结构

```
pr-anime-loop-wallpaper-matlab-mcp/
├── README.md                        # 项目文档（本文件）
├── matlab/
│   ├── frame_match.m                # 帧相似度匹配脚本（AI 生成）
│   ├── ai_prompt.txt                # 生成 MATLAB 代码的完整 AI 提示词
│   └── algorithm_compare.md         # MSE/SSIM/ORB 算法对比与选型
├── mcp-config/
│   ├── matlab_custom_mcp.py         # Python 自定义 MCP 服务脚本
│   ├── vscode-copilot-mcp.json      # VS Code Copilot MCP 配置模板
│   └── cline-mcp-settings.json      # Cline (Claude Dev) 配置模板
├── pr-guide/
│   ├── pr-workflow.md               # PR 完整剪辑导出操作步骤
│   └── export-setting.png           # PR 帧导出 / 壁纸导出参数截图
└── docs/
    └── problem-log.md               # 全流程踩坑解决方案日志
```

## 前置环境

| 组件 | 版本 | 说明 |
|------|------|------|
| MATLAB | R2021a+ (推荐 R2025b) | 含 Image Processing Toolbox，加入系统 PATH |
| Python | 3.10 | conda 虚拟环境 |
| conda | Miniconda / Anaconda | 环境名 basic3106 |
| Node.js | — | conda 环境内安装 (`conda install -c conda-forge nodejs`) |
| VS Code | — | 安装 GitHub Copilot Chat 或 Cline 扩展 |
| Adobe Premiere Pro | — | 用于帧导出与最终壁纸编码 |

### Python 依赖

```bash
conda activate basic3106
pip install matlabengine==25.2.2
pip install mcp
```

## 快速开始

### 1. 下载官方 MATLAB MCP Server

从 [MathWorks/matlab-mcp-server](https://github.com/matlab/matlab-mcp-server/releases/latest) 下载 `matlab-mcp-server-windows-x64.exe`。

### 2. 配置 MCP 服务器

将 `mcp-config/` 下的配置模板合并到对应客户端：

| 客户端 | 配置路径 |
|--------|---------|
| VS Code Copilot | `%APPDATA%/Code/User/mcp.json` |
| Cline | `%APPDATA%/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json` |

配置中的路径占位符 `<...>` 替换为实际安装路径。

### 3. PR 导出帧

参考 [pr-guide/pr-workflow.md](pr-guide/pr-workflow.md) 完成：
- PNG 序列帧导出（1920×1080，最高质量，无音频）
- 基准参考帧单独导出

### 4. AI 生成匹配脚本

将 [matlab/ai_prompt.txt](matlab/ai_prompt.txt) 的内容粘贴给 VS Code Copilot 或 Cline：

> "请根据这个提示词生成完整的 MATLAB 帧匹配脚本"

AI 将通过 MCP 自动调用 MATLAB 生成、调试、运行代码。

### 5. PR 裁剪 + 壁纸导出

MATLAB 返回最优匹配帧编号 → 换算 PR 时间码 → 裁剪冗余片段 → H.264 无音频导出 → WeTab 应用。

## MCP 工具清单

### 官方服务器 (matlab)

| 工具 | 功能 |
|------|------|
| `detect_matlab_toolboxes` | 列出已安装工具箱及版本 |
| `check_matlab_code` | 静态代码分析（风格、潜在错误、性能）|
| `evaluate_matlab_code` | 执行 MATLAB 代码字符串 |
| `run_matlab_file` | 运行 .m 脚本文件 |
| `run_matlab_test_file` | 运行 MATLAB 单元测试 |

### 自定义服务器 (matlab-custom)

| 工具 | 功能 | 本场景用途 |
|------|------|-----------|
| `execute_matlab_code` | 执行 MATLAB 代码，工作区持久保留 | 分步调试匹配算法 |
| `run_m_script` | 运行 .m 脚本，自动切换工作目录 | 一键执行 frame_match.m |
| `get_workspace_vars` | 查看工作区变量 | 查看匹配结果矩阵 |
| `clear_workspace` | 清空工作区 | 切换素材时重置状态 |
| `save_current_figure` | 保存 Figure 为 PNG/JPG/FIG | 导出 ORB 匹配图、热力图 |

## 匹配算法选型

```
MSE 均方误差 → 批量初筛，快速排除 95% 差异帧 (O(n))
      ↓ Top 5
SSIM 结构相似性 → 二次校验，区分发丝/水纹/配饰结构差异
      ↓ 最优
ORB + 热力图 → 可视化验证匹配区域空间分布
```

详见 [matlab/algorithm_compare.md](matlab/algorithm_compare.md)。

## 场景局限

含**随机漂浮花瓣、动态水面反光、粒子特效**的动漫素材**不存在 MSE=0 的完美匹配帧**。此时调整策略：
- MSE 阈值宽松 (< 5.0) + SSIM > 0.95 双重判定
- ORB 特征匹配图人工确认

## 常见问题

### MCP 不显示

- 确认配置文件路径正确（VS Code 用户级是 `%APPDATA%/Code/User/mcp.json`，不是 `.vscode/mcp.json`）
- 确认 MATLAB 在系统 PATH 中
- 重启 VS Code

### 自定义 MCP 首次调用超时

MATLAB 引擎首次启动需 10-30 秒。在 Cline 配置中将 `timeout` 设为 120。

### 非整数帧率换算

部分素材 60.157fps 等非整数帧率，长期线累积偏移。确保 PR 时间轴与导出帧率严格一致。

### 双 MATLAB 内存占用

两个 MCP 服务器各启动一个 MATLAB 实例 (~2GB 每个)。内存紧张时可在配置中仅保留 `matlab-custom`。

### 更多问题

见 [docs/problem-log.md](docs/problem-log.md) 完整踩坑日志。

## 许可

MIT License — 可自由商用、二次修改分发。
