#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Representational Momentum 実験 (PsychoPy) - 統合版
"""

from psychopy import visual, core, event, gui, data, monitors
from psychopy.tools.monitorunittools import pix2deg
import os
import itertools
import random

# 機能分離されたモジュールから設定と関数をインポート
from config import CONFIG
from utils import show_instructions, save_data_and_quit, show_countdown
from tasks import run_relative_trial, run_absolute_trial, run_1way_trial

# =============================================================================
# 4. 実験実行
# =============================================================================

def main_experiment_flow():
    """実験全体の流れ（参加者情報、ウィンドウ、ブロック、試行）を管理する"""
    
    # --- 参加者情報とデバッグモードの取得 ---
    exp_info = {'participant': 'P001', 'debug': CONFIG['debug_mode']}
    dlg = gui.DlgFromDict(dictionary=exp_info, title=CONFIG['experiment_name'])
    if not dlg.OK:
        core.quit()
    
    # ダイアログの結果をCONFIGに反映
    CONFIG['debug_mode'] = exp_info['debug']
    
    # デバッグモードの場合、ウィンドウ設定を上書き
    if CONFIG['debug_mode']:
        CONFIG['screen']['fullscr'] = False
        print("--- デバッグモード有効 ---")
    
    # --- データファイルの準備 ---
    filename = (f"data/{exp_info['participant']}_"
                f"{CONFIG['experiment_name']}.csv")
    if not os.path.exists('data'):
        os.makedirs('data')
    
    exp_handler = data.ExperimentHandler(
        name=CONFIG['experiment_name'],
        version='2.0',
        extraInfo=exp_info,
        dataFileName=filename
    )

    # --- モニターとウィンドウの準備 ---
    mon = monitors.Monitor(CONFIG['monitor']['name'])
    mon.setWidth(CONFIG['monitor']['width_cm'])
    mon.setDistance(CONFIG['monitor']['distance_cm'])
    mon.setSizePix(CONFIG['screen']['size'])
    
    win = visual.Window(
        size=CONFIG['screen']['size'],
        monitor=mon,
        units=CONFIG['screen']['units'],
        fullscr=CONFIG['screen']['fullscr'],
        color=CONFIG['screen']['color'],
        allowGUI=False
    )
    frame_rate = win.getActualFrameRate()
    if frame_rate is None:
        frame_rate = 60.0
        print(f"警告: フレームレートを取得できません。{frame_rate}Hz を仮定します。")
    print(f"実測フレームレート: {frame_rate:.2f} Hz")
    
    # --- 刺激の準備 ---
    bar_width, bar_height = CONFIG['stimuli']['bar_size_deg']
    # バーが中央で隣接するように、バーの半分の幅をX座標とする
    bar_x_pos = bar_width / 2.0

    stimuli = {
        'fixation': visual.TextStim(win, text='+', 
                                    pos=(0, 0), 
                                    height=CONFIG['stimuli']['fixation_size_deg'], 
                                    color=CONFIG['stimuli']['fixation_color']),
        'bar_left': visual.Rect(win, 
                                width=bar_width, height=bar_height, 
                                pos=(-bar_x_pos, 0),
                                fillColor=CONFIG['stimuli']['bar_color'], 
                                lineColor=CONFIG['stimuli']['bar_color']),
        'bar_right': visual.Rect(win, 
                                 width=bar_width, height=bar_height, 
                                 pos=(bar_x_pos, 0),
                                 fillColor=CONFIG['stimuli']['bar_color'], 
                                 lineColor=CONFIG['stimuli']['bar_color']),
        'bar': visual.Rect(win, # 1wayタスク用
                           width=bar_width, height=bar_height, 
                           pos=(-bar_x_pos, 0),
                           fillColor=CONFIG['stimuli']['bar_color'], 
                           lineColor=CONFIG['stimuli']['bar_color']),
        'mouse': event.Mouse(win=win, visible=False),
        'cursor': visual.Circle(win, 
                                radius=0.1, 
                                edges=32, 
                                fillColor=CONFIG['stimuli']['cursor_color'], 
                                lineColor=CONFIG['stimuli']['cursor_color'])
    }


    # --- ブロックの準備とランダム化 ---
    block_types = CONFIG['factors']['block_types']
    random.shuffle(block_types)
        
    # --- 実験ループ ---
    show_instructions(win, CONFIG['text']['welcome'], CONFIG['sounds'].get('welcome'))
    
    for block_num, block_type in enumerate(block_types):
        
        # --- ブロックごとの試行リストを作成 ---
        factors = CONFIG['factors']
        velocities = list(factors['velocities_deg_per_sec'].keys())
        left_bar_starts = factors['left_bar_start_positions']
        
        trial_list = []
        
        if block_type == 'relative_2way':
            offsets = CONFIG['block_params']['relative_2way']['offsets_pix']
            combinations = list(itertools.product(velocities, left_bar_starts, offsets))
            for vel, left_start, offset in combinations:
                trial_list.append({
                    'block_type': block_type,
                    'velocity_key': vel,
                    'velocity': factors['velocities_deg_per_sec'][vel],
                    'left_bar_start': left_start,
                    'offset_pix': offset
                })
        elif block_type == 'absolute_2way':
            offsets = CONFIG['block_params']['absolute_2way']['offsets_pix']
            target_bars = factors['target_bar']
            combinations = list(itertools.product(velocities, left_bar_starts, offsets, target_bars))
            for vel, left_start, offset, target in combinations:
                trial_list.append({
                    'block_type': block_type,
                    'velocity_key': vel,
                    'velocity': factors['velocities_deg_per_sec'][vel],
                    'left_bar_start': left_start,
                    'offset_pix': offset,
                    'target_bar': target
                })
        else: # absolute_1way
            combinations = list(itertools.product(velocities, left_bar_starts))
            for vel, left_start in combinations:
                trial_list.append({
                    'block_type': block_type,
                    'velocity_key': vel,
                    'velocity': factors['velocities_deg_per_sec'][vel],
                    'left_bar_start': left_start,
                    'offset_pix': '' # offsetがないことを明示
                })

        # --- ブロックごとの教示 ---
        instruction_key = f"instructions_{block_type}"
        sound_key = f"instructions_{block_type}"
        pressed_key = show_instructions(win, CONFIG['text'][instruction_key], CONFIG['sounds'].get(sound_key))
        
        # デバッグモードでスキップキーが押されたら、このブロックをスキップ
        if CONFIG['debug_mode'] and pressed_key == CONFIG['keys']['skip_block']:
            print(f"--- ブロック '{block_type}' をスキップします ---")
            exp_handler.addData('skipped_block', block_type)
            exp_handler.nextEntry()
            continue
            
        # --- 練習試行 ---
        n_practice_reps = CONFIG['block_params'][block_type].get('n_practice_reps', 0)
        if n_practice_reps > 0:
            while True: # 練習試行のリトライループ
                # 全試行リストから練習用の試行をランダムに n_practice_reps 個だけ抽出
                # trial_listがn_practice_repsより少ない場合に備えてminで小さい方をとる
                num_practice = min(len(trial_list), n_practice_reps)
                practice_trial_list = random.sample(trial_list, num_practice)
                
                practice_trials = data.TrialHandler(trialList=practice_trial_list, nReps=1, method='sequential')
                show_instructions(win, CONFIG['text']['instructions_practice_start'], CONFIG['sounds'].get('instructions_practice_start'))
                
                for trial in practice_trials:
                    # レスポンス変数を初期化
                    pos_x, pos_y, response, rt, analysis_data = None, None, None, None, None
                    
                    if block_type == 'absolute_1way':
                        trial['bar_direction'] = trial['left_bar_start']
                        pos_x, pos_y, analysis_data = run_1way_trial(win, trial, stimuli, frame_rate)
                    elif block_type == 'absolute_2way':
                        pos_x, pos_y, analysis_data = run_absolute_trial(win, trial, stimuli, frame_rate)
                    elif block_type == 'relative_2way':
                        response, rt, analysis_data = run_relative_trial(win, trial, stimuli, frame_rate)
                    
                    # 練習試行ではデータは保存しないが、終了キーはチェック
                    if (pos_x == 'quit') or (response == 'quit'):
                        save_data_and_quit(win, exp_handler)
                
                # 練習終了画面（リトライキーを受け付ける）
                pressed_key = show_instructions(win, 
                                              CONFIG['text']['instructions_practice_end'], 
                                              CONFIG['sounds'].get('instructions_practice_end'),
                                              additional_keys=[CONFIG['keys']['retry_practice']])
                
                # リトライキーが押された場合はループを継続（再試行）、それ以外（スペースキー）ならループを抜ける
                if pressed_key == CONFIG['keys']['retry_practice']:
                    continue
                else:
                    break

        # --- 本番試行 ---
        show_countdown(win) # カウントダウンを表示
        n_reps = CONFIG['block_params'][block_type]['n_reps']
        trials = data.TrialHandler(trialList=trial_list, nReps=n_reps, method='random')
        exp_handler.addLoop(trials)

        # --- 本番試行ループ ---
        trial_counter = 0
        for trial in trials:
            # レスポンス変数を初期化
            pos_x, pos_y, response, rt, analysis_data = None, None, None, None, None

            # --- 試行実行 ---
            if block_type == 'absolute_1way':
                # 1wayタスク用に'bar_direction'キーを追加
                trial['bar_direction'] = trial['left_bar_start']
                pos_x, pos_y, analysis_data = run_1way_trial(win, trial, stimuli, frame_rate)
            elif block_type == 'absolute_2way':
                pos_x, pos_y, analysis_data = run_absolute_trial(win, trial, stimuli, frame_rate)
            elif block_type == 'relative_2way':
                response, rt, analysis_data = run_relative_trial(win, trial, stimuli, frame_rate)

            # --- データ保存 ---
            # 終了チェック
            if (pos_x == 'quit') or (response == 'quit'):
                save_data_and_quit(win, exp_handler)

            # レスポンスデータを追加
            if pos_x is not None:
                exp_handler.addData('clicked_x_deg', pos_x)
                exp_handler.addData('clicked_y_deg', pos_y)
            if response is not None:
                exp_handler.addData('response', response)
                exp_handler.addData('rt', rt)
            
            # --- デバッグ出力 ---
            print(f"DEBUG - Analysis Data: {analysis_data}")
            
            # 分析用データを追加
            if analysis_data:
                # statusキーは不要なので削除
                analysis_data.pop('status', None)
                for key, value in analysis_data.items():
                    exp_handler.addData(key, value)
            
            # TrialHandlerが試行パラメータを自動保存するので、手動追加は不要
            exp_handler.nextEntry()
            
            # デバッグモードの場合、指定試行回数でブロックを中断
            trial_counter += 1
            if CONFIG['debug_mode'] and trial_counter >= CONFIG['debug_n_trials']:
                print(f"--- デバッグモード: {CONFIG['debug_n_trials']}試行でブロックを終了します ---")
                break
        
        if block_num < len(block_types) - 1:
            show_instructions(win, CONFIG['text']['block_break'], CONFIG['sounds'].get('block_break'))

    show_instructions(win, CONFIG['text']['end_experiment'], CONFIG['sounds'].get('end_experiment'))
    save_data_and_quit(win, exp_handler)

if __name__ == '__main__':
    main_experiment_flow()
