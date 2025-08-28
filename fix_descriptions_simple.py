import csv
import os

# 标准作物价格和特性
CROP_INFO = {
    '辣椒': {
        'price': 16.0,
        'water_need': '中高',
        'salt_tolerance': '轻度',
        'rotation': '小麦'
    },
    '棉花': {
        'price': 7.8,
        'water_need': '中等',
        'salt_tolerance': '中度',
        'rotation': '玉米'
    },
    '枣树': {
        'price': 7.0,
        'water_need': '中等',
        'salt_tolerance': '中度',
        'rotation': '长期种植'
    },
    '核桃': {
        'price': 16.8,
        'water_need': '中等',
        'salt_tolerance': '中度',
        'rotation': '长期种植'
    },
    '小麦': {
        'price': 3.19,
        'water_need': '中等',
        'salt_tolerance': '轻度',
        'rotation': '玉米、棉花'
    },
    '玉米': {
        'price': 1.9,
        'water_need': '中等',
        'salt_tolerance': '轻度',
        'rotation': '小麦、棉花'
    },
    '苜蓿': {
        'price': 2.0,
        'water_need': '中等',
        'salt_tolerance': '高度',
        'rotation': '改良土壤'
    },
    '沙棘': {
        'price': 7.0,
        'water_need': '低',
        'salt_tolerance': '高度',
        'rotation': '生态恢复'
    },
    '苹果': {
        'price': 8.0,
        'water_need': '中等',
        'salt_tolerance': '中度',
        'rotation': '长期种植'
    }
}

def format_description(crop, salt_value, moisture):
    """生成标准化的作物描述"""
    info = CROP_INFO[crop]
    return (f"{crop}耐{info['salt_tolerance']}盐碱（{salt_value:.3f}），"
            f"需水量{info['water_need']}（土壤含水量{moisture:.3f}），"
            f"市场价格{info['price']}元/kg，"
            f"适合{info['rotation']}。")

def process_csv(input_file):
    temp_file = input_file + '.tmp'
    
    with open(input_file, 'r', encoding='utf-8') as fin, \
         open(temp_file, 'w', encoding='utf-8', newline='') as fout:
        
        reader = csv.DictReader(fin)
        writer = csv.DictWriter(fout, fieldnames=reader.fieldnames)
        writer.writeheader()
        
        for row in reader:
            crop = row['chosen_crop']
            if crop in CROP_INFO:
                # 更新价格
                row['prev_price'] = CROP_INFO[crop]['price']
                
                # 更新描述
                salt = float(row['salinization'])
                moisture = float(row['soil_moisture'])
                row['reasoning'] = format_description(crop, salt, moisture)
            
            writer.writerow(row)
    
    # 替换原文件
    os.replace(temp_file, input_file)
    print(f"已更新文件: {input_file}")

if __name__ == "__main__":
    file_path = "final_data/大农治理后评价_自由种植模式.csv"
    process_csv(file_path) 