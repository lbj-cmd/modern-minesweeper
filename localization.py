import os
import pygame
from os.path import join

# 支持的语言列表
supported_languages = ['en', 'zh', 'ja', 'fr', 'de', 'ar']

# 默认语言
default_language = 'en'

# 当前语言
current_language = default_language

# 本地化文本资源
localized_texts = {
    'en': {
        'game_title': 'Minesweeper',
        'difficulty_easy': 'easy',
        'difficulty_medium': 'medium',
        'difficulty_hard': 'hard',
        'difficulty_extreme': 'extreme',
        'settings': 'Settings',
        'sound': 'sound',
        'safe_starting_tile': 'safe starting tile',
        'themes': 'Themes :',
        'controls': 'Controls',
        'close': 'x',
        'controls_text': "- Reveal a tile : left click or [RETURN]\n- Flag / unflag a tile : right click or [f]\n- Chord : middle click or both left and right click or [SPACE]\n- Reset the level : Ctrl+r or F5\n- Zoom in hard and extreme levels : mouse wheel up/down or +/-\n- Move when the board is zoomed : arrows UP/DOWN RIGHT/LEFT\n- Switch sound : [m]\n- Show the suggested safe starting tile : [t]\n- Navigate between themes : scoll up/down or arrows [UP]/[DOWN]\n- Open / close the settings menu : [s]\n- Show this message again : [k]\n- Quit the game : [ECHAP]",
        'theme': 'theme',
        'main_theme': 'main theme',
        'classic_theme': 'classic theme'
    },
    'zh': {
        'game_title': '扫雷',
        'difficulty_easy': '简单',
        'difficulty_medium': '中等',
        'difficulty_hard': '困难',
        'difficulty_extreme': '极限',
        'settings': '设置',
        'sound': '声音',
        'safe_starting_tile': '安全起始格',
        'themes': '主题 :',
        'controls': '控制',
        'close': 'x',
        'controls_text': "- 揭示格子 : 左键点击或 [回车]\n- 标记/取消标记 : 右键点击或 [f]\n- 和弦 : 中键点击或左右键同时点击或 [空格]\n- 重置关卡 : Ctrl+r 或 F5\n- 放大困难和极限关卡 : 鼠标滚轮上下或 +/-\n- 缩放时移动 : 方向键 上/下 左/右\n- 切换声音 : [m]\n- 显示建议的安全起始格 : [t]\n- 在主题之间导航 : 滚动上下或方向键 [上]/[下]\n- 打开/关闭设置菜单 : [s]\n- 再次显示此消息 : [k]\n- 退出游戏 : [ESC]",
        'theme': '主题',
        'main_theme': '主主题',
        'classic_theme': '经典主题'
    },
    'ja': {
        'game_title': 'マインスイーパー',
        'difficulty_easy': '簡単',
        'difficulty_medium': '中級',
        'difficulty_hard': '難しい',
        'difficulty_extreme': '極限',
        'settings': '設定',
        'sound': 'サウンド',
        'safe_starting_tile': '安全なスタートタイル',
        'themes': 'テーマ :',
        'controls': 'コントロール',
        'close': 'x',
        'controls_text': "- タイルを明らかにする : 左クリックまたは [RETURN]\n- フラグ / フラグ解除 : 右クリックまたは [f]\n- コード : 中クリックまたは左右クリック同時または [SPACE]\n- レベルをリセット : Ctrl+r または F5\n- ハードおよびエクストリームレベルをズームイン : マウスホイール上下または +/-\n- ズーム時の移動 : 矢印キー UP/DOWN RIGHT/LEFT\n- サウンド切り替え : [m]\n- 推奨される安全なスタートタイルを表示 : [t]\n- テーマ間を移動 : 上下スクロールまたは矢印キー [UP]/[DOWN]\n- 設定メニューを開く/閉じる : [s]\n- このメッセージを再表示 : [k]\n- ゲームを終了 : [ECHAP]",
        'theme': 'テーマ',
        'main_theme': 'メインテーマ',
        'classic_theme': 'クラシックテーマ'
    },
    'fr': {
        'game_title': 'Démineur',
        'difficulty_easy': 'facile',
        'difficulty_medium': 'moyen',
        'difficulty_hard': 'difficile',
        'difficulty_extreme': 'extrême',
        'settings': 'Paramètres',
        'sound': 'son',
        'safe_starting_tile': 'tuile de départ sûre',
        'themes': 'Thèmes :',
        'controls': 'Contrôles',
        'close': 'x',
        'controls_text': "- Révéler une tuile : clic gauche ou [RETURN]\n- Marquer / démarquer une tuile : clic droit ou [f]\n- Accord : clic central ou clic gauche et droit simultanés ou [SPACE]\n- Réinitialiser le niveau : Ctrl+r ou F5\n- Zoomer sur les niveaux difficiles et extrêmes : roulette de la souris vers le haut/bas ou +/-\n- Déplacer quand le plateau est zoomé : flèches HAUT/BAS DROITE/GAUCHE\n- Basculer le son : [m]\n- Afficher la tuile de départ sûre suggérée : [t]\n- Naviguer entre les thèmes : défilement vers le haut/bas ou flèches [HAUT]/[BAS]\n- Ouvrir / fermer le menu des paramètres : [s]\n- Afficher ce message à nouveau : [k]\n- Quitter le jeu : [ECHAP]",
        'theme': 'thème',
        'main_theme': 'thème principal',
        'classic_theme': 'thème classique'
    },
    'de': {
        'game_title': 'Minesweeper',
        'difficulty_easy': 'einfach',
        'difficulty_medium': 'mittel',
        'difficulty_hard': 'schwer',
        'difficulty_extreme': 'extrem',
        'settings': 'Einstellungen',
        'sound': 'Ton',
        'safe_starting_tile': 'sicheres Startfeld',
        'themes': 'Themen :',
        'controls': 'Steuerung',
        'close': 'x',
        'controls_text': "- Feld aufdecken : Linksklick oder [RETURN]\n- Feld markieren / markierung aufheben : Rechtsklick oder [f]\n- Akkord : Mittelklick oder gleichzeitiger Link- und Rechtsklick oder [SPACE]\n- Level zurücksetzen : Ctrl+r oder F5\n- Auf schwere und extreme Level zoomen : Mausrad hoch/runter oder +/-\n- Bewegen wenn das Brett gezoomt ist : Pfeiltasten HOCH/RUNTER RECHTS/LINKS\n- Ton umschalten : [m]\n- Vorschlagenes sicheres Startfeld anzeigen : [t]\n- Zwischen Themen navigieren : Hoch/runter scrollen oder Pfeiltasten [HOCH]/[RUNTER]\n- Einstellungsmenü öffnen / schließen : [s]\n- Diese Nachricht wieder anzeigen : [k]\n- Spiel beenden : [ECHAP]",
        'theme': 'thema',
        'main_theme': 'hauptthema',
        'classic_theme': 'klassisches thema'
    },
    'ar': {
        'game_title': 'مغامر المина',
        'difficulty_easy': 'سهل',
        'difficulty_medium': 'متوسط',
        'difficulty_hard': 'صعب',
        'difficulty_extreme': 'غاية الصعوبة',
        'settings': 'الإعدادات',
        'sound': 'الصوت',
        'safe_starting_tile': 'البلاط الآمن للبدء',
        'themes': 'السمات :',
        'controls': 'التحكم',
        'close': 'x',
        'controls_text': "- كشف بلاط : نقر بزر اليسار أو [ENTER]\n- وضع علامة / إزالة العلامة : نقر بزر الأيمن أو [f]\n- تنسق : نقر بزر الأوسط أو نقر بزر اليسار والأيمن معًا أو [SPACE]\n- إعادة تعيين المستوى : Ctrl+r أو F5\n- تكبير المستويات الصعبة والغاية الصعوبة : عجلة الماوس لأعلى/أسفل أو +/-\n- التحرك عندما يكون اللوحة مكبرة : مفاتيح الأسهم لأعلى/أسفل يمين/يسار\n- تبديل الصوت : [m]\n- عرض البلاط الآمن المقترح للبدء : [t]\n- التنقل بين السمات : التمرير لأعلى/أسفل أو مفاتيح الأسهم [أعلى]/[أسفل]\n- فتح / إغلاق قائمة الإعدادات : [s]\n- عرض هذه الرسالة مرة أخرى : [k]\n- الخروج من اللعبة : [ECHAP]",
        'theme': 'سمة',
        'main_theme': 'سمة رئيسية',
        'classic_theme': 'سمة كلاسيكية'
    }
}

# 本地化资源路径
localized_paths = {
    'en': {
        'flag_icon': join('asset', 'icons', 'flag_icon.png'),
        'reload_icon': join('asset', 'icons', 'reload_icon.png'),
        'settings_icon': join('asset', 'icons', 'settings_icon.png'),
        'time_icon': join('asset', 'icons', 'time_icon.png'),
        'mine_img': join('asset', 'images', 'mine.png'),
        'flag_img': join('asset', 'images', 'flag.png'),
        'flag2_img': join('asset', 'images', 'flag2.png'),
        'theme_preview_bkg': join('asset', 'logos', 'theme_preview_bkg.png'),
        'logo2': join('asset', 'logos', 'logo2.png'),
        'font': join('asset', 'font', 'JetBrainsMono-SemiBold.ttf'),
        'refresh_sound': join('asset', 'sounds', 'refresh.mp3'),
        'click_sound': join('asset', 'sounds', 'click_sound.wav'),
        'exp_sound': join('asset', 'sounds', 'explosion_sound.wav'),
        'flag_sound': join('asset', 'sounds', 'flag_sound.wav'),
        'unflag_sound': join('asset', 'sounds', 'unflag_sound.wav'),
        'win_sound': join('asset', 'sounds', 'win_sound.wav')
    }
}

# RTL语言列表
rtl_languages = ['ar']

# 文化适配配置
cultural_adaptations = {
    'zh': {
        'difficulty_levels': {
            'easy': {'mines': 10, 'map_size': 10},
            'medium': {'mines': 30, 'map_size': 15},
            'hard': {'mines': 60, 'map_size': 20},
            'extreme': {'mines': 100, 'map_size': 25}
        },
        'game_content': {
            'message_win': '恭喜你赢了！',
            'message_lose': '很遗憾，你输了！'
        }
    },
    'ja': {
        'difficulty_levels': {
            'easy': {'mines': 8, 'map_size': 8},
            'medium': {'mines': 20, 'map_size': 12},
            'hard': {'mines': 40, 'map_size': 16},
            'extreme': {'mines': 80, 'map_size': 20}
        },
        'game_content': {
            'message_win': '勝利です！',
            'message_lose': '敗北です！'
        }
    },
    'ar': {
        'difficulty_levels': {
            'easy': {'mines': 10, 'map_size': 10},
            'medium': {'mines': 30, 'map_size': 15},
            'hard': {'mines': 60, 'map_size': 20},
            'extreme': {'mines': 100, 'map_size': 25}
        },
        'game_content': {
            'message_win': 'تهانينا، فازت!',
            'message_lose': 'للأسف، خسرت!'
        }
    }
}

def get_cultural_adaptation(key, default=None):
    """获取文化适配内容"""
    if current_language in cultural_adaptations and key in cultural_adaptations[current_language]:
        return cultural_adaptations[current_language][key]
    else:
        return default

def set_language(language):
    """设置当前语言"""
    global current_language
    if language in supported_languages:
        current_language = language
        print(f"[LOCALIZATION] 语言已切换为: {current_language}")
        print(f"[LOCALIZATION] RTL布局: {is_rtl()}")
        return True
    else:
        print(f"[LOCALIZATION] 不支持的语言: {language}")
        return False

def get_text(key):
    """获取本地化文本"""
    return localized_texts[current_language].get(key, localized_texts[default_language].get(key, key))

def is_rtl():
    """检查当前语言是否为RTL语言"""
    rtl = current_language in rtl_languages
    # print(f"[LOCALIZATION] RTL布局检查: {rtl}")
    return rtl

def get_text_alignment():
    """获取文本对齐方式，RTL语言返回右对齐，否则左对齐"""
    # pygame的对齐常量在pygame模块中
    return "right" if is_rtl() else "left"

def get_layout_direction():
    """获取布局方向"""
    return -1 if is_rtl() else 1

def get_localized_path(key):
    """获取本地化资源路径"""
    if current_language in localized_paths and key in localized_paths[current_language]:
        return localized_paths[current_language][key]
    elif default_language in localized_paths and key in localized_paths[default_language]:
        return localized_paths[default_language][key]
    else:
        return None