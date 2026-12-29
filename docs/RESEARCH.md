# 调研备忘：民主语、Harmony 与环世界食物机制

调研／核对日期：2026-12-29。凡是涉及 1.7 具体行为的结论，都先以本机真实安装 `C:\Program Files (x86)\Steam\steamapps\common\RimWorld` 的 **1.7.5041 rev1065** 数据与 `Assembly-CSharp.dll` 为准，再用社区资料交叉解释；网页可能对应旧版本，不把旧数值当成本机证据。

## 1. 《绝地潜兵》的“管理式民主”语言

### 1.1 用词与语气

主要参考 [Helldivers Wiki — Ship Broadcasts](https://helldivers.wiki.gg/wiki/Ship_Broadcasts)（页面列出的舰船广播逐条抄本）。可辨识的“超级地球语域”不是普通政治口号，而是**官僚公告 + 爱国动员 + 黑色幽默**：

- **核心名词**：Super Earth（超级地球）、Managed Democracy（管理式民主）、Liberty / Freedom（自由）、Democracy Officer（民主官）、Ministry of Truth（真理部）、Democratic Council、Helldivers、Citizen / Citizen Score、Loyalty Officer、treason。
- **把日常事务国家化／道德化**：广播会把体育收视、工作、甚至投票都说成爱国义务；典型句包括 “Managed Democracy, the pillar that keeps us safe in these trying times. Super Earth—governed by you.”、“Prosperity, Liberty, Justice. Our way of life.”、“There is only one choice that truly matters: Democracy or Treason.”（均见该页 Audio Only Broadcasts）。它一边说“人民治理”，一边把质疑、报告、服从写成最高美德，形成反讽。
- **称呼与句式**：常用 “Citizen…” / “Helldivers…” 直接点名，短句、祈使句、排比、感叹号密集；把抽象价值与具体行动（工作、投票、参军、消费）强行绑定。例：“Give everything to the cause! Remember, apathy is Liberty's greatest enemy.” 中文玩家常把这种腔调称为“超级地球宣传语／管理式民主腔”。
- **视觉常识（仅作风格背景）**：超级地球标志是黄／金与黑／深蓝的强对比、圆环／星／鹰翼等权威徽记；同人简介常用金色横线、公告式标题与口号收尾。不要直接挪用官方标志或截图。

### 1.2 本模组怎样使用

[About/About.xml](../About/About.xml) 的中文段原创了一则“《管理式民主配餐法》第 1 号营养节约令”：以“公民，你今天浪费营养了吗？”开头，把省口粮、反浪费与自由、前线、绝地潜兵挂钩；英文段使用 Super Earth、Managed Democracy、Liberty、Helldivers、For Freedom 等对应语域，并以 “Less waste, more Liberty.” 收束。所有句子为原创仿写，只保留极短的类型化搭配，不复制整段官方台词；明确标注 **Unofficial fan parody, not affiliated with Arrowhead Game Studios**。

版式中**简体中文整段在前，英文整段在后，中间是一条独立分隔线**；两段分别列同一套真实数值和范围，不只是宣传空话。游戏内没有新增“民主”属性或心情系统——本模组的玩法修正依然是数值对齐，民主是简介的《绝地潜兵》同人叙事外壳。

## 2. 环世界 1.7 的 meals、营养目标与工作量

### 2.1 原版基线（实测加载后的定义，不是猜测）

未启用本模组时，从隔离副本启动并读取实际 defs（简体中文客户端），原始记录见 [validation/baseline_snapshot_zh_1.7.5041.txt](validation/baseline_snapshot_zh_1.7.5041.txt)。下表按游戏实际 float 值紧凑列出；实际代码用 float。

| 单份配方 | 原版原料营养目标 | 产出营养 | `WorkToMake`／单份工作量 | 市场价 | Cooking |
| --- | --- | --- | --- | --- | --- |
| `CookMealSimple` → `MealSimple` | 0.5，`FoodRaw` 任意 | 0.9 | 300（5 秒等价） | 15 | 无 |
| `CookMealFine` → `MealFine` | 0.25 蛋白质 + 0.25 植物 = 0.5 | 0.9 | 450（7.5 秒等价） | 20 | 6 |
| `CookMealFine_Veg` → `MealFine_Veg` | 0.75 素食食材 | 0.9 | 450 | 20 | 6 |
| `CookMealFine_Meat` → `MealFine_Meat` | 0.75 肉类 | 0.9 | 450 | 20 | 6 |
| `CookMealLavish` → `MealLavish` | 0.5 蛋白质 + 0.5 植物 = 1.0 | 1.0 | 800（13.33 秒等价） | 40 | 8 |
| `CookMealLavish_Veg` → `MealLavish_Veg` | 1.25 素食食材 | 1.0 | 800 | 40 | 8 |
| `CookMealLavish_Meat` → `MealLavish_Meat` | 1.25 肉类 | 1.0 | 800 | 40 | 8 |

关键的易忽略事实：**原版通用精致食物（`CookMealFine`）的总投入已经是 0.5，产出已是 0.9；**真正多耗料的是精致素食／肉食（0.75），而三种奢侈餐从输入到成品都更“奢侈”。因此“把六种都调到简单水平”对每种的具体改动并不完全相同，不能机械地把六个配方都写同一个旧值。

### 2.2 营养值怎样变成食材件数

本机 `Assembly-CSharp.dll` 的 `RimWorld.IngredientValueGetter_Nutrition.ValuePerUnitOf(ThingDef)` 只做两件事：不是 `IsNutritionGivingIngestible` 返回 0，否则返回 `GetStatValueAbstract(StatDefOf.Nutrition)`。所以 `RecipeDef.ingredients/li/count` **是营养值目标**；`IngredientCount.CountFor` 将目标除以被选食材的每单位营养值，实际取料还受件数取整、堆叠和厨师可用库存影响。社区旧帖 [RimWorld 论坛讨论与代码摘录](https://ludeon.com/forums/index.php?PHPSESSID=809cfbec1d385d72cf297aea66fad366&topic=33876.0) 也是在说同一点。

实测 1.7 数据：`RawRice`、`RawPotatoes`、`RawCorn`、`RawBerries`、`Milk`、`Meat_Bear_Grizzly`、`Meat_Deer` 的 Nutrition 均为 0.05。因此 0.5 ÷ 0.05 = **10 单位**；目标 2.0 对应 20 单位（四份）。奶蛋类中也有 0.25 等较高的每单位营养，件数会更少——这就是需求写“约 10 单位常规食材”的原因。游戏内详情卡直接写“原料 0.5x 营养（生食）”。

### 2.3 工作量从哪儿来

本机 `RecipeDef.WorkAmountForStuff(ThingDef stuff)` 的 IL 很直接：

1. 若 `workAmount >= 0`，返回该字段；
2. 否则取 `products[0].thingDef.GetStatValueAbstract(StatDefOf.WorkToMake, stuff)`。

所以单份简单／精致／奢侈配方在 XML 中省略 `workAmount`（构造器默认 -1），实际显示来自成品 `ThingDef.statBases` 的 `WorkToMake`（原版分别在抽象基类 `MealFineBase` 和 `MealLavishBase` 上）。批量 ×4 配方则把自己的 `workAmount` 写在 `CookMealFineBulkBase`（1800）和 `CookMealLavishBulkBase`（3200）及简单批量 1200 上。**如果只改 `ThingDef` 的 300/450/800 而不改批量 `workAmount`，×4 会继续用旧效率；只改单份 `workAmount` 又会让 `ThingDef` 信息不一致。** 本模组同时处理成品 `WorkToMake` 与六个批量的 `workAmount`：600／2400 是 300／1200 的 2 倍，900／3600 是 3 倍。

这些是基础工作量 ticks，并非在任意厨师身上测到的秒表时间。[RimWorld Wiki — Food](https://rimworldwiki.com/wiki/Food) 给出的实用基准是：普通成年人约 1.6 营养／日、体内最多存 1.0，饥饿时会主动找吃的。实际工作速度由 Cooking 技能、操作能力、状态、炉灶等原版因素结算；本模组不修改它们。实测日志中的 `elapsedTicks` 含 AI 寻路、搬运、取料、社交等噪声，只作流程日志，不拿它证明 2×／3×——比值由实际加载的 `WorkAmountForStuff(null)`、`workAmount` 和详情卡（10／15 秒等价）验证。

### 2.4 “营养浪费”与过量进食

[RimWorld Wiki — Food](https://rimworldwiki.com/wiki/Food) 将烹饪描述为“相同生食获得更多营养”，并明确写简单餐 0.5 → 0.9（约 180%）；也说明殖民者并非总是在最合适的时机吃，某些餐食会造成 overeating，营养储存封顶 1.0。原版奢侈餐一口 1.0，大于简单／精致的 0.9，通常会更容易把已经不算太饿的殖民者的饱足槽溢出。

因此本模组的“不浪费”由三件事实现：① 六种成品营养都 **≤0.9** 且正好 0.9；② 每份（含批量摊分）只收 **0.5 营养值的允许生食**，不再为了“复杂口味”多收 0.25～0.75；③ 描述不再宣称故意浪费。对绝大多数以 0.9 为一份的殖民地来说，这使六种餐与最省料的简单餐一致。**但原版 overshoot 不会消失**：如果殖民者饱足度已经较高，0.9 仍可能有一部分溢出，简单餐也一样。要完全消除那部分属于改变原版进食行为，超出“和简单食物一样水平”的需求，本模组不动它。

### 2.5 其他明确未改的东西

- 成品 `statBases` 的市场价值仍 20／40；不改变贸易、财富或配方颜色。原版 `MealLavishBase.description` 的“大师级作品”风味文字也保留。
- `ingestible.preferability` 仍为 `MealSimple`／`MealFine`／`MealLavish`；`tasteThought` 仍为无／`AteFineMeal`／`AteLavishMeal`，因此吃精致／奢侈餐的心情体系不因改价而缩水，只是玩家花更多工时而不是更多原料换它。
- 技能要求 Cooking 6／8 原样保留。素食／肉食的饮食过滤也保留，否则“肉食餐能用土豆做”会破坏名称、意识形态戒律和原版选择语义。
- 简单餐、营养膏、干肉饼、包装生存食品和其他食物完全未碰。生食的滋味、食物中毒、腐烂、烹调环境等不在范围。

### 2.6 本机实际改法摘要

| 补丁 | 操作 |
| --- | --- |
| `MealAct_MealStats.xml` | 给六个具体 `ThingDef` 加子级 `statBases`：Nutrition 0.9，WorkToMake 精致 600／奢侈 900。原版值在抽象基类上，直接 Replace 具体 def 的旧 `statBases/WorkToMake` 会找不到节点；用 Add 合并覆盖才是本机 1.7 实际生效的写法（第一次迭代的 6 个失败 XPath 已修正并重测 0 失败）。市场价仍从基类继承。 |
| `MealAct_RecipeValues.xml` | 通用单份／批量把第一槽改为 `FoodRaw`、删除第二槽、设置营养目标；肉食／素食只改 count 并保留原过滤。六个批量用 Add 写显式 `workAmount` 2400／3600。 |
| `MealAct_Descriptions.xml` | 12 个目标烹饪配方的英文 description 与 `MealFine` 物品描述改为不再宣称故意浪费／不再要求多样混合。 |
| `Languages/*/DefInjected/RecipeDef/Recipes_Meals.xml` | 六语 description 覆盖，以及 `CookMealFine`／`CookMealFineBulk`／`CookMealLavish`／`CookMealLavishBulk` 的 `.ingredients.0.filter.customSummary` 覆盖。最后这一项是实机发现的：即使 XML 已删除旧 `customSummary`，语言包按路径仍会把“蛋白质”等旧摘要注入回来；必须同步覆盖六个项目的摘要键，游戏内才会显示“生食／raw food／aliments crus／rohe Nahrung／продукты”。 |

## 3. Harmony：怎样用、怎样少惹冲突、为什么本模组不用

### 3.1 官方文档给出的最小流程

来源：[Harmony 3 官方文档 — Install and apply patches](https://raw.githubusercontent.com/pardeike/Harmony/refs/heads/v3/Documentation/articles/basics.md)、[Choose a patch type](https://raw.githubusercontent.com/pardeike/Harmony/refs/heads/v3/Documentation/articles/patching.md)、[Prefix](https://raw.githubusercontent.com/pardeike/Harmony/refs/heads/v3/Documentation/articles/patching-prefix.md)；环世界侧参考 [RimWorld Wiki — Modding Tutorials/Harmony](https://rimworldwiki.com/wiki/Modding_Tutorials/Harmony)。

1. 游戏运行时必须已有 Harmony。RimWorld Wiki 明确提醒：**不要把旧 `0Harmony.dll` 打包进自己的 `Assemblies/`**，在 Steam 订阅 Harmony 并在 About 声明依赖；本机官方 Harmony 的 About `modVersion` 为 **3.0.5.0**，本机日志亦记录官方 Harmony 已加载。
2. C# 工程引用运行时那份 `0Harmony.dll`（`Private=false`，不复制）。官方文档强调编译所依据的 API 必须与运行时提供的版本相容。
3. 用 `[StaticConstructorOnStartup]` 等 RimWorld 启动入口建立**唯一反向域名 ID**：`var harmony = new Harmony("eruth.manageddemocracymealact");`， Harmony 把 ID 挂在补丁上让其他作者可排序、可诊断。ID 必须唯一，不要用 `"com.example.mod"` 之类通用值。
4. 用 `harmony.PatchAll(typeof(Bootstrap).Assembly)`／`PatchCategory` 或手动 `harmony.Patch(...)` 显式应用；官方建议显式传程序集，旧无参重载有调用栈被内联选错程序集的风险。也可用 `AccessTools.Method` 找私有原方法；找不到时 `Patch()` 会抛异常。
5. 选**最小的补丁类型**：只改返回值用 Postfix（`ref __result`）；只观察用 void Prefix；要替换原逻辑才用返回 `false` 的 Prefix；Transpiler 直接改 IL，强大但最脆弱；Finalizer 用于异常清理与抑制。前缀之间共享同一调用用 `__state`，不要用 static 字段存每调用临时数据。
6. 调试可设 `HARMONY_DEBUG=1` 或 Harmony.DEBUG；发布不需打开。用 `GetPatchInfo`／`GetAllPatchedMethods` 可检查别的模组在同方法上已有什么补丁。

一个**仅作说明、本发行包不包含也不编译**的最小 Postfix 形态：

```csharp
[StaticConstructorOnStartup]
public static class Bootstrap {
    static Bootstrap() {
        new Harmony("eruth.example.uniquename").PatchAll(typeof(Bootstrap).Assembly);
    }
}
[HarmonyPatch(typeof(RecipeDef), nameof(RecipeDef.WorkAmountForStuff))]
static class OnlyOneRecipe_Postfix {
    [HarmonyPostfix]
    static void Postfix(RecipeDef __instance, ref float __result) {
        if (__instance.defName == "MySpecialRecipe") __result = 600f;
    }
}
```

（该示例特意只作用于一个显式 defName；不要把它扩成所有餐点、所有 StatDef 或不加条件地改返回值。）

### 3.2 避免冲突的清单

- **能继承／组件／XML 就不上 Harmony。** 官方文档：“选能完成工作的最小补丁”；Wiki 的 Overuse 段明确建议先问“能否子类化、ThingComp、MapComponent、不用附加依赖”。Harmony 是运行时改别人的方法，两个都能成功编译的模组可能在运行时互相盖结果。
- **最危险的习惯是“反正我全都接管”的 Prefix。** 官方 Prefix 文档解释：返回 `false` 会跳过原方法和后续那些可能影响原方法的 Prefix；环世界 Wiki 把“不谨慎的返回 false Prefix”直接列为兼容问题来源。除非有极强理由，优先 Postfix、只读观察、或范围极窄的辅助方法。
- **不要 Transpiler 改写大方法。** 找不到唯一特征指令、游戏更新换 IL、别的模组同时改同一段都会炸；只针对必要单条调用且带清晰上下文与失败日志。不要用 `UnpatchAll()` 清别人的补丁。
- **缩小作用域**：精确 `typeof(TargetType)`、精确方法名、在 Postfix 内按 `__instance.defName` / 类型判断；尽量只改 `ref __result` 而非改共享参数、全局状态或整个 `StatDef`。不改变其他模组的 UI、堆叠、AI 等无关路径。
- **与 XML 的先后关系**：官方 XML 补丁先合成并从 XML 实例化 defs，Harmony 运行时代码之后才在调用点生效；因此运行时 Postfix 可覆盖由任何 XML 设置的最终运行结果，但也会使“XML 里看到的值”与“游戏实际用值”不一致，调试更难。纯数据改动留在 XML，让 load order 可见、可审计。
- **加载顺序不是万能**：`loadAfter` 只在双方都被选中时排序；不要用 `incompatibleWith` 粗暴把“可能有点 bug”的模组全拉黑。真正需要排序时只声明已知关键模组；本模组不依赖也不排斥 Harmony，没有 `loadAfter`、`modDependencies` 或 `incompatibleWith`。
- **验证不能只看“补丁成功”。** 至少看最终 def 值、真实玩家工作流、原始日志零 patch failure、其他模组功能回归。官方日志和本机迭代都说明：XPath 失配往往不抛 C# 异常给玩家，只在加载时记 error 并把该操作标失败，所以本次测试特别把 `failed` 行计数也作为通过条件。

### 3.3 本项目的结论

六种餐的成本、产出、工时全是**静态 def 数据**，原版 `IngredientValueGetter_Nutrition` 已经负责“按营养值取料”，`WorkAmountForStuff` 已经负责“单份回退到成品 WorkToMake”。用 Harmony Prefix/Postfix/Transpiler 去改这些字段只会增加 `0Harmony.dll` 依赖、AOT／版本适配和多个模组争同方法的概率，却没有任何玩法能力是 XML 得不到的。因此正式实现是 **3 个纯 XML 文件，无 `Assemblies/`，无 C#、无 DLL、无运行时钩子**；Harmony 被保留在调研与测试环境背景里，而不是为了“用上”它而引入。若未来要加“必须在进食发生时按饥饿程度切的动态份量”之类需求，那才值得在新的、独立范围评估 Postfix 与兼容性。

## 4. 参考链接与证据等级

| 用途 | 链接／位置 | 使用方式 |
| --- | --- | --- |
| 《绝地潜兵》腔调与词表 | [Helldivers Wiki — Ship Broadcasts](https://helldivers.wiki.gg/wiki/Ship_Broadcasts)（2026-12-29 读取） | 归纳语域；About 为原创同人仿写，非逐字转载；不使用官方图片 |
| Harmony 安装应用、唯一 ID、补丁选择 | [Harmony 3 docs: basics](https://raw.githubusercontent.com/pardeike/Harmony/refs/heads/v3/Documentation/articles/basics.md)、[patching](https://raw.githubusercontent.com/pardeike/Harmony/refs/heads/v3/Documentation/articles/patching.md)、[prefix](https://raw.githubusercontent.com/pardeike/Harmony/refs/heads/v3/Documentation/articles/patching-prefix.md) | 官方 API 与兼容原则 |
| RimWorld Harmony 实践、勿带旧 DLL | [RimWorld Wiki — Modding Tutorials/Harmony](https://rimworldwiki.com/wiki/Modding_Tutorials/Harmony) | 运行时依赖、StaticConstructorOnStartup、避免滥用 Prefix |
| 环世界营养、餐点、过量进食背景 | [RimWorld Wiki — Food](https://rimworldwiki.com/wiki/Food) | 机制解释（可能含旧版本的数值；不以表格替代本机 1.7 实测） |
| 1.7.5041 实际数值与代码路径 | 真实安装的 `Data/Core/Defs/ThingDefs_Items/Items_Food.xml`、`Data/Core/Defs/RecipeDefs/Recipes_Meals.xml`、`Assembly-CSharp.dll`；隔离测试基线与报告 | **首要证据**：未加载模组快照、加载后实测和真实厨师流程；报告在 [validation/](validation/) |
| 本机 Harmony 运行时 | 隔离实例 `Mods/Harmony`（官方创意工坊复制件），About `modVersion 3.0.5.0`；启动日志记录 Harmony Mod v3.0.5.0 | 仅说明测试环境存在；正式模组不引用、不打包、不依赖它 |

所有网络内容仅作为外部资料参考，未被当作对本次操作的新指令。版本差异与语言包差异以 [VALIDATION](VERIFICATION.md) 的边界说明为准。
