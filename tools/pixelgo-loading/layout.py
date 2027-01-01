"""Branche les images de scene.py sur les deux etapes du chargement, avec la meme geometrie :
  1. fenetre de demarrage (Drippy Early Loading) : config/drippyloadingscreen/options.txt
  2. chargement des ressources (Drippy + FancyMenu) : layout drippy_loading_overlay

    python tools/pixelgo-loading/layout.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OPTIONS = ROOT / 'config/drippyloadingscreen/options.txt'
LAYOUT = ROOT / 'config/fancymenu/customization/drippy_loading_overlay_layout.txt'
DIR = '/config/fancymenu/assets/loading/'
BAR_H, TEXT, BALL = 16, '#E6DEFF', 40

EARLY = {
    'window_title': 'PixelGO - To the Sky 2',
    'background_texture_path': DIR + 'scene.apng', 'background_preserve_aspect_ratio': 'true', 'background_color': '#0D0828',
    'hide_logo': 'true',                                   # le logo est dans la scene
    'hide_bar': 'false', 'bar_background_texture_path': DIR + 'bar_frame.png', 'bar_progress_texture_path': DIR + 'bar_fill.apng',
    'bar_width': '-1', 'bar_height': BAR_H, 'bar_position_offset_x': 0, 'bar_position_offset_y': 0,
    'bar_frame_color': '#8F8FD0', 'bar_fill_color': '#A63DFF',
    'bar_show_text': 'true', 'bar_text': 'Mods {progress}%', 'bar_text_color': TEXT, 'bar_text_scale': '1.0',
    'bottom_right_watermark_texture_path': DIR + 'ball_capture.apng',
    'bottom_right_watermark_width': BALL, 'bottom_right_watermark_height': BALL,
    'bottom_right_watermark_position_offset_x': -6, 'bottom_right_watermark_position_offset_y': -4,
    'hide_logger': 'false', 'logger_text_color': '#9A8CD6', 'logger_text_scale': '0.5',
}


def ph(name, **values):
    v = ',"values":{' + ','.join(f'"{k}":"{x}"' for k, x in values.items()) + '}' if values else ''
    return '{"placeholder":"' + name + '"' + v + '}'


def calc(expr):
    return ph('calc', decimal='false', expression=expr)


GW, GH = ph('guiwidth'), ph('guiheight')
HALF = f'floor((0.75*{GW}+{GH}-abs(0.75*{GW}-{GH}))/4)'    # demi-largeur vanilla : min(0.75 w, h) / 2
BAR_X, BAR_W = calc(f'floor({GW}/2)-{HALF}'), calc(f'2*{HALF}')
BAR_Y = f'floor({GH}*0.8325)-{BAR_H // 2}'

COMMON = dict(appearance_delay='no_delay', disappearance_delay='no_delay', fade_in_v2='no_fading', fade_out='no_fading',
              auto_sizing='false', sticky_anchor='false', stay_on_screen='false', anchor_point='top-left', x=0, y=0,
              should_be_affected_by_decoration_overlays='false', base_opacity='1.0')


def block(kind, **props):
    return kind + ' {\n' + ''.join(f'  {k} = {v}\n' for k, v in props.items()) + '}\n\n'


def element(kind, ident, **props):
    return block('element', **{**dict(element_type=kind, instance_identifier='pixelgo-loading-' + ident), **COMMON, **props})


def image(ident, file, **props):
    return element('image', ident, source=f'[source:local]{file}', repeat_texture='false', nine_slice_texture='false',
                   restart_animated_on_menu_load='false', image_tint='#FFFFFF', **props)


def main():
    txt = OPTIONS.read_bytes().decode('utf-8')
    for key, val in EARLY.items():
        txt, n = re.subn(rf"(?m)^([A-Z]:early_loading_{key} = ')[^'\r\n]*(';)", lambda m: m[1] + str(val) + m[2], txt)
        assert n == 1, key
    OPTIONS.write_bytes(txt.encode('utf-8'))

    out = 'type = fancymenu_layout\n\n'
    out += block('layout-meta', identifier='drippy_loading_overlay', render_custom_elements_behind_vanilla='false',
                 last_edited_time=1798844400000, is_enabled='true', widget_identifier_revision=2, randommode='false',
                 randomgroup=1, randomonlyfirsttime='false', layout_index=0)
    out += block('menu_background', instance_identifier='pixelgo-loading-scene', background_type='image', show_background='true',
                 image_path=f'[source:local]{DIR}scene.apng', slide='false', repeat_texture='false', parallax='false',
                 restart_animated_on_menu_load='false')
    out += block('customization', action='backgroundoptions', keepaspectratio='true')
    for w in ('mojang_logo', 'progress_bar'):              # elements vanilla remplaces
        out += block('vanilla_button', element_type='vanilla_button', instance_identifier=w, is_hidden='true',
                     anchor_point='vanilla', x=0, y=0, width=0, height=0)
    out += element('progress_bar', 'bar', bar_texture=f'[source:local]{DIR}bar_fill.apng', bar_nine_slice='false',
                   background_texture=f'[source:local]{DIR}bar_frame.png', background_nine_slice='false', direction='right',
                   progress_for_element_anchor='true', value_mode='percentage', smooth_filling_animation='true',
                   progress_source=ph('game_loading_progress'), width=200, height=BAR_H,
                   advanced_posx=BAR_X, advanced_posy=calc(BAR_Y), advanced_width=BAR_W)
    # au bout de la barre : la Poke Ball roule, Ectoplasma (sprite de l'ecran de monde) la poursuit
    tip = dict(anchor_point='element', anchor_point_element='pixelgo-loading-bar')
    out += image('chaser', '/config/fancymenu/assets/gif123.gif', **{**tip, 'x': -52, 'y': -30, 'width': 40, 'height': 39})
    out += image('ball', DIR + 'ball_roll.apng', **{**tip, 'x': -12, 'y': -4, 'width': 24, 'height': 24})
    out += element('text_v2', 'percent', source=f'^^^%n%Textures {ph("game_loading_progress")}%%n%^^^', source_mode='direct', shadow='false',
                   case_mode='normal', scale='1.0', base_color=TEXT, text_border=0, line_spacing=2, enable_scrolling='false',
                   auto_line_wrapping='false', parse_markdown='true', interactable='false', width=200, height=14,
                   advanced_posx=BAR_X, advanced_posy=calc(f'{BAR_Y}+{BAR_H + 2}'), advanced_width=BAR_W)
    out += image('capture', DIR + 'ball_capture.apng',
                 **dict(anchor_point='bottom-right', x=-BALL - 6, y=-BALL - 4, width=BALL, height=BALL))
    LAYOUT.write_text(out.rstrip() + '\n', encoding='utf-8', newline='\n')
    print('options + layout ecrits')


if __name__ == '__main__':
    main()
