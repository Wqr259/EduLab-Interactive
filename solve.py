"""Open an interactive Codex session with a local exercise image."""
from pathlib import Path
import shutil
import subprocess
import sys


def main():
    codex = shutil.which("codex.exe") or shutil.which("codex")
    if not codex:
        sys.exit("请先安装 Codex CLI。")
    args = [codex, "-c", 'forced_login_method="chatgpt"', "-c", 'model_provider="openai"']
    status = subprocess.run([*args, "login", "status"], capture_output=True, text=True)
    if status.returncode or "Logged in using ChatGPT" not in status.stdout + status.stderr:
        sys.exit("请通过 codex login 登录 ChatGPT 后再试。")

    filename = sys.argv[1] if len(sys.argv) > 1 else ""
    if not filename:
        from tkinter.filedialog import askopenfilename
        filename = askopenfilename(title="选择题目截图", filetypes=[("题目图片", "*.png *.jpg *.jpeg *.webp")])
    if not filename:
        return 0
    image = Path(filename).resolve()
    if not image.is_file() or image.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
        sys.exit("请选择 PNG、JPG 或 WebP 格式的题目图片。")
    prompt = "请按工作区 AGENTS.md 解答图片中的题目，生成无配音互动图文网页并验证，给出答案和文件链接。"
    return subprocess.call([*args, "--image", str(image), "--", prompt], cwd=Path(__file__).resolve().parent)


if __name__ == "__main__":
    sys.exit(main())
