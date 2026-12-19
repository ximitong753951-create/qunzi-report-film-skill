# 阶段 3 参考：即梦 CLI（Dreamina + Seedance 2.0 mini）影视生图生视频指南

本指南提供经验证的即梦 CLI 命令模板与四大防翻车视觉提示词配方（若用户选用其他图生视频工具，可保留提示词方法论、替换对应 CLI）。

---

## 一、预算检查与核心命令模板

### 1. 动手前先查余额并报预算
```bash
dreamina user_credit
```
向用户汇报本片所需关键帧数量（通常 10–14 张 2K）与视频条数（通常 12–16 条 6–8s）及预计积分，经确认后再**每批 3–4 条**分批提交。

### 2. 生图（`2K` · `16:9` 纯净无字关键帧）
```bash
dreamina text2image \
  --prompt="<电影摄影构图提示词，严禁出现任何文字、LOGO、水印>" \
  --model_version=5.0 \
  --ratio=16:9 \
  --resolution_type=2k \
  --poll=120
```

### 3. 图生视频（首选，强制 `seedance2.0mini` · `720p` · `16:9`）
```bash
dreamina image2video \
  --image="./assets/images/IMG-01.jpg" \
  --prompt="<稳定电影运镜：缓慢推进 / 45度平滑环绕 / 航拍缓缓拉升，无畸变、无文字>" \
  --model_version=seedance2.0mini \
  --ratio=16:9 \
  --video_resolution=720p \
  --duration=6 \
  --poll=180
```
- `--duration` 在 `seedance2.0mini` 下支持 **`4–15` 秒**；普通实景/科技镜头建议 `6` 秒，开篇宏观镜、真 3D 绕飞与结尾航拍拉升建议 `8` 秒。
- 无底图纯特效镜头可使用文生视频：
  ```bash
  dreamina text2video \
    --prompt="<电影运镜提示词>" \
    --model_version=seedance2.0mini \
    --ratio=16:9 \
    --video_resolution=720p \
    --duration=6 \
    --poll=180
  ```

### 4. 异步查询与下载
若 `--poll=180` 后返回 `gen_status=querying`，记录 `submit_id` 并执行：
```bash
dreamina query_result --submit_id="<submit_id>" --download_dir="./assets/videos"
```
只有当 `gen_status=success` 才视为完成。若首次使用返回 `AigcComplianceConfirmationRequired`，提醒用户在即梦 Web 端用 `seedance2.0mini` 完成一次合规确认后重试。

---

## 二、四大高难镜头提示词防翻车配方

### 配方 1：真 3D 数字资产展示（彻底告别“2D 屏幕贴纸感”）
- **错误写法**：`an artist looking at 3D models on a computer monitor grid`（极易生成扁平 2D 网格图）。
- **正确写法 A（实景激光扫描）**：
  `Cinematic 45-degree aerial orbital drone shot slowly circling a tranquil Chinese lakeside architectural landmark at twilight, a sweeping translucent ice-cyan volumetric LiDAR laser scan wave transforming the real pavilion and landscape into glowing high-density 3D point cloud and wireframe mesh, realistic depth of field, anamorphic lens, ultra-detailed, zero text`
- **正确写法 B（暗黑展厅悬浮 3D 实体）**：
  `Dark obsidian museum exhibition hall, volumetric warm champagne-gold and ice-cyan spotlights illuminating a photorealistic 3D ancient Chinese wooden pavilion and celadon porcelain sculpture floating in mid-air, smoothly rotating 360 degrees with subtle holographic wireframe-to-PBR material transition, cinema camera slow orbital push-in, zero text, zero flat screens`

### 配方 2：暗黑全息 3D 楼层剖面（替代刺眼白底平面图）
- **正确写法**：
  `Isometric cutaway architectural visualization of a modern 3-story creative film studio building suspended in a dark obsidian-blue studio void, translucent glowing ice-cyan and warm champagne-gold holographic blueprints revealing 1F green-screen studio and compact server room, 2F open workstations, 3F glass project suites, slow sweeping camera glide, ultra-crisp cinema lighting, zero text`

### 配方 3：暗黑鎏金荣耀殿堂（KPI 爆发高潮底图）
- **正确写法**：
  `Monumental modern architectural hall in deep obsidian blue and brushed dark marble, dramatic volumetric golden god rays streaming diagonally from high skylights with subtle floating golden dust motes, slow majestic camera push-in, solemn prestigious gala atmosphere, high contrast, generous dark center space for overlay typography, zero text, zero people`

### 配方 4：跨区域发光全息沙盘（明年规划/区域联动）
- **正确写法**：
  `Sleek dark-tech provincial holographic topographic sandtable in a dim obsidian command center, five luminous city hubs connected by arcing golden and ice-cyan optical fiber light streams pulsing gracefully across the terrain, slow cinematic low-angle dolly glide, shallow depth of field, zero text, zero labels`

---

## 三、生成后 1080p 30fps 预缩放脚本（消除渲染抖动）
```bash
ffmpeg -y -i input_720p.mp4 \
  -vf "scale=1920:1080:flags=lanczos,unsharp=5:5:0.35,fps=30" \
  -c:v libx264 -profile:v high -crf 15 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -an \
  output_1080p_30fps.mp4
```
对于需要超过原视频时长的连续长镜头（如 12.7s 结尾航拍攀升），用 `setpts=(TARGET_DUR/SRC_DUR)*PTS` 做平滑缓速定长，**严禁循环拼接导致回跳**。
