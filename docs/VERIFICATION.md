# 验证说明（v1.0.0）

本文件回答三件事：**改前到底是什么、改后在真实运行的游戏里变成了什么、哪些边界没有冒充已验证。** 原始日志原样保存在 [validation/](validation/)，发布前再做 ZIP／源码一致性复核（哈希随最终交付清单给出）。

## 1. 冻结基线

- 唯一底本：`C:\Program Files (x86)\Steam\steamapps\common\RimWorld`，`Version.txt` 为 **1.7.5041 rev1065**。
- 测试实例：`_test/game_meal_portable`，由上述真实安装复制，复制时**没有**复制用户真实 `Mods/` 中无关的项目。随后只放入官方 Harmony 3.0.5.0（来自已安装创意工坊复制件）和独立测试辅助 `MealLiveTest`。官方 Core 数据与程序集保持底本。
- 真实基准文件的 SHA-256（小写）：

| 文件（相对真实安装根） | SHA-256 |
| --- | --- |
| `Version.txt` | `6a839fb8fd04231658e5a6773f1d90542659e10ad8e6afe39a08bca13abf407d` |
| `Assembly-CSharp.dll` | `031463bb992f011de23fa06302181735c4b80b3546c683d33ada090d3bae28ab` |
| `Data/Core/Defs/ThingDefs_Items/Items_Food.xml` | `9b111fcdfd43fe6bad8e14c0f8cfb6d723365fb82c7732245df82dd2a49fbdc4` |
| `Data/Core/Defs/RecipeDefs/Recipes_Meals.xml` | `ecb025e0b521b2e174f3d8cecb7d0263a1c7310b957cf6d849d414361b566789` |

未启用本法令的隔离基线快照：[validation/baseline_snapshot_zh_1.7.5041.txt](validation/baseline_snapshot_zh_1.7.5041.txt)（从游戏进程内读 `DefDatabase`/stat，不是从 XML 文本猜值）。随后将工作树的 `About`、`Patches`、`Languages`、`docs` 同步到隔离实例的 `Mods/ManagedDemocracyMealAct`，才进行正式运行。

## 2. 构建与静态验证

- **发行模组没有 C# 源码、没有 DLL、没有编译步骤**——必要修改均为原版 def 的 XML patch。`dotnet build` 对模组本体自然不适用，不是省略了编译失败。
- 独立测试辅助 `_test/MealLiveTest/MealLiveTest.csproj` 在 .NET SDK 10.0.401 下构建：**0 warning / 0 error**。它只存在于 `_test`，不在源发行目录或 ZIP 中。
- `Tools/validate.py` 审计所有源码 XML 可解析、六语键集合逐项相同（RecipeDef 16 键 + ThingDef 1 键，六目录全等）、About 的简介确为中段在前、分隔线、英文在后并含管理式民主／自由语域、无禁用二进制或测试辅助；并断言 `ModIcon.png` 为 512×512、**`Preview.png` 为 1024×1024（1:1）**。最终打包脚本另行计算 SHA-256。
- 正式 XML 加载：中文最终运行 stdout 中 `failed` 行数为 **0**、` ERROR ` 行数 **0**、`Exception` 行数 **0**；英文运行同样三者均为 0。开发迭代中曾因把 patch 放进 `Defs/` 误报为 def、及在具体 `MealFine` 上 Replace 不存在的本地 stat 节点而出现错误；已移到 `Patches/`、改用 Add 覆盖，最终以上计数为 0。

## 3. 游戏内加载后的定义断言（中、英文运行共同使用）

`live_report_*.txt` 中每条断言均来自 RimWorld 1.7.5041 进程内实际加载后的 `.GetStatValueAbstract`、`WorkAmountForStuff(null)`、`RecipeDef.ingredients`、`ThingFilter.Allows`、`SkillRequirement` 等，不是用测试脚本另写一套期望值来比较自己的表。

### 3.1 成品（MEAL）

| defName | 营养值（Stat） | CachedNutrition | WorkToMake | 市场价 | Preferability |
| --- | --- | --- | --- | --- | --- |
| `MealSimple` | 0.9 | 0.9 | 300 | 15 | MealSimple |
| `MealFine` | 0.9 | 0.9 | **600** | 20 | MealFine |
| `MealFine_Veg` | 0.9 | 0.9 | **600** | 20 | MealFine |
| `MealFine_Meat` | 0.9 | 0.9 | **600** | 20 | MealFine |
| `MealLavish` | **0.9**（原 1.0） | 0.9 | **900** | 40 | MealLavish |
| `MealLavish_Veg` | **0.9**（原 1.0） | 0.9 | **900** | 40 | MealLavish |
| `MealLavish_Meat` | **0.9**（原 1.0） | 0.9 | **900** | 40 | MealLavish |

回归对照：`MealSurvivalPack` 营养 0.9／WorkToMake 450／市场价 24，`MealNutrientPaste` 营养 0.9／市场价 10，`Pemmican` 营养 0.05，均与基线一致。精致与奢侈的 `tasteThought` 仍分别是 `AteFineMeal`／`AteLavishMeal`，`optimalityOffsetFeedingAnimals` 仍 -75／-100，简单 -25。Cooking 门槛仍为精致 6、奢侈 8、简单无。

### 3.2 配方原料与工时（实际 `RecipeDef` 对象）

| 单份配方 | `WorkAmountForStuff(null)` | 原料总营养目标 | 槽数 | 产物 | 过滤类型实测 |
| --- | --- | --- | --- | --- | --- |
| `CookMealSimple` | 300 | 0.5 | 1 | MealSimple ×1 | FoodRaw：米、奶、蛋、肉全部 true |
| `CookMealFine` | **600** | **0.5** | **1** | MealFine ×1 | FoodRaw：米、奶、蛋、肉全部 true，Summary＝生食 |
| `CookMealFine_Veg` | **600** | **0.5** | 1 | MealFine_Veg ×1 | 米/奶/蛋 true、肉 false |
| `CookMealFine_Meat` | **600** | **0.5** | 1 | MealFine_Meat ×1 | 肉 true、米/奶/蛋 false |
| `CookMealLavish` | **900** | **0.5** | **1** | MealLavish ×1 | FoodRaw：米、奶、蛋、肉全部 true，Summary＝生食 |
| `CookMealLavish_Veg` | **900** | **0.5** | 1 | MealLavish_Veg ×1 | 米/奶/蛋 true、肉 false |
| `CookMealLavish_Meat` | **900** | **0.5** | 1 | MealLavish_Meat ×1 | 肉 true、米/奶/蛋 false |

六个单份全部 `workAmount = -1`（走产品 WorkToMake 回退）、`IngredientValueGetter_Nutrition`。原料取样使用真实 `ThingDef`：`RawRice`、`RawCorn`、`RawPotatoes`、`RawBerries`、`Milk`、`Meat_Bear_Grizzly`、`Meat_Deer` 的 Nutrition 均 0.05；`IngredientValueGetter_Nutrition.ValuePerUnitOf(RawRice)=0.05`，0.5 / 0.05 = 10。一般款过滤摘要键被六语覆盖为各自“生食／raw food／aliments crus／rohe Nahrung／продукты”，与实际 categories 都为 FoodRaw；不会只改数值却把材料界面残留为“蛋白质”。

六个批量目标实测：`CookMealFineBulk`、`CookMealFineBulk_Veg`、`CookMealFineBulk_Meat` 均 `WorkAmountForStuff(null)=2400`、原料 2.0（1 槽）、产物对应 Meal ×4；`CookMealLavishBulk`、`CookMealLavishBulk_Veg`、`CookMealLavishBulk_Meat` 均 3600、2.0、×4。过滤约束与对应单份相同。简单批量对照仍 1200 / 2.0 / MealSimple ×4。每餐摊分投入 0.5、产出 0.9，报告有逐项 pass。`MealLavish` 旧 800 和 `MealFine` 旧 450 的淘汰也单独断言。

## 4. 完整实机工作流（不是只测谓词）

### 4.1 运行配置

中文最终运行包：[validation/live_report_zh_1.7.5041.txt](validation/live_report_zh_1.7.5041.txt)，`SUMMARY pass=190 fail=0`。英文：[validation/live_report_en_1.7.5041.txt](validation/live_report_en_1.7.5041.txt)，同 **190 / 0**，且独立验证了英文“raw food”摘要与无“deliberately wasted”的配方说明。两者均记录 `1.7.5041 rev1065`、活动包列表包含 `eruth.manageddemocracymealact`、五个官方 DLC、官方 Harmony 与仅测试用的 `eruth.meallivetest`。

测试辅助在隔离实例中实际做了：

- 在 250×250 quicktest 地图上程序寻找一块 9×11 无建筑、无顶、可站立的空地，生成一台 `FueledStove`、加足燃料；实际 `InteractionCell=(x,z-1)`，创建原版默认储存区（15 格）紧邻交互格。
- 从 quicktest 的自由殖民者里挑一位烹饪技能未禁用、非 `Gourmand`、非 `Pyromaniac` 的厨师（这两类特性会随机暴食／纵火，干扰食材计数；**仅测试角色筛选，不是模组规则**），把其 Cooking 提到 20 使三种技能门槛都可执行，并把 Cooking 工作类型优先级设 1。测试期间暂时把殖民者食物／休息／心情／娱乐补满，避免无关需要打断或吃掉实验材料；这些测试扶持没有写进发行包，也不改任何配方或游戏规则。
- 对简单对照和六种目标逐项：在储存区生成正好 10 单位指定生食 → 创建只做一份、只允许该厨师、原料过滤只留该指定食材的 `Bill_Production` → 恢复 Ultrafast 让原版 `WorkGiver_DoBill`／JobDriver 选人、寻路、搬运、取料、烹饪、出餐。辅助只观察计数；**没有直接调用 `MakeRecipeProducts` 伪造成品**。
- 英文与中文共用相同测试代码。最终中文运行（showcase 实例）下表七项全部完成，`mealGained=1` 是实际生成成品（个别情况下成品在厨师物品栏里也计入，因为 `HaulToCell` 可能紧接着发生；随后 Showcase 在同一次运行中能从地图选中并打开所有六种的目标物品详情卡）。

### 4.2 七轮实机结果（最终中文运行 `live_report_zh_1.7.5041.txt`）

| # | 配方 | 实投原料（10 单位） | 单份基础工作量 | 实际消耗 | 实际成品 | 从创建账单到首次见到成品的 ticks（仅日志） |
| --- | --- | --- | --- | --- | --- | --- |
| 1（对照） | CookMealSimple | RawRice | 300 | 10 | MealSimple ×1 | 1245 |
| 2 | CookMealFine | RawCorn | 600 | 10 | MealFine ×1 | 958 |
| 3 | CookMealFine_Veg | RawPotatoes | 600 | 10 | MealFine_Veg ×1 | 3153 |
| 4 | CookMealFine_Meat | Meat_Bear_Grizzly | 600 | 10 | MealFine_Meat ×1 | 836 |
| 5 | CookMealLavish | RawCorn | 900 | 10 | MealLavish ×1 | 1019 |
| 6 | CookMealLavish_Veg | Milk | 900 | 10 | MealLavish_Veg ×1 | 968 |
| 7 | CookMealLavish_Meat | Meat_Deer | 900 | 10 | MealLavish_Meat ×1 | 1073 |

每行都是 10 单位、每单位 0.05 = **0.5 营养投入 → 实际存在 1 份 0.9 营养成品**。每一项均有名称 PASS 的产出／消耗断言；原始日志还含每个 case 的初始基线、账单 `GetWorkAmount()` 校验及 `TRACE` 状态。最后一列的 ticks 仅用来证明 AI 实际完成并暴露噪声：耗时有路径、搬运、寻路、社交等差异，**不能拿它直接算工时比**；设计比 2×／3× 由实际加载的 300／600／900 基础工作量与游戏信息卡验证。

开发期测试迭代的教训（非发行缺陷）：最早选取烹饪等级最高的殖民者，多次恰好是带 `Gourmand` 的殖民者（其随从物还会给地图生成额外精致餐，造成 `mealBaseline=3`）；其随机暴食会吃掉生食、令测试超时。后改为明确排除 `Gourmand`／`Pyromaniac` 并把“成品在厨师物品栏”也计为已生成后，七项连续完成。游戏规则的原版特性未被修改；最终结果与 [validation/live_report_zh_1.7.5041.txt](validation/live_report_zh_1.7.5041.txt) 完全对应。

## 5. 实机选中检查面板截图（六张）

全部来自最终中文运行的**真实 RimWorld 窗口**，通过桌面截图工具读取 1666×1001 的窗口画面；开发模式调色板／教学助手仍在画面中可见，属于测试实例状态。打开信息卡的方式是游戏原版 `Dialog_InfoCard(thing, null)`，选择的是该轮厨师刚刚真实制作的物品（不是合成表、控制台数字或绘制图）。原始采集副本是窗口工具返回的 WebP，入档时用 Pillow 无损转存 PNG；截图未裁剪／未改字。

| 成品 | 文件 | 详情卡可见读数 |
| --- | --- | --- |
| 精致食物 | [zh_MealFine.png](screenshots/zh_MealFine.png) | 营养值 0.90；市场价值 20 银；原料 玉米；原料 0.5x 营养（生食）；工作量（制作）10 |
| 精致肉食 | [zh_MealFine_Meat.png](screenshots/zh_MealFine_Meat.png) | 营养值 0.90；原料 熊肉；0.5x 营养（肉类）；工作量 10 |
| 精致素食 | [zh_MealFine_Veg.png](screenshots/zh_MealFine_Veg.png) | 营养值 0.90；原料 土豆；0.5x 营养（素食食材）；工作量 10 |
| 奢侈食物 | [zh_MealLavish.png](screenshots/zh_MealLavish.png) | 营养值 0.90；原料 玉米；0.5x 营养（生食）；工作量 15 |
| 奢侈肉食 | [zh_MealLavish_Meat.png](screenshots/zh_MealLavish_Meat.png) | 营养值 0.90；原料 鹿肉；0.5x 营养（肉类）；工作量 15 |
| 奢侈素食 | [zh_MealLavish_Veg.png](screenshots/zh_MealLavish_Veg.png) | 营养值 0.90；原料 奶；0.5x 营养（素食食材）；工作量 15 |

游戏信息卡把基础工作量显示为秒等价（300 ticks＝5、600＝10、900＝15），与原版简单餐同尺；截图中的 `0.90`、`0.5x`、`10`／`15` 是对“0.5 → 0.9、×2／×3”的玩家可见交叉证据。图片原始状态记录见 [validation/showcase_state_zh.txt](validation/showcase_state_zh.txt)。

## 6. 明确边界与未声称事项

- **未做全语言完整手动通关。** 中文和英文各执行了完整的 190 项中文／英文实机流程；繁體中文、Français、Deutsch、Русский 只做 XML 良构、六语键集合完全一致、UTF-8 读取与逻辑等值审计，并在最终模组中随发行包；没有声称逐一在该语言下跑过 7 轮。英文实际运行与中文证明语言覆盖机制、原料摘要注入机制生效。未覆盖的第三方语言包仍可能显示旧的“浪费”描述；数值全局生效。
- **未测试其他模组改同一字段时的所有组合。** 实际测试启用全部官方 DLC，且装了官方 Harmony，但未引入会改写餐点定义的第三方大修。纯 XML 同字段冲突由加载顺序决定，静态与运行时 Harmony 的交互见调研报告；未做虚假的“与全宇宙所有模组兼容”保证。
- **没有改原版过饱时的溢出。** 如 [RESEARCH.md](RESEARCH.md) 2.4 所述，饱足度较高时吃 0.9 的任何一餐仍可能溢出；本模组把六种餐对齐到简单餐的配方效率，不保证玩家在任意饱足度下绝对零溢出。
- **没有改实际墙钟时间公式。** 2×／3× 指原版基础工作量；不同厨师、火焰／温度、状态及操作速度等照常影响实际耗时。测试日志 elapsedTicks 含搬运、社交、寻路噪声，不用于精确比例。
- **没有专门测试在旧存档中把正在进行的旧奢侈账单中途切换。** 纯 Def 资产数值会在重新加载后生效；建议备份，新档或新账单最干净。
- **没有上传 Steam 创意工坊或外部 Git 远端。** 这是本地可安装发行包与本机 Git 源仓库；不伪造 `PublishedFileId.txt` 或远端 URL。

## 7. 交付完整性（打包时复核）

发行包顶层为 `ManagedDemocracyMealAct/`，只含可安装的 `About/`、`Patches/`、`Languages/`、`docs/`、`README.md`、`CHANGELOG.md`、`LICENSE`；没有 `Assemblies/`、`*.dll`、`*.pdb`、`bin/`、`obj/`、`MealLiveTest`、测试运行 PID／stop 控制文件或任何源码 ZIP。源码包由本地 Git `git archive` 产生，含全部 XML、生成脚本、审核规则、文档、原始证据与 `SOURCE_MANIFEST.sha256`，同样无编译产物／发行 ZIP。最终 SHA-256、CRC 通过数、文件数与源目录逐字节比对结果写进 `/deliverables/SHA256SUMS.txt` 及 `/deliverables/PACKAGE_AUDIT.txt`（位于模组工作树之外，不属于模组内容）。任何哈希随文件变化而变化，以最终清单为准。
