
import random
import tkinter as tk
from collections import deque

# -------- Settings --------
ROWS, COLS = 21, 21          # odd numbers work best
CELL = 26                    # pixels per cell
MARGIN = 12                  # canvas padding
BG = "#121417"
WALL = "#2b2f36"
PATH = "#e8e8e8"
PLAYER = "#74c0fc"
GOAL = "#94d82d"
SOLN = "#ffd43b"
TEXT = "#dbe4ff"

class MazeApp:
    def __init__(self, root):
        self.root = root
        root.title("Simple Maze — DAA: Maze Gen (DFS) + BFS Shortest Path")
        w = COLS*CELL + MARGIN*2
        h = ROWS*CELL + MARGIN*2 + 42
        self.canvas = tk.Canvas(root, width=w, height=h, bg=BG, highlightthickness=0)
        self.canvas.pack()
        self.info = self.canvas.create_text(MARGIN, ROWS*CELL + MARGIN + 18, anchor="w",
                                            fill=TEXT, font=("Arial", 11), text="")
        self.show_solution = False
        self.reset()

        root.bind("<space>", self.on_regen)
        root.bind("<s>", self.on_toggle_solution)
        root.bind("<r>", self.on_solve)
        root.bind("<Left>", lambda e: self.move(-1,0))
        root.bind("<Right>", lambda e: self.move(1,0))
        root.bind("<Up>", lambda e: self.move(0,-1))
        root.bind("<Down>", lambda e: self.move(0,1))

    # -------- Maze generation (randomized DFS backtracker) --------
    def reset(self):
        self.grid = [[1]*COLS for _ in range(ROWS)]   # 1=wall, 0=free
        self._carve(1, 1)
        self.start = (1,1)
        self.goal = (ROWS-2, COLS-2)
        self.player = list(self.start)
        self.solution = self.bfs(self.start, self.goal)
        self.steps = 0
        self.draw()

    def _neighbors_2step(self, r, c):
        for dr, dc in [(0,2),(0,-2),(2,0),(-2,0)]:
            nr, nc = r+dr, c+dc
            if 1 <= nr < ROWS-1 and 1 <= nc < COLS-1:
                yield nr, nc, dr, dc

    def _carve(self, r, c):
        self.grid[r][c] = 0
        dirs = list(self._neighbors_2step(r,c))
        random.shuffle(dirs)
        for nr, nc, dr, dc in dirs:
            if self.grid[nr][nc] == 1:
                self.grid[r+dr//2][c+dc//2] = 0  # knock wall
                self.grid[nr][nc] = 0
                self._carve(nr, nc)

    # -------- BFS shortest path --------
    def bfs(self, start, goal):
        sr, sc = start; gr, gc = goal
        q = deque([(sr, sc)])
        prev = { (sr, sc): None }
        while q:
            r, c = q.popleft()
            if (r,c) == (gr,gc):
                path = []
                at = (gr,gc)
                while at:
                    path.append(at)
                    at = prev[at]
                return list(reversed(path))
            for dr, dc in [(1,0),(-1,0),(0,1),(0,-1)]:
                nr, nc = r+dr, c+dc
                if 0 <= nr < ROWS and 0 <= nc < COLS:
                    if self.grid[nr][nc] == 0 and (nr,nc) not in prev:
                        prev[(nr,nc)] = (r,c)
                        q.append((nr,nc))
        return []

    # -------- Drawing --------
    def draw(self):
        self.canvas.delete("all")
        for r in range(ROWS):
            for c in range(COLS):
                x0 = MARGIN + c*CELL
                y0 = MARGIN + r*CELL
                x1 = x0 + CELL
                y1 = y0 + CELL
                color = WALL if self.grid[r][c] == 1 else PATH
                self.canvas.create_rectangle(x0, y0, x1, y1, fill=color, width=0)

        if self.show_solution and self.solution:
            for (r,c) in self.solution:
                x0 = MARGIN + c*CELL + CELL*0.25
                y0 = MARGIN + r*CELL + CELL*0.25
                x1 = x0 + CELL*0.5
                y1 = y0 + CELL*0.5
                self.canvas.create_rectangle(x0, y0, x1, y1, fill=SOLN, width=0)

        sr, sc = self.start
        gr, gc = self.goal
        pr, pc = self.player
        def center(r,c):
            return (MARGIN + c*CELL + CELL//2, MARGIN + r*CELL + CELL//2)
        sx, sy = center(sr, sc)
        gx, gy = center(gr, gc)
        px, py = center(pr, pc)
        self.canvas.create_oval(sx-8, sy-8, sx+8, sy+8, fill=PATH, outline="#9be15d", width=3)
        self.canvas.create_oval(gx-10, gy-10, gx+10, gy+10, fill=GOAL, outline="#6aa114", width=2)
        self.canvas.create_oval(px-8, py-8, px+8, py+8, fill=PLAYER, outline="", width=0)

        self.info = self.canvas.create_text(
            MARGIN, ROWS*CELL + MARGIN + 18, anchor="w",
            fill=TEXT, font=("Arial", 11),
            text="Arrows: move   Space: new maze   S: toggle solution   R: recompute solution   "
                 f"Steps: {self.steps}   Shortest: {len(self.solution) if self.solution else 0}"
        )

    # -------- Controls --------
    def move(self, dx, dy):
        r, c = self.player
        nr, nc = r+dy, c+dx
        if 0 <= nr < ROWS and 0 <= nc < COLS and self.grid[nr][nc] == 0:
            self.player = [nr, nc]
            self.steps += 1
            self.draw()
            if tuple(self.player) == self.goal:
                self.flash_goal()

    def flash_goal(self):
        for k in range(6):
            self.canvas.after(70)
            color = "#ffe066" if k%2==0 else GOAL
            gr, gc = self.goal
            x = MARGIN + gc*CELL + CELL//2
            y = MARGIN + gr*CELL + CELL//2
            self.canvas.create_oval(x-14, y-14, x+14, y+14, outline=color, width=4)
            self.canvas.update()

    def on_regen(self, _=None):
        self.reset()

    def on_toggle_solution(self, _=None):
        self.show_solution = not self.show_solution
        self.draw()

    def on_solve(self, _=None):
        self.solution = self.bfs(tuple(self.player), self.goal)
        self.draw()

if __name__ == "__main__":
    random.seed()
    root = tk.Tk()
    app = MazeApp(root)
    root.mainloop()
