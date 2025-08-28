import pandas as pd
import random
import numpy as np
from typing import List, Dict

class FlexibleDescriptionGenerator:
    def __init__(self):
        self.crop_prices = {
            '辣椒': 16.0, '棉花': 7.8, '枣树': 7.0, '核桃': 16.8,
            '小麦': 3.19, '玉米': 1.9, '苜蓿': 2.0, '沙棘': 7.0, '苹果': 8.0,
            '水稻': 2.8  # 添加水稻价格
        }
        
        # 种植套餐类型定义
        self.package_types = {
            '稳粮基础型': {
                'crops': {'小麦': 0.5, '玉米': 0.3, '苜蓿': 0.2},
                'features': ['以粮食作物为主', '确保基本收益', '注重土壤改良'],
                'advantage': ['投入最少', '技术简单', '风险最低', '适合新手'],
                'suitable': ['适合初期经营', '资金极少', '保守策略']
            },
            '现金作物型': {
                'crops': {'辣椒': 0.5, '核桃': 0.3, '玉米': 0.2},
                'features': ['以高价值作物为主', '搭配基础粮食保障', '注重市场效益'],
                'advantage': ['单产值高', '市场潜力大', '规模效应好'],
                'suitable': ['资金充足', '技术条件好', '市场渠道稳定']
            },
            '稳健收益型': {  # 林果B
                'crops': {'苹果': 0.4, '小麦': 0.3, '玉米': 0.3},
                'features': ['果树与粮食均衡', '中等投资回报', '产业链稳定'],
                'advantage': ['收益稳定', '风险可控', '长短结合'],
                'suitable': ['适合长期经营', '产业链完善', '劳动力充足']
            },
            '高值耐心型': {  # 林果A
                'crops': {'核桃': 0.5, '苹果': 0.3, '玉米': 0.2},
                'features': ['以高值果树为主', '长期投资导向', '重视经济效益'],
                'advantage': ['后期收益高', '市场价值大', '升值潜力强'],
                'suitable': ['有耐心等待', '资金储备足', '注重长远']
            },
            '高产双季型': {
                'crops': {'辣椒': 0.4, '小麦': 0.4, '玉米': 0.2},
                'features': ['双季种植', '高效利用土地', '复种指数高'],
                'advantage': ['年收益高', '土地利用率高', '轮作效果好'],
                'suitable': ['劳动力充足', '技术水平高', '土地条件好']
            }
        }
        
        # 作物特点描述
        self.crop_features = {
            '辣椒': {
                'salt': ['耐轻度盐碱', '适应轻度盐碱环境', '对盐碱有一定耐受性'],
                'water': ['需水量适中', '灌溉要求适中', '需合理灌溉管理'],
                'economic': ['经济效益高', '单产值高', '高附加值'],
                'rotation': ['适合高频轮作', '可与粮食作物轮作', '轮作效益好'],
                'tech': ['技术要求较高', '需要专业化管理', '农资投入较大']
            },
            '棉花': {
                'salt': ['耐中度盐碱', '盐碱适应性强', '较强的盐碱耐受性'],
                'water': ['耐旱节水', '用水效率高', '水分利用效率好'],
                'economic': ['收益稳定', '市场需求稳定', '规模效益显著'],
                'rotation': ['轮作效果好', '改良土壤', '适合长期种植'],
                'tech': ['技术要求中等', '管理难度适中', '适合规模化种植']
            },
            '苜蓿': {
                'salt': ['高度耐盐碱', '盐碱地首选', '极强的盐碱耐受性'],
                'water': ['超强耐旱性', '极低需水量', '水分需求少'],
                'economic': ['低投入成本', '稳定收益', '风险较低'],
                'rotation': ['改善土壤结构', '提升地力', '生态改良效果好'],
                'tech': ['技术要求低', '易于管理', '适合推广']
            },
            '水稻': {  # 添加水稻特点
                'salt': ['耐轻度盐碱', '需要淡化改良', '盐碱适应性一般'],
                'water': ['需水量大', '灌溉需求高', '水分管理重要'],
                'economic': ['收益稳定', '市场需求大', '粮食作物'],
                'rotation': ['适合轮作', '改善土壤结构', '轮作效益好'],
                'tech': ['技术要求中等', '管理相对简单', '机械化程度高']
            }
        }
        
        # 水分评价模板
        self.water_eval = {
            'very_low': ['适合耐旱作物', '需选择耐旱品种', '需注意水分管理'],
            'low': ['水分偏低但可种植', '灌溉条件允许', '需适当补充灌溉'],
            'medium': ['水分条件适宜', '土壤墒情适中', '水分供应充足'],
            'high': ['水分充足', '需注意排水', '应控制灌溉量']
        }
        
        # 盐碱评价模板
        self.salt_eval = {
            'very_low': ['盐碱度低', '土壤盐碱轻微', '盐碱胁迫小'],
            'low': ['轻度盐碱', '盐碱适中', '盐碱可控'],
            'medium': ['中度盐碱', '盐碱胁迫明显', '需注意改良'],
            'high': ['重度盐碱', '盐碱严重', '需强耐盐作物']
        }
        
        # 多样化作物描述模板（不涉及轮作）
        self.crop_templates = {
            '棉花': [
                "棉花耐中度盐碱（地块盐碱度{salt:.2f}），适合当前土壤含水量（{water:.2f}），单价{price:.1f}元/kg，产值高，经济效益突出，管理难度适中。",
                "当前地块含水量{water:.2f}、盐碱度{salt:.2f}，棉花适应性强，单价{price:.1f}元/kg，适合追求稳定收益的农户。",
                "棉花单价{price:.1f}元/kg，地块盐碱度{salt:.2f}，含水量{water:.2f}，经济性与适应性兼备，投入产出比高。",
                "棉花适合盐碱度{salt:.2f}、含水量{water:.2f}的地块，单价{price:.1f}元/kg，产量稳定，收益可观。",
                "地块盐碱度{salt:.2f}，含水量{water:.2f}，棉花单价{price:.1f}元/kg，经济效益显著，适合规模化经营。",
                "棉花对当前地块（盐碱度{salt:.2f}，含水量{water:.2f}）有良好适应性，单价{price:.1f}元/kg，产值高，风险可控。",
                "棉花单价{price:.1f}元/kg，地块含水量{water:.2f}，盐碱度{salt:.2f}，适合高效益目标，管理灵活。",
                "棉花经济性突出（单价{price:.1f}元/kg），适应地块盐碱度{salt:.2f}和含水量{water:.2f}，适合多种经营模式。"
            ],
            '辣椒': [
                "辣椒经济效益高（单价{price:.1f}元/kg），耐轻度盐碱（地块盐碱度{salt:.2f}），需水量适中（含水量{water:.2f}），适合当前地块条件。",
                "当前地块含水量{water:.2f}、盐碱度{salt:.2f}，辣椒适应性强，单价{price:.1f}元/kg，适合追求高收益的农户。",
                "辣椒单价{price:.1f}元/kg，地块盐碱度{salt:.2f}，含水量{water:.2f}，高附加值，市场需求旺盛。",
                "辣椒适合盐碱度{salt:.2f}、含水量{water:.2f}的地块，单价{price:.1f}元/kg，产量高，收益显著。",
                "地块盐碱度{salt:.2f}，含水量{water:.2f}，辣椒单价{price:.1f}元/kg，经济效益突出，适合高投入高回报模式。",
                "辣椒对当前地块（盐碱度{salt:.2f}，含水量{water:.2f}）有良好适应性，单价{price:.1f}元/kg，产值高，风险可控。",
                "辣椒单价{price:.1f}元/kg，地块含水量{water:.2f}，盐碱度{salt:.2f}，适合高利润目标，管理精细度要求高。",
                "辣椒经济性突出（单价{price:.1f}元/kg），适应地块盐碱度{salt:.2f}和含水量{water:.2f}，适合有经验的种植者。"
            ],
            '苹果': [
                "苹果耐中度盐碱（地块盐碱度{salt:.2f}），适合当前土壤含水量（{water:.2f}），单价{price:.1f}元/kg，产值稳定，经济效益突出，管理难度适中。",
                "当前地块含水量{water:.2f}、盐碱度{salt:.2f}，苹果适应性强，单价{price:.1f}元/kg，适合追求稳定收益的农户。",
                "苹果单价{price:.1f}元/kg，地块盐碱度{salt:.2f}，含水量{water:.2f}，经济性与适应性兼备，投入产出比高。",
                "苹果适合盐碱度{salt:.2f}、含水量{water:.2f}的地块，单价{price:.1f}元/kg，产量稳定，收益可观。",
                "地块盐碱度{salt:.2f}，含水量{water:.2f}，苹果单价{price:.1f}元/kg，经济效益显著，适合长期经营。",
                "苹果对当前地块（盐碱度{salt:.2f}，含水量{water:.2f}）有良好适应性，单价{price:.1f}元/kg，产值高，风险可控。",
                "苹果单价{price:.1f}元/kg，地块含水量{water:.2f}，盐碱度{salt:.2f}，适合高效益目标，管理灵活。",
                "苹果经济性突出（单价{price:.1f}元/kg），适应地块盐碱度{salt:.2f}和含水量{water:.2f}，适合多种经营模式。"
            ],
            '核桃': [
                "核桃耐中度盐碱（地块盐碱度{salt:.2f}），适合当前土壤含水量（{water:.2f}），单价{price:.1f}元/kg，高产值，经济效益突出，管理难度适中。",
                "当前地块含水量{water:.2f}、盐碱度{salt:.2f}，核桃适应性强，单价{price:.1f}元/kg，适合追求高回报的农户。",
                "核桃单价{price:.1f}元/kg，地块盐碱度{salt:.2f}，含水量{water:.2f}，经济性与适应性兼备，投入产出比高。",
                "核桃适合盐碱度{salt:.2f}、含水量{water:.2f}的地块，单价{price:.1f}元/kg，产量稳定，收益可观。",
                "地块盐碱度{salt:.2f}，含水量{water:.2f}，核桃单价{price:.1f}元/kg，经济效益显著，适合长期经营。",
                "核桃对当前地块（盐碱度{salt:.2f}，含水量{water:.2f}）有良好适应性，单价{price:.1f}元/kg，产值高，风险可控。",
                "核桃单价{price:.1f}元/kg，地块含水量{water:.2f}，盐碱度{salt:.2f}，适合高效益目标，管理灵活。",
                "核桃经济性突出（单价{price:.1f}元/kg），适应地块盐碱度{salt:.2f}和含水量{water:.2f}，适合多种经营模式。"
            ],
            '枣树': [
                "枣树耐中度盐碱（地块盐碱度{salt:.2f}），适合当前土壤含水量（{water:.2f}），单价{price:.1f}元/kg，产值高，经济效益突出，管理难度低。",
                "当前地块含水量{water:.2f}、盐碱度{salt:.2f}，枣树适应性强，单价{price:.1f}元/kg，适合追求稳定收益的农户。",
                "枣树单价{price:.1f}元/kg，地块盐碱度{salt:.2f}，含水量{water:.2f}，经济性与适应性兼备，投入产出比高。",
                "枣树适合盐碱度{salt:.2f}、含水量{water:.2f}的地块，单价{price:.1f}元/kg，产量稳定，收益可观。",
                "地块盐碱度{salt:.2f}，含水量{water:.2f}，枣树单价{price:.1f}元/kg，经济效益显著，适合长期经营。",
                "枣树对当前地块（盐碱度{salt:.2f}，含水量{water:.2f}）有良好适应性，单价{price:.1f}元/kg，产值高，风险可控。",
                "枣树单价{price:.1f}元/kg，地块含水量{water:.2f}，盐碱度{salt:.2f}，适合高效益目标，管理灵活。",
                "枣树经济性突出（单价{price:.1f}元/kg），适应地块盐碱度{salt:.2f}和含水量{water:.2f}，适合多种经营模式。"
            ],
            '玉米': [
                "玉米耐轻度盐碱（地块盐碱度{salt:.2f}），适合当前土壤含水量（{water:.2f}），单价{price:.1f}元/kg，产值稳定，经济效益突出，管理难度低。",
                "当前地块含水量{water:.2f}、盐碱度{salt:.2f}，玉米适应性强，单价{price:.1f}元/kg，适合追求稳健收益的农户。",
                "玉米单价{price:.1f}元/kg，地块盐碱度{salt:.2f}，含水量{water:.2f}，经济性与适应性兼备，投入产出比高。",
                "玉米适合盐碱度{salt:.2f}、含水量{water:.2f}的地块，单价{price:.1f}元/kg，产量稳定，收益可观。",
                "地块盐碱度{salt:.2f}，含水量{water:.2f}，玉米单价{price:.1f}元/kg，经济效益显著，适合大面积种植。",
                "玉米对当前地块（盐碱度{salt:.2f}，含水量{water:.2f}）有良好适应性，单价{price:.1f}元/kg，产值高，风险可控。",
                "玉米单价{price:.1f}元/kg，地块含水量{water:.2f}，盐碱度{salt:.2f}，适合高效益目标，管理灵活。",
                "玉米经济性突出（单价{price:.1f}元/kg），适应地块盐碱度{salt:.2f}和含水量{water:.2f}，适合多种经营模式。"
            ],
            '小麦': [
                "小麦耐轻度盐碱（地块盐碱度{salt:.2f}），适合当前土壤含水量（{water:.2f}），单价{price:.2f}元/kg，产值稳定，经济效益突出，管理难度低。",
                "当前地块含水量{water:.2f}、盐碱度{salt:.2f}，小麦适应性强，单价{price:.2f}元/kg，适合追求稳健收益的农户。",
                "小麦单价{price:.2f}元/kg，地块盐碱度{salt:.2f}，含水量{water:.2f}，经济性与适应性兼备，投入产出比高。",
                "小麦适合盐碱度{salt:.2f}、含水量{water:.2f}的地块，单价{price:.2f}元/kg，产量稳定，收益可观。",
                "地块盐碱度{salt:.2f}，含水量{water:.2f}，小麦单价{price:.2f}元/kg，经济效益显著，适合长期经营。",
                "小麦对当前地块（盐碱度{salt:.2f}，含水量{water:.2f}）有良好适应性，单价{price:.2f}元/kg，产值高，风险可控。",
                "小麦单价{price:.2f}元/kg，地块含水量{water:.2f}，盐碱度{salt:.2f}，适合高效益目标，管理灵活。",
                "小麦经济性突出（单价{price:.2f}元/kg），适应地块盐碱度{salt:.2f}和含水量{water:.2f}，适合多种经营模式。"
            ],
            '苜蓿': [
                "苜蓿高度耐盐碱（地块盐碱度{salt:.2f}），适合当前土壤含水量（{water:.2f}），单价{price:.1f}元/kg，产值稳定，经济效益突出，管理难度低。",
                "当前地块含水量{water:.2f}、盐碱度{salt:.2f}，苜蓿适应性强，单价{price:.1f}元/kg，适合追求稳健收益的农户。",
                "苜蓿单价{price:.1f}元/kg，地块盐碱度{salt:.2f}，含水量{water:.2f}，经济性与适应性兼备，投入产出比高。",
                "苜蓿适合盐碱度{salt:.2f}、含水量{water:.2f}的地块，单价{price:.1f}元/kg，产量稳定，收益可观。",
                "地块盐碱度{salt:.2f}，含水量{water:.2f}，苜蓿单价{price:.1f}元/kg，经济效益显著，适合长期经营。",
                "苜蓿对当前地块（盐碱度{salt:.2f}，含水量{water:.2f}）有良好适应性，单价{price:.1f}元/kg，产值高，风险可控。",
                "苜蓿单价{price:.1f}元/kg，地块含水量{water:.2f}，盐碱度{salt:.2f}，适合高效益目标，管理灵活。",
                "苜蓿经济性突出（单价{price:.1f}元/kg），适应地块盐碱度{salt:.2f}和含水量{water:.2f}，适合多种经营模式。"
            ],
            '沙棘': [
                "沙棘耐盐碱（地块盐碱度{salt:.2f}），适合当前土壤含水量（{water:.2f}），单价{price:.1f}元/kg，产值稳定，经济效益突出，管理难度低。",
                "当前地块含水量{water:.2f}、盐碱度{salt:.2f}，沙棘适应性强，单价{price:.1f}元/kg，适合追求生态与经济双重收益的农户。",
                "沙棘单价{price:.1f}元/kg，地块盐碱度{salt:.2f}，含水量{water:.2f}，经济性与适应性兼备，投入产出比高。",
                "沙棘适合盐碱度{salt:.2f}、含水量{water:.2f}的地块，单价{price:.1f}元/kg，产量稳定，收益可观。",
                "地块盐碱度{salt:.2f}，含水量{water:.2f}，沙棘单价{price:.1f}元/kg，经济效益显著，适合长期经营。",
                "沙棘对当前地块（盐碱度{salt:.2f}，含水量{water:.2f}）有良好适应性，单价{price:.1f}元/kg，产值高，风险可控。",
                "沙棘单价{price:.1f}元/kg，地块含水量{water:.2f}，盐碱度{salt:.2f}，适合高效益目标，管理灵活。",
                "沙棘经济性突出（单价{price:.1f}元/kg），适应地块盐碱度{salt:.2f}和含水量{water:.2f}，适合多种经营模式。"
            ],
            '水稻': [
                "水稻需水量大（地块含水量{water:.2f}），适合水分充足地块，单价{price:.1f}元/kg，产值稳定，经济效益突出，管理难度适中。",
                "当前地块含水量{water:.2f}、盐碱度{salt:.2f}，水稻适应性强，单价{price:.1f}元/kg，适合追求稳健收益的农户。",
                "水稻单价{price:.1f}元/kg，地块盐碱度{salt:.2f}，含水量{water:.2f}，经济性与适应性兼备，投入产出比高。",
                "水稻适合盐碱度{salt:.2f}、含水量{water:.2f}的地块，单价{price:.1f}元/kg，产量稳定，收益可观。",
                "地块盐碱度{salt:.2f}，含水量{water:.2f}，水稻单价{price:.1f}元/kg，经济效益显著，适合大面积种植。",
                "水稻对当前地块（盐碱度{salt:.2f}，含水量{water:.2f}）有良好适应性，单价{price:.1f}元/kg，产值高，风险可控。",
                "水稻单价{price:.1f}元/kg，地块含水量{water:.2f}，盐碱度{salt:.2f}，适合高效益目标，管理灵活。",
                "水稻经济性突出（单价{price:.1f}元/kg），适应地块盐碱度{salt:.2f}和含水量{water:.2f}，适合多种经营模式。"
            ]
        }
            
    def get_water_level(self, value: float) -> str:
        if value < 0.065:
            return 'very_low'
        elif value < 0.07:
            return 'low'
        elif value < 0.085:
            return 'medium'
        else:
            return 'high'
            
    def get_salt_level(self, value: float) -> str:
        if value < 0.2:
            return 'very_low'
        elif value < 0.3:
            return 'low'
        elif value < 0.4:
            return 'medium'
        else:
            return 'high'
            
    def get_package_type(self, crop_name):
        """根据主要作物判断适合的套餐类型"""
        if crop_name in ['辣椒', '核桃']:
            return '现金作物型'
        elif crop_name in ['小麦', '玉米']:
            return '稳粮-多元型'
        elif crop_name in ['棉花', '苹果']:
            return '稳健收益型'
        elif crop_name in ['苜蓿']:
            return '生态改良型'
        else:
            return None
            
    def normalize_type(self, crop_type: str) -> str:
        """标准化套餐类型名称"""
        # 移除后缀并处理别名
        if '（林果A）' in crop_type:
            return '高值耐心型'
        elif '（林果B）' in crop_type:
            return '稳健收益型'
        
        crop_type = crop_type.strip()
        
        # 类型映射
        type_mapping = {
            '稳粮-多元型': '稳粮基础型',
            '高值耐心型': '高值耐心型',
            '稳健收益型': '稳健收益型',
            '现金作物型': '现金作物型',
            '高产双季型': '高产双季型',
            '稳粮基础型': '稳粮基础型'
        }
        
        return type_mapping.get(crop_type, crop_type)
        
    def generate_description(self, row: pd.Series) -> str:
        crop = str(row['chosen_crop']).strip()
        water = row['soil_moisture']
        salt = row['salinization']
        price = self.crop_prices.get(crop, None)
        # 优先使用多样化模板
        if crop in self.crop_templates:
            template = random.choice(self.crop_templates[crop])
            return template.format(salt=salt, water=water, price=price)
        # 兼容套餐型
        crop_type = self.normalize_type(crop)
        water_level = self.get_water_level(water)
        salt_level = self.get_salt_level(salt)
        if crop_type in self.package_types:
            package = self.package_types[crop_type]
            parts = []
            features = random.choice(package['features'])
            main_crop, ratio = max(package['crops'].items(), key=lambda x: x[1])
            parts.append(f"{crop_type}套餐{features}，以{main_crop}为主（{self.crop_prices[main_crop]:.1f}元/kg，占比{ratio*100:.0f}%）")
            other_crops = [f"{crop}（{self.crop_prices[crop]:.1f}元/kg，占比{r*100:.0f}%）" 
                         for crop, r in package['crops'].items() 
                         if crop != main_crop]
            parts.append(f"搭配{'、'.join(other_crops)}")
            salt_eval = random.choice(self.salt_eval[salt_level])
            water_eval = random.choice(self.water_eval[water_level])
            parts.append(f"地块盐碱度{salt*100:.1f}%（{salt_eval}），含水量{water*100:.1f}%（{water_eval}）")
            advantage = random.choice(package['advantage'])
            suitable = random.choice(package['suitable'])
            parts.append(f"{advantage}，{suitable}")
            return "，".join(parts) + "。"
        else:
            return f"{crop}适合种植，盐碱度{salt*100:.1f}%，含水量{water*100:.1f}%。"

def extract_crop_from_reasoning(reasoning: str) -> str:
    """取理由字段前两个字作为作物名（去除空格和不可见字符）"""
    return str(reasoning).strip()[:2]

def process_csv(input_file: str, output_file: str = None):
    """处理CSV文件，只要reasoning前两个字与chosen_crop不一致就修正（strip后判断）"""
    if output_file is None:
        output_file = input_file
        
    df = pd.read_csv(input_file)
    generator = FlexibleDescriptionGenerator()
    update_count = 0
    for idx, row in df.iterrows():
        chosen_crop = str(row['chosen_crop']).strip()
        old_reasoning = str(row['reasoning']).strip()
        reasoning_crop = extract_crop_from_reasoning(old_reasoning)
        if reasoning_crop != chosen_crop[:2]:
            df.at[idx, 'reasoning'] = generator.generate_description(row)
            update_count += 1
    # 保存结果
    df.to_csv(output_file, index=False)
    print(f'已更新文件: {output_file}')
    print(f'修正了 {update_count} 条描述（只要前两个字不一致就修正，strip后判断）')

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python flexible_descriptions.py input_file [output_file]")
        sys.exit(1)
        
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    process_csv(input_file, output_file) 