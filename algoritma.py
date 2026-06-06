"""
Modul Algoritma Pencarian Rute
Mata Kuliah: Analisis dan Strategi Algoritma (ASA)

Membuat rute konveyor belt menggunakan BFS, DFS, Greedy, Dijkstra (DP), dan ACO.
"""

from collections import deque
import heapq
import numpy as np
import random
from struktur_data import DIRECTIONS, smooth_path


def dapatkan_tetangga_valid(grid, r, c, dr, dc, phase, splitter_inputs, merger_outputs, start_rc, goal_rc):
    """
    Mendapatkan koordinat tetangga yang dapat dilalui berdasarkan orientasi port dan splitter/merger.
    """
    height, width = grid.shape
    v_curr = grid[r, c]
    
    if v_curr == 6:  # Merger
        out_dir = merger_outputs.get((r, c))
        if out_dir:
            neighbors = [(r + out_dir[0], c + out_dir[1])]
        else:
            neighbors = []
    else:
        neighbors = []
        for ndr, ndc in DIRECTIONS:
            nr, nc = r + ndr, c + ndc
            if 0 <= nr < height and 0 <= nc < width:
                neighbors.append((nr, nc))

    valid = []
    for nr, nc in neighbors:
        ndr, ndc = nr - r, nc - c
        
        # Cegah gerakan mundur langsung
        if dr is not None and dc is not None:
            if ndr == -dr and ndc == -dc:
                continue
        
        # Validasi arah keluar dari tile saat ini
        if v_curr == 4:  # Port Output
            if (ndr, ndc) != (1, 0):
                continue
        elif v_curr == 5:  # Splitter
            in_dir = splitter_inputs.get((r, c))
            if in_dir and ndr == -in_dir[0] and ndc == -in_dir[1]:
                continue

        # Validasi arah masuk ke tile berikutnya
        v_next = grid[nr, nc]
        
        if v_next == 1:
            if phase != 3:
                continue
        if phase == 1 and v_next == 2:
            continue
            
        if v_next == 3 and (nr, nc) != goal_rc:
            continue
        if v_next == 4 and (nr, nc) != start_rc:
            continue
            
        if (nr, nc) != goal_rc:
            if v_next == 3:  # Port Input
                if (ndr, ndc) != (1, 0):
                    continue
            elif v_next == 5:  # Splitter
                in_dir = splitter_inputs.get((nr, nc))
                if in_dir and (ndr, ndc) != in_dir:
                    continue
            elif v_next == 6:  # Merger
                out_dir = merger_outputs.get((nr, nc))
                if out_dir and ndr == -out_dir[0] and ndc == -out_dir[1]:
                    continue
                
        valid.append((nr, nc, ndr, ndc))
    return valid


def _apakah_bisa_dilewati(grid, r, c, phase):
    """
    Memeriksa kemampuan lintasan sel grid pada fase pathfinding tertentu.
    """
    v = grid[r, c]
    if v == 1:
        if phase == 3:
            return True
        return False
    if phase == 1 and v == 2:
        return False
    return True


def _biaya_sel(grid, r, c, phase):
    """
    Menentukan bobot (cost) per tile untuk optimasi Dijkstra.
    """
    v = grid[r, c]
    if v == 1:
        if phase == 3:
            return 1000
        return None
    if phase == 1 and v == 2:
        return None
    if (phase == 2 or phase == 3) and v == 2:
        return 10
    return 1


def bfs(grid, start_rc, goal_rc, phase, splitter_inputs, merger_outputs):
    """
    Mencari rute terpendek menggunakan Breadth-First Search tanpa bobot.
    """
    start_state = (start_rc[0], start_rc[1], None, None)
    visited = {start_rc}
    queue = deque([(start_state, [start_rc])])

    while queue:
        (r, c, dr, dc), path = queue.popleft()
        if (r, c) == goal_rc:
            return path
        for nr, nc, ndr, ndc in dapatkan_tetangga_valid(grid, r, c, dr, dc, phase, splitter_inputs, merger_outputs, start_rc, goal_rc):
            if (nr, nc) not in visited:
                visited.add((nr, nc))
                queue.append(((nr, nc, ndr, ndc), path + [(nr, nc)]))
    return None


def dfs(grid, start_rc, goal_rc, phase, splitter_inputs, merger_outputs):
    """
    Mencari rute optimal menggunakan DFS yang diarahkan dengan Manhattan distance.
    """
    start_state = (start_rc[0], start_rc[1], None, None)
    visited = set()
    stack = [(start_state, [start_rc])]

    while stack:
        (r, c, dr, dc), path = stack.pop()
        if (r, c) == goal_rc:
            return path
        if (r, c) in visited:
            continue
        visited.add((r, c))
        
        neighbors = dapatkan_tetangga_valid(grid, r, c, dr, dc, phase, splitter_inputs, merger_outputs, start_rc, goal_rc)
        neighbors.sort(key=lambda n: abs(n[0] - goal_rc[0]) + abs(n[1] - goal_rc[1]), reverse=True)
        
        for nr, nc, ndr, ndc in neighbors:
            if (nr, nc) not in visited:
                stack.append(((nr, nc, ndr, ndc), path + [(nr, nc)]))
    return None


def greedy(grid, start_rc, goal_rc, phase, splitter_inputs, merger_outputs):
    """
    Mencari rute optimal menggunakan Greedy Best-First Search dengan heuristik jarak Manhattan.
    """
    def h(r, c):
        return abs(r - goal_rc[0]) + abs(c - goal_rc[1])

    start_state = (start_rc[0], start_rc[1], None, None)
    visited = set()
    heap = [(h(*start_rc), 0, start_rc[0], start_rc[1], None, None, [start_rc])]

    while heap:
        _, g, r, c, dr, dc, path = heapq.heappop(heap)
        if (r, c) == goal_rc:
            return path
        if (r, c) in visited:
            continue
        visited.add((r, c))
        for nr, nc, ndr, ndc in dapatkan_tetangga_valid(grid, r, c, dr, dc, phase, splitter_inputs, merger_outputs, start_rc, goal_rc):
            if (nr, nc) not in visited:
                next_g = g + 1
                f = next_g + h(nr, nc)
                heapq.heappush(heap, (f, next_g, nr, nc, ndr, ndc, path + [(nr, nc)]))
    return None


def dp_route(grid, start_rc, goal_rc, phase, splitter_inputs, merger_outputs):
    """
    Mencari lintasan biaya terendah menggunakan algoritma Pemrograman Dinamis (Dijkstra).
    """
    INF = float('inf')
    start_state = (start_rc[0], start_rc[1], None, None)
    dist = {start_state: 0}
    heap = [(0, start_rc[0], start_rc[1], None, None, [start_rc])]

    while heap:
        cost, r, c, dr, dc, path = heapq.heappop(heap)
        state = (r, c, dr, dc)
        if (r, c) == goal_rc:
            return path
        if cost > dist.get(state, INF):
            continue
        for nr, nc, ndr, ndc in dapatkan_tetangga_valid(grid, r, c, dr, dc, phase, splitter_inputs, merger_outputs, start_rc, goal_rc):
            if (nr, nc) in path:
                continue
            next_state = (nr, nc, ndr, ndc)
            v = grid[nr, nc]
            if v in (3, 4, 5, 6):
                nc_cost = 1
            else:
                nc_cost = _biaya_sel(grid, nr, nc, phase)
            if nc_cost is None:
                continue
            new_cost = cost + nc_cost
            if new_cost < dist.get(next_state, INF):
                dist[next_state] = new_cost
                heapq.heappush(heap, (new_cost, nr, nc, ndr, ndc, path + [(nr, nc)]))
    return None


class KoloniSemut:
    """
    Implementasi optimasi rute berbasis Ant Colony Optimization.
    """
    def __init__(self, grid, phase, splitter_inputs, merger_outputs,
                 n_ants: int = 40,
                 n_iter: int = 80,
                 alpha: float = 1.0,
                 beta: float = 30.0,
                 evap: float = 0.3,
                 lam: int = 10):
        self.grid = grid
        self.phase = phase
        self.splitter_inputs = splitter_inputs
        self.merger_outputs = merger_outputs
        self.H, self.W = grid.shape
        self.n_ants = n_ants
        self.n_iter = n_iter
        self.alpha = alpha
        self.beta = beta
        self.evap = evap
        self.lam = lam
        self.pheromone = np.ones((self.H, self.W)) * 0.1

    def _eta(self, r, c, goal):
        d = abs(r - goal[0]) + abs(c - goal[1])
        return 1.0 / (d + 1e-9)

    def _berjalan(self, start, goal):
        path = [start]
        visited = {start}
        r, c = start
        dr, dc = None, None
        max_steps = self.H * self.W * 2

        for _ in range(max_steps):
            if (r, c) == goal:
                return path
            candidates = []
            for nr, nc, ndr, ndc in dapatkan_tetangga_valid(self.grid, r, c, dr, dc, self.phase, self.splitter_inputs, self.merger_outputs, start, goal):
                if (nr, nc) in visited:
                    continue
                tau = self.pheromone[nr, nc] ** self.alpha
                eta = self._eta(nr, nc, goal)
                weight = tau * (eta ** self.beta)
                
                if dr is not None and dc is not None:
                    if (ndr, ndc) != (dr, dc):
                        weight *= 0.05
                        
                candidates.append(((nr, nc, ndr, ndc), weight))
            if not candidates:
                return None
            total = sum(w for _, w in candidates)
            if total == 0:
                return None
            probs = [w / total for _, w in candidates]
            chosen_state = random.choices([state for state, _ in candidates], weights=probs)[0]
            nr, nc, ndr, ndc = chosen_state
            path.append((nr, nc))
            visited.add((nr, nc))
            r, c = nr, nc
            dr, dc = ndr, ndc
        return None

    def run(self, start, goal):
        best_path = None
        best_score = -1.0

        for _ in range(self.n_iter):
            paths = []
            for _ in range(self.n_ants):
                p = self._berjalan(start, goal)
                if p and p[-1] == goal:
                    paths.append(p)

            self.pheromone *= (1.0 - self.evap)
            self.pheromone = np.clip(self.pheromone, 1e-4, None)

            for p in paths:
                length = len(p)
                turns = 0
                for idx in range(2, len(p)):
                    v1 = (p[idx-1][0] - p[idx-2][0], p[idx-1][1] - p[idx-2][1])
                    v2 = (p[idx][0] - p[idx-1][0], p[idx][1] - p[idx-1][1])
                    if v1 != v2:
                        turns += 1
                
                overlaps = sum(1 for r2, c2 in p if self.grid[r2, c2] == 2)
                cost = length * 25.0 + turns * 75.0 + self.lam * overlaps * 50.0
                score = 1.0 / (cost + 1e-9)
                for r2, c2 in p:
                    self.pheromone[r2, c2] += score
                if score > best_score:
                    best_score = score
                    best_path = p

        return best_path


def aco_route(grid, start_rc, goal_rc, phase, splitter_inputs, merger_outputs):
    """
    Mencari rute optimal menggunakan simulasi kecerdasan kelompok koloni semut (ACO).
    """
    solver = KoloniSemut(grid, phase, splitter_inputs, merger_outputs)
    path = solver.run(start_rc, goal_rc)
    if path:
        return smooth_path(path)
    return None
