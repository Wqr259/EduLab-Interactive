---
name: edu-math-video
description: Codex 根据题目截图或文字制作 math 无声动画讲解、字幕与 MP4。
---

由当前 Codex 会话读题，先解题、验算，结合 reference/ 下的学科解题和绘图说明设计分镜。
复制 template 到工作区 output 下的独立目录。改写题图、episode.json、script.json、storyboard.md 和 anim.js。
每个场景含 scene 和 lines，每行写 zh 中文字幕和可选 en 英文字幕。按 S.at(k, f) 对齐图形与字幕。
在副本运行 python build_audio.py 生成时间轴和 subtitles.srt，打开 index.html 验证。
运行 node render.mjs motion 和 node render.mjs stills auto 检查动作与布局，需要 MP4 时运行 node render.mjs video 2。
仅生成无声内容，跳过旧参考资料中的所有语音、密钥和音频步骤。
数学板书也可参照 lesson/examples 编写 lesson.json，执行 node lesson/scripts/make.mjs <lesson.json>，追加 --render 导出视频。
