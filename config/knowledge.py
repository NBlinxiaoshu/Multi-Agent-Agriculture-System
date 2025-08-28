# -*- coding: utf-8 -*-
# 新疆温宿县农作物及轮作知识库 for RAG 检索增强
# 提供作物简介、种植周期、轮作模式等信息

crop_knowledge = {
    "小麦": {
        "planting_season": "两季",
        "revenue_volatility": "低",
        "tech_requirement": "中",
        "salinization": "耐轻度盐碱",
        "soil_moisture": "需水量中等，含水量15%左右最佳",
        "type": "粮食"
    },
    "玉米": {
        "planting_season": "春播",
        "revenue_volatility": "低",
        "tech_requirement": "中",
        "salinization": "不耐盐碱",
        "soil_moisture": "需水量中等，高温灌溉期可适度调水",
        "type": "粮食"
    },
    "水稻": {
        "planting_season": "春播",
        "revenue_volatility": "低",
        "tech_requirement": "高",
        "salinization": "不耐盐碱",
        "soil_moisture": "需水量大，田间需保持浅水层",
        "type": "粮食"
    },
    "棉花": {
        "planting_season": "春播",
        "revenue_volatility": "中",
        "tech_requirement": "高",
        "salinization": "耐中度盐碱",
        "soil_moisture": "需水量中等，适合干湿交替管理",
        "type": "经济作物"
    },
    "油葵": {
        "planting_season": "春播",
        "revenue_volatility": "中",
        "tech_requirement": "中",
        "salinization": "耐中度盐碱",
        "soil_moisture": "耐旱作物，适合低水分环境",
        "type": "油料作物"
    },
    "西红柿": {
        "planting_season": "两季",
        "revenue_volatility": "中",
        "tech_requirement": "中",
        "salinization": "耐轻度盐碱",
        "soil_moisture": "需水量中等，适宜水肥一体化管理",
        "type": "蔬菜"
    },
    "辣椒": {
        "planting_season": "两季",
        "revenue_volatility": "高",
        "tech_requirement": "中",
        "salinization": "耐轻度盐碱",
        "soil_moisture": "需水量中高，忌积水",
        "type": "蔬菜"
    },
    "食用瓜": {
        "planting_season": "两季",
        "revenue_volatility": "高",
        "tech_requirement": "中",
        "salinization": "耐轻度盐碱",
        "soil_moisture": "需水量中高，生长期需稳定供水",
        "type": "果用瓜"
    },
    "苜蓿": {
        "planting_season": "秋播",
        "revenue_volatility": "低",
        "tech_requirement": "低",
        "salinization": "耐高度盐碱",
        "soil_moisture": "需水量中等，适合滴灌维持地表湿润",
        "type": "饲草"
    }
}

rotation_patterns = [
    {
        "pattern": ["小麦", "玉米"],
        "season_1": "秋播",
        "season_2": "春播",
        "salinization_tolerance": "low-mid",
        "llm_description": "小麦秋播后接种春季玉米，适合盐碱较轻、基础水肥条件好的地块，形成稳定轮作收益结构。",
        "avoid": ["小麦连续种植", "玉米连作"]
    },
    {
        "pattern": ["油葵", "辣椒"],
        "season_1": "春播",
        "season_2": "秋播",
        "salinization_tolerance": "mid",
        "llm_description": "春播油葵生长期短，适合轮作秋播辣椒，追求高频复种收益。",
        "avoid": ["辣椒连作"]
    },
    {
        "pattern": ["小麦", "西红柿"],
        "season_1": "秋播",
        "season_2": "春播",
        "salinization_tolerance": "low",
        "llm_description": "秋播冬小麦后轮作春季西红柿，适合设施农业区域，在水肥保障下实现高净收益。",
        "avoid": []
    },
    {
        "pattern": ["玉米", "食用瓜"],
        "season_1": "春播",
        "season_2": "秋播",
        "salinization_tolerance": "mid",
        "llm_description": "春播玉米打底稳定，秋播甜瓜补充收益，适合中等水盐条件。",
        "avoid": []
    },
    {
        "pattern": ["苜蓿", "小麦"],
        "season_1": "秋播",
        "season_2": "春播",
        "salinization_tolerance": "high",
        "llm_description": "秋播苜蓿耐盐改土，次年春播小麦形成生态轮作结构，适合治理型种植区。",
        "avoid": ["苜蓿连作超过3年"]
    }
]

climate_conditions = {
    "气候类型": "暖温带大陆性气候",
    "无霜期": "约227天",
    "日照": "年均2760小时",
    "昼夜温差": "可达20℃",
    "水源": "天山融雪，50余条河流，年降水量65-78mm",
    "地形": "北山南平原，适宜不同作物"
}

# 将价格信息整合到 crop_knowledge 中
from config.crop_prices import CROP_PRICE_TABLE  # 导入价格表

# 添加价格信息到 crop_knowledge
for crop, details in crop_knowledge.items():
    details['price'] = CROP_PRICE_TABLE[2025].get(crop, None)  # 从 2025 年价格表中获取价格
