# qunzi-report-film-skill

<p align="center">
  <strong>通用政企 / 国央企 / 产业园区 / 企业年终汇报片全流程交互式 Agent Skill</strong>
</p>

<p align="center">
  <a href="#快速安装"><img src="https://img.shields.io/badge/Agent_Skill-v1.1-E5C17B?style=flat-square" alt="Agent Skill v1.1" /></a>
  <a href="docs/showcase/demo_annual_report_720p.mp4"><img src="https://img.shields.io/badge/Demo_Video-720p_3min_MP4-1D4ED8?style=flat-square" alt="Demo Video" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-22C55E?style=flat-square" alt="MIT License" /></a>
</p>

> 只要你手头有**今年的文字汇报材料（或已写好的配音文字稿）**和**一批基础实拍素材**，装上这个 Skill 后，AI 会先主动发问定调、读完文字为你开出定制《原始素材准备清单》引导打包，再严格按「**已有配音稿拆解 / 仅原始材料梳理写稿**」二选一推进，完整跑通 **分镜方案 → 生图确认 → 即梦 `seedance2.0mini` 生视频 → 声学静音谷字幕对齐 → 国央企黑金无框 Remotion 剪辑 → 广播级动态 EQ 混音与硬检交付**。

---

## 一、成片视频案例参考与画面预览

### 1. 动图速览（8 大高光镜头节选）

<p align="center">
  <img src="docs/showcase/showcase_highlights.gif" alt="Annual Report Film Highlights" width="840" />
</p>

### 2. 完整 3 分钟参考成片（720p 压缩版，约 25 MB）

- **参考视频（完整 03:00 成片）**：[点击查看 / 下载 `demo_annual_report_720p.mp4`](docs/showcase/demo_annual_report_720p.mp4)
- **配套中文字幕**：[`demo_annual_report_720p.srt`](docs/showcase/demo_annual_report_720p.srt)
- **案例完整拆解说明**：[`examples/daju-opc-2026-case.md`](examples/daju-opc-2026-case.md)（虚拟案例：《大橘影视 OPC 社区 · 2026 年度工作汇报片》，`180.000s / 5,400 帧 / 96 BPM / I = -15.10 LUFS / LRA = 5.50 LU / 0 黑闪`）

---

### 3. 核心场景 1080p 剧照展示

| 黑金光纤宏观开篇（S01） | 六维全链路生态图谱（S05） |
| :---: | :---: |
| <img src="docs/showcase/still_01_intro.jpg" alt="Black-Gold Intro" width="440" /> | <img src="docs/showcase/still_02_ecomap.jpg" alt="Ecosystem Map" width="440" /> |
| **暗黑全息 3D 楼层剖面（S06）** | **真 3D 航拍环绕激光点云扫描（S15a）** |
| <img src="docs/showcase/still_03_holo3f.jpg" alt="Holographic 3F Cutaway" width="440" /> | <img src="docs/showcase/still_04_true3d_lake.jpg" alt="True 3D LiDAR Scan" width="440" /> |
| **360° 悬浮真 3D 文创古建资产（S15b）** | **鎏金荣耀殿堂 · 四大超级 KPI 卡拍落印（S21）** |
| <img src="docs/showcase/still_05_true3d_ip.jpg" alt="Floating 3D Assets" width="440" /> | <img src="docs/showcase/still_06_glory_kpi.jpg" alt="Glory Hall KPIs" width="440" /> |
| **3D 金属授牌 + 4 张仿真网络/电视新闻截图（S22）** | **跨省域五地市发光全息沙盘（S24）** |
| <img src="docs/showcase/still_07_news_plaques.jpg" alt="3D Plaques and Mock News Screenshots" width="440" /> | <img src="docs/showcase/still_08_sandtable.jpg" alt="5-City Sandtable" width="440" /> |
| **四阶运营闭环回流图 + 定制 3D 图标（S10）** | **四维能力向心汇聚架构图（S19）** |
| <img src="docs/showcase/still_09_ops_loop.jpg" alt="4-Stage Closed-Loop Ops Diagram" width="440" /> | <img src="docs/showcase/still_10_service_converge.jpg" alt="4-Pillar Converging Service Architecture" width="440" /> |

### 4. 全片 25 宫格高清视觉总览

<p align="center">
  <img src="docs/showcase/qa_grid_25.jpg" alt="25-Panel Full Film Overview" width="900" />
</p>

---

## 二、交互式制片全流程（先沟通、开清单、再开工）

本 Skill **不会**一上来瞎猜写稿或盲目烧积分生视频，而是按真实制片导演的协作节奏推进：

```mermaid
flowchart LR
    S0["阶段 0：主动发问定调\n汇报对象 · 场景 · 预算\n【二选一】已有配音稿 vs 仅原始材料"]
    S1["阶段 1：精读文字 → 开素材清单\n定制《原始素材准备清单》\n给出目录树引导用户打包交料"]
    S2["阶段 2：文案拆解 / 梳理写稿\n路径 A：尊重原稿拆镜提炼大字\n路径 B：主体升维写三幕口播稿"]
    S3["阶段 3：方案拍板 → 生图 → 生视频\n关键帧接触表确认\n即梦 Seedance 2.0 mini 影视大片"]
    S4["阶段 4：音频先行与静音谷对齐\n48kHz 洁净旁白 + 静音谷切字幕\n单一 BPM 三乐章交响 + 真实 SFX"]
    S5["阶段 5：黑金无框大屏 Remotion\n>=22px 字号 · 防抖计数器\n零黑闪扫屏 · 仿真新闻截图"]
    S6["阶段 6：分块渲染与广播级硬检\n--concurrency=4 分块压制\n动态 EQ 混音 · 25 宫格逐格终检"]

    S0 --> S1 --> S2 --> S3 --> S4 --> S5 --> S6
```

---

## 三、本 Skill 解决的核心工程痛点

1. **交互式启动与双路径分支**：开局主动问清「汇报给谁看」以及「已有配音逐字稿（路径 A）还是仅有原始年度总结材料（路径 B）」，读完文字后主动开具《原始素材准备清单》（活动照、财务/运营报表、专家照、反白 Logo、荣誉与媒体报道），引导用户一次打包到位。
2. **文案结构化拆解与写稿方法论**：内置 [`references/scriptwriting-and-structuring.md`](references/scriptwriting-and-structuring.md)，教会模型（含轻量快速模型如 DeepSeek Flash）跳出流水账，从运营/业务主体视角提炼生态图谱、闭环逻辑与标准服务包，按 `3.2–3.5 字/秒` 反推字数并消除口播与屏幕数字口径偏差。
3. **彻底摆脱廉价 PPT 模板感**：内置 [`templates/themeV2.ts`](templates/themeV2.ts) 与 [`templates/CinemaPrimitives.tsx`](templates/CinemaPrimitives.tsx)，采用曜石深蓝 + 拉丝香槟金 + 冰晶青（3D 专用）无框电影 HUD，废除灰网格、圆角玻璃框、刺眼白底图框与黑底字幕框；全片强制 **`0` 处 `<22px` 可读文字**，会议室后排一眼看清核心 KPI。
4. **防数字乱抖 + 防首帧 `0%` 穿帮 + 仿真新闻截图**：
   - `HeroCounter` 内置 `whiteSpace: "nowrap"` + `flexShrink: 0` + `tabular-nums`，彻底杜绝滚轮数字换行跳动乱抖；默认从目标值 `72%` 起跳落位，杜绝首帧 `0万 / +0% / 1:0.0` 穿帮；
   - [`templates/NewsScreenshotCard.tsx`](templates/NewsScreenshotCard.tsx) 提供开箱即用的仿真网络新闻网页与电视新闻截图卡片，搭配 3D 金属授牌显著提升汇报公信力。
5. **真 3D 立体视觉与即梦 `seedance2.0mini` 工作流**：内置 [`references/dreamina-seedance-guide.md`](references/dreamina-seedance-guide.md)，给出经实测验证的 `dreamina` CLI 生图（5.0 2K）与 `seedance2.0mini` 生视频命令模板，并用航拍激光扫描 + 暗黑展厅 360° 悬浮雕塑配方根治“3D 资产像 2D 贴纸”问题。
6. **声学静音谷字幕对齐、广播级动态 EQ 混音与一票否决硬门禁（v1.1 新增）**：
   - [`scripts/align_subs_acoustic.py`](scripts/align_subs_acoustic.py) 直接扫描 WAV 真实静音谷（`< -36 dB`）对齐句内字幕切点，并自动剥离行尾逗号/顿号/分号/句号；
   - [`scripts/render_chunks.py`](scripts/render_chunks.py) 以 `<=250` 帧分块 + `--concurrency=4` 稳定渲染防内存溢出；
   - [`scripts/mix_broadcast.py`](scripts/mix_broadcast.py) 对 BGM 做 `320Hz–3.4kHz` 人声中频动态避让，输出 `I ≈ -15 LUFS`、`LRA ≥ 5.0 LU`、`TP ≤ -1.0 dBTP`、`0` 黑闪成片，并自动生成 25 宫格质检图；
   - [`scripts/qa_final_video.py`](scripts/qa_final_video.py) 提供**一票否决成片终检门禁**，自动拦截静帧占比 `>15%` 的 PPT 化假视频、低码率静图压制、正片黑闪、`LRA < 4.5` 情绪死线、`0.1s` 零前奏直接开嗓及字幕行尾标点残留，任意一项 `FAIL` 强制阻断交付。
7. **关系图谱优先于纯文字罗列 + 定制 3×3 生图切图图标体系**：
   - 凡文案存在因果制约、闭环回流、向心汇聚、问题→破局映射等逻辑关系，一律绘制带方向箭头与流动光脉的 SVG 关系图谱（拒绝干瘪 1-2-3 文字列表）；
   - 配套 [`scripts/crop_icon_sheet.py`](scripts/crop_icon_sheet.py) 将批量生成的黑底 3×3 奢华 3D 浮雕图标精灵图自动居中裁切并平滑去黑底透明化，嵌在图谱节点强化大屏视觉记忆。

---

## 四、快速安装

### 1. 安装到 `dsh`（DeepSeek Harness）
```bash
git clone https://github.com/ximitong753951-create/qunzi-report-film-skill.git ~/.dsh/skills/annual-report-film
```

### 2. 安装到通用 Agent Skills 目录（Antigravity / Claude Code / Codex 等）
```bash
git clone https://github.com/ximitong753951-create/qunzi-report-film-skill.git ~/.agents/skills/annual-report-film
```

### 3. 前置环境建议
- **Node.js 18+**（用于 Remotion 工程渲染）
- **Python 3.9+** + `numpy`、`soundfile`、`Pillow`（用于静音谷字幕对齐、动态 EQ 混音与 25 宫格质检）
- **FFmpeg / FFprobe**（支持 `libx264`、`ebur128`、`blackdetect`）
- **即梦 CLI (`dreamina`)**（可选，推荐用于生图与 `seedance2.0mini` 图生视频；也可替换为其他视频生成工具）

---

## 五、快速上手示例

安装好 Skill 后，只需对你的 Agent 说：

```text
请加载 annual-report-film skill，我想做一条 2026 年度工作汇报片。请先向我提问了解背景和文案现状，再告诉我需要准备哪些素材。
```

Agent 会立刻按 **阶段 0（问汇报对象 + 已有配音稿 / 仅原始材料二选一）→ 阶段 1（读完文字开具《原始素材准备清单》与目录结构）→ 阶段 2–6** 一步步带你完成从零到广播级成片的全过程。

---

## 六、仓库目录结构

```text
qunzi-report-film-skill/
├── SKILL.md                                # Skill 主入口（交互式六阶段总纲）
├── README.md                               # 项目说明、图文与视频案例参考
├── LICENSE                                 # MIT 开源协议
├── references/
│   ├── onboarding-and-checklist.md         # 阶段 0 主动发问清单 + 阶段 1 《原始素材准备清单》与打包目录树
│   ├── scriptwriting-and-structuring.md    # 路径 A（原稿拆解）与路径 B（原始材料梳理写稿）方法论
│   └── dreamina-seedance-guide.md          # 即梦 CLI 5.0 2K 生图与 seedance2.0mini 生视频配方
├── templates/
│   ├── themeV2.ts                          # 国央企黑金科技 + 冰晶青色板与安全区常量
│   ├── CinemaPrimitives.tsx                # 零黑闪 ShotLayer、光学扫屏、防抖动防 0% HeroCounter
│   └── NewsScreenshotCard.tsx              # 仿真网络新闻网页 / 电视新闻截图组件
├── scripts/
│   ├── align_subs_acoustic.py              # 声学静音谷字幕对齐 + 自动去行尾标点脚本
│   ├── audit_remotion.py                   # >=22px 字号、nowrap 与静态资源自动化门禁
│   ├── crop_icon_sheet.py                  # 黑底 3×3 定制 3D 图标自动居中裁切去底脚本
│   ├── render_chunks.py                    # <=250 帧 --concurrency=4 防崩溃分块渲染器
│   ├── mix_broadcast.py                    # 320Hz–3.4kHz 动态 EQ 广播混音 + ebur128 + 25 宫格
│   └── qa_final_video.py                   # v1.1 一票否决成片终检门禁（静帧/码率/黑闪/LRA/起势/字幕）
├── examples/
│   └── daju-opc-2026-case.md               # 官方虚拟参考案例全案拆解
└── docs/showcase/
    ├── demo_annual_report_720p.mp4         # 完整 3 分钟 720p 参考成片（25 MB）
    ├── demo_annual_report_720p.srt         # 配套中文字幕
    ├── showcase_highlights.gif             # 8 镜头高光动图预览
    ├── qa_grid_25.jpg                      # 全片 25 宫格视觉总览
    └── still_01..10_*.jpg                  # 10 张 1080p 核心场景高清剧照
```

---

## License

[MIT License](LICENSE)
