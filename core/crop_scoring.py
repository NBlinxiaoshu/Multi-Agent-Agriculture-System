import pandas as pd
import os

# === 1. 路径设置 ===
DATA_PATH = "data"  # 使用项目的data目录
INPUT_PATH = os.path.join(DATA_PATH, "output.csv")  # 使用模型预测输出作为输入
OUTPUT_PATH = os.path.join(DATA_PATH, "scored_output.csv")  # 评分后的输出文件

# === 2. 列名设置 ===
COL_CROP = "chosen_crop"  # 保持与原始预测输出一致
COL_UPDATED = "chosen_crop"  # 这里直接使用chosen_crop，因为我们不需要更新
COL_REV = "total_revenue"

# === 3. 作物评分映射 ===
CROP_ECO_SCORES = {
    "小麦": (1, 2),   # (地下水评分, 盐碱评分)
    "玉米": (1, 2),
    "水稻": (3, 3),
    "棉花": (2, 2),
    "辣椒": (3, 2),
    "苜蓿": (1, 1),
    "核桃": (2, 3),
    "苹果": (2, 2),
    "沙棘": (0, 0),
    "枣":   (1, 1)
}
MAIN_CROPS = {"小麦", "玉米", "水稻"}  # 粮食安全主粮

def calculate_crop_scores():
    """计算作物的生态和粮食安全评分"""
    print(f"开始处理作物评分...")
    
    # === 4. 读取数据 ===
    try:
        df = pd.read_csv(INPUT_PATH)
        print(f"成功读取数据，共 {len(df)} 条记录")
    except Exception as e:
        print(f"读取数据失败: {e}")
        return

    # === 5. 生态评分：地下水 + 盐碱 ===
    print("计算生态评分...")
    df[["gw_score", "sal_score"]] = df[COL_UPDATED].apply(
        lambda c: pd.Series(CROP_ECO_SCORES.get(c, (0, 0)))
    )

    # === 6. 粮食安全评分 ===
    print("计算粮食安全评分...")
    main_ratio = df[COL_UPDATED].isin(MAIN_CROPS).mean()
    print(f"主粮作物比例: {main_ratio:.2%}")

    def fs_score(crop):
        """计算粮食安全评分"""
        if crop in MAIN_CROPS:
            return 0
        elif main_ratio < 0.10:
            return 3
        elif main_ratio < 0.15:
            return 2
        elif main_ratio < 0.20:
            return 1
        else:
            return 0

    df["fs_score"] = df[COL_UPDATED].apply(fs_score)

    # 添加总评分
    df["total_score"] = df["gw_score"] + df["sal_score"] + df["fs_score"]
    
    # 添加评分解释
    df["score_explanation"] = df.apply(
        lambda row: f"地下水影响:{row['gw_score']}, "
                   f"盐碱影响:{row['sal_score']}, "
                   f"粮食安全影响:{row['fs_score']}, "
                   f"总分:{row['total_score']}", 
        axis=1
    )

    # === 7. 保存结果 ===
    try:
        df.to_csv(OUTPUT_PATH, index=False, encoding='utf-8')
        print(f"处理完成，已保存到：{OUTPUT_PATH}")
        
        # 输出评分统计
        print("\n=== 评分统计 ===")
        print(f"平均总分: {df['total_score'].mean():.2f}")
        print("\n各作物平均评分:")
        crop_scores = df.groupby(COL_UPDATED)['total_score'].mean().sort_values(ascending=False)
        for crop, score in crop_scores.items():
            print(f"{crop}: {score:.2f}")
            
    except Exception as e:
        print(f"保存结果失败: {e}")

if __name__ == "__main__":
    calculate_crop_scores() 