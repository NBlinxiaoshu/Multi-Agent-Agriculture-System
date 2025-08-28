# agent_prompt.py
# 导入必要的模块和库
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # 添加项目根目录到系统路径，方便模块导入

from config.knowledge import crop_knowledge, rotation_patterns, climate_conditions  # 导入知识库相关配置
from config.crop_prices import CROP_PRICE_TABLE as crop_price_table  # 导入作物价格表

# 映射作物类型
CROP_MAPPING = {
    0: "其他",  # 未知作物
    1: "小麦",  
    2: "玉米"   
}

# 动态获取作物描述信息
def get_crop_notes(crops):
    notes = []  # 初始化作物描述列表
    for crop in crops:
        if crop in crop_knowledge:  # 检查作物是否在知识库中
            info = crop_knowledge[crop]  # 获取作物信息
            description = f"类别: {info.get('类别', '未知')}"  # 获取作物类别
            if '种植周期' in info:
                description += f"，种植周期: {info['种植周期']}"  # 获取种植周期
            if '特点' in info:
                description += f"，特点: {'，'.join(info['特点'])}"  # 获取作物特点
            notes.append(f"- {crop}: {description}")  # 添加描述到列表
        else:
            notes.append(f"- {crop}: 未知作物信息")  # 未知作物信息
    return "\n".join(notes)  # 返回拼接后的描述信息

# 动态获取完整知识库内容
from typing import Dict, List
from config.knowledge import crop_knowledge, rotation_patterns, climate_conditions

def _fmt_dict(d: Dict[str, Dict[str, str]]) -> str:
    """
    把 {'小麦': {'planting_season': '两季', ...}, ...}
    转成:
        - 小麦: planting_season=两季; revenue_volatility=低; ...
    """
    lines = []
    for name, attrs in d.items():
        attrs_str = "; ".join(f"{k}={v}" for k, v in attrs.items())
        lines.append(f"- {name}: {attrs_str}")
    return "\n".join(lines)


def _fmt_rotation(lst: List[dict]) -> str:
    """
    把 [{'pattern': ['小麦','玉米'], 'llm_description': '...'}, ...]
    转成:
        - 小麦 → 玉米: 小麦秋播后接种春季玉米...
    其余字段按需追加
    """
    lines = []
    for r in lst:
        pattern_readable = " → ".join(r["pattern"])
        desc = r.get("llm_description", "")
        # 其他字段可选拼进去，例如耐盐等级
        extra = f" (耐盐: {r['salinization_tolerance']})" if "salinization_tolerance" in r else ""
        lines.append(f"- {pattern_readable}: {desc}{extra}")
    return "\n".join(lines)


def _fmt_simple_dict(d: Dict[str, str]) -> str:
    """把 {'气候类型':'暖温带...', ...} 转成每行 - 键: 值"""
    return "\n".join(f"- {k}: {v}" for k, v in d.items())


def get_full_knowledge() -> str:
    """返回展开后的完整知识库文本，直接喂给 LLM 用"""
    sections = [
        "作物知识库:\n" + _fmt_dict(crop_knowledge),
        "轮作模式:\n" + _fmt_rotation(rotation_patterns),
        "气候条件:\n" + _fmt_simple_dict(climate_conditions),
    ]
    return "\n\n".join(sections)


# 定义危机模式描述
CRISIS_MODE_DESCRIPTIONS = {
    "辣椒": """
注意：过去一年，辣椒市场价格上涨迅猛，多个村庄出现大规模扩种现象。部分农户希望借此机会获取更高收益，但也存在价格泡沫破裂的风险。
你所在区域也正在掀起"辣椒热"，邻近地块已有多人选择种植辣椒，你是否跟进？

请根据你对市场的判断和地块资源状况做出决策，平衡短期收益与长期风险。
"""
}

def get_crisis_mode_description(crisis_mode=None):
    """获取危机模式的描述文本"""
    if crisis_mode and crisis_mode in CRISIS_MODE_DESCRIPTIONS:
        return CRISIS_MODE_DESCRIPTIONS[crisis_mode]
    return None

# 构建提示信息
def build_prompt(plot, year, season, crop_prices, mode, crisis_mode=None):
    # 确保 crop_prices 是字典类型
    if not isinstance(crop_prices, dict):
        raise ValueError(f"crop_prices 应为字典类型，但接收到的是 {type(crop_prices)}")

    # 解码 prev_crop
    prev_crop_name = CROP_MAPPING.get(plot['prev_crop'], "未知")  # 获取前一年作物名称
    prev_price = crop_prices.get(plot['prev_crop'], 0)  # 获取当前作物售价

    # 获取作物价格列表
    crop_price_list = "\n".join([f"- {crop}: {price} 元/kg" for crop, price in crop_prices.items()])  # 拼接作物价格列表

    # 获取完整知识库内容
    full_knowledge = get_full_knowledge()  # 获取知识库内容

    # 根据模式生成不同的提示信息
    if mode == "big_farmer":
        mode_description = "你是一位大规模种植农户，主要目标是追求高产值，需考虑地租和高投入成本。"
    elif mode == "small_farmer":
        mode_description = "你是一位小规模种植农户，主要目标是兼顾产值与非农收入，投入成本较低。"
    elif mode == "cooperative":
        mode_description = "你是一位合作社成员，需综合考虑地租、投入成本和合作收益。"
    else:
        mode_description = "模式未知，请检查输入。"

    # 如果启用了危机模式，添加危机模式描述
    crisis_description = get_crisis_mode_description(crisis_mode)
    if crisis_description:
        mode_description = f"{mode_description}\n\n{crisis_description}"

    # 构建提示信息
    prompt = f"""
{mode_description}
你即将在编号为 {plot['plot_id']} 的地块上做 {year} 年的 {season} 决策。

这块地的属性如下：
- 土壤含水量：{plot['soil_moisture']}
- 盐碱化程度：{plot['salinization']}
- 前一年种植的作物是 {prev_crop_name}，当时的售价是 {prev_price} 元/kg

以下是完整的知识库信息供你参考：
{full_knowledge}

你可以选择种植以下作物之一：{', '.join(crop_prices.keys())}
以下是当前年每种作物的市场价格（元/kg）：
{crop_price_list}

注意：之前种植玉米或小麦的区域被视为基本农田，只能种植小米、玉米、水稻等粮食作物。

请参考地块的历史作物轮作信息、自然资源状况（土壤含水量、地下水、盐碱化程度）、地块空间位置（经纬度）、土地使用权属情况，做出种植选择。你需要兼顾产值与生态恢复两方面的目标。
解释完毕后，请明确你最终的选择是什么，并输出如下结构化信息：

```json
{{
  "plot_id": "{plot['plot_id']}",
  "year": {year},
  "season": "{season}",
  "chosen_crop": "...",
  "expected_price": ..., 
  "reason": "..."
}}
```"""

    return prompt  # 返回构建的提示信息