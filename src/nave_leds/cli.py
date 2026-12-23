import matplotlib.pyplot as plt
from .calc_positions import calc_vertices_hex, calc_lines_hex, calc_pos_leds
from .animation import create_animation, anim_arrow_hor, anim_arrow_ver, anim_arrow_ver2
from .snake_game import SnakeGame

RADIUS = 1
CENTER = (0, 0)
LEDS_LAT = 18
LEDS_DIAG = 19

LED_COLOR = {
    'A': (0xFF/255, 0xFF/255, 0xFF/255, 1.0),  # #02C39A
    'B': (0xFF/255, 0xFF/255, 0xFF/255, 0.8),  # #21A6B0
    'C': (0xFF/255, 0xFF/255, 0xFF/255, 0.6),  # #3F88C5
    'D': (0xFF/255, 0xFF/255, 0xFF/255, 0.4),  # #FF57BB
    'E': (0xFF/255, 0xFF/255, 0xFF/255, 0.2),  # #8D397E
    'F': (0xFF/255, 0xFF/255, 0xFF/255, 0.1),  # #1A1B41
}


def main() -> None:
    vertices_x, vertices_y = calc_vertices_hex(radius=RADIUS, center=CENTER)
    led_pos = calc_pos_leds(vertices_x, vertices_y, center=CENTER,
                            leds_lat=LEDS_LAT, leds_diag=LEDS_DIAG)
    hex_data = calc_lines_hex(vertices_x, vertices_y, center=CENTER)
    # anim1 = anim_arrow_hor(hex_data, led_pos, LED_COLOR, left=True)
    # plt.show(block=False)
    # plt.pause(4)
    # plt.close()
    # anim2 = anim_arrow_hor(hex_data, led_pos, LED_COLOR, left=False)
    # plt.show(block=False)
    # plt.pause(4)
    # plt.close()
    # anim3 = anim_arrow_ver(hex_data, led_pos, LED_COLOR, up=True)
    # plt.show(block=False)
    # plt.pause(6)
    # plt.close()
    # anim4 = anim_arrow_ver(hex_data, led_pos, LED_COLOR, up=False)
    # plt.show(block=False)
    # plt.pause(6)
    # plt.close()
    # anim5 = anim_arrow_ver2(hex_data, led_pos, LED_COLOR, up=True)
    # plt.show(block=False)
    # plt.pause(6)
    # plt.close()
    # anim6 = anim_arrow_ver2(hex_data, led_pos, LED_COLOR, up=False)
    # plt.show(block=False)
    # plt.pause(6)
    # plt.close()
    game = SnakeGame(hex_data=hex_data, led_pos=led_pos)
    game.run()

