import sys, os, csv
import pandas as pd

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.decision_logic import big_farmer_revenue,compute_small_farmer_revenue,compute_cooperative_revenue,adjust_prices
from config.crop_prices import CROP_PRICE_TABLE

# ---------- 全局参数 ----------
DATA_PATH       = 'data'
PREDICTIONS_PATH = os.path.join(DATA_PATH, 'predictions.csv')
OUTPUT_PATH     = os.path.join(DATA_PATH, 'output.csv')

YEAR    = 2025
FIELDNAMES = [
    'plot_id', 'year', 'season', 'chosen_crop',
    'total_revenue', 'adjusted_price',
    'prev_price', 'total_yield',
    'soil_moisture', 'salinization', 'reasoning',
    'sal_score', 'fs_score', 'cat_score', 'gw_score', 'price_score',
    'updated_crop', 'price_score_new', 'sal_score_new', 'gw_score_new', 
    'cat_score_new', 'fs_score_new'
]

# ---------- 主流程：价格结算 ----------
def main():
    # ===== 读取中间文件 predictions.csv =====
    print("正在读取预测结果...")
    all_decisions = pd.read_csv(PREDICTIONS_PATH).to_dict('records')
    crop_prices   = CROP_PRICE_TABLE.get(YEAR, {})
    if not crop_prices:
        raise ValueError(f"{YEAR} 年的价格表缺失")

    print(f"\n共读取到 {len(all_decisions)} 个地块的预测结果")
    print("\n原始作物价格：")
    for crop, price in crop_prices.items():
        print(f"{crop}: {price}")

    # ===== 统一调价 =====
    print("\n开始调整价格...")
    adjusted_prices = adjust_prices(PREDICTIONS_PATH, crop_prices)
    
    print("\n调整后的作物价格：")
    for crop, price in adjusted_prices.items():
        print(f"{crop}: {price}")

    # ===== 统一按新价格计算收益 =====
    print("\n开始计算收益...")
    total_revenue = 0
    for d in all_decisions:
        # 更新prev_price为原始价格
        d['prev_price'] = crop_prices.get(d['chosen_crop'], 0)
        d['adjusted_price'] = adjusted_prices.get(d['chosen_crop'], 0)
        plot_features = {
            'soil_moisture': d['soil_moisture'],
            'salinization' : d['salinization'],
            'total_acres'  : 1
        }
        d['total_revenue'] = compute_small_farmer_revenue(
            d['chosen_crop'], adjusted_prices, plot_features
        )
        total_revenue += d['total_revenue']
        
        # 实时输出每个地块的结果
        print(f"\n地块 {d['plot_id']}:")
        print(f"  选择作物: {d['chosen_crop']}")
        print(f"  调整后价格: {d['adjusted_price']}")
        print(f"  总产量: {d['total_yield']}")
        print(f"  地块收益: {d['total_revenue']}")

    print(f"\n所有地块总收益: {total_revenue}")

    # ===== 写入最终 output.csv =====
    with open(OUTPUT_PATH, 'w', newline='', encoding='utf-8') as fo:
        writer = csv.DictWriter(fo, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(all_decisions)

    print(f"\n✅ 价格结算完成，结果已保存 → {OUTPUT_PATH}")

if __name__ == "__main__":
    main()