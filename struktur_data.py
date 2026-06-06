"""
Modul Struktur Data
Mata Kuliah: Analisis dan Strategi Algoritma (ASA)

Memuat konstanta arah dan utilitas manipulasi koordinat grid.
"""

DIRECTIONS = [(0, 1), (0, -1), (1, 0), (-1, 0)]  # Kanan, Kiri, Bawah, Atas


def dunia_ke_grid(x, y, tinggi_grid):
    """
    Mengonversi koordinat kartesian dunia ke koordinat baris dan kolom grid (2D array).
    """
    return tinggi_grid - 1 - y, x


def smooth_path(path):
    """
    Mendeteksi dan menghapus lintasan melingkar (looping) pada rute konveyor.
    """
    if not path:
        return path
    smoothed = []
    seen = {}
    for idx, cell in enumerate(path):
        if cell in seen:
            prev_idx = seen[cell]
            for removed_cell in smoothed[prev_idx + 1:]:
                if removed_cell in seen:
                    del seen[removed_cell]
            smoothed = smoothed[:prev_idx + 1]
        else:
            seen[cell] = len(smoothed)
            smoothed.append(cell)
    return smoothed
