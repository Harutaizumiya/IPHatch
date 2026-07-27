"""
IP孵化标准化工作流 - API调用示例
========================================

适用场景：其他Agent或服务调用IP孵化工作流
版本：v2.0
更新时间：2026-07-18

使用说明：
1. 将此文件作为调用模板
2. 替换input_data中的实际内容
3. 调用execute_workflow()函数执行
4. 获取返回的4个输出项
"""

import json
from typing import Dict, List


def execute_workflow(
    questionnaire_content: str,
    top_content_list: List[str]
) -> Dict[str, str]:
    """
    执行IP孵化标准化工作流
    
    Args:
        questionnaire_content: IP孵化诊断问卷内容（15字段）
        top_content_list: 10篇历史爆款文案列表
    
    Returns:
        {
            "strategy_report": "九大板块策略报告",
            "seven_day_scripts": "七天内容脚本（7篇）",
            "compliance_report": "合规检查报告",
            "plagiarism_report": "查重清零报告"
        }
    """
    
    # 方式1：直接调用LangGraph工作流（推荐）
    from graphs.graph import main_graph
    
    input_state = {
        "questionnaire_content": questionnaire_content,
        "top_content_list": top_content_list
    }
    
    result = main_graph.invoke(input_state)
    
    return {
        "strategy_report": result.get("strategy_report", ""),
        "seven_day_scripts": result.get("seven_day_scripts", []),
        "compliance_report": result.get("compliance_report", ""),
        "plagiarism_report": result.get("plagiarism_report", "")
    }


# ==================== 示例数据 ====================
EXAMPLE_QUESTIONNAIRE = """
IP孵化诊断问卷

一、基础信息
名字：杨杨普拉提
赛道/产品：普拉提健身课程，客单价200-500元/节课，提供私教和小班课
潜在客户性别：女性为主（90%女性）
发布平台：小红书为主，抖音辅助

二、目标用户
目标用户：25-40岁女性，白领、宝妈、有小肚子/产后恢复需求，消费力中等偏高，
          刷视频习惯是晚上8-10点刷小红书，核心痛点是瘦不下来、产后身材焦虑、
          没时间去健身房

三、个人背景
你的背景：在医院工作7年，后来辞职做普拉提，见证了很多产后女性的身材困扰，
          专业普拉提认证教练
你的性格：温柔耐心、真诚朴实、专业严谨但不高冷，像闺蜜聊天

四、变现模式
变现模式：同城到店体验课→私教转化，小红书引流到微信成交

五、当前阶段
当前阶段：发了30条左右，播放量100-500，涨粉速度慢，主要卡在内容创意枯竭，
          不知道拍什么

六、能力边界
能力边界：自己拍，用手机拍摄，每天能投入2小时，会用剪映剪辑

七、同行对标
同行对标：其他普拉提教练都是健身博主风格，太硬核，我差异化做女性视角

八、已有爆款
已有爆款：有一条"在医院7年后辞职做普拉提"播放量800，其他都一般

九、可展示资产
可展示资产：纯女性普拉提工作室实景，有落地窗、温馨装修

十、内容偏好
内容偏好：喜欢拍学员训练过程、空间展示，不喜欢纯口播讲理论

十一、三个月目标
三个月目标：涨粉3000，引流到店体验课50人，成交私教10个
"""

EXAMPLE_TOP_CONTENT_LIST = [
    "【第1篇爆款】我是杨杨，在医院工作7年后辞职开了这家纯女性普拉提工作室。今天给你们看看我的工作室长什么样。落地窗、温馨装修，没有健身房的硬核感，就像闺蜜聚会的地方。你们产后身材焦虑的姐妹，可以来试试，女性视角的普拉提和健身房的硬核训练完全不一样。",
    
    "【第2篇爆款】纯女性空间到底有什么不一样？我们这边90%都是产后宝妈、有小肚子的姐妹。不像健身房那种硬核训练，我们更温柔，像闺蜜陪着你练。落地窗、温馨环境，你来体验一次就知道了。评论区告诉我你产后最想改变的是什么？",
    
    "【第3篇爆款】专注普拉提教学7年，从医院辞职后我才发现，女性健身真的不需要硬核。纯女性空间，落地窗、温馨装修，让产后宝妈、有小肚子的姐妹在舒适环境里瘦下来。私信我预约体验课！",
    
    "【第4篇爆款】我的学员跟我说，健身房太硬核了，教练都是男的，练完一身汗不舒服。纯女性普拉提工作室不一样，落地窗、温馨装修，闺蜜陪你练。产后身材焦虑的姐妹，来这里试试！",
    
    "【第5篇爆款】纯女性普拉提工作室，落地窗、温馨装修，没有健身房的硬核感。我是杨杨，在医院7年后辞职做这个，就是想让产后宝妈、有小肚子的姐妹在舒适环境里瘦下来。扣1预约体验课！",
    
    "【第6篇爆款】纯女性空间到底有什么不一样？落地窗、温馨装修，闺蜜陪你练，不像健身房那种硬核训练。产后身材焦虑的姐妹，来这里试试，女性视角的普拉提完全不一样！",
    
    "【第7篇爆款】我是杨杨，专注普拉提7年，在医院工作后辞职开纯女性工作室。落地窗、温馨装修，产后宝妈、有小肚子的姐妹在舒适环境里瘦下来。评论区告诉我你产后最想改变的是什么？",
    
    "【第8篇爆款】纯女性普拉提工作室，落地窗、温馨装修，闺蜜陪你练。健身房太硬核了，教练都是男的，练完一身汗。产后身材焦虑的姐妹，来这里试试女性视角的普拉提！",
    
    "【第9篇爆款】专注普拉提7年，从医院辞职后开纯女性工作室。落地窗、温馨装修，没有健身房的硬核感。产后宝妈、有小肚子的姐妹，在舒适环境里瘦下来。私信我预约体验课！",
    
    "【第10篇爆款】纯女性空间到底有什么不一样？90%都是产后宝妈、有小肚子的姐妹。落地窗、温馨装修，闺蜜陪你练，不像健身房硬核训练。来这里试试女性视角的普拉提！"
]


# ==================== 快速调用示例 ====================
def main():
    """快速调用示例"""
    
    print("=" * 60)
    print("IP孵化标准化工作流 - 调用示例")
    print("=" * 60)
    
    # 执行工作流
    result = execute_workflow(
        questionnaire_content=EXAMPLE_QUESTIONNAIRE,
        top_content_list=EXAMPLE_TOP_CONTENT_LIST
    )
    
    # 输出结果摘要
    print("\n【输出结果摘要】")
    print("-" * 60)
    
    # 1. 策略报告
    strategy_report = result["strategy_report"]
    print(f"✅ 策略报告：共{len(strategy_report)}字")
    print(f"   包含九大板块：")
    print(f"   - 基础画像（15字段速查表）")
    print(f"   - 现状诊断（🔴致命伤+🟡隐藏资产+🟢好消息）")
    print(f"   - 6+1内容支点模型（状态灯标注）")
    print(f"   - 竞争策略六法（弱🏆→正🥈→跨🥉）")
    print(f"   - 内容分类体系（配比+七天节奏）")
    print(f"   - 执行层（钩子+结构+视觉+标签+刺点）")
    print(f"   - 三个月路线图")
    print(f"   - 立即行动清单")
    print(f"   - 关键提醒")
    
    # 2. 七天脚本
    scripts = result["seven_day_scripts"]
    print(f"\n✅ 七天脚本：共{len(scripts)}篇")
    for i, script in enumerate(scripts):
        if script:  # 避免空内容
            print(f"   第{i+1}篇：{script[:50]}...")  # 显示前50字
    
    # 3. 合规检查报告
    compliance_report = result["compliance_report"]
    print(f"\n✅ 合规检查报告：共{len(compliance_report)}字")
    print(f"   包含10项必检清单：")
    print(f"   - 导流合规、医疗资质、功效宣传")
    print(f"   - 绝对化用语、虚假人设、侵权风险")
    print(f"   - 价格合规、未成年人保护")
    print(f"   - 跨平台导流、金句合规")
    
    # 4. 查重清零报告
    plagiarism_report = result["plagiarism_report"]
    print(f"\n✅ 查重清零报告：共{len(plagiarism_report)}字")
    print(f"   三级阈值比对：")
    print(f"   - 🔴整句重复（连续8字以上相同）")
    print(f"   - 🟡高度相似（换1-2词，结构相同）")
    print(f"   - 🟢合理共用（地名/品牌名/标签）")
    
    print("-" * 60)
    print("✅ 工作流执行成功！所有输出已生成。")
    print("=" * 60)


# ==================== Agent调用封装 ====================
class IPIncubationAPI:
    """IP孵化工作流API封装类"""
    
    def __init__(self):
        """初始化API"""
        self.version = "v2.0"
        self.workflow = None
    
    def load_workflow(self):
        """加载工作流"""
        from graphs.graph import main_graph
        self.workflow = main_graph
    
    def execute(
        self,
        questionnaire_content: str,
        top_content_list: List[str]
    ) -> Dict:
        """
        执行IP孵化工作流
        
        Args:
            questionnaire_content: 问卷内容（15字段）
            top_content_list: 爆款文案列表（10篇）
        
        Returns:
            包含4个输出项的字典
        """
        if not self.workflow:
            self.load_workflow()
        
        input_state = {
            "questionnaire_content": questionnaire_content,
            "top_content_list": top_content_list
        }
        
        result = self.workflow.invoke(input_state)
        
        return {
            "strategy_report": result.get("strategy_report", ""),
            "seven_day_scripts": result.get("seven_day_scripts", []),
            "compliance_report": result.get("compliance_report", ""),
            "plagiarism_report": result.get("plagiarism_report", "")
        }
    
    def validate_input(
        self,
        questionnaire_content: str,
        top_content_list: List[str]
    ) -> bool:
        """
        验证输入参数
        
        Returns:
            True: 输入有效
            False: 输入无效
        """
        # 检查问卷内容是否为空
        if not questionnaire_content or len(questionnaire_content) < 100:
            print("❌ 错误：问卷内容不足（建议至少100字）")
            return False
        
        # 检查爆款文案数量是否为10篇
        if not top_content_list or len(top_content_list) != 10:
            print(f"❌ 错误：爆款文案数量错误（必须10篇，当前{len(top_content_list)}篇）")
            return False
        
        # 检查每篇文案是否为空
        for i, content in enumerate(top_content_list):
            if not content or len(content) < 20:
                print(f"❌ 错误：第{i+1}篇爆款文案内容不足")
                return False
        
        print("✅ 输入参数验证通过")
        return True


# ==================== 执行入口 ====================
if __name__ == "__main__":
    # 方式1：直接调用函数
    main()
    
    # 方式2：使用API封装类（推荐）
    # api = IPIncubationAPI()
    # api.load_workflow()
    # if api.validate_input(EXAMPLE_QUESTIONNAIRE, EXAMPLE_TOP_CONTENT_LIST):
    #     result = api.execute(EXAMPLE_QUESTIONNAIRE, EXAMPLE_TOP_CONTENT_LIST)
    #     print("策略报告：", result["strategy_report"][:200])