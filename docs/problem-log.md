# 全流程踩坑日志

## 环境搭建

### conda 路径配置
- **问题**：conda 默认 pkgs/envs 路径分散在 C 盘和 D 盘，`.condarc` 中 `--remove` 无法删除内置默认路径
- **解决**：手动编辑 `.condarc`，只保留自定义路径（如 `D:\conda_envs`）；C 盘默认路径仅作为兜底只读目录

### Node.js 识别失败
- **问题**：conda 激活后 `node -v` 报错 "无法识别"
- **原因**：系统安装的 Node.js 未写入 conda 环境 PATH
- **解决**：`conda install -c conda-forge nodejs` 在 basic3106 环境内安装 Node

### matlabengine 安装
- **必须版本匹配**：`matlabengine==25.2.2` 对应 MATLAB R2025b
- 安装前确认 conda 环境已激活，Python 版本 3.10

---

## MCP 通信

### MCP 不显示在 VS Code
- **问题**：配置写入了 `C:\Users\<用户名>\.vscode\mcp.json`，但 MCP 面板看不到 MATLAB
- **原因**：VS Code 用户级 MCP 配置路径是 `%APPDATA%/Code/User/mcp.json`，不是 `.vscode` 目录
- **解决**：将配置写入正确路径，或通过 Command Palette → "MCP: Open User Configuration" 打开

### Cline 与 Copilot 配置格式不同
- Copilot 用 `"servers"` 作为顶层 key
- Cline 用 `"mcpServers"` 作为顶层 key，路径文件也不同
- 两套配置需分别维护

### 中文路径报错
- MATLAB `saveas` 接收 Windows 反斜杠路径时可能解析失败
- **解决**：Python 侧统一 `path.replace('\\', '/')` 转为正斜杠

---

## MATLAB 引擎

### 冷启动超时
- **问题**：首次调用工具时 `matlab.engine.start_matlab()` 需 10-30 秒，MCP 客户端可能超时断开
- **解决**：使用懒加载模式（`_get_engine()`），并在 Cline 配置中将 `timeout` 设为 120 秒

### 双 MATLAB 实例
- 官方 MCP Server 和自定义 Python MCP 各启动一个 MATLAB 进程
- 每个实例约 1-2 GB 内存
- **优化**：内存紧张时可仅启用自定义 Python MCP（牺牲官方代码分析功能）

### `eng.run()` 不存在
- MATLAB Engine for Python 没有 `run()` 方法
- **正确用法**：`eng.eval(f"run('{script_name}')", nargout=0, ...)`

### `eng.who()` 返回值类型
- 返回 MATLAB 字符串数组对象，不能直接用 Python 的 `str.join()`
- **正确用法**：`list(eng.who(nargout=1))`

---

## 帧匹配算法

### 非整数帧率换算偏移
- 60.157fps 等非整数帧率，长时间线累积会导致帧序号→时间码换算误差
- **解决**：以实际导出帧率为准，PR 时间轴设置与导出设置严格一致

### 无完美匹配帧
- 含随机元素（花瓣、水波反光、粒子）的动漫素材不存在 MSE=0 的帧
- **解决**：调整 MSE 阈值（<5.0）+ SSIM > 0.95 双重判定，配合 ORB 可视化人工确认

### PR 导出压缩导致 MSE 偏移
- PR 导出 PNG 时如有质量压缩设置，像素值会轻微偏移，导致 MSE 偏高
- **解决**：导出 PNG 时确认"最高渲染质量"，不要勾选任何压缩选项

---

## 性能优化

### 大批量帧处理
- 10 秒 60fps = 600 帧，一次性加载全部到 MATLAB 内存可能 OOM
- **解决**：分 2 批处理，每批 300 帧

### MCP 服务精简
- 两个 MCP + 两个 MATLAB 实例 ≈ 4GB 内存占用
- **优化方案**：仅用自定义 Python MCP，移除官方二进制服务
