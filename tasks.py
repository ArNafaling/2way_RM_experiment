from psychopy import visual, core, event
from psychopy.tools.monitorunittools import deg2pix, pix2deg

import numpy as np
from config import CONFIG
from trajectory import generate_bar_trajectory, synchronize_trajectories, calculate_trial_parameters
from utils import play_sound

# =============================================================================
# 2. 内部関数 (Internal Functions)
# =============================================================================

def _run_trial_animation(win, stimuli, frame_rate, trial_params):
    """
    2本バー試行のアニメーション部分を実行する共通関数。
    """
    # (...内容は変更なし...)
    # --- パラメータ設定 ---
    velocity_deg_s = trial_params['velocity']
    left_bar_start = trial_params['left_bar_start']
    start_y_deg = CONFIG['timing']['start_y_pos_deg']
    
    # 右バーの開始位置を決定 (左バーと逆)
    right_bar_start = 'bottom' if left_bar_start == 'top' else 'top'
    direction = {'left': left_bar_start, 'right': right_bar_start}

    bar_left_stim = stimuli['bar_left']
    bar_right_stim = stimuli['bar_right']
    
    # --- 合流地点のランダム化 ---
    screen_height_pix = CONFIG['screen']['size'][1]
    center_y_range_pix = screen_height_pix * (CONFIG['timing']['merge_point_random_range_percent'] / 100.0) / 2.0
    center_y_range_deg = pix2deg(center_y_range_pix, win.monitor)
    merge_point_y_deg = np.random.uniform(-center_y_range_deg, center_y_range_deg)

    # --- 試行パラメータの計算 ---
    offset_deg = 0
    if 'offset_pix' in trial_params:
        offset_deg = pix2deg(trial_params['offset_pix'], win.monitor)
    
    params = calculate_trial_parameters(velocity_deg_s, start_y_deg, merge_point_y_deg, offset_deg)

    # --- 開始位置、速度、停止位置を方向に応じて設定 ---
    start_y_map = {'top': start_y_deg, 'bottom': -start_y_deg}
    velocity_sign_map = {'top': -1, 'bottom': 1}
    stop_y_map = {'top': params['stop_y_top'], 'bottom': params['stop_y_bottom']}

    start_y_left = start_y_map[direction['left']]
    start_y_right = start_y_map[direction['right']]
    
    vel_left = velocity_sign_map[direction['left']] * velocity_deg_s
    vel_right = velocity_sign_map[direction['right']] * velocity_deg_s

    stop_y_left = stop_y_map[direction['left']]
    stop_y_right = stop_y_map[direction['right']]

    delay_map = {'top': params['delay_top'], 'bottom': params['delay_bottom']}
    delay_left = delay_map[direction['left']]
    delay_right = delay_map[direction['right']]

    # --- 軌道リストの生成 ---
    traj_left = generate_bar_trajectory(start_y_left, stop_y_left, vel_left, frame_rate, delay_left)
    traj_right = generate_bar_trajectory(start_y_right, stop_y_right, vel_right, frame_rate, delay_right)
    traj_left, traj_right = synchronize_trajectories(traj_left, traj_right)
    
    # --- ブロックタイプに応じた開始シーケンス ---
    if trial_params.get('block_type') == 'relative_2way':
        bar_left_stim.pos = (bar_left_stim.pos[0], start_y_left)
        bar_right_stim.pos = (bar_right_stim.pos[0], start_y_right)
        bar_left_stim.draw()
        bar_right_stim.draw()
        win.flip()
        core.wait(1.0)
        
        win.flip()
        core.wait(1.0)

    # --- 合流地点に十字線を1秒表示 ---
    fixation_stim = stimuli['fixation']
    fixation_stim.pos = (0, merge_point_y_deg)
    fixation_stim.draw()
    win.flip()
    core.wait(1.0)
    
    # --- アニメーションループ ---
    event.clearEvents()
    for frame in range(len(traj_left)):
        y_left = traj_left[frame]
        y_right = traj_right[frame]

        if y_left is not None:
            bar_left_stim.pos = (bar_left_stim.pos[0], y_left)
            bar_left_stim.draw()

        if y_right is not None:
            bar_right_stim.pos = (bar_right_stim.pos[0], y_right)
            bar_right_stim.draw()

        win.flip()
        
        if event.getKeys(keyList=[CONFIG['keys']['quit']]):
            return {'status': 'quit'}
    
    # 分析に必要なパラメータを返す
    return {
        'status': 'ok',
        'merge_point_y_deg': merge_point_y_deg,
        'stop_y_left_deg': stop_y_left,
        'stop_y_right_deg': stop_y_right
    }

def _collect_mouse_response(win, stimuli, prompt_key=None):
    """
    マウス応答を収集する共通関数。事後教示の音声再生もサポート。
    """
    mouse = stimuli['mouse']
    cursor = stimuli['cursor']
    
    # 画面をクリアし、事後教示（音声）を再生
    win.flip()
    if prompt_key:
        sound_path = CONFIG['sounds'][prompt_key]
        play_sound(sound_path)
    
    # マウスとカーソルのリセット位置を計算
    screen_y_extents = CONFIG['timing']['screen_y_extents_deg']
    aspect_ratio = win.size[0] / win.size[1]
    screen_x_extents = screen_y_extents * aspect_ratio
    reset_x = (screen_x_extents * 2 * 0.8) - screen_x_extents
    reset_pos = (reset_x, 0)

    mouse.setPos(newPos=reset_pos)
    cursor.setPos(reset_pos)
    mouse.setVisible(True)
    event.clearEvents(eventType='mouse')

    # 応答収集ループ
    clicked = False
    pos_x, pos_y = None, None
    while not clicked:
        mouse_pos = mouse.getPos()
        cursor.setPos(mouse_pos)
        
        cursor.draw()
        win.flip()
        
        if mouse.getPressed()[0]:
            clicked = True
            pos_x, pos_y = mouse_pos
        
        if event.getKeys(keyList=[CONFIG['keys']['quit']]):
            return 'quit', 'quit'
            
    # クリック後の待機シーケンス
    core.wait(1.0)
    mouse.setPos(newPos=reset_pos)
    cursor.setPos(reset_pos)
    cursor.draw()
    win.flip()
    core.wait(1.0)

    # 終了処理
    mouse.setVisible(False)
    win.flip()
    core.wait(CONFIG['timing']['iti_seconds'])
    
    return pos_x, pos_y

# =============================================================================
# 3. 試行関数 (Trial Functions)
# =============================================================================

def run_relative_trial(win, trial_params, stimuli, frame_rate):
    """
    相対判断タスクの1試行を実行する。
    """
    win.flip()
    win.flip()
    animation_results = _run_trial_animation(win, stimuli, frame_rate, trial_params)
    if animation_results['status'] == 'quit':
        return 'quit', None, None

    win.flip()
    keys = event.waitKeys(keyList=[CONFIG['keys']['relative_yes'], CONFIG['keys']['relative_no'], CONFIG['keys']['quit']], timeStamped=True)
    
    if keys is None:
        print("エラー: キー入力が取得できませんでした。")
        return 'quit', None, None

    key, rt = keys[0]

    if key == CONFIG['keys']['quit']:
        return 'quit', None, None
    
    response = 'yes' if key == CONFIG['keys']['relative_yes'] else 'no'
    core.wait(CONFIG['timing']['iti_seconds'])
    return response, rt, animation_results

def run_absolute_trial(win, trial_params, stimuli, frame_rate):
    """
    絶対判断タスク(2本バー)の1試行を実行する。
    """
    win.flip()
    win.flip()
    animation_results = _run_trial_animation(win, stimuli, frame_rate, trial_params)
    if animation_results['status'] == 'quit':
        return 'quit', 'quit', None

    # 事後教示のキーを決定
    target = trial_params.get('target_bar', 'left') # デフォルトは'left'
    prompt_key = f"prompt_absolute_{target}"

    pos_x, pos_y = _collect_mouse_response(win, stimuli, prompt_key=prompt_key)
    return pos_x, pos_y, animation_results

def run_1way_trial(win, trial_params, stimuli, frame_rate):
    """
    1本バー絶対判断タスクの1試行を実行する。
    """
    win.flip()
    win.flip()
    
    # --- パラメータ設定 ---
    velocity_deg_s = trial_params['velocity']
    bar_direction = trial_params['bar_direction']
    start_y_deg = CONFIG['timing']['start_y_pos_deg']
    
    bar_stim = stimuli['bar_left']
    
    # --- 停止位置のランダム化 ---
    screen_height_pix = CONFIG['screen']['size'][1]
    center_y_range_pix = screen_height_pix * (CONFIG['timing']['merge_point_random_range_percent'] / 100.0) / 2.0
    center_y_range_deg = pix2deg(center_y_range_pix, win.monitor)
    stop_y_deg = np.random.uniform(-center_y_range_deg, center_y_range_deg)

    start_y = start_y_deg if bar_direction == 'top' else -start_y_deg
    velocity = -velocity_deg_s if bar_direction == 'top' else velocity_deg_s

    trajectory = generate_bar_trajectory(start_y, stop_y_deg, velocity, frame_rate)
    
    # --- 待機 ---
    win.flip()
    core.wait(1.0)
    
    # --- アニメーションループ ---
    event.clearEvents()
    for y_pos in trajectory:
        if y_pos is not None:
            bar_stim.pos = (bar_stim.pos[0], y_pos)
            bar_stim.draw()
        win.flip()
        
        if event.getKeys(keyList=[CONFIG['keys']['quit']]):
            return 'quit', 'quit', None

    # --- 応答収集 ---
    pos_x, pos_y = _collect_mouse_response(win, stimuli, prompt_key=None)
    
    # 分析用データを辞書として作成
    analysis_data = {
        'merge_point_y_deg': None, # 1wayには合流地点はない
        'stop_y_left_deg': stop_y_deg,
        'stop_y_right_deg': None # 1wayには右バーはない
    }
    
    return pos_x, pos_y, analysis_data
