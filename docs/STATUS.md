# 拾遗 · 当前状态（可供下次接手）

最后更新：2026-12-02 21:40

## 现在能跑的东西

实例：`测试Magic`（NeoForge 1.21.1，21 个模组），mod 包已装入
`mods/gleanings-0.1.0.jar`（80,524 字节，源 `e4f188f`）。

- 独立创造栏「拾遗」（晶核图标），不再混进原版标签页
- 10 件物品 + 2 个方块，全部 16×16 或程序化生成
- 头盔/靴子是 `ArmorItem` + 自定义 `ArmorMaterial`，身上有渲染
- 重盾：三块 elements 的鸢形 3D 模型，第三人称竖在左臂侧
- 靴子：跳跃 +0.12（约 2 格），蹲下 0.7 秒站起弹 3 格

## 已验证 / 未验证

| 项 | 状态 | 依据 |
|---|---|---|
| 盾的渲染 | ✅ 已验证 | 走原版 ShieldModel，第一/第三人称都挂在手臂上 |
| 护甲渲染 | ✅ 已验证 | 游戏内能看到灯、肩带、黄铜底 |
| 物品图标 | ✅ 已看 | 创造栏截图 |
| 靴子的跳跃加成 | ✅ 已实测 | F3 读坐标：站立 Y=-60.000，起跳 0.35s 后 Y=-58.407，已升 1.59 格（原版上限 1.25） |
| 蓄力弹跳 | ⚠️ 未实测 | 同上 |

## 关键技术结论（别再踩）

1. **原版跳跃键不向服务端同步。** `LivingEntity#jumping` 只在客户端有值，
   `ServerboundPlayerInputPacket` 只带移动和潜行。任何"按住跳跃蓄力"的方案
   在服务端都读不到键状态，必须换键（现在用潜行，`isShiftKeyDown` 是同步的）。
2. **不要给 `JUMP_STRENGTH` 加 -1.0。** 那会让跳跃彻底失效，而不是"压制跳跃"。
3. **护甲层 UV**：64×32，头部正面 `x8..15 / y8..12`，腿部 `x0..15 / y26..31`。
   画在 `y23..26` 会落到身体上。
4. **不要用 elements 手搓盾牌模型。** 原版盾不是物品模型，是 `builtin/entity` + 一个
   `BlockEntityWithoutLevelRenderer`（`ShieldModel`）；手臂连接、副手角度、格挡姿势
   全在那个渲染器里。手搓盒子只会得到"飘在身边的板子"。
   正确做法：`HeavyShieldItem#initializeClient` 里返回自定义 BEWLR，
   用 `ModelLayers.SHIELD` 烘焙原版模型，只换 `renderType(TEXTURE)` 的贴图。
   贴图取 `textures/entity/shield/shield_base_nopattern.png` 换色即可（64×64）。
5. **物品模型 `rotation [0,0,0]` 时，我们这张盾面是平躺的**（法线朝上下），
   必须绕 X 转 -90° 才立起来。这条是游戏内实测出来的。
6. **`raw.githubusercontent.com` 有 CDN 缓存**，CI 出新包后仍可能拿到旧的。
   取件走 `https://api.github.com/repos/<owner>/<repo>/contents/<file>?ref=ci-build`
   加 `Accept: application/vnd.github.raw`。
7. **`ci-build` 是孤儿分支，只有 jar 和 BUILD.txt**，没有源码树。

## 热更新通道（下次省时间）

把模型 JSON 放进 `测试Magic/resourcepacks/<name>/assets/gleanings/models/...`，
在 `options.txt` 的 `resourcePacks` 末尾追加 `"file/<name>"`，重启一次即可。
之后改文件只需 `F3+T` 重载（注意：通过注入发的 `F3+T` 组合键在游戏里不生效，
要手动按）。已验证这条通道能覆盖 mod 内资源。

## 下一步候选

- 靴子跳跃 / 蓄力弹跳的实测
- 共鸣弓的拉弓动画与箭速是否与原版一致
- 沉重石的世界生成（目前只有方块，没有自然产出）
- 残渣、沉重核心第三用途仍未定


## 美术流水线（2026-12-04 收尾时状态）

已跑通的链：`用户描述 → agent.py --design 出 LOOK/HEX/PROMPT → comfy-gen.js 渲染
→ fit16.py 归一化 → agent.py --review 看图评审 → 装进模组`

- 已按此链重做并安装：共鸣残渣、共鸣晶核、挖掘头盔（AI 设计）／共鸣弦、共鸣书（原版剪影换色）
- 已在游戏里跑过评测表：16×16 的 6 张合格，32×32 的 5 张全部重做完毕
- **进行中**：羽翼靴／耳塞／洗涤腐肉 各 3 个方案，已渲出 4 张，未评审、未安装
  设计稿在 `gleanings-art/review/design3_spec.md`，成品在 `gleanings-art/out/variants/`
- 工具：`mc-assets/{comfy-gen.js, fit16.py, design_run.py, redraw32.py}`

## 待办

1. 跑完剩下 5 张方案 → 评审三选一 → 安装
2. 方块贴图（沉重深板岩、沉重核心）与护甲层还没走这条链
3. **游戏内功能验收**（显卡空出来才能做）：矿脉可见性、挖掘耗时 ~7s、砸人伤害 4.0/60、
   靴子蓄力弹跳、耳塞睡眠、重盾被动格挡
