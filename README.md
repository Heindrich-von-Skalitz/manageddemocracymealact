# 管理式民主配餐法 · Managed Democracy Meal Act

> **RimWorld 1.7 · v1.0.0 · 纯 XML · 零前置依赖**
>
> “浪费营养，就是浪费自由。”——超级地球民主配餐委员会（同人虚构机构）

![管理式民主配餐法预览](About/Preview.png)

这是一份《绝地潜兵》风格的管理式民主同人小模组，也是一份认真的环世界数值修正：**六种精致／奢侈食物全部改为和简单食物同等的营养效率——0.5 营养值的允许生食 → 0.9 营养值；精致餐工作量是简单餐的 2 倍，奢侈餐是 3 倍。** 番茄、玉米、米饭、土豆、奶、肉，都不许在厨房里为“排场”白白牺牲。

## 改了什么

“原料”列的单位是**营养值**，不是食材件数。环世界原版用 `IngredientValueGetter_Nutrition` 按营养值取料：常规生食每单位 0.05 营养值，所以 0.5 营养值目标通常正好需要 **10 单位**常规食材（例如 10 玉米、10 大米、10 肉）。实际可用的种类仍受原版配方过滤器约束。

| 食物 | defName | 原版投入 → 新版投入 | 原版产出 → 新版产出 | 原版工作量 → 新版工作量 |
| --- | --- | --- | --- | --- |
| 简单食物（对照，未改） | `MealSimple` | 0.5 → 0.5 | 0.9 → 0.9 | 300 → 300 |
| 精致食物 | `MealFine` | 0.25 蛋白质 + 0.25 素食 → **0.5 任意允许生食** | 0.9 → 0.9 | 450 → **600（×2）** |
| 精致素食 | `MealFine_Veg` | 0.75 素食食材 → **0.5 素食食材** | 0.9 → 0.9 | 450 → **600（×2）** |
| 精致肉食 | `MealFine_Meat` | 0.75 肉类 → **0.5 肉类** | 0.9 → 0.9 | 450 → **600（×2）** |
| 奢侈食物 | `MealLavish` | 0.5 蛋白质 + 0.5 素食 → **0.5 任意允许生食** | 1.0 → **0.9** | 800 → **900（×3）** |
| 奢侈素食 | `MealLavish_Veg` | 1.25 素食食材 → **0.5 素食食材** | 1.0 → **0.9** | 800 → **900（×3）** |
| 奢侈肉食 | `MealLavish_Meat` | 1.25 肉类 → **0.5 肉类** | 1.0 → **0.9** | 800 → **900（×3）** |

### 批量 ×4 也一起遵守法令

只改单份、不改批量键就会留下漏洞，所以 6 个批量配方同步调整（简单批量保持原版）：

| 批量配方 | 原版总投入 → 新版总投入 | 原版 `workAmount` → 新版 |
| --- | --- | --- |
| 精致食物 ×4 / 精致素食 ×4 / 精致肉食 ×4 | 2.0 / 3.0 / 3.0 → **2.0** | 1800 → **2400**（每份 600） |
| 奢侈食物 ×4 / 奢侈素食 ×4 / 奢侈肉食 ×4 | 4.0 / 5.0 / 5.0 → **2.0** | 3200 → **3600**（每份 900） |
| 简单食物 ×4（对照，未改） | 2.0 → 2.0 | 1200 → 1200（每份 300） |

批量成品分别为 4 × 0.9 = **3.6 营养值**；投入 2.0 → 3.6，与四份单份的换算完全一致。

### 食材过滤器

- **通用款**（精致食物、奢侈食物及其 ×4）：改为和简单食物一样的单一 `FoodRaw` 槽，接受任意允许的生食。原来必须先放蛋白质再放植物的强制搭配已取消；`CookMealBase` 对 `AllowPlantFood` 及原版禁用的特殊食材的过滤照常继承。
- **肉食款**只收 `MeatRaw`；**素食款**只收 `PlantFoodRaw + AnimalProductRaw`（沿用原版“素食”可含奶蛋的定义），继续拒绝肉类。
- 原版的烹饪技能门槛保留：精致款 **Cooking 6**，奢侈款 **Cooking 8**；简单款无门槛。口味偏好、`tasteThought` 心情加成、市场价值（精致 20／奢侈 40）、腐烂与老化均未改。
- 简单食物、营养膏、干肉饼、包装生存食品及其他所有食物未动。口味与工作速度仍按原版机制结算；600／900 是**基础工作量（ticks）**，实际墙钟耗时还会受厨师技能、操作能力、炉灶效率等影响，和原版简单的“300 ticks＝信息卡 5 秒等价”采用同一把尺。

> 关于“不再浪费”的边界：本模组消除了精致／奢侈配方相较简单食物的**配方级营养损耗和奢侈餐 1.0 的过量一口**，让六种餐都严格对齐简单餐的 0.5 → 0.9。环世界里殖民者并非等到胃口全空才吃；和其他食物一样，如果开吃时饱和度已高，仍可能有少量“过量进食”溢出。这是原版进食机制的共同边界，不是配方浪费。

## 安装

1. 将发行压缩包解压到 `RimWorld/Mods/`，确保路径形如 `RimWorld/Mods/ManagedDemocracyMealAct/About/About.xml`。
2. 在模组列表启用 **管理式民主配餐法｜Managed Democracy Meal Act**。
3. **不需要 Harmony，也不捆绑 `0Harmony.dll`。** 仅支持实测的 **RimWorld 1.7（1.7.5041 rev1065）**；更老的游戏版本未测试。

本模组只读改原版定义数值，不新增或删除任何 `defName`。移除模组后原版数值恢复。建议在大型存档启用前备份；已在烹饪中的旧账单中途切换未作专项测试，新开账单或重开游戏最稳妥。

## 简介与本地化

`About/About.xml` 的模组简介是**简体中文在上、英文在下、中间以独立分界线分隔**的管理式民主双语布告：中文包含“超级地球”“管理式民主”“绝地潜兵”“为了自由”等《绝地潜兵》语域，英文包含 “Super Earth / Managed Democracy / Liberty / Helldivers / For Freedom”。它是原创同人戏仿，不代表 Arrowhead Game Studios，也不是官方《绝地潜兵》内容。

游戏内配方与精致食物的描述在 **English、简体中文、繁體中文、Français、Deutsch、Русский** 六种项目中同步，不再说“食材会被浪费掉”，并写明 0.5 → 0.9 的新换算。未收录的其他语言包可能仍显示原版旧描述文字，但数值修改对所有语言生效。研究摘录与完整来源见 [docs/RESEARCH.md](docs/RESEARCH.md)。

## 兼容性与 Harmony

- 实现是 `Patches/` 下 3 个**定点 XML 补丁**：只碰 `MealFine`、`MealFine_Veg`、`MealFine_Meat`、`MealLavish`、`MealLavish_Veg`、`MealLavish_Meat` 六个 `ThingDef` 与 `CookMealSimple` 之外的 12 个目标 `RecipeDef` 的统计、原料、`workAmount` 和描述。无代码、无 `Assemblies/`、无运行时钩子。
- **Harmony 只用于调研，没有塞进这个需求不需要它的静态数值里。** 官方文档明确建议选最小的补丁类型；环世界 Wiki 也建议先考虑继承／组件／(本项目适用的)纯 XML，能不用 Harmony 就不用。若以后要加运行时行为，应使用唯一反向域名 ID，并优先非破坏性的 Postfix。详见研究报告与兼容性边界。
- XML 补丁加载顺序为“后加载者覆盖同字段”。若其他模组改同一批字段：把本法令放在它后面即可让本模组生效；若希望对方覆盖本法令，把它放前面。未声明 `incompatibleWith`。对不碰这些字段的食物／堆叠／烹饪效率／心情模组不改变行为。不会污染或改写其他模组文件。

## 实测与证据

隔离实例来自由真实安装复制的 **1.7.5041 rev1065**，启用 Core + 全部五个官方 DLC、官方 Harmony 3.0.5.0（仅背景）及独立测试辅助 `MealLiveTest`（绝不进发行包）。`MealLiveTest.dll` 只存在于 `_test`。

- 中文完整实机流程：**190 PASS / 0 FAIL**；英文完整实机流程：**190 PASS / 0 FAIL**。摘要见 [docs/VERIFICATION.md](docs/VERIFICATION.md)，原始报告见 [docs/validation/](docs/validation/)。
- 7 轮真实厨师 AI：简单对照 + 六种目标单份，均由殖民者搬 10 单位指定原料、实际烹饪、消耗 10 单位并产出恰好 1 份对应成品。批量配方另外做完整的加载后定义断言。
- 6 张来自**实际选中已烹饪成品后打开的游戏内详情卡**，逐张显示 `营养值 0.90`、`原料 0.5x 营养（生食/素食食材/肉类）`，精致为 `工作量（制作）10`、奢侈为 `15`（对应 600／900 ticks；简单仍为 5／300）。它们在 [docs/screenshots/](docs/screenshots/)，是本次中文实机流程的真实窗口截图，不是合成表或控制台数据。
- 发行前逐字节核对 ZIP CRC／文件清单，并与构建源目录逐文件比对；源码包不含 DLL、PDB、`bin/`、`obj/` 或发行 ZIP。SHA-256 随交付清单提供。

## 文件地图

| 路径 | 用途 |
| --- | --- |
| [About/About.xml](About/About.xml) | 中英双语简介、版本、兼容版本 |
| [About/ModIcon.png](About/ModIcon.png)、[About/Preview.png](About/Preview.png) | 原创矢量绘制风格图标与 **1024×1024（1:1）** 预览：左上金色角标 `1.7`，主文案“奢侈食物和精致食物不再浪费营养”，下附英文 “Lavish meals and fine meals no longer waste nutrition.”（非官方素材） |
| [Patches/MealAct_MealStats.xml](Patches/MealAct_MealStats.xml) | 六个餐点的营养值与 WorkToMake |
| [Patches/MealAct_RecipeValues.xml](Patches/MealAct_RecipeValues.xml) | 12 个目标配方的营养目标、过滤槽、批量工时 |
| [Patches/MealAct_Descriptions.xml](Patches/MealAct_Descriptions.xml) | 英文源描述不再声称故意浪费 |
| [Languages/](Languages/) | 六语描述与通用款原料摘要覆盖 |
| [docs/RESEARCH.md](docs/RESEARCH.md) | 绝地潜兵民主语、Harmony、环世界食物机制调研 |
| [docs/VERIFICATION.md](docs/VERIFICATION.md) | 验证设计、前后对照、限制与证据索引 |
| `Tools/validate.py`（仅源码包） | 无第三方依赖的源码／本地化／发行包审计 |
| `Tools/generate_art.py`（仅源码包） | 用 Pillow 重建原创图标与预告图 |
| `Tools/package.py`（仅源码包） | 分离生成发行包／源码包并做 CRC、逐字节、哈希审计 |
| [CHANGELOG.md](CHANGELOG.md)、[LICENSE](LICENSE) | 版本记录与 MIT 许可 |

**为了超级地球！为了管理式民主！**

*非官方同人作品，与 Arrowhead Game Studios 及 Ludeon Studios 的官方产品无关；RimWorld 是 Ludeon Studios 的商标，HELLDIVERS 是 Sony Interactive Entertainment 的商标。*
