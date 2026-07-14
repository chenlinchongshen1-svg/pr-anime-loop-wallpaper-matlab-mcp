"""
MATLAB Custom MCP Server
扩展官方 MATLAB MCP Server 未覆盖的功能：
- 直接执行 MATLAB 代码（工作区变量持久保留）
- 运行 .m 脚本（自动切换工作目录）
- 查看/清空工作区变量
- 保存 Figure 为图片
"""
from mcp.server.fastmcp import FastMCP
import matlab.engine
import io
import os

# 懒加载：MCP 启动时不立即拉起 MATLAB，首次调用工具时才启动
_eng = None

def _get_engine():
    """获取或创建 MATLAB 引擎实例（懒加载）"""
    global _eng
    if _eng is None:
        _eng = matlab.engine.start_matlab("-nodesktop -nosplash")
    return _eng


mcp = FastMCP("MATLAB-Custom-Tools")


@mcp.tool()
def execute_matlab_code(code: str) -> str:
    """
    直接执行 MATLAB 代码片段，工作区变量持久保留。
    适用于：计算、绘图、变量赋值等交互式操作。
    注意：代码在同一个 MATLAB 会话中运行，之前定义的变量仍然存在。
    """
    try:
        eng = _get_engine()
        out_buf = io.StringIO()
        err_buf = io.StringIO()
        eng.eval(code, nargout=0, stdout=out_buf, stderr=err_buf)

        result = out_buf.getvalue()
        err_msg = err_buf.getvalue()
        if err_msg:
            result += "\n[警告/错误]\n" + err_msg

        return result.strip() or "✅ 执行完成，无输出"
    except Exception as e:
        return f"❌ 执行失败: {str(e)}"


@mcp.tool()
def run_m_script(file_path: str) -> str:
    """
    运行指定路径的 .m 脚本文件。
    自动切换 MATLAB 工作目录到脚本所在文件夹。
    返回控制台输出和错误信息。
    """
    if not file_path:
        return "❌ 请提供脚本路径"

    if not os.path.isfile(file_path):
        return f"❌ 文件不存在: {file_path}"

    if not file_path.lower().endswith(".m"):
        return f"❌ 不是 .m 文件: {file_path}"

    try:
        eng = _get_engine()
        folder = os.path.dirname(file_path) or "."
        script_name = os.path.splitext(os.path.basename(file_path))[0]

        # 切换到脚本所在目录
        eng.cd(folder, nargout=0)

        out_buf = io.StringIO()
        err_buf = io.StringIO()
        # 使用 eval + run 命令执行脚本
        eng.eval(f"run('{script_name}')", nargout=0,
                 stdout=out_buf, stderr=err_buf)

        result = out_buf.getvalue()
        err_msg = err_buf.getvalue()
        if err_msg:
            result += "\n[警告/错误]\n" + err_msg

        return result.strip() or "✅ 脚本运行完成，无控制台输出"
    except Exception as e:
        return f"❌ 运行失败: {str(e)}"


@mcp.tool()
def get_workspace_vars() -> str:
    """
    查看当前 MATLAB 工作区中所有变量名。
    返回变量名列表，便于了解当前会话状态。
    """
    try:
        eng = _get_engine()
        raw_vars = eng.who(nargout=1)
        # who() 返回 MATLAB 字符串数组，需转为 Python list
        vars_list = list(raw_vars) if raw_vars else []

        if not vars_list:
            return "📭 当前工作区为空"

        lines = ["📋 工作区变量:"]
        for i, v in enumerate(vars_list, 1):
            lines.append(f"  {i}. {v}")
        return "\n".join(lines)
    except Exception as e:
        return f"❌ 读取失败: {str(e)}"


@mcp.tool()
def clear_workspace() -> str:
    """
    清空当前 MATLAB 工作区的所有变量（相当于执行 clear all）。
    适用于开始全新计算前清理状态。
    """
    try:
        eng = _get_engine()
        eng.eval("clear all", nargout=0)
        return "🧹 工作区已清空"
    except Exception as e:
        return f"❌ 清空失败: {str(e)}"


@mcp.tool()
def save_current_figure(save_path: str) -> str:
    """
    保存当前 MATLAB Figure 窗口为图片文件。
    支持格式：.png / .jpg / .fig
    注意：需要先通过绘图命令（如 plot, surf 等）生成 Figure。
    """
    if not save_path:
        return "❌ 请提供保存路径"

    ext = os.path.splitext(save_path)[1].lower()
    if ext not in (".png", ".jpg", ".jpeg", ".fig"):
        return "❌ 不支持的格式，请使用 .png / .jpg / .fig"

    try:
        eng = _get_engine()
        # Windows 路径转正斜杠，MATLAB 才能正确解析
        safe_path = save_path.replace("\\", "/")
        eng.saveas(eng.gcf(), safe_path, nargout=0)
        return f"🖼️ 图片已保存到: {save_path}"
    except Exception as e:
        return f"❌ 保存失败: {str(e)}"


if __name__ == "__main__":
    mcp.run()
