from concurrent.futures import ThreadPoolExecutor, as_completed

def run_multithread(task_fn, task_data_list, max_workers=5):
    """
    使用多线程执行任务。

    :param task_fn: 单个任务的处理函数
    :param task_data_list: 任务数据列表，每个元素可以是单个参数或参数元组
    :param max_workers: 最大线程数
    :return: 所有任务的结果列表
    """
    results = []
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_data = {
            executor.submit(task_fn, *data if isinstance(data, tuple) else (data,)): data 
            for data in task_data_list
        }
        for future in as_completed(future_to_data):
            try:
                results.append(future.result())
            except Exception as e:
                print(f"Task failed: {e}")
    return results