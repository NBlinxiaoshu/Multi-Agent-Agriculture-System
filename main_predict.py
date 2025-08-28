import sys, os, csv, codecs, pickle
from tqdm import tqdm
import pandas as pd

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.agent_prompt import build_prompt
from core.postprocess  import extract_decision
from llm.openai_caller import call_llm_with_key, API_KEYS
from config.crop_prices import CROP_PRICE_TABLE, YIELD_TABLE
from utils.multithread import run_multithread

# ---------- 全局参数 ----------
DATA_PATH       = 'data'
PLOT_INPUT_PATH = os.path.join(DATA_PATH, 'bigfarmer.csv')
OUTPUT_PATH     = os.path.join(DATA_PATH, 'predictions.csv')

YEAR    = 2025
SEASON  = "spring"
MODE    = "big_farmer"
CRISIS_MODE = None  # 修改：危机模式，CRISIS_MODE = "辣椒"
MAX_SAMPLE = 15          # 测试时可改小

# 定义保存进度的文件路径
PROGRESS_FILE = os.path.join(DATA_PATH, 'progress.pkl')

def save_progress(progress):
    with open(PROGRESS_FILE, 'wb') as f:
        pickle.dump(progress, f)

def load_progress():
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, 'rb') as f:
            return pickle.load(f)
    return None

# 定义单个任务的函数
def process_plot(plot_ctx, crop_prices, pbar):
    prompt = build_prompt(plot_ctx, YEAR, SEASON, crop_prices, MODE, CRISIS_MODE)
    llm_answer = call_llm_with_key(prompt, API_KEYS[0])
    print(f"\n地块 {plot_ctx['plot_id']} 的决策结果：")
    print(llm_answer)  # 打印 LLM 输出的种植理由
    decision = extract_decision(llm_answer) or {}

    chosen_crop = decision.get('chosen_crop', '')
    yield_per_acre = YIELD_TABLE.get(chosen_crop, 0)
    total_yield = yield_per_acre * plot_ctx['total_acres']
    prev_price = crop_prices.get(chosen_crop, 0)

    # 返回结果
    result = {
        'plot_id': plot_ctx['plot_id'],
        'year': YEAR,
        'season': SEASON,
        'chosen_crop': chosen_crop,
        'total_revenue': 0,  # 先占位
        'adjusted_price': 0,  # 先占位
        'prev_price': prev_price,
        'total_yield': total_yield,
        'soil_moisture': plot_ctx['soil_moisture'],
        'salinization': plot_ctx['salinization'],
        'reasoning': decision.get('reason', ''),  # 只保存 reason 字段
    }
    
    # 实时写入结果
    pd.DataFrame([result]).to_csv(
        OUTPUT_PATH,
        mode='a',
        header=not os.path.exists(OUTPUT_PATH),
        index=False,
        encoding='utf-8',
    )
    
    # 更新进度条
    pbar.update(1)
    
    return result

# ---------- 主流程：LLM 预测 ----------
def main():
    all_decisions = []                       # 先把所有地块决策收集起来
    crop_prices   = CROP_PRICE_TABLE.get(YEAR, {})
    if not crop_prices:
        raise ValueError(f"{YEAR} 年的价格表缺失")

    # 加载上次的进度
    progress = load_progress()
    completed_plots = progress.get('completed_plots', set()) if progress else set()

    # 提示从哪里开始预测
    if completed_plots:
        print(f"从上次中断的地方继续，已完成地块数: {len(completed_plots)}")
    else:
        print("从头开始预测")

    task_data_list = []
    with codecs.open(PLOT_INPUT_PATH, 'r', encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            if len(task_data_list) >= MAX_SAMPLE:
                break
                
            plot_id = row.get('plot_id')
            if not plot_id or plot_id in completed_plots:
                continue

            plot_ctx = {
                'plot_id'      : plot_id,
                'soil_moisture': float(row.get('soil_moisture', 0)),
                'salinization' : float(row.get('salinization', 0)),
                'prev_crop'    : row.get('prev_crop', ''),
                'prev_price'   : float(row.get('prev_price', 0)),
                'total_acres'  : 1
            }
            task_data_list.append(plot_ctx)

    # 创建进度条
    with tqdm(total=len(task_data_list), desc="处理地块") as pbar:
        # 使用多线程处理地块
        results = []
        for plot_ctx in task_data_list:
            try:
                result = process_plot(plot_ctx, crop_prices, pbar)
                results.append(result)
            except Exception as e:
                print(f"处理地块 {plot_ctx['plot_id']} 时出错: {e}")

    # 更新进度
    for result in results:
        completed_plots.add(result['plot_id'])
    save_progress({'completed_plots': completed_plots})

    print(f"\n✅ LLM 预测完成，结果已保存 → {OUTPUT_PATH}")
    print(f"共处理 {len(results)} 个地块")

if __name__ == "__main__":
    main()