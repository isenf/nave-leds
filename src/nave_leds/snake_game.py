import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from collections import deque
import random

from .calc_positions import calc_vertices_hex, calc_lines_hex, calc_pos_leds
from .plot_hex import create_figure


class SnakeGame():
    """
    Snake Game on a Regular Hexagon.
    """
    def __init__(
        self, 
        hex_data,
        led_pos, 
        leds_diag=19, 
        leds_lat=18,
        figsize=(7,7)
    ):
        self.hex_data = hex_data
        self.led_pos = led_pos
        self.leds_diag = leds_diag
        self.leds_lat = leds_lat
        self.keys = ['A', 'B', 'C', 'D', 'E', 'F']

        self.coords = {}
        self.adj = {}
        self._build_graph()
        self.fig, self.ax = create_figure(size=figsize)
        self.food_plot = self.ax.plot(
            [], [], "o", color="#FF2A55", markersize=9, markeredgecolor="black",
            markeredgewidth=0.8, zorder=4
        )
        self.body_plot = self.ax.plot(
            [], [], "o", color="#08FF6F", markersize=7.5, markeredgecolor="black",
            markeredgewidth=0.5, zorder=5
        )
        self.head_plot = self.ax.plot(
            [], [], "o", color="#08C1FF", markersize=9.5, markeredgecolor="black",
            markeredgewidth=1, zorder=6
        )
        self.title_text = self.ax.set_title(
            "points: 0 | use arrows keys or WASD"
        )

        self.desired_dir = np.array([1.0, 0.0])
        self.reset_game()
        self.fig.canvas.mpl_connect("key_press_event", self._on_key_press)


    def _build_graph(self):
        """
        Build the neighbor map based on the geometry of the six strips.
        """
        total_leds = self.leds_diag+self.leds_lat
        for k in self.keys:
            for i in range(total_leds):
                self.coords[(k, i)] = np.array(self.led_pos[k][i])
                self.adj[(k, i)] = set()
        for idx_k, k in enumerate(self.keys):
            prev_k = self.keys[(idx_k-1)%6]
            next_k = self.keys[(idx_k+1)%6]
            for i in range(total_leds-1):   # sequential conection along the strip itself
                self.adj[(k,i)].add((k, i+1))
                self.adj[(k, i+1)].add((k, i))
            for other_k in self.keys:   # center conection
                if other_k != k:
                    self.adj[(k, 0)].add((other_k, 0))
            v_diag = self.leds_diag-1
            v_lat_start = self.leds_lat
            v_lat_end = total_leds-1
            self.adj[(prev_k, v_lat_end)].add((k, v_diag))
            self.adj[(k, v_diag)].add((prev_k, v_lat_end))
            self.adj[(prev_k, v_lat_end)].add((k, v_lat_end))
            self.adj[(k, v_lat_start)].add((prev_k, v_lat_end))


    def reset_game(self):
        pass


    def _on_key_press(self):
        pass


    # def run(
    #     self,
    #     speed_ms=160
    # ) -> None:
    
        
if __name__ == '__main__':    
    RADIUS = 1
    CENTER = (0, 0)
    LEDS_LAT = 18
    LEDS_DIAG = 19

    vertices_x, vertices_y = calc_vertices_hex(radius=RADIUS, center=CENTER)
    led_pos = calc_pos_leds(vertices_x, vertices_y, center=CENTER,
                            leds_lat=LEDS_LAT, leds_diag=LEDS_DIAG)
    hex_data = calc_lines_hex(vertices_x, vertices_y, center=CENTER)
    
    game = SnakeGame(hex_data=hex_data, led_pos=led_pos)
    
    plt.show()
