import pygame
import sys
import os

# 添加当前目录到系统路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import localization

def test_language_switching():
    """测试语言切换功能"""
    print("=== 测试语言切换功能 ===")
    
    # 测试所有支持的语言
    for lang in localization.supported_languages:
        print(f"\n切换到语言: {lang}")
        localization.set_language(lang)
        
        # 测试文本本地化
        print(f"游戏标题: {localization.get_text('game_title')}")
        print(f"简单难度: {localization.get_text('difficulty_easy')}")
        print(f"中等难度: {localization.get_text('difficulty_medium')}")
        print(f"困难难度: {localization.get_text('difficulty_hard')}")
        print(f"极限难度: {localization.get_text('difficulty_extreme')}")
        print(f"设置: {localization.get_text('settings')}")
        print(f"声音: {localization.get_text('sound')}")
        print(f"安全起始格: {localization.get_text('safe_starting_tile')}")
        print(f"主题: {localization.get_text('themes')}")
        print(f"控制: {localization.get_text('controls')}")
        
        # 测试RTL布局
        print(f"RTL布局: {localization.is_rtl()}")
        print(f"文本对齐: {localization.get_text_alignment()}")
        print(f"布局方向: {localization.get_layout_direction()}")

def test_cultural_adaptation():
    """测试文化适配功能"""
    print("\n=== 测试文化适配功能 ===")
    
    # 测试中文文化适配
    localization.set_language('zh')
    zh_adapt = localization.get_cultural_adaptation('difficulty_levels')
    print(f"中文难度设置: {zh_adapt}")
    
    # 测试日文文化适配
    localization.set_language('ja')
    ja_adapt = localization.get_cultural_adaptation('difficulty_levels')
    print(f"日文难度设置: {ja_adapt}")
    
    # 测试阿拉伯文文化适配
    localization.set_language('ar')
    ar_adapt = localization.get_cultural_adaptation('difficulty_levels')
    print(f"阿拉伯文难度设置: {ar_adapt}")

def test_rtl_support():
    """测试RTL语言支持"""
    print("\n=== 测试RTL语言支持 ===")
    
    # 切换到阿拉伯语
    localization.set_language('ar')
    
    print(f"当前语言: {localization.current_language}")
    print(f"RTL布局: {localization.is_rtl()}")
    print(f"文本对齐: {localization.get_text_alignment()}")
    print(f"布局方向: {localization.get_layout_direction()}")
    
    # 测试RTL文本
    print(f"游戏标题: {localization.get_text('game_title')}")
    print(f"设置: {localization.get_text('settings')}")
    print(f"控制: {localization.get_text('controls')}")

if __name__ == "__main__":
    # 初始化pygame
    pygame.init()
    
    try:
        test_language_switching()
        test_cultural_adaptation()
        test_rtl_support()
        print("\n=== 所有测试完成 ===")
    finally:
        pygame.quit()