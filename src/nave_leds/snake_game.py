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
        self._draw_background()
        self.food_plot, = self.ax.plot(
            [], [], "o", color="#FF2A55", markersize=9, markeredgecolor="black",
            markeredgewidth=0.8, zorder=4
        )
        self.body_plot, = self.ax.plot(
            [], [], "o", color="#08FF6F", markersize=7.5, markeredgecolor="black",
            markeredgewidth=0.5, zorder=5
        )
        self.head_plot, = self.ax.plot(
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
        v_diag = self.leds_diag-1
        v_lat_start = self.leds_diag
        v_lat_end = total_leds-1
        for k in self.keys:
            for i in range(total_leds):
                self.coords[(k, i)] = np.array(self.led_pos[k][i])
                self.adj[(k, i)] = set()
        for idx_k, k in enumerate(self.keys):
            prev_k = self.keys[(idx_k-1)%6]
            next_k = self.keys[(idx_k+1)%6]
            # sequential conection along the strip itself
            for i in range(total_leds-1):
                self.adj[(k,i)].add((k, i+1))
                self.adj[(k, i+1)].add((k, i))
            # center conection
            for other_k in self.keys:
                if other_k != k:
                    self.adj[(k, 0)].add((other_k, 0))
            corner_nodes = [
                (k, v_diag),
                (k, v_lat_start),
                (prev_k, v_lat_end)
            ]
            for n1 in corner_nodes:
                for n2 in corner_nodes:
                    if n1 != n2:
                        self.adj[n1].add(n2)


    def _get_branch_dir(self, cur_node, cand_node):
        strip, idx = cand_node
        total_leds = self.leds_diag+self.leds_lat
        v_diag = self.leds_diag-1
        v_lat_start = self.leds_diag
        v_lat_end = total_leds-1
        if idx == 0 and cur_node[1] == 0:
            vec = self.coords[(strip, 3)] - self.coords[(strip, 0)]
        elif idx == v_lat_start and cur_node in [(strip, v_diag), (self.keys[(self.keys.index(strip)-1)%6], v_lat_end)]:
            vec = self.coords[(strip, v_lat_start + 3)] - self.coords[(strip, v_lat_start)]
        elif idx == v_lat_end and cur_node[1] in [v_diag, v_lat_start]:
            vec = self.coords[(strip, v_lat_end - 3)] - self.coords[(strip, v_lat_end)]
        elif idx == v_diag and cur_node[1] in [v_lat_start, v_lat_end]:
            vec = self.coords[(strip, v_diag - 3)] - self.coords[(strip, v_diag)]
        else:
            vec = self.coords[cand_node] - self.coords[cur_node]
        norm = np.linalg.norm(vec)
        return vec / norm if norm > 0 else np.zeros(2)


    def _draw_background(self):
        """
        Draw the hexagon structure.
        """
        hex_x, hex_y = self.hex_data["perimeter"]
        self.ax.plot(hex_x, hex_y, color="#CCCCCC", linewidth=0.8, zorder=1)
        for line in self.hex_data["center_vertices"]:
            self.ax.plot(line[0], line[1], color="#CCCCCC", linewidth=0.8, zorder=1)
        all_x = [c[0] for c in self.coords.values()]
        all_y = [c[1] for c in self.coords.values()]
        self.ax.plot(all_x, all_y, "o", color="#E0E0E0", markersize=5,
                     markeredgecolor="black", markeredgewidth=0.4, zorder=2)
        self.ax.set_aspect("equal")


    def reset_game(self):
        """
        Reset the snake, points and food.
        """
        self.snake = deque([("A", 4), ("A", 3), ("A", 2), ("A", 1)])
        self.score = 0
        self.game_over = False
        self.desired_dir = np.array([1.0, 0.0])
        self._spawn_food()
        self._update_title()


    def _spawn_food(self):
        free_nodes = [node for node in self.coords.keys() if node not in self.snake]
        self.food = random.choice(free_nodes) if free_nodes else None


    def _update_title(self):
        if self.game_over:
            self.title_text.set_text(f"GAME OVER! points: {self.score} | press 'R' to RESET")
            self.title_text.set_color("red")
        else:
            self.title_text.set_text(f"points: {self.score} | use arrows keys or WASD")
            self.title_text.set_color("black")


    def _on_key_press(self, event):
        key = event.key.lower()
        if key in ["up", "w"]:
            self.desired_dir = np.array([0.0, 1.0])
        elif key in ["down", "s"]:
            self.desired_dir = np.array([0.0, -1.0])
        elif key in ["left", "a"]:
            self.desired_dir = np.array([-1.0, 0.0])
        elif key in ["right", "d"]:
            self.desired_dir = np.array([1.0, 0.0])
        elif key == "r" and self.game_over:
            self.reset_game()


    def _choose_next_node(self):
        head = self.snake[0]
        neck = self.snake[1] if len(self.snake) > 1 else None
        head_pos = self.coords[head]
        candidates = [n for n in self.adj[head] if n!= neck]
        if not candidates:
            return None
        best_node = None
        best_score = -999
        for c in candidates:
            unit_vec = self._get_branch_dir(head, c)
            alignment = np.dot(unit_vec, self.desired_dir)
            if alignment > best_score:
                best_score=alignment
                best_node = c
        return best_node


    def step(self, frame):
        if self.game_over:
            return self.food_plot, self.body_plot, self.head_plot
        next_node = self._choose_next_node()
        body_wout_tail = list(self.snake)[:-1]
        if next_node is None or next_node in body_wout_tail:
            self.game_over = True
            self._update_title()
            return self.food_plot, self.body_plot, self.head_plot
        self.snake.appendleft(next_node)
        if next_node == self.food:
            self.score += 10
            self._spawn_food()
            self._update_title()
        else:
            self.snake.pop()
        heax_xy = self.coords[self.snake[0]]
        self.head_plot.set_data([heax_xy[0]], [heax_xy[1]])
        if len(self.snake) > 1:
            body_x = [self.coords[n][0] for n in list(self.snake)[1:]]
            body_y = [self.coords[n][1] for n in list(self.snake)[1:]]
            self.body_plot.set_data(body_x, body_y)
        else:
            self.body_plot.set_data([], [])
        if self.food:
            food_xy = self.coords[self.food]
            self.food_plot.set_data([food_xy[0]], [food_xy[1]])
        return self.food_plot, self.body_plot, self.head_plot

    
    def run(
        self,
        speed_ms=160
    ) -> None:
        for param in plt.rcParams:
            if param.startswith("keymap."):
                plt.rcParams[param] = []
        self.anim = FuncAnimation(
            self.fig, self.step, interval=speed_ms, cache_frame_data=False
        )
        plt.show()
    
        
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
    game.run()
