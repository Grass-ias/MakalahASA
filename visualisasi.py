"""
Modul Visualisasi Grafis
Mata Kuliah: Analisis dan Strategi Algoritma (ASA)

Mengisolasi rendering tata letak grid 2D dan perbandingan diagram batang komparatif performa algoritma.
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from kalkulator_ipm import hitung_aliran_ipm


def visualisasikan_grid(grid, height, width, labels, routes, active_algo, splitter_inputs, merger_outputs, title=None, show=True):
    """
    Menggambar representasi spasial pabrik 2D beserta jalur aliran conveyor belt.
    """
    if title is None:
        title = f"Sistem Manufaktur & Virtual Splitter ({active_algo})"
        
    cmap = ListedColormap([
        '#1A1A24',  # 0: Kosong
        '#4A4A5A',  # 1: Bodi Mesin
        '#2C2C3A',  # 2: Belt Cell
        '#FF6B6B',  # 3: Input Port
        '#51CF66',  # 4: Output Port
        '#FCC419',  # 5: Splitter
        '#FF922B'   # 6: Merger
    ])
    
    fig, ax = plt.subplots(figsize=(14, 10))
    fig.patch.set_facecolor('#111116')
    ax.set_facecolor('#1A1A24')
    
    ax.imshow(grid, cmap=cmap, vmin=0, vmax=6)
    
    ax.set_xticks(np.arange(-0.5, width, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, height, 1), minor=True)
    ax.grid(which="minor", color="#2A2A35", linestyle='-', linewidth=1)
    ax.tick_params(which="minor", size=0)
    
    ax.set_xticks(np.arange(width))
    ax.set_yticks(np.arange(height))
    ax.set_yticklabels(np.arange(height - 1, -1, -1))
    
    ax.tick_params(colors='#8E8E9E', labelsize=9)
    ax.xaxis.label.set_color('#8E8E9E')
    ax.yaxis.label.set_color('#8E8E9E')
    ax.title.set_color('#FFFFFF')

    for (r, c), text in labels.items():
        if "SPL" in text:
            font_color = '#FCC419'
        elif "MRG" in text:
            font_color = '#FF922B'
        elif text in ["I", "I1", "I2"]:
            font_color = '#FF6B6B'
        elif text == "O":
            font_color = '#51CF66'
        else:
            font_color = '#FFFFFF'
        
        fontsize = 7 if "\n" in text or len(text) > 4 else 8
        ax.text(c, r, text, ha='center', va='center',
                color=font_color, fontsize=fontsize, fontweight='bold',
                bbox=dict(facecolor='#111116', alpha=0.6, boxstyle='round,pad=0.2', edgecolor='none'))

    route_colors = [
        '#4DABF7', '#3BC9DB', '#38D9A9', '#FF8787', '#FFD43B',
        '#DA77F2', '#B197FC', '#FF922B', '#82C91E', '#E599F7',
        '#A5D8FF', '#FFC9C9'
    ]

    n_routes = len(routes)
    adj = {k: set() for k in range(n_routes)}
    has_overlap = [False] * n_routes
    
    for k in range(n_routes):
        path_k = set(routes[k][1])
        for j in range(k + 1, n_routes):
            path_j = set(routes[j][1])
            if path_k & path_j:
                adj[k].add(j)
                adj[j].add(k)
                has_overlap[k] = True
                has_overlap[j] = True
                
    colors = {}
    overlapping_indices = [k for k in range(n_routes) if has_overlap[k]]
    for k in overlapping_indices:
        used_colors = {colors[neighbor] for neighbor in adj[k] if neighbor in colors}
        c = 0
        while c in used_colors:
            c += 1
        colors[k] = c
        
    if colors:
        num_colors = max(colors.values()) + 1
    else:
        num_colors = 0
        
    offsets = [0.0] * n_routes
    spacing = 0.12
    for k in range(n_routes):
        if has_overlap[k]:
            if num_colors > 1:
                offsets[k] = (colors[k] - (num_colors - 1) / 2.0) * spacing
            else:
                offsets[k] = 0.0

    flow = hitung_aliran_ipm(routes)
    for i, (label, path) in enumerate(routes):
        color = route_colors[i % len(route_colors)]
        offset = offsets[i]
        
        xs = [c + offset for r, c in path]
        ys = [r + offset for r, c in path]
        
        ax.plot(xs, ys, color=color, linewidth=2.5, label=label, alpha=0.9)
        ax.plot(xs[0], ys[0], marker='o', color=color, markersize=5)
        ax.plot(xs[-1], ys[-1], marker='x', color=color, markersize=6, markeredgewidth=2)

        if len(path) > 1:
            flow_val = flow.get(label, 0.0)
            flow_str = f"{int(flow_val)} IPM" if flow_val.is_integer() else f"{flow_val:.1f} IPM"
            
            mid_idx = len(path) // 2
            r_mid, c_mid = path[mid_idx]
            x_mid = c_mid + offset
            y_mid = r_mid + offset
            
            ax.text(x_mid, y_mid, flow_str, ha='center', va='center',
                    color='#FFFFFF', fontsize=7, fontweight='bold',
                    bbox=dict(facecolor=color, alpha=0.85, boxstyle='round,pad=0.2', edgecolor='none'))

    plt.title(title, fontsize=14, fontweight='bold', pad=15)
    ax.legend(bbox_to_anchor=(1.04, 1), loc="upper left", facecolor='#1E1E2F', edgecolor='#2C2C3A', labelcolor='#FFFFFF', fontsize=9)
    plt.tight_layout()
    
    if show:
        plt.show()


def visualisasikan_grafik_ringkasan(data):
    """
    Membuat 3 grafik batang komparatif performa algoritma (panjang lintasan, overlap, waktu) dengan highlight kuning untuk pemenang/seri.
    """
    algos = list(data.keys())
    path_lengths = [data[a]["best_len"] for a in algos]
    overlaps = [data[a]["best_ov"] for a in algos]
    avg_times = [data[a]["avg_time"] for a in algos]
    
    min_len = min(path_lengths)
    min_ov = min(overlaps)
    min_time = min(avg_times)
    
    plt.style.use('dark_background')
    fig, axs = plt.subplots(1, 3, figsize=(18, 6))
    fig.patch.set_facecolor('#111116')
    
    # Subplot 1: Panjang Lintasan
    axs[0].set_facecolor('#1A1A24')
    colors0 = ['#FCC419' if val == min_len else '#4DABF7' for val in path_lengths]
    bars0 = axs[0].bar(algos, path_lengths, color=colors0, edgecolor='#2C2C3A', width=0.6)
    axs[0].set_title("Total Path Length (Tiles)", color='#FFFFFF', fontsize=11, fontweight='bold', pad=10)
    axs[0].set_ylabel("Tiles", color='#8E8E9E')
    axs[0].grid(axis='y', color='#2A2A35', linestyle='--', linewidth=0.5)
    axs[0].tick_params(colors='#8E8E9E')
    for bar in bars0:
        yval = bar.get_height()
        axs[0].text(bar.get_x() + bar.get_width()/2.0, yval + max(path_lengths)*0.01, f"{int(yval)}", ha='center', va='bottom', color='#FFFFFF', fontsize=9, fontweight='bold')
        
    # Subplot 2: Overlap
    axs[1].set_facecolor('#1A1A24')
    colors1 = ['#FCC419' if val == min_ov else '#4DABF7' for val in overlaps]
    bars1 = axs[1].bar(algos, overlaps, color=colors1, edgecolor='#2C2C3A', width=0.6)
    axs[1].set_title("Total Overlaps", color='#FFFFFF', fontsize=11, fontweight='bold', pad=10)
    axs[1].set_ylabel("Overlaps", color='#8E8E9E')
    axs[1].grid(axis='y', color='#2A2A35', linestyle='--', linewidth=0.5)
    axs[1].tick_params(colors='#8E8E9E')
    for bar in bars1:
        yval = bar.get_height()
        max_ov = max(overlaps)
        y_text = yval + max_ov * 0.01 if max_ov > 0 else 0.1
        axs[1].text(bar.get_x() + bar.get_width()/2.0, y_text, f"{int(yval)}", ha='center', va='bottom', color='#FFFFFF', fontsize=9, fontweight='bold')
        
    # Subplot 3: Waktu Eksekusi
    axs[2].set_facecolor('#1A1A24')
    colors2 = ['#FCC419' if val == min_time else '#4DABF7' for val in avg_times]
    bars2 = axs[2].bar(algos, avg_times, color=colors2, edgecolor='#2C2C3A', width=0.6)
    axs[2].set_title("Average Execution Time (ms)", color='#FFFFFF', fontsize=11, fontweight='bold', pad=10)
    axs[2].set_ylabel("Time (ms)", color='#8E8E9E')
    axs[2].grid(axis='y', color='#2A2A35', linestyle='--', linewidth=0.5)
    axs[2].tick_params(colors='#8E8E9E')
    for bar in bars2:
        yval = bar.get_height()
        axs[2].text(bar.get_x() + bar.get_width()/2.0, yval + max(avg_times)*0.01, f"{yval:.2f}", ha='center', va='bottom', color='#FFFFFF', fontsize=9, fontweight='bold')
        
    plt.suptitle("Figure 1: Komparasi Performa Algoritma Routing", color='#FFFFFF', fontsize=14, fontweight='bold', y=0.98)
    plt.tight_layout()
    plt.show()
