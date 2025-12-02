# =============================================================================
# 1. 設定 (CONFIG)
# =============================================================================
# この辞書を変更するだけで、実験の主要な側面を調整可能（保守可能性・柔軟性）
CONFIG = {
    # --------------------------------
    # 実験の基本設定
    # --------------------------------
    'experiment_name': 'RM_Experiment_Combined',
    'n_participants': 10,
    'debug_mode': False,  # Trueにするとウィンドウが小さくなる
    'debug_n_trials': 10, # デバッグモードで実行する最大試行数
    
    # --------------------------------
    # モニター設定 (!!! 要調整!!!)
    # --------------------------------
    'monitor': {
        'name': 'default_monitor',
        'width_cm': 34.5,
        'distance_cm': 60.0,
    },
    'screen': {
        'size': [1920, 1080],
        'units': 'deg',
        'fullscr': True,
        'color': [-1, -1, -1]
    },

    # --------------------------------
    # 刺激パラメータ
    # --------------------------------
    'stimuli': {
        'bar_size_deg': [5.7, 0.67],
        'bar_color': [1, 1, 1],
        'fixation_size_deg': 0.5,
        'fixation_color': [1, 1, 1],
        'cursor_color': [1, -1, -1],
    },

    # --------------------------------
    # 独立変数 (IV) とブロック設定
    # --------------------------------
    'factors': {
        'block_types': ['absolute_1way', 'absolute_2way', 'relative_2way'],
        'velocities_deg_per_sec': {
            'low': 8.0,
            'high': 40.0,
        },
        # 左バーの開始位置 (top or bottom)
        'left_bar_start_positions': ['top', 'bottom'],
        # absolute_2wayで回答するターゲットバー
        'target_bar': ['left', 'right'],
    },

    # --------------------------------
    # 試行パラメータ
    # --------------------------------
    'timing': {
        'start_y_pos_deg': 14.0,
        'screen_y_extents_deg': 12.0,
        'stop_y_pos_deg': 0.0,
        'iti_seconds': 1.0,
        'merge_point_random_range_percent': 30,
    },
    
    # --------------------------------
    # ブロック別パラメータ
    # --------------------------------
    'block_params': {
        'absolute_1way': {
            'n_reps': 3,
            'n_practice_reps': 3,
        },
        'absolute_2way': {
            'n_reps': 2,
            'n_practice_reps': 3,
            'offsets_pix': [-12, -8, -3, 0, 3, 8, 12] 
        },
        'relative_2way': {
            'n_reps': 4,
            'n_practice_reps': 3,
            'offsets_pix': [-12, -8, -3, 0, 3, 8, 12] 
        }
    },
    
    # --------------------------------
    # テキストとキー
    # --------------------------------
    'text': {
        'welcome': u"実験へようこそ。\n\n[スペースキー] を押して開始します。",
        'instructions_absolute_1way': (
            u"【位置判断タスクR】\nこのブロックではマウスを使用します\n\n"
            u"画面にバーが1本だけ表示され、上または下に移動し、\n途中で消えます。\n"
            u"バーが最後に消えた場所を覚えてください。\n\n"
            u"その後、マウスポインタが表示されます、\n"
            u"バーが消えた位置を、\n"
            u"マウスでクリックしてください。\n\n"
            u"[スペースキー] でこのブロックを開始します。"
        ),
        'instructions_absolute_2way': (
            u"【位置判断タスクT】\nこのブロックではマウスを使用します\n\n"
            u"2本のバーが画面上のどこかに向かって移動し、\n同時に消えます。\n"
            u"バーが最後に消えた場所を覚えてください。\n"
            u"その後、マウスポインタが表示されます、\n\n"
            u"音声で指示された「左または右」のバーの最終位置を\nマウスでクリックしてください。\n\n"
            u"[スペースキー] でこのブロックを開始します。"
        ),
        'instructions_relative_2way': (
            u"【すれ違い判断タスク】\nこのブロックではキーボードを使用します\n\n"
            u"2本のバーが画面上のどこかに向かって移動し、\n同時に消えます。\n"
            u"バーが「すれ違った」と思ったら [Q] キーを、\n"
            u"「すれ違っていない（または丁度並んだ）」と思ったら [P] キーを\n"
            u"押してください。\n\n"
            u"[スペースキー] でこのブロックを開始します。"
        ),
        'instructions_practice_start': u"これから3回の練習を始めます。\n\n[スペースキー] を押して開始します。",
        'instructions_practice_end': u"練習は終了です。\n\n[スペースキー] を押して本試行を開始します。\n\n[ R ]キーでもう一度テスト試行を実行できます。",
        'prompt_absolute_left': u"「左のバー」が消えた位置をクリックしてください。",
        'prompt_absolute_right': u"「右のバー」が消えた位置をクリックしてください。",
        'block_break': u"いったん休憩です。\n次の準備ができたら [スペースキー] で次のブロックに進みます。",
        'end_experiment': u"実験は終了です。\nありがとうございました。",
    },
    'keys': {
        'relative_yes': 'q',
        'relative_no': 'p',
        'continue': 'space',
        'retry_practice': 'r',
        'quit': 'escape',
        'skip_block': 'm' # デバッグ用: ブロックスキップ
    },
    
    # --------------------------------
    # 音声ファイルパス
    # --------------------------------
    'sounds': {
        'welcome': 'wav/welcome.wav',
        'instructions_absolute_1way': 'wav/instructions_absolute_1way.wav',
        'instructions_absolute_2way': 'wav/instructions_absolute_2way.wav',
        'instructions_relative_2way': 'wav/instructions_relative_2way.wav',
        'instructions_practice_start': 'wav/practice_line.wav',
        'instructions_practice_end': 'wav/main_line.wav',
        'prompt_absolute_left': 'wav/prompt_left.wav',
        'prompt_absolute_right': 'wav/prompt_right.wav',
        'block_break': 'wav/break.wav',
        'end_experiment': 'wav/end.wav',
    }
}

# デバッグモードの場合、ウィンドウ設定を上書き
if CONFIG['debug_mode']:
    CONFIG['screen']['fullscr'] = False
    print("--- デバッグモード有効 ---")
