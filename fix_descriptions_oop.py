from dataclasses import dataclass
from typing import Dict, List
import csv
import os
import sys

@dataclass
class CropCharacteristics:
    price: float
    water_need: str
    salt_tolerance: str
    rotation_crops: List[str]
    ecological_benefits: str

class CropManager:
    def __init__(self):
        self.crops: Dict[str, CropCharacteristics] = {
            '辣椒': CropCharacteristics(
                price=16.0,
                water_need='中高',
                salt_tolerance='轻度',
                rotation_crops=['小麦'],
                ecological_benefits='提高土地利用率'
            ),
            '棉花': CropCharacteristics(
                price=7.8,
                water_need='中等',
                salt_tolerance='中度',
                rotation_crops=['玉米'],
                ecological_benefits='改善土壤结构'
            ),
            '枣树': CropCharacteristics(
                price=7.0,
                water_need='中等',
                salt_tolerance='中度',
                rotation_crops=[],
                ecological_benefits='长期改良土壤'
            ),
            '核桃': CropCharacteristics(
                price=16.8,
                water_need='中等',
                salt_tolerance='中度',
                rotation_crops=[],
                ecological_benefits='水土保持'
            ),
            '小麦': CropCharacteristics(
                price=3.19,
                water_need='中等',
                salt_tolerance='轻度',
                rotation_crops=['玉米', '棉花'],
                ecological_benefits='保持地力'
            ),
            '玉米': CropCharacteristics(
                price=1.9,
                water_need='中等',
                salt_tolerance='轻度',
                rotation_crops=['小麦', '棉花'],
                ecological_benefits='增加有机质'
            ),
            '苜蓿': CropCharacteristics(
                price=2.0,
                water_need='中等',
                salt_tolerance='高度',
                rotation_crops=[],
                ecological_benefits='固氮改良土壤'
            ),
            '沙棘': CropCharacteristics(
                price=7.0,
                water_need='低',
                salt_tolerance='高度',
                rotation_crops=[],
                ecological_benefits='防风固沙'
            ),
            '苹果': CropCharacteristics(
                price=8.0,
                water_need='中等',
                salt_tolerance='中度',
                rotation_crops=[],
                ecological_benefits='长期生态效益'
            )
        }

    def get_crop_description(self, crop_name: str, salt_value: float, moisture: float) -> str:
        """生成作物描述"""
        if crop_name not in self.crops:
            return ""
            
        crop = self.crops[crop_name]
        rotation_text = "、".join(crop.rotation_crops) if crop.rotation_crops else crop.ecological_benefits
        
        return (
            f"{crop_name}耐{crop.salt_tolerance}盐碱（{salt_value:.3f}），"
            f"需水量{crop.water_need}（土壤含水量{moisture:.3f}），"
            f"市场价格{crop.price}元/kg，"
            f"{rotation_text}。"
        )

class CSVProcessor:
    def __init__(self, crop_manager: CropManager):
        self.crop_manager = crop_manager

    def process_file(self, file_path: str):
        temp_file = file_path + '.tmp'
        
        with open(file_path, 'r', encoding='utf-8') as fin, \
             open(temp_file, 'w', encoding='utf-8', newline='') as fout:
            
            reader = csv.DictReader(fin)
            writer = csv.DictWriter(fout, fieldnames=reader.fieldnames)
            writer.writeheader()
            
            for row in reader:
                crop = row['chosen_crop']
                if crop in self.crop_manager.crops:
                    # 更新价格
                    row['prev_price'] = self.crop_manager.crops[crop].price
                    
                    # 更新描述
                    salt = float(row['salinization'])
                    moisture = float(row['soil_moisture'])
                    row['reasoning'] = self.crop_manager.get_crop_description(crop, salt, moisture)
                
                writer.writerow(row)
        
        # 替换原文件
        os.replace(temp_file, file_path)
        print(f"已更新文件: {file_path}")

def main():
    crop_manager = CropManager()
    processor = CSVProcessor(crop_manager)
    
    if len(sys.argv) != 2:
        print("用法: python3 fix_descriptions_oop.py <csv文件路径>")
        sys.exit(1)
    file_path = sys.argv[1]
    processor.process_file(file_path)

if __name__ == "__main__":
    main() 