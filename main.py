import numpy as np
import time
from struktur_data import dunia_ke_grid, smooth_path
from algoritma import bfs, dfs, greedy, dp_route, aco_route
from kalkulator_ipm import hitung_aliran_ipm
from visualisasi import visualisasikan_grid, visualisasikan_grafik_ringkasan


class PabrikSatisfactory:
    def __init__(self):
        self.width = 20
        self.height = 15
        self.grid = np.zeros((self.height, self.width), dtype=int)
        self.labels = {}
        self.splitter_inputs = {}
        self.merger_outputs = {}
        self.routes = []
        self.active_algo = "ACO"
        self._inisialisasi_pabrik()

    def _w2rc(self, x, y):
        return dunia_ke_grid(x, y, self.height)

    def _tandai(self, x, y, value, label=None):
        r, c = self._w2rc(x, y)
        self.grid[r, c] = value
        if label:
            self.labels[(r, c)] = label

    def _inisialisasi_pabrik(self):
        #Penempatan Splitter dan Merger Logistik
        self._tandai(4, 14, 5, "SPLIT")
        self.splitter_inputs[self._w2rc(4, 14)] = (1, 0)
        
        self._tandai(3, 13, 5, "SPL1")
        self.splitter_inputs[self._w2rc(3, 13)] = (1, 0)
        
        self._tandai(7, 13, 5, "SPL2")
        self.splitter_inputs[self._w2rc(7, 13)] = (1, 0)
        
        self._tandai(3, 8, 6, "MRG1")
        self.merger_outputs[self._w2rc(3, 8)] = (1, 0)
        
        self._tandai(2, 7, 5, "SPL3")
        self.splitter_inputs[self._w2rc(2, 7)] = (0, -1)
        
        self._tandai(7, 8, 6, "MRG2")
        self.merger_outputs[self._w2rc(7, 8)] = (1, 0)

        #Jalur Kiri - 2 Constructor Iron Rod
        for i, x in enumerate([2, 3], 1):
            self._tandai(x, 12, 3, "I")
            self._tandai(x, 11, 1, f"CON_ROD_{i}")
            self._tandai(x, 10, 4, "O")

        #Jalur Kanan - 3 Constructor Iron Plate
        for i, x in enumerate([6, 7, 8], 1):
            self._tandai(x, 12, 3, "I")
            self._tandai(x, 11, 1, f"CON_PLT_{i}")
            self._tandai(x, 10, 4, "O")

        #Jalur Screw - 3 Constructor Screw
        for i, x in enumerate([1, 2, 3], 1):
            self._tandai(x, 6, 3, "I")
            self._tandai(x, 5, 1, f"CON_SCR_{i}")
            self._tandai(x, 4, 4, "O")

        #Penempatan Assembler 1
        self._tandai(6, 3, 1)
        self._tandai(6, 2, 1)
        self._tandai(7, 3, 1)
        self._tandai(7, 2, 1)
        self._tandai(6, 4, 3, "I1")
        self._tandai(7, 4, 3, "I2")
        self._tandai(7, 1, 4, "O")
        r_center, c_center = self._w2rc(6.5, 2.5)
        self.labels[(r_center, c_center)] = "ASM1"

        #Penempatan Assembler 2
        self._tandai(9, 3, 1)
        self._tandai(9, 2, 1)
        self._tandai(10, 3, 1)
        self._tandai(10, 2, 1)
        self._tandai(9, 4, 3, "I1")
        self._tandai(10, 4, 3, "I2")
        self._tandai(10, 1, 4, "O")
        r_center, c_center = self._w2rc(9.5, 2.5)
        self.labels[(r_center, c_center)] = "ASM2"

    def _lukis_jalur(self, path):
        for r, c in path[1:-1]:
            if self.grid[r, c] == 0:
                self.grid[r, c] = 2

    def _hitung_overlap(self, path):
        return sum(1 for r, c in path[1:-1] if self.grid[r, c] == 2)

    def _kalkulasi_rute(self, algo_fn, start_xy, goal_xy, phase, algo_name, label=""):
        start_rc = self._w2rc(*start_xy)
        goal_rc = self._w2rc(*goal_xy)
        
        path = None
        used_phase = phase
        
        path = algo_fn(self.grid.copy(), start_rc, goal_rc, used_phase, self.splitter_inputs, self.merger_outputs)
        
        if path is None and used_phase < 2:
            used_phase = 2
            path = algo_fn(self.grid.copy(), start_rc, goal_rc, 2, self.splitter_inputs, self.merger_outputs)
            
        if path is None and used_phase < 3:
            used_phase = 3
            path = algo_fn(self.grid.copy(), start_rc, goal_rc, 3, self.splitter_inputs, self.merger_outputs)
            
        if path is None:
            print(f"  [{algo_name}] {label} -> GAGAL")
            return None, 0, used_phase
            
        path = smooth_path(path)
        overlaps = self._hitung_overlap(path)
        self._lukis_jalur(path)
        self.routes.append((label, path))
        return path, overlaps, used_phase

    def jalankan_simulasi_routing(self):
        algorithms = [
            ("BFS",    bfs),
            ("DFS",    dfs),
            ("Greedy", greedy),
            ("DP",     dp_route),
            ("ACO",    aco_route),
        ]

        ROUTES_SEQUENCE = [
            # SPLIT UTAMA
            ((4, 14), (3, 13), "SPLIT->SPL1"),
            ((4, 14), (7, 13), "SPLIT->SPL2"),
            
            # DISTRIBUSI ROD
            ((3, 13), (2, 12), "SPL1->CON_ROD_1_I"),
            ((3, 13), (3, 12), "SPL1->CON_ROD_2_I"),
            
            # DISTRIBUSI PLATE
            ((7, 13), (6, 12), "SPL2->CON_PLT_1_I"),
            ((7, 13), (7, 12), "SPL2->CON_PLT_2_I"),
            ((7, 13), (8, 12), "SPL2->CON_PLT_3_I"),
            
            # ROD KE SCREW
            ((2, 10), (3, 8), "CON_ROD_1_O->MRG1"),
            ((3, 10), (3, 8), "CON_ROD_2_O->MRG1"),
            ((3, 8), (2, 7), "MRG1->SPL3"),
            ((2, 7), (1, 6), "SPL3->CON_SCR_1_I"),
            ((2, 7), (2, 6), "SPL3->CON_SCR_2_I"),
            ((2, 7), (3, 6), "SPL3->CON_SCR_3_I"),
            
            # PLATE KE MRG2 & ASSEMBLER
            ((6, 10), (7, 8), "CON_PLT_1_O->MRG2"),
            ((7, 10), (7, 8), "CON_PLT_2_O->MRG2"),
            ((8, 10), (10, 4), "CON_PLT_3_O->ASM2_I2"),
            ((7, 8), (7, 4), "MRG2->ASM1_I2"),
            
            # FINAL KE ASSEMBLER
            ((1, 4), (6, 4), "CON_SCR_1_O->ASM1_I1"),
            ((2, 4), (9, 4), "CON_SCR_2_O->ASM2_I1"),
            ((3, 4), (6, 4), "CON_SCR_3_O->ASM1_I1"),
        ]

        print("=" * 68)
        print("  ANALISIS KINERJA ALGORITMA ROUTING PADA JALUR PABRIK")
        print("=" * 68)

        benchmark_results = {}

        for algo_name, algo_fn in algorithms:
            print(f"\n{'-'*68}")
            print(f"  ALGORITMA : {algo_name} (Benchmark 5 Iterasi)")
            print(f"{'-'*68}")

            run_times = []
            run_lengths = []
            run_overlaps = []
            run_routes_saved = []
            run_grid_saved = []

            for iter_idx in range(1, 6):
                self.grid = np.zeros((self.height, self.width), dtype=int)
                self.labels = {}
                self.splitter_inputs = {}
                self.merger_outputs = {}
                self.routes = []
                self.active_algo = algo_name
                self._inisialisasi_pabrik()

                t_start = time.perf_counter()

                total_length  = 0
                total_overlaps = 0
                success_count  = 0
                total_count    = 0

                for (sx, sy), (gx, gy), label in ROUTES_SEQUENCE:
                    total_count += 1
                    path, ov, final_phase = self._kalkulasi_rute(
                        algo_fn, (sx, sy), (gx, gy),
                        phase=1, algo_name=algo_name, label=label
                      )
                    if path:
                        success_count += 1
                        total_length  += len(path)
                        total_overlaps += ov

                t_end   = time.perf_counter()
                exec_ms = (t_end - t_start) * 1000

                run_times.append(exec_ms)
                run_lengths.append(total_length)
                run_overlaps.append(total_overlaps)
                run_routes_saved.append(list(self.routes))
                run_grid_saved.append(self.grid.copy())

                print(f"  [Iter {iter_idx}] Sukses: {success_count}/{total_count}  Waktu: {exec_ms:.3f} ms  Pjg: {total_length}  Ov: {total_overlaps}")

            avg_time = sum(run_times) / 5.0
            
            best_idx = 0
            best_val = (run_overlaps[0], run_lengths[0])
            for i in range(1, 5):
                val = (run_overlaps[i], run_lengths[i])
                if val < best_val:
                    best_val = val
                    best_idx = i

            best_len = run_lengths[best_idx]
            best_ov = run_overlaps[best_idx]
            
            score = (best_len * 1.0) + (best_ov * 10.0) + (avg_time * 0.1)

            benchmark_results[algo_name] = {
                "avg_time": avg_time,
                "best_len": best_len,
                "best_ov": best_ov,
                "score": score
            }

            self.routes = run_routes_saved[best_idx]
            self.grid = run_grid_saved[best_idx]

            flow = hitung_aliran_ipm(self.routes)
            f_screw_1 = flow.get("CON_SCR_1_O->ASM1_I1", 0.0) + flow.get("CON_SCR_3_O->ASM1_I1", 0.0)
            f_plate_1 = flow.get("MRG2->ASM1_I2", 0.0)
            eff_1 = min(1.0, min(f_screw_1 / 40.0, f_plate_1 / 20.0) if f_screw_1 and f_plate_1 else 0.0) * 100.0
            
            f_screw_2 = flow.get("CON_SCR_2_O->ASM2_I1", 0.0)
            f_plate_2 = flow.get("CON_PLT_3_O->ASM2_I2", 0.0)
            eff_2 = min(1.0, min(f_screw_2 / 40.0, f_plate_2 / 20.0) if f_screw_2 and f_plate_2 else 0.0) * 100.0

            print(f"\n  +- RINGKASAN (ITERASI TERBAIK) {'-'*30}")
            print(f"  |  Panjang Jalur Terbaik: {best_len} tiles")
            print(f"  |  Total Overlaps       : {best_ov}")
            print(f"  |  Rata-rata Waktu      : {avg_time:.3f} ms")
            print(f"  |  Efisiensi Assembler 1: {eff_1:.1f}%")
            print(f"  |  Efisiensi Assembler 2: {eff_2:.1f}%")
            print(f"  |  Skor Keseluruhan     : {score:.3f}")
            print(f"  +{'-'*45}")

            visualisasikan_grid(
                self.grid, self.height, self.width, self.labels, self.routes,
                self.active_algo, self.splitter_inputs, self.merger_outputs,
                title=f"Sistem Manufaktur - {algo_name}", show=False
            )

        algos = list(benchmark_results.keys())
        tercepat = min(algos, key=lambda a: benchmark_results[a]["avg_time"])
        terpendek = min(algos, key=lambda a: benchmark_results[a]["best_len"])
        overlap_terendah = min(algos, key=lambda a: benchmark_results[a]["best_ov"])
        terbaik = min(algos, key=lambda a: benchmark_results[a]["score"])

        print("\n" + "=" * 68)
        print("  HASIL BENCHMARKING AKHIR & KATEGORI PEMENANG")
        print("=" * 68)
        print(f"  1. TERCEPAT (Avg Exec Time)  : {tercepat} ({benchmark_results[tercepat]['avg_time']:.3f} ms)")
        print(f"  2. PALING EFISIEN (Path Len) : {terpendek} ({benchmark_results[terpendek]['best_len']} tiles)")
        print(f"  3. OVERLAP TERENDAH (Overlaps): {overlap_terendah} ({benchmark_results[overlap_terendah]['best_ov']} overlaps)")
        print(f"  4. TERBAIK KESELURUHAN (Score): {terbaik} (Skor: {benchmark_results[terbaik]['score']:.3f})")
        print("=" * 68)

        flow = hitung_aliran_ipm(self.routes)
        suplai_kanan = flow.get("SPL2->CON_PLT_1_I", 0.0) + flow.get("SPL2->CON_PLT_2_I", 0.0) + flow.get("SPL2->CON_PLT_3_I", 0.0)
        suplai_kiri = flow.get("SPL1->CON_ROD_1_I", 0.0) + flow.get("SPL1->CON_ROD_2_I", 0.0)
        suplai_rod_screw = flow.get("SPL3->CON_SCR_1_I", 0.0) + flow.get("SPL3->CON_SCR_2_I", 0.0) + flow.get("SPL3->CON_SCR_3_I", 0.0)
        kebutuhan_rod_screw = 30.0
        screw_eff = (suplai_rod_screw / kebutuhan_rod_screw) * 100.0
        
        print("\n" + "=" * 68)
        print("  LAPORAN ANALISIS LOAD BALANCING (ALIRAN IPM)")
        print("=" * 68)
        print(f"  - Suplai Mesin Kanan (CON_PLT_1-CON_PLT_3)  : {suplai_kanan:.2f} / 90.00 IPM")
        print(f"  - Suplai Mesin Kiri (CON_ROD_1-CON_ROD_2)   : {suplai_kiri:.2f} / 30.00 IPM")
        deficit = int(kebutuhan_rod_screw - suplai_rod_screw)
        if deficit > 0:
            print(f"  - Efisiensi Mesin Screw                     : Efisiensi: {screw_eff:.2f}% - BOTTLENECK TERDETEKSI: Defisit {deficit} Rod/menit")
        else:
            print(f"  - Efisiensi Mesin Screw                     : Efisiensi: {screw_eff:.2f}% - KESEIMBANGAN TERCAPAI: Defisit 0 Rod/menit")
        print("=" * 68)
        print("\n  Menampilkan visualisasi dan grafik perbandingan...")
        print("=" * 68)

        visualisasikan_grafik_ringkasan(benchmark_results)


if __name__ == "__main__":
    pabrik = PabrikSatisfactory()
    pabrik.jalankan_simulasi_routing()
