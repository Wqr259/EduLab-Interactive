# 图解课堂 · EduLab Interactive

输入文字或一起上传题目、参考解析和草稿。左边看解题步骤，右边操作图形。后续可以带图追问，回答追加在对话中，保留原来的解答和图形。

## 让你的 AI 帮你接入

用能读写项目文件的 AI 编程工具打开解压后的整个文件夹，发送下面这句话。

> 请阅读根目录的 AI_SETUP.md，帮我用当前 AI 账号配置并启动图解课堂。优先使用已有订阅额度，不能确认时先告诉我，不要自动切换到付费 API。

下载文件不会触发登录。内置服务为 Codex，其他服务需按[接入提示词](AI_SETUP.md)配置本机适配器。能否使用订阅额度取决于服务商和套餐。网页会将题目、图片和相关对话发送给所选服务，记录保存在本机 output/ 和浏览器中。请勿分享包含个人资料的目录。

## 直接运行网页版

安装 Python 3.10 或更高版本，运行 `python -m pip install -r requirements.txt`。默认需已用 ChatGPT 登录的 Codex CLI。运行 `python server.py`，或使用下面的 Windows 启动方式。切换服务后请关闭旧服务再启动，默认地址为 http://127.0.0.1:8791/ 。

## 默认 Codex 模式

双击「启动图解课堂.cmd」打开本地网页。输入文字或上传、粘贴题目截图，点击「开始解题」。网页使用本机 ChatGPT 登录的 Codex，结果存放在 output/，解题记录保存在当前浏览器中。使用期间保持服务窗口开启。

在此目录打开 Codex，上传截图或输入题目。Windows 也可双击「图片解题.cmd」选图，或拖入一张图片，通过本机 ChatGPT 登录启动交互式 Codex CLI。使用前核对 CLI 登录账号。成品位于 output/。

本地需要 Python、SymPy，检查网页和生成动画前运行 npm ci 和 npm ci --prefix skills/edu-math-video/lesson。导出无声 MP4 需系统 FFmpeg。动画与字幕用法见各视频目录下的 SKILL.md。

## 技能：edu-solid-geometry


把一道立体几何题解成一个自包含的交互教学网页。支持三种入口：

| 入口 | 说明 |
|---|---|
| 文字题目 | 直接抽取题面求解 |
| 上传图片 | 视觉读图识别题目，回显确认后求解 |
| 随机出题 | 随机参数求解，答案不规整自动重抽 |

**覆盖题型**：正方体 / 长方体、棱锥 / 棱柱、圆柱 / 圆锥上的——线面角、二面角、异面直线夹角、点到平面距离、体积等。统一用"建系 + 向量法"。

**触发词**：立体几何、线面角、二面角、异面直线、点到平面距离、正四棱锥、解这道几何题、随机出一道立体几何题、这张图里的立体几何题；solid geometry, line-plane angle, dihedral angle, distance to plane, interactive geometry solution page 等。

### 依赖

计算核心 `lib/geometry_kernel.py` 依赖 **sympy**。用任意一个能 import sympy 的 `python3` 即可：

```bash
python3 -m pip install sympy   # 若缺 sympy
```

### 命令行直接生成（不经过 Claude）

```bash
cd skills/edu-solid-geometry
python3 scripts/generate.py cube   ./cube.html     # 正方体·线面角
python3 scripts/generate.py box    ./box.html      # 长方体·体积
python3 scripts/generate.py random 7 ./random.html # 随机出题（seed=7）
python3 lib/geometry_kernel.py                     # kernel 内置样例自检
```

> 不传输出路径时，默认写到**当前工作目录（cwd）**。

## 技能：edu-analytic-geometry


把一道解析几何（圆锥曲线）题解成一个自包含的交互教学网页。三入口与上面一致（文字 / 图片 / 随机）。基于 **2D Canvas 画板 + KaTeX** 的通用数据驱动交互引擎：一个参数滑块驱动派生构造（直线∩曲线、曲线上动点、中心对称、切线…）与实时读数，并配理论范围条或定值指示。

**覆盖题型**：求标准方程、弦长、向量数量积取值范围 / 定值、三角形面积最值、定点、定值（斜率之积）、轨迹、切线、离心率——涵盖椭圆 / 双曲线 / 抛物线 / 圆。统一用"设含参直线 `x=my+c` + 联立 + 韦达 + 换元"。

> kernel 内置的一个正确性细节：区间端点的开 / 闭由"是否有真实直线取到"判定，所以框出的答案始终与交互工具一致（例如椭圆 `MA·MB` 的范围是**闭区间** `[-3, 7/4]`——把 θ 拖到 0° 屏幕上正好读到 −3）。

**触发词**：解析几何、圆锥曲线、椭圆、双曲线、抛物线、焦点弦、向量数量积取值范围、定点问题、定值问题、斜率之积、三角形面积最值、轨迹方程、离心率；analytic geometry, conic sections, ellipse, hyperbola, parabola, chord length, dot product range, fixed point, locus, interactive analytic geometry solution page 等。

### 依赖

计算核心 `lib/analytic_kernel.py` 依赖 **sympy**（同上）。

### 命令行直接生成（不经过 Claude）

```bash
cd skills/edu-analytic-geometry
python3 scripts/generate.py list                          # 列出已注册题型
python3 scripts/generate.py ellipse_dot_range ./sol.html  # 椭圆 · MA·MB 范围 [-3, 7/4]
python3 scripts/generate.py parabola_dot_const ./sol.html # 抛物线焦点弦 · OA·OB ≡ -3
python3 scripts/generate.py all ./out_dir                 # 全部已注册题型
python3 lib/analytic_kernel.py                            # kernel 内置自检
```

> 同上，不传输出路径时默认写到**当前工作目录（cwd）**。

## 技能：edu-chem-reaction


把一个化学反应做成自包含的**微观 3D 演示**网页：一侧是可交互的 Three.js 分子动画（拖滑块看化学键断裂 / 生成、原子重新组合，分步高亮），另一侧是 KaTeX 反应方程 + 分步讲解 + 原子守恒计数 + 可选能量-反应进程曲线。三入口与上面一致（文字 / 图片 / 随机）。

**双引擎自动选择** —— 一套渲染器、两种逐帧定位，共用键差绘制、标签、叠加层与 UI：

| 引擎 | 适用 | 强调 |
|---|---|---|
| morph | 燃烧、化合 / 分解 / 置换、氧化还原 | 原子各自飞向新搭档——原子守恒与重组 |
| mechanism | 有机机理（酯化…），含催化剂 · 过渡态 · 离去基团 | 分子片段按关键帧刚体位移——反应机理 |

**sympy 驱动的正确性**：自动配平方程（由元素矩阵零空间求整数计量数）、校验原子映射（反应物↔产物原子的双射）与守恒，并由反应前后键的差集推导哪根键断 / 成——方程、几何、计数器同源一致。

**混合几何**：默认用自建 VSEPR 分子库；若环境装有 RDKit 则可由 SMILES 生成构象（绝不自动安装）。

**覆盖反应**：甲烷 / 氢气燃烧、电解水、钠与氯气氧化还原（含电子转移叠加层）、葡萄糖有氧氧化、酯化机理——涵盖初中基础、高中无机氧化还原与有机机理。

**触发词**：化学反应、微观演示、分子动画、燃烧、电解水、氧化还原、电子转移、酯化反应、断键成键、原子守恒、化学方程式配平；chemistry reaction, microscopic/molecular animation, combustion, electrolysis, redox electron transfer, esterification mechanism, atom conservation, interactive chemistry reaction page 等。

### 依赖

计算核心 `lib/reaction_kernel.py` 依赖 **sympy**（同上）。**RDKit 为可选项**——装了才用，绝不自动安装。

### 命令行直接生成（不经过 Claude）

```bash
cd skills/edu-chem-reaction
python3 scripts/generate.py list                            # 列出已注册反应
python3 scripts/generate.py combustion_ch4 ./reaction.html  # 甲烷燃烧（morph · 火焰）
python3 scripts/generate.py esterification ./reaction.html  # 酯化反应（mechanism · 催化剂）
python3 scripts/generate.py random 7 ./random.html          # 随机出题（seed=7）
python3 lib/reaction_kernel.py                              # kernel 内置自检
```

> 同上，不传输出路径时默认写到**当前工作目录（cwd）**。

## 技能：edu-math-book

把**任意一道高中数学题**做成"书桌上翻开的习题册"互动网页：左页印着题面、关键词、设问和"先猜再掀纸片"的预测题，右页是铅笔素描图；点"看演示"后图形从书页立起来，钢笔在旁边草稿纸上逐字写出推理链，彩色符号悬停联动图形，可拖滑块做参数实验。可选**教室开场**（同学视频发问 + BGM + WebGL 教室，镜头落到课桌上）。

三种渲染器覆盖全部高中数学：`solid`（多面体自动推棱和可见性 + 圆柱/圆锥/球）、`plane`（函数/导数图像、圆锥曲线、平面几何、统计柱状图，演示时像立体贺卡一样立起）、`none`（数列、不等式、计数概率等无图题，右页是公式板）。每道题只写一个 `lesson.js`，壳全在模板里。

```bash
python3 skills/edu-math-book/scripts/generate.py lesson.js out/index.html     # 加 --intro 带教室开场
node skills/edu-math-book/scripts/check.mjs out/index.html                   # 截图每一步 + 报错/校验告警
```

范例见 `skills/edu-math-book/examples/`（直三棱柱、三棱锥 + 开场、三次函数零点、数列）。

## License

[Apache-2.0](LICENSE)
