## 项目概述
- **名称**: 每日内容工作流 V2
- **功能**: 通过 generation_mode 分流，支持三种内容生成模式：周计划规划、每日脚本生成、脚本重写调整

## V2 工作流（当前主工作流）

### 模式说明
| 模式 | generation_mode | 功能 | 输出 |
|------|----------------|------|------|
| 周计划 | `weekly_plan` | 规划连续7天主题 | `weekly_plan`: 7条主题规划 |
| 每日脚本 | `daily_script` | 生成当天完整脚本 | `daily_script`: {title, content} |
| 脚本重写 | `adjust_script` | 根据用户指令重写脚本 | `daily_script`: {title, content} |

### 节点清单
| 节点名 | 文件位置 | 类型 | 功能描述 | 分支逻辑 | 配置文件 |
|-------|---------|------|---------|---------|---------|
| weekly_plan | `nodes/weekly_plan_node.py` | agent | 规划连续7天主题（不生成完整脚本） | weekly_plan模式 | `config/weekly_plan_llm_cfg.json` |
| daily_script | `nodes/daily_script_node.py` | agent | 生成当天完整拍摄脚本 | daily_script模式 | `config/daily_script_llm_cfg.json` |
| adjust_script | `nodes/adjust_script_node.py` | agent | 根据用户指令重写当前脚本 | adjust_script模式 | `config/adjust_script_llm_cfg.json` |

**类型说明**: task(task节点) / agent(大模型) / condition(条件分支) / looparray(列表循环) / loopcond(条件循环)

### 完整流程
```
GraphInput（generation_mode + 问卷 + 参数）
  ↓
[条件分支] 根据 generation_mode 路由
  ├→ weekly_plan 模式 → weekly_plan节点 → 输出 weekly_plan
  ├→ daily_script 模式 → daily_script节点 → 输出 daily_script
  └→ adjust_script 模式 → adjust_script节点 → 输出 daily_script
  ↓
GraphOutput（weekly_plan 或 daily_script）
```

### 输入参数
| 参数 | 类型 | 必填场景 | 说明 |
|------|------|---------|------|
| generation_mode | String | 全部 | weekly_plan / daily_script / adjust_script |
| output_schema_version | Integer | 全部 | 固定为 2 |
| questionnaire_content | String | 全部 | 问卷答案JSON字符串 |
| top_content_list | Array<String> | 全部 | 爆款参考列表，可为空 |
| content_preferences | Array<String> | 周计划/每日脚本 | 用户长期内容偏好 |
| plan_start_date | String | 周计划 | yyyy-MM-dd |
| plan_days | Integer | 周计划 | 固定为 7 |
| target_date | String | 每日脚本 | yyyy-MM-dd |
| daily_plan | Object | 每日脚本 | {date, theme, objective, content_type, key_point} |
| adjustment_instruction | String | 重写 | 用户调整指令 |

### 输出说明
**周计划模式**:
```json
{
  "weekly_plan": [
    {
      "date": "yyyy-MM-dd",
      "theme": "当天主题",
      "objective": "当天目标",
      "content_type": "口播/演示/故事/问答",
      "key_point": "核心要点"
    }
  ]
}
```

**每日脚本/重写模式**:
```json
{
  "daily_script": {
    "title": "标题",
    "content": "完整拍摄脚本文本"
  }
}
```

### 快速调用
```python
from graphs.graph import main_graph

# 周计划模式
result = main_graph.invoke({
    "generation_mode": "weekly_plan",
    "output_schema_version": 2,
    "questionnaire_content": '{"赛道": "健康管理", ...}',
    "top_content_list": ["爆款1", "爆款2"],
    "content_preferences": ["专业但亲和"],
    "plan_start_date": "2024-01-15",
    "plan_days": 7
})

# 每日脚本模式
result = main_graph.invoke({
    "generation_mode": "daily_script",
    "output_schema_version": 2,
    "questionnaire_content": '{"赛道": "健康管理", ...}',
    "top_content_list": [],
    "content_preferences": [],
    "target_date": "2024-01-15",
    "daily_plan": {"date": "2024-01-15", "theme": "...", ...}
})

# 脚本重写模式
result = main_graph.invoke({
    "generation_mode": "adjust_script",
    "output_schema_version": 2,
    "questionnaire_content": '{"赛道": "健康管理"}\n\n[当前文案]...',
    "top_content_list": [],
    "content_preferences": [],
    "adjustment_instruction": "请把语气改得更幽默一些"
})
```

## 技能使用
- 所有节点使用大语言模型技能（LLM）
- weekly_plan_node: 规划7天主题
- daily_script_node: 生成完整拍摄脚本
- adjust_script_node: 根据指令重写脚本

## 合规约束
所有文案生成节点内置合规红线检查，确保输出内容不触犯平台规则：
- **导流合规**：禁止"私信我""加我""扣1"等导流禁用词
- **医疗暗示**：禁止无资质声称医疗身份或暗示治疗效果
- **功效宣传**：禁止绝对效果承诺（如"X天瘦X斤"）
- **绝对化用语**：禁止"最好""第一""100%"等表述
- **虚假人设**：禁止伪造或夸大履历
- **内容原创**：避免与爆款参考高度相似

详见 `assets/IP报告合规雷区汇总.md`

## 关键文档
- `assets/江大华课程分析.md`: 三套课程整合体系（心法+策略+实操）
- `assets/IP报告合规雷区汇总.md`: 十类合规雷区+自查清单
- `assets/IP孵化项目_完整说明文档.md`: 标准化SOP流程+案例迭代链
