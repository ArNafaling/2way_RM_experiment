from psychopy import visual, core, event
import pygame
import os
from config import CONFIG

def show_instructions(win, text, sound_path=None, additional_keys=None):
    """
    画面に教示文を表示し、キー入力があるまで待機する。
    音声パスが指定された場合、再生し、キー入力で中断する。
    additional_keys: 追加で待機するキーのリスト
    """
    instructions = visual.TextStim(win, text=text, height=0.7, color='white', alignText='left', anchorHoriz='left')
    
    # --- 音声の準備と再生 ---
    sound = None
    if sound_path and os.path.exists(sound_path):
        init_mixer()
        if _mixer_initialized:
            try:
                sound = pygame.mixer.Sound(sound_path)
                sound.play()
            except Exception as e:
                print(f"音声ファイル '{sound_path}' の再生準備中にエラー: {e}")
                sound = None
    elif sound_path:
        print(f"警告: 音声ファイルが見つかりません: {sound_path}")

    # --- キー入力待機ループ ---
    keys_to_wait = [CONFIG['keys']['continue'], CONFIG['keys']['quit']]
    if additional_keys:
        keys_to_wait.extend(additional_keys)
    if CONFIG['debug_mode']:
        keys_to_wait.append(CONFIG['keys']['skip_block'])
    
    event.clearEvents()
    while True:
        instructions.draw()
        win.flip()
        
        keys = event.getKeys(keyList=keys_to_wait)
        if keys:
            if sound:
                sound.stop()
            
            if keys[0] == CONFIG['keys']['quit']:
                # main_experiment_flowから呼ばれるわけではないので、ここで直接終了処理
                win.close()
                core.quit()

            return keys[0] # 押されたキーを返す
        
        # 念のため毎フレーム終了キーをチェック
        if event.getKeys(keyList=[CONFIG['keys']['quit']]):
            if sound:
                sound.stop()
            win.close()
            core.quit()

def save_data_and_quit(win, exp_handler):
    """
    データを保存し、ウィンドウを閉じて終了する。
    """
    exp_handler.saveAsWideText(exp_handler.dataFileName, delim=',')
    win.close()
    core.quit()

# --- Pygame Mixerによる音声再生 ---
_mixer_initialized = False

def init_mixer():
    """
    (内部関数) pygame.mixerを一度だけ初期化する。
    """
    global _mixer_initialized
    if not _mixer_initialized:
        try:
            pygame.mixer.init()
            _mixer_initialized = True
        except Exception as e:
            print(f"pygame.mixer の初期化に失敗しました: {e}")

def play_sound(wav_path):
    """
    pygame.mixerを使ってWAVファイルを再生する。
    """
    init_mixer()
    if not _mixer_initialized:
        return

    if not os.path.exists(wav_path):
        print(f"警告: 音声ファイルが見つかりません: {wav_path}")
        return
        
    try:
        sound = pygame.mixer.Sound(wav_path)
        sound.play()
    except Exception as e:
        print(f"音声ファイル '{wav_path}' の再生中にエラーが発生しました: {e}")

def show_countdown(win, duration=3):
    """
    指定された秒数のカウントダウンを画面中央に表示する。
    """
    countdown_text = visual.TextStim(win, text='', height=2, color='white')
    
    for i in range(duration, 0, -1):
        countdown_text.setText(str(i))
        countdown_text.draw()
        win.flip()
        core.wait(1.0)
    
    # カウントダウン後に画面をクリア
    win.flip()
