# decision_logic.py
# 导入必要的模块和库
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # 添加项目根目录到系统路径，方便模块导入

from config.crop_prices import YIELD_TABLE, COST_TABLE, SUBSIDY_TABLE  # 导入作物产量表、成本表和补贴表
import pandas as pd  # 用于处理 CSV 文件

# 计算地租
def compute_rent(soil_moisture, salinization):
    base_rent = 900  # 基础地租，单位：元/亩
    α, β = 0.3, 3  # 土壤含ure - β * salinization)  # 根据公式计算地租水量和盐碱化程度的权重系数
    return base_rent * (1 + α * soil_moisture - β * salinization)  # 返回计算后的地租，单位：元/亩  

# 添加价格调节函数
def adjust_prices(output_path, base_prices):
    """
    根据供应量调整作物价格。
    :param output_path: 输出文件路径，包含供应量数据。
    :param base_prices: 去年的基础价格。
    :return: 调整后的价格字典。
    """
    try:
        # 读取 output.csv 文件，计算每种作物的总产量
        data = pd.read_csv(output_path)
        if 'chosen_crop' not in data.columns or 'total_yield' not in data.columns:
            raise ValueError("output.csv 文件缺少必要的列：'chosen_crop' 或 'total_yield'")

        # 按作物分组计算总产量
        total_yield = data.groupby('chosen_crop')['total_yield'].sum()

        # 添加调试日志
        print("调试信息: total_yield 内容:", total_yield)
        print("调试信息: base_prices 内容:", base_prices)

        # 检查 total_yield.mean() 是否为 0
        if total_yield.mean() == 0:
            raise ValueError("total_yield.mean() 为 0，无法进行价格调整。")

        # 调整价格：产量高的作物价格下降，产量低的作物价格上升
        adjusted_prices = {}
        for crop, base_price in base_prices.items():
            if base_price == 0:
                print(f"警告: 作物 {crop} 的 base_price 为 0，跳过价格调整。")
                adjusted_prices[crop] = 0
                continue

            yield_factor = total_yield.get(crop, 1)  # 获取产量，默认为1避免除零
            # 修改调整因子公式为非线性形式，确保价格不会为负数
            adjustment_factor = max(0.5, 1 + 0.1 * (1 - (yield_factor / total_yield.mean())**0.9))
            adjusted_price = base_price * adjustment_factor
            adjusted_prices[crop] = adjusted_price

            # 输出调节价格的计算过程和公式
            print(f"作物: {crop}")
            print(f"基础价格: {base_price}")
            print(f"产量因子 (yield_factor): {yield_factor}")
            print(f"平均产量 (total_yield.mean()): {total_yield.mean()}")
            print(f"调整因子 (adjustment_factor): {adjustment_factor}")
            print(f"调整后价格 (adjusted_price): {adjusted_price}")

        return adjusted_prices
    except Exception as e:
        print(f"价格调节失败: {e}")
        return base_prices  # 如果失败，返回基础价格

# 计算大农总收益，假设每个农户有3000亩地
def big_farmer_revenue(crop, adjusted_prices, plot):
    """
    大农收益模式：包含地租，投入成本较高，无非农收入。
    """
    yield_per_acre = YIELD_TABLE.get(crop, 0)  # 获取作物的单位产量，单位：kg/亩
    rent_per_acre = compute_rent(plot['soil_moisture'], plot['salinization'])  # 计算每亩地租
    total_acres = 10000  # 每个农户的地块面积，单位：亩
    total_yield = yield_per_acre * total_acres  # 计算总产量
    total_rent = rent_per_acre * total_acres  # 计算总地租
    adjusted_price = adjusted_prices.get(crop, 0)  # 使用调整后的价格
    subsidy = SUBSIDY_TABLE.get(crop, 0)  # 获取补贴
    cost = COST_TABLE.get(crop, 0)  # 获取成本

    # 添加调试日志
    print(f"调试信息: crop={crop}, yield_per_acre={yield_per_acre}, rent_per_acre={rent_per_acre}, total_acres={total_acres}")
    print(f"调试信息: total_yield={total_yield}, total_rent={total_rent}, adjusted_price={adjusted_price}, subsidy={subsidy}, cost={cost}")

    # 检查 adjusted_price 是否为 0
    if adjusted_price == 0:
        print(f"警告: 作物 {crop} 的 adjusted_price 为 0，可能导致收益计算异常。")

    total_revenue = (total_yield * adjusted_price + subsidy * total_acres) - (cost * total_acres + total_rent)  # 根据公式计算总收益
    print(f"计算结果: total_revenue={total_revenue}")
    return total_revenue  # 返回总收益


def compute_small_farmer_revenue(crop, adjusted_prices, plot):
    """
    小农收益模式：不包含地租，投入成本较低，包含非农收入。
    """
    yield_per_acre = YIELD_TABLE[crop]  # 获取作物的单位产量，单位：kg/亩
    total_acres = 10  # 小农的地块面积，单位：亩
    total_yield = yield_per_acre * total_acres  # 计算总产量
    adjusted_price = adjusted_prices.get(crop, 0)  # 使用调整后的价格
    subsidy = SUBSIDY_TABLE.get(crop, 0)  # 获取补贴
    cost = COST_TABLE.get(crop, 0)  # 获取成本
    non_farm_income = 45000  # 非农收入，单位：元
    total_revenue = (total_yield * adjusted_price + subsidy * total_acres) - (cost * total_acres) + non_farm_income  # 根据公式计算总收益
    return total_revenue  # 返回总收益


def compute_cooperative_revenue(crop, adjusted_prices, plot):
    """
    合作社收益模式：包含部分地租，投入成本较高，无非农收入。
    """
    yield_per_acre = YIELD_TABLE[crop]  # 获取作物的单位产量，单位：kg/亩
    rent_per_acre = compute_rent(plot['soil_moisture'], plot['salinization']) * 0.5  # 合作社地租较低
    total_acres = 3000  # 合作社的地块面积，单位：亩
    total_yield = yield_per_acre * total_acres  # 计算总产量
    adjusted_price = adjusted_prices.get(crop, 0)  # 使用调整后的价格
    subsidy = SUBSIDY_TABLE.get(crop, 0)  # 获取补贴
    cost = COST_TABLE.get(crop, 0)  # 获取成本
    total_revenue = (total_yield * adjusted_price + subsidy * total_acres) - (cost * total_acres)  # 根据公式计算总收益
    return total_revenue  # 返回总收益