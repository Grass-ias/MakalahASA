"""
Modul Kalkulator IPM
Mata Kuliah: Analisis dan Strategi Algoritma (ASA)

Memuat rumus matematika kekekalan aliran untuk menghitung laju material (Items Per Minute).
"""

def hitung_aliran_ipm(routes):
    """
    Menghitung aliran material statis (Items Per Minute) di setiap cabang conveyor belt.
    """
    routes_dict = {label: path for label, path in routes}
    flow = {}
    
    # 1. SPLIT UTAMA (Sumber): Menghasilkan 120 IPM Iron Ore.
    flow["SPLIT->SPL1"] = 120.0 * (30.0 / 120.0) if "SPLIT->SPL1" in routes_dict else 0.0
    flow["SPLIT->SPL2"] = 120.0 * (90.0 / 120.0) if "SPLIT->SPL2" in routes_dict else 0.0
    
    # 2. SPL1 (Splitter Rod) - Suplai ke 2 Constructor (CON_ROD_1, CON_ROD_2), masing-masing butuh 15 IPM
    r_in_spl1 = flow.get("SPLIT->SPL1", 0.0)
    flow["SPL1->CON_ROD_1_I"] = r_in_spl1 * (15.0 / 30.0) if "SPL1->CON_ROD_1_I" in routes_dict else 0.0
    flow["SPL1->CON_ROD_2_I"] = r_in_spl1 * (15.0 / 30.0) if "SPL1->CON_ROD_2_I" in routes_dict else 0.0
    
    # 3. SPL2 (Splitter Plate) - Suplai ke 3 Constructor (CON_PLT_1..3), masing-masing butuh 30 IPM
    r_in_spl2 = flow.get("SPLIT->SPL2", 0.0)
    flow["SPL2->CON_PLT_1_I"] = r_in_spl2 * (30.0 / 90.0) if "SPL2->CON_PLT_1_I" in routes_dict else 0.0
    flow["SPL2->CON_PLT_2_I"] = r_in_spl2 * (30.0 / 90.0) if "SPL2->CON_PLT_2_I" in routes_dict else 0.0
    flow["SPL2->CON_PLT_3_I"] = r_in_spl2 * (30.0 / 90.0) if "SPL2->CON_PLT_3_I" in routes_dict else 0.0
    
    # 4. Constructor Rod (Masing-masing menghasilkan 15 IPM Iron Rod dari 15 IPM input)
    flow["CON_ROD_1_O->MRG1"] = flow.get("SPL1->CON_ROD_1_I", 0.0) if "CON_ROD_1_O->MRG1" in routes_dict else 0.0
    flow["CON_ROD_2_O->MRG1"] = flow.get("SPL1->CON_ROD_2_I", 0.0) if "CON_ROD_2_O->MRG1" in routes_dict else 0.0
    
    # 5. MRG1 (Merger) - Output sum = 30 IPM Rod
    flow["MRG1->SPL3"] = (flow.get("CON_ROD_1_O->MRG1", 0.0) + flow.get("CON_ROD_2_O->MRG1", 0.0)) if "MRG1->SPL3" in routes_dict else 0.0
    
    # SPL3 (Splitter) - Menerima 30 IPM dari MRG1 dan membaginya ke 3 cabang (masing-masing 10 IPM)
    r_in_spl3 = flow.get("MRG1->SPL3", 0.0)
    flow["SPL3->CON_SCR_1_I"] = r_in_spl3 * (10.0 / 30.0) if "SPL3->CON_SCR_1_I" in routes_dict else 0.0
    flow["SPL3->CON_SCR_2_I"] = r_in_spl3 * (10.0 / 30.0) if "SPL3->CON_SCR_2_I" in routes_dict else 0.0
    flow["SPL3->CON_SCR_3_I"] = r_in_spl3 * (10.0 / 30.0) if "SPL3->CON_SCR_3_I" in routes_dict else 0.0
    
    # 6. Constructor Screw CON_SCR_1..3 (Butuh 10 IPM Iron Rod, menghasilkan 40 IPM Screw)
    flow["CON_SCR_1_O->ASM1_I1"] = (flow.get("SPL3->CON_SCR_1_I", 0.0) / 10.0) * 40.0 if "CON_SCR_1_O->ASM1_I1" in routes_dict else 0.0
    flow["CON_SCR_2_O->ASM2_I1"] = (flow.get("SPL3->CON_SCR_2_I", 0.0) / 10.0) * 40.0 if "CON_SCR_2_O->ASM2_I1" in routes_dict else 0.0
    flow["CON_SCR_3_O->ASM1_I1"] = (flow.get("SPL3->CON_SCR_3_I", 0.0) / 10.0) * 40.0 if "CON_SCR_3_O->ASM1_I1" in routes_dict else 0.0
    
    # 7. Constructor Plate CON_PLT_1..3 (Butuh 30 IPM input, menghasilkan 20 IPM Iron Plate)
    flow["CON_PLT_1_O->MRG2"] = (flow.get("SPL2->CON_PLT_1_I", 0.0) / 30.0) * 20.0 if "CON_PLT_1_O->MRG2" in routes_dict else 0.0
    flow["CON_PLT_2_O->MRG2"] = (flow.get("SPL2->CON_PLT_2_I", 0.0) / 30.0) * 20.0 if "CON_PLT_2_O->MRG2" in routes_dict else 0.0
    flow["CON_PLT_3_O->ASM2_I2"] = (flow.get("SPL2->CON_PLT_3_I", 0.0) / 30.0) * 20.0 if "CON_PLT_3_O->ASM2_I2" in routes_dict else 0.0
    
    # 8. MRG2 (Merger) - Output sum of CON_PLT_1 and CON_PLT_2 = 40 IPM Plate
    flow["MRG2->ASM1_I2"] = (flow.get("CON_PLT_1_O->MRG2", 0.0) + flow.get("CON_PLT_2_O->MRG2", 0.0)) if "MRG2->ASM1_I2" in routes_dict else 0.0
    
    return flow
