import pandas as pd
import os

# === 1. 设置参数 ===
DATA_PATH = "data"  # 使用项目的data目录
INPUT_FILE = os.path.join(DATA_PATH, "scored_output.csv")  # 使用评分后的文件作为输入
OUTPUT_FILE = os.path.join(DATA_PATH, "updated_output.csv")  # 更新后的输出文件

# 列名设置
COL_CROP = "chosen_crop"
COL_REV = "total_revenue"
COL_FS = "fs_score"
COL_SALT = "salinization"
COL_MOIST = "soil_moisture"

def update_crop_selections():
    """根据评分和环境条件更新作物选择"""
    print("开始处理作物更新...")
    
    try:
        # === 2. 读入数据 ===
        df = pd.read_csv(INPUT_FILE)
        print(f"成功读取数据，共 {len(df)} 条记录")

        # === 3. 计算作物类型数量和收入20%阈值 ===
        print("计算作物统计信息...")
        crop_counts = df[COL_CROP].value_counts()
        df["crop_total_count"] = df[COL_CROP].map(crop_counts)
        
        # 计算每个作物的收入分位数
        df["crop_20pct_rev"] = df.groupby(COL_CROP)[COL_REV].transform(lambda x: x.quantile(0.2))

        # 标记是否为需要更新的治理对象
        df["need_update"] = (
            (df[COL_FS] == 3) &
            (df["crop_total_count"] > 5) &
            (df[COL_REV] <= df["crop_20pct_rev"])
        )

        # === 4. 应用更新规则 ===
        print("应用作物更新规则...")
        def update_crop(row):
            """根据土壤条件更新作物选择"""
            if not row["need_update"]:
                return row[COL_CROP]  # 不更新则返回原作物
            
            salt = row[COL_SALT]
            moist = row[COL_MOIST]
            
            if salt <= 0.35 and moist > 0.075:
                return "水稻"
            elif moist <= 0.075:
                return "玉米"
            elif salt > 0.35 and moist > 0.075:
                return "小麦"
            else:
                return row[COL_CROP]  # 不符合则保留原作物

        df["updated_crop"] = df.apply(update_crop, axis=1)

        # 统计更新信息
        updates = (df[COL_CROP] != df["updated_crop"]).sum()
        print(f"\n共更新了 {updates} 个地块的作物选择")
        
        if updates > 0:
            print("\n更新详情:")
            changes = df[df[COL_CROP] != df["updated_crop"]].groupby([COL_CROP, "updated_crop"]).size()
            for (old, new), count in changes.items():
                print(f"  {old} → {new}: {count}个地块")

        # === 5. 保存结果 ===
        df.to_csv(OUTPUT_FILE, index=False, encoding='utf-8')
        print(f"\n✅ 作物更新完成，已保存至：{OUTPUT_FILE}")
        
        # 输出最终作物分布
        print("\n最终作物分布:")
        final_dist = df["updated_crop"].value_counts()
        for crop, count in final_dist.items():
            print(f"  {crop}: {count}个地块 ({count/len(df):.1%})")
            
    except Exception as e:
        print(f"处理过程出错: {e}")

if __name__ == "__main__":
    update_crop_selections() 