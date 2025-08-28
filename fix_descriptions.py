import pandas as pd
import numpy as np
import sys

# 标准作物价格字典
CROP_PRICES = {
    '辣椒': 16.0,
    '棉花': 7.8,
    '枣树': 7.0,
    '核桃': 16.8,
    '小麦': 3.19,
    '玉米': 1.9,
    '苜蓿': 2.0,
    '沙棘': 7.0,
    '苹果': 8.0
}

# 耐盐碱程度阈值
SALT_TOLERANCE = {
    'light': 0.3,    # 轻度盐碱
    'medium': 0.5,   # 中度盐碱
    'high': 0.7      # 高度盐碱
}

def get_salt_tolerance_level(salt_value):
    if salt_value < SALT_TOLERANCE['light']:
        return '轻度盐碱'
    elif salt_value < SALT_TOLERANCE['medium']:
        return '中度盐碱'
    else:
        return '高度盐碱'

def generate_crop_description(row):
    crop = row['chosen_crop']
    salt = row['salinization']
    moisture = row['soil_moisture']
    
    salt_level = get_salt_tolerance_level(salt)
    
    # 根据作物生成标准描述
    if crop == '辣椒':
        return f"辣椒耐{salt_level}（{salt:.3f}），需水量中高（土壤含水量{moisture:.3f}），产值高（{CROP_PRICES['辣椒']}元/kg），适合与小麦轮作。"
    elif crop == '棉花':
        return f"棉花耐{salt_level}（{salt:.3f}），需水量中等（土壤含水量{moisture:.3f}），产值稳定（{CROP_PRICES['棉花']}元/kg），适合春播且可与玉米轮作。"
    elif crop == '枣树':
        return f"枣树耐{salt_level}（{salt:.3f}），适应性强（土壤含水量{moisture:.3f}），产值稳定（{CROP_PRICES['枣树']}元/kg），长期改良土壤。"
    elif crop == '核桃':
        return f"核桃耐{salt_level}（{salt:.3f}），需水量适中（土壤含水量{moisture:.3f}），高产值（{CROP_PRICES['核桃']}元/kg），生态效益显著。"
    elif crop == '小麦':
        return f"小麦耐{salt_level}（{salt:.3f}），需水量中等（土壤含水量{moisture:.3f}），收益稳定（{CROP_PRICES['小麦']}元/kg），适合与玉米轮作。"
    elif crop == '玉米':
        return f"玉米耐{salt_level}（{salt:.3f}），需水量中等（土壤含水量{moisture:.3f}），产量稳定（{CROP_PRICES['玉米']}元/kg），适合基本农田。"
    elif crop == '苜蓿':
        return f"苜蓿耐{salt_level}（{salt:.3f}），需水量中等（土壤含水量{moisture:.3f}），生态效益高（{CROP_PRICES['苜蓿']}元/kg），改良土壤。"
    elif crop == '沙棘':
        return f"沙棘耐{salt_level}（{salt:.3f}），适应性强（土壤含水量{moisture:.3f}），产值稳定（{CROP_PRICES['沙棘']}元/kg），生态价值高。"
    elif crop == '苹果':
        return f"苹果耐{salt_level}（{salt:.3f}），需水量中等（土壤含水量{moisture:.3f}），收益可观（{CROP_PRICES['苹果']}元/kg），适合长期种植。"
    else:
        return "未知作物类型"

def update_csv_file(file_path):
    # 读取CSV文件
    df = pd.read_csv(file_path)
    
    # 更新价格
    for crop, price in CROP_PRICES.items():
        mask = df['chosen_crop'] == crop
        df.loc[mask, 'prev_price'] = price
    
    # 更新描述
    df['reasoning'] = df.apply(generate_crop_description, axis=1)
    
    # 保存修改后的文件
    df.to_csv(file_path, index=False)
    print(f"已更新文件: {file_path}")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("使用方法: python3 fix_descriptions.py <csv文件路径>")
        sys.exit(1)
        
    file_path = sys.argv[1]
    update_csv_file(file_path) 