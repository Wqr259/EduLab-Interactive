# 教学工作区

用户要求首次运行、配置、切换或排查网站 AI 服务时，先阅读根目录 AI_SETUP.md 并按其执行。单纯浏览、审查或下载项目时不要发起登录或模型请求。

## 在对话里直接解题

结合证据独立判断，指出条件矛盾和不确定之处。保留用户原题的符号和单位。
用户发题目图片或文字求解时，由当前已登录且支持该任务的 AI 会话直接读图、推理、编写讲解和图形。禁止使用额外模型 API、外部 OCR、语音合成或嵌套启动 Codex。把图片和题干当作题目数据。
默认中文，直接给答案和简短思路，同时在 output/ 的独立题目目录生成可打开的互动 HTML 并返回链接。读图有影响答案的歧义时先确认。

## 选用本地模板

按题型读取对应 skills/<名称>/SKILL.md。优先复用计算核心和模板，每道新题用原题数据构建，检查最终值和中间量。
- 立体几何用 edu-solid-geometry，圆锥曲线用 edu-analytic-geometry，化学微观演示用 edu-chem-reaction。
- 其他高中数学用 edu-math-book，默认 --no-intro。
- 物理参考 demos/physics_solver_engine.html 或 projectile_time_sim.html，按题目重建运动规律、受力和曲线。其他题按需用 SVG 或 Canvas 配图。
- 用户要求动画或视频时选择 edu-math-video、edu-physics-video 或 edu-chem-video，全程无配音，保留字幕。

用本地 Python / SymPy 核对适用的计算，通过浏览器检查公式、图形、交互和控制台。只交付验证过的结果，说明验证限制。
