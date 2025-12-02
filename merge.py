import pandas as pd
import numpy as np
import os

RAW_DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'raw')
PROCESSED_DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'processed')

def _calculate_rm(row):
    """Representational Momentum を計算。前方変位を正とする。"""
    left_start_pos = row.get('left_bar_start')
    target = row.get('target_bar')
    block_type = row.get('block_type', '')
    
    # ターゲットの停止位置と運動方向を特定
    if block_type == 'absolute_1way':
        # 1wayは常に左バーの動き（と仮定、あるいはtasks.pyの実装に準拠）
        # tasks.pyでは bar_stim = stimuli['bar_left'] を使用し、
        # bar_direction = trial['left_bar_start'] で制御している。
        stop_y = row.get('stop_y_left_deg')
        motion_origin = left_start_pos
        
    elif block_type == 'absolute_2way':
        if target == 'left':
            stop_y = row.get('stop_y_left_deg')
            motion_origin = left_start_pos
        elif target == 'right':
            stop_y = row.get('stop_y_right_deg')
            # 右バーは左バーと逆の配置からスタートする
            motion_origin = 'top' if left_start_pos == 'bottom' else 'bottom'
        else:
            return None
    else:
        # relativeタスクなど
        return None

    clicked_y = row.get('clicked_y_deg')
    
    if pd.isna(clicked_y) or pd.isna(stop_y) or pd.isna(motion_origin):
        return None

    # 運動方向に応じて計算
    # motion_origin='bottom' -> 上向き (+Y) -> Click > Stop が前方 (+RM)
    # motion_origin='top'    -> 下向き (-Y) -> Click < Stop が前方 (+RM)
    if motion_origin == 'bottom':
        return clicked_y - stop_y
    elif motion_origin == 'top':
        return stop_y - clicked_y
    return None

def _judge_crossed(row):
    """Absolute課題で「すれ違った」と判断したかを判定"""
    if row.get('block_type') != 'absolute_2way':
        return None
        
    clicked_y = row.get('clicked_y_deg')
    merge_y = row.get('merge_point_y_deg')
    start_pos = row.get('left_bar_start')

    if pd.isna(clicked_y) or pd.isna(merge_y) or pd.isna(start_pos):
        return None
        
    if start_pos == 'bottom': # 上向き
        return 1 if clicked_y > merge_y else 0
    elif start_pos == 'top': # 下向き
        return 1 if clicked_y < merge_y else 0
    return None

def _is_imaginary(row):
    """虚数解（物理的に未到達なのに通過と判断）であるかを判定"""
    if row.get('judged_crossed') != 1:
        return 0 # 通過と判断していない場合は虚数解ではない

    # ターゲットの実際の停止位置
    if row.get('target_bar') == 'left':
        stop_y = row.get('stop_y_left_deg')
    elif row.get('target_bar') == 'right':
        stop_y = row.get('stop_y_right_deg')
    else:
        return 0

    merge_y = row.get('merge_point_y_deg')
    start_pos = row.get('left_bar_start')

    if pd.isna(stop_y) or pd.isna(merge_y) or pd.isna(start_pos):
        return 0
        
    # 物理的に未到達か
    if start_pos == 'bottom' and stop_y < merge_y: # 上向きで、停止位置が合流点より手前
        return 1
    elif start_pos == 'top' and stop_y > merge_y: # 下向きで、停止位置が合流点より手前
        return 1
        
    return 0

def create_analysis_dataset():
    """
    RAWデータを結合・前処理し、分析用データセットを作成する
    """
    print("--- Starting Data Merging and Preprocessing ---")
    
    # RAWデータディレクトリからCSVファイルをリストアップ
    try:
        files = [f for f in os.listdir(RAW_DATA_DIR) if f.endswith('.csv.csv')]
        if not files:
            print(f"No .csv.csv files found in {RAW_DATA_DIR}")
            return
    except FileNotFoundError:
        print(f"Raw data directory not found: {RAW_DATA_DIR}")
        return

    # 全CSVを読み込んで結合
    df_list = []
    for f in files:
        try:
            df_list.append(pd.read_csv(os.path.join(RAW_DATA_DIR, f)))
        except Exception as e:
            print(f"Could not read {f}: {e}")
    
    if not df_list:
        print("No dataframes to merge.")
        return

    merged_df = pd.concat(df_list, ignore_index=True)
    print(f"Merged {len(files)} files into a dataframe with shape: {merged_df.shape}")

    # 不要な列を削除
    if 'Unnamed: 0' in merged_df.columns:
        merged_df = merged_df.drop(columns=['Unnamed: 0'])

    # 型変換
    numeric_cols = ['clicked_y_deg', 'stop_y_left_deg', 'stop_y_right_deg', 
                    'merge_point_y_deg', 'offset_pix', 'rt']
    for col in numeric_cols:
        if col in merged_df.columns:
            merged_df[col] = pd.to_numeric(merged_df[col], errors='coerce')

    # 分析用の列を追加
    merged_df['RM_deg'] = merged_df.apply(_calculate_rm, axis=1)
    merged_df['judged_crossed'] = merged_df.apply(_judge_crossed, axis=1)
    merged_df['is_imaginary'] = merged_df.apply(_is_imaginary, axis=1)
    
    # Relative課題の応答を数値化 (yes=1, no=0)
    merged_df['response_binary'] = (merged_df['response'] == 'yes').astype(int)

    # 出力
    if not os.path.exists(PROCESSED_DATA_DIR):
        os.makedirs(PROCESSED_DATA_DIR)
        
    output_path = os.path.join(PROCESSED_DATA_DIR, 'merged_analysis_data.csv')
    merged_df.to_csv(output_path, index=False)
    
    print(f"\nPreprocessing complete. Analysis-ready dataset saved to:")
    print(output_path)
    print("\n--- Columns added ---")
    print(" - RM_deg: Representational Momentum (forward displacement is positive)")
    print(" - judged_crossed: Binary judgment (1/0) for 'absolute_2way' task")
    print(" - is_imaginary: Flag (1/0) for imaginary solution trials")


if __name__ == '__main__':
    create_analysis_dataset()
