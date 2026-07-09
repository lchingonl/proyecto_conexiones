from src.formulas.limit_states import *

def build_shear_w_hss(gen, sheet):
    cells = {}
    current_row = 2
    
    def write_header(title):
        nonlocal current_row
        sheet.write(current_row, 0, title, gen.header_fmt)
        if title == "INPUTS" or title == "ESTADO LIMITE":
             sheet.write(current_row, 1, "Valor / Capacidad" if title == "ESTADO LIMITE" else "Valor", gen.header_fmt)
             if title == "ESTADO LIMITE":
                 sheet.write(current_row, 2, "D/C RATIO", gen.header_fmt)
                 sheet.write(current_row, 3, "STATUS", gen.header_fmt)
             else:
                 sheet.write(current_row, 2, "Unidad", gen.header_fmt)
        current_row += 1

    def write_input(key, label, default_val, unit="", dropdown=None):
        nonlocal current_row
        sheet.write(current_row, 0, label)
        sheet.write(current_row, 1, default_val, gen.input_fmt)
        if unit:
            sheet.write(current_row, 2, unit)
        if dropdown:
            sheet.data_validation(current_row, 1, current_row, 1, {'validate': 'list', 'source': f'={dropdown}'})
        cells[key] = f"B{current_row+1}"
        current_row += 1

    def write_calc(key, label, formula):
        nonlocal current_row
        sheet.write(current_row, 0, label)
        sheet.write_formula(current_row, 1, formula, gen.calc_fmt)
        cells[key] = f"B{current_row+1}"
        current_row += 1

    def write_limit_state(label, formula, force_cell=None):
        nonlocal current_row
        sheet.write(current_row, 0, label)
        sheet.write_formula(current_row, 1, formula, gen.calc_fmt)
        fc = force_cell if force_cell else cells['Vu_kips']
        dc_formula = f"={fc}/B{current_row+1}"
        sheet.write_formula(current_row, 2, dc_formula, gen.dc_fmt)
        status_formula = f'=IF(C{current_row+1}<=1.0, "CUMPLE", "FALLA")'
        sheet.write_formula(current_row, 3, status_formula, gen.ok_fmt)
        current_row += 1
        
    def write_geom_check(label, min_val_formula, input_cell):
        nonlocal current_row
        sheet.write(current_row, 0, label)
        sheet.write_formula(current_row, 1, min_val_formula, gen.calc_fmt)
        sheet.write(current_row, 2, "N/A", gen.header_fmt)
        status_formula = f'=IF({input_cell}>=B{current_row+1}, "CUMPLE", "FALLA")'
        sheet.write_formula(current_row, 3, status_formula, gen.ok_fmt)
        current_row += 1

    def add_blank():
        nonlocal current_row
        current_row += 1

    write_header("INPUTS")
    write_input("Vu", "Carga Última a Corte (Vu)", 20.0, "Ton")
    write_input("W_Profile", "Perfil Viga W", "W16X50", "", gen.w_shapes_range)
    write_input("HSS_Profile", "Perfil Columna HSS", "HSS10X10X5/8", "", gen.hss_shapes_range)
    add_blank()
    write_input("Fy", "Material Placa (Fy)", 2530.0, "kg/cm2")
    write_input("Fu", "Material Placa (Fu)", 4080.0, "kg/cm2")
    write_input("Fnv", "Pernos (Fnv)", 3800.0, "kg/cm2")
    write_input("Fexx", "Soldadura (Fexx)", 4920.0, "kg/cm2")
    add_blank()
    write_input("t", "Espesor Placa (t)", 0.375, "in")
    write_input("L", "Longitud Placa (L)", 9.0, "in")
    write_input("db", "Diametro Perno (db)", 0.75, "in")
    write_input("n", "Num. Pernos (n)", 3, "")
    write_input("D", "Tamano Soldadura (D/16)", 4, "x/16 in")
    add_blank()
    write_input("s", "Espaciamiento pernos (s)", 3.0, "in")
    write_input("Lev_p", "Dist. Borde Vert. Placa (Lev_p)", 1.5, "in")
    write_input("Leh_p", "Dist. Borde Horiz. Placa (Leh_p)", 1.5, "in")
    write_input("Lev_b", "Dist. Borde Vert. Viga (Lev_b)", 1.5, "in")
    write_input("Leh_b", "Dist. Borde Horiz. Viga (Leh_b)", 1.5, "in")
    add_blank()
    
    write_header("PROPIEDADES (VLOOKUP & CALCS)")
    db_range = f"AISC_DB!$A$2:$I${gen.db_max_row}"
    write_calc("tw", "Viga tw", f'=VLOOKUP({cells["W_Profile"]}, {db_range}, 5, FALSE)')
    write_calc("tdes", "HSS tdes", f'=VLOOKUP({cells["HSS_Profile"]}, {db_range}, 9, FALSE)')
    write_calc("Ab", "Area Perno (Ab)", f'=3.14159 * ({cells["db"]}^2) / 4')
    write_calc("h", "Diametro Agujero Efec. (h)", f'={cells["db"]} + 0.125') # db + 1/8 in
    add_blank()
    
    write_calc("Vu_kips", "Vu (kips)", f'={cells["Vu"]} * 2.20462')
    write_calc("Fy_ksi", "Fy (ksi)", f'={cells["Fy"]} / 70.307')
    write_calc("Fu_ksi", "Fu (ksi)", f'={cells["Fu"]} / 70.307')
    write_calc("Fnv_ksi", "Fnv (ksi)", f'={cells["Fnv"]} / 70.307')
    write_calc("Fexx_ksi", "Fexx (ksi)", f'={cells["Fexx"]} / 70.307')
    add_blank()
    
    write_calc("lc_edge_p", "lc borde (Placa)", f'={cells["Lev_p"]} - {cells["h"]}/2')
    write_calc("lc_inner", "lc interior", f'={cells["s"]} - {cells["h"]}')
    write_calc("lc_edge_b", "lc borde (Viga)", f'={cells["Lev_b"]} - {cells["h"]}/2')
    write_calc("Agv_shear", "Area Bruta Corte (Placa)", f'={cells["L"]}*{cells["t"]}')
    write_calc("Anv_shear", "Area Neta Corte (Placa)", f'={cells["Agv_shear"]} - {cells["n"]}*{cells["h"]}*{cells["t"]}')
    write_calc("Agv_bs", "Agv Bloque Cortante", f'=({cells["Lev_p"]} + ({cells["n"]}-1)*{cells["s"]})*{cells["t"]}')
    write_calc("Anv_bs", "Anv Bloque Cortante", f'={cells["Agv_bs"]} - ({cells["n"]}-0.5)*{cells["h"]}*{cells["t"]}')
    write_calc("Ant_bs", "Ant Bloque Cortante", f'=({cells["Leh_p"]} - 0.5*{cells["h"]})*{cells["t"]}')
    write_calc("t_min_col", "t min (Columna)", f'=MIN({cells["t"]}, {cells["tdes"]})')
    add_blank()
    
    write_header("ESTADO LIMITE")
    start_ls_row = current_row
    
    f_bolt_shear = bolt_shear(Fnv_cell=cells["Fnv_ksi"], Ab_cell=cells["Ab"], n_shear_planes=cells["n"])
    write_limit_state("Corte en Pernos", f_bolt_shear)
    
    bearing_p = bolt_bearing(d_cell=cells["db"], t_cell=cells["t"], Fu_cell=cells["Fu_ksi"])
    tearout_edge_p = bolt_tearout(lc_cell=cells["lc_edge_p"], t_cell=cells["t"], Fu_cell=cells["Fu_ksi"])
    tearout_inner_p = bolt_tearout(lc_cell=cells["lc_inner"], t_cell=cells["t"], Fu_cell=cells["Fu_ksi"])
    f_brg_tear_p = f"=MIN({bearing_p[1:]}, {tearout_edge_p[1:]}) + ({cells['n']}-1)*MIN({bearing_p[1:]}, {tearout_inner_p[1:]})"
    write_limit_state("Aplastamiento/Desgarre (Placa)", f_brg_tear_p)
    
    bearing_b = bolt_bearing(d_cell=cells["db"], t_cell=cells["tw"], Fu_cell="65.0")
    tearout_edge_b = bolt_tearout(lc_cell=cells["lc_edge_b"], t_cell=cells["tw"], Fu_cell="65.0")
    tearout_inner_b = bolt_tearout(lc_cell=cells["lc_inner"], t_cell=cells["tw"], Fu_cell="65.0")
    f_brg_tear_b = f"=MIN({bearing_b[1:]}, {tearout_edge_b[1:]}) + ({cells['n']}-1)*MIN({bearing_b[1:]}, {tearout_inner_b[1:]})"
    write_limit_state("Aplastamiento/Desgarre (Viga)", f_brg_tear_b)
    
    f_shear_yld = shear_yielding(Agv_cell=cells["Agv_shear"], Fy_cell=cells["Fy_ksi"])
    write_limit_state("Fluencia por Cortante (Placa)", f_shear_yld)
    
    f_shear_rup = shear_rupture(Anv_cell=cells["Anv_shear"], Fu_cell=cells["Fu_ksi"])
    write_limit_state("Rotura por Cortante (Placa)", f_shear_rup)
    
    f_block_shear = block_shear(Agv_cell=cells["Agv_bs"], Anv_cell=cells["Anv_bs"], Ant_cell=cells["Ant_bs"], Fy_cell=cells["Fy_ksi"], Fu_cell=cells["Fu_ksi"], Ubs=1.0)
    write_limit_state("Bloque de Cortante (Placa)", f_block_shear)
    
    f_weld = fillet_weld_shear(Fexx_cell=cells["Fexx_ksi"], D_sixteenths_cell=cells["D"], length_cell=cells["L"], n_welds=2)
    write_limit_state("Soldadura Filete a HSS", f_weld)
    
    f_Dmin_col = f'=IF({cells["t_min_col"]}<=0.25, 2, IF({cells["t_min_col"]}<=0.5, 3, IF({cells["t_min_col"]}<=0.75, 4, 5)))'
    write_geom_check("Filete Mínimo a Columna", f_Dmin_col, cells["D"])
    
    end_ls_row = current_row
    sheet.conditional_format(f'D{start_ls_row+1}:D{end_ls_row}', {'type': 'cell', 'criteria': '==', 'value': '"FALLA"', 'format': gen.fail_fmt})
    sheet.conditional_format(f'D{start_ls_row+1}:D{end_ls_row}', {'type': 'cell', 'criteria': '==', 'value': '"CUMPLE"', 'format': gen.ok_fmt})


def build_shear_welded_w_hss(gen, sheet):
    cells = {}
    current_row = 2
    
    def write_header(title):
        nonlocal current_row
        sheet.write(current_row, 0, title, gen.header_fmt)
        if title == "INPUTS" or title == "ESTADO LIMITE":
             sheet.write(current_row, 1, "Valor / Capacidad" if title == "ESTADO LIMITE" else "Valor", gen.header_fmt)
             if title == "ESTADO LIMITE":
                 sheet.write(current_row, 2, "D/C RATIO", gen.header_fmt)
                 sheet.write(current_row, 3, "STATUS", gen.header_fmt)
             else:
                 sheet.write(current_row, 2, "Unidad", gen.header_fmt)
        current_row += 1

    def write_input(key, label, default_val, unit="", dropdown=None):
        nonlocal current_row
        sheet.write(current_row, 0, label)
        sheet.write(current_row, 1, default_val, gen.input_fmt)
        if unit:
            sheet.write(current_row, 2, unit)
        if dropdown:
            sheet.data_validation(current_row, 1, current_row, 1, {'validate': 'list', 'source': f'={dropdown}'})
        cells[key] = f"B{current_row+1}"
        current_row += 1

    def write_calc(key, label, formula):
        nonlocal current_row
        sheet.write(current_row, 0, label)
        sheet.write_formula(current_row, 1, formula, gen.calc_fmt)
        cells[key] = f"B{current_row+1}"
        current_row += 1

    def write_limit_state(label, formula, force_cell=None):
        nonlocal current_row
        sheet.write(current_row, 0, label)
        sheet.write_formula(current_row, 1, formula, gen.calc_fmt)
        fc = force_cell if force_cell else cells['Vu_kips']
        dc_formula = f"={fc}/B{current_row+1}"
        sheet.write_formula(current_row, 2, dc_formula, gen.dc_fmt)
        status_formula = f'=IF(C{current_row+1}<=1.0, "CUMPLE", "FALLA")'
        sheet.write_formula(current_row, 3, status_formula, gen.ok_fmt)
        current_row += 1
        
    def write_geom_check(label, min_val_formula, input_cell):
        nonlocal current_row
        sheet.write(current_row, 0, label)
        sheet.write_formula(current_row, 1, min_val_formula, gen.calc_fmt)
        sheet.write(current_row, 2, "N/A", gen.header_fmt)
        status_formula = f'=IF({input_cell}>=B{current_row+1}, "CUMPLE", "FALLA")'
        sheet.write_formula(current_row, 3, status_formula, gen.ok_fmt)
        current_row += 1

    def add_blank():
        nonlocal current_row
        current_row += 1

    write_header("INPUTS")
    write_input("Vu", "Carga Última a Corte (Vu)", 20.0, "Ton")
    write_input("W_Profile", "Perfil Viga W", "W16X50", "", gen.w_shapes_range)
    write_input("HSS_Profile", "Perfil Columna HSS", "HSS10X10X5/8", "", gen.hss_shapes_range)
    add_blank()
    write_input("Fy", "Material Placa (Fy)", 2530.0, "kg/cm2")
    write_input("Fu", "Material Placa (Fu)", 4080.0, "kg/cm2")
    write_input("Fexx", "Soldadura (Fexx)", 4920.0, "kg/cm2")
    add_blank()
    write_input("t", "Espesor Placa (t)", 0.375, "in")
    write_input("L", "Longitud Placa (L)", 9.0, "in")
    write_input("D_col", "Soldadura a Columna (D/16)", 4, "x/16 in")
    write_input("D_viga", "Soldadura a Viga (D/16)", 4, "x/16 in")
    add_blank()
    
    write_header("PROPIEDADES (VLOOKUP & CALCS)")
    db_range = f"AISC_DB!$A$2:$I${gen.db_max_row}"
    
    write_calc("tw", "Viga tw", f'=VLOOKUP({cells["W_Profile"]}, {db_range}, 5, FALSE)')
    write_calc("tdes", "HSS tdes", f'=VLOOKUP({cells["HSS_Profile"]}, {db_range}, 9, FALSE)')
    write_calc("Agv", "Area Bruta Corte Placa (Agv)", f'={cells["L"]}*{cells["t"]}')
    add_blank()
    
    write_calc("Vu_kips", "Vu (kips)", f'={cells["Vu"]} * 2.20462')
    write_calc("Fy_ksi", "Fy (ksi)", f'={cells["Fy"]} / 70.307')
    write_calc("Fu_ksi", "Fu (ksi)", f'={cells["Fu"]} / 70.307')
    write_calc("Fexx_ksi", "Fexx (ksi)", f'={cells["Fexx"]} / 70.307')
    write_calc("t_min_col", "t min (Columna)", f'=MIN({cells["t"]}, {cells["tdes"]})')
    write_calc("t_min_viga", "t min (Viga)", f'=MIN({cells["t"]}, {cells["tw"]})')
    add_blank()
    
    write_header("ESTADO LIMITE")
    start_ls_row = current_row
    
    f_weld_col = fillet_weld_shear(Fexx_cell=cells["Fexx_ksi"], D_sixteenths_cell=cells["D_col"], length_cell=cells["L"], n_welds=2)
    write_limit_state("Soldadura a Columna (x2)", f_weld_col)
    
    f_weld_viga = fillet_weld_shear(Fexx_cell=cells["Fexx_ksi"], D_sixteenths_cell=cells["D_viga"], length_cell=cells["L"], n_welds=2)
    write_limit_state("Soldadura a Viga (x2)", f_weld_viga)
    
    f_shear_yld = shear_yielding(Agv_cell=cells["Agv"], Fy_cell=cells["Fy_ksi"])
    write_limit_state("Fluencia por Cortante (Placa)", f_shear_yld)
    
    f_shear_rup = shear_rupture(Anv_cell=cells["Agv"], Fu_cell=cells["Fu_ksi"])
    write_limit_state("Rotura por Cortante (Placa)", f_shear_rup)
    
    f_bm_yld_viga = f"=1.00 * 0.60 * 50.0 * {cells['L']} * {cells['tw']}"
    write_limit_state("Fluencia Metal Base (Viga)", f_bm_yld_viga)
    
    f_bm_rup_viga = f"=0.75 * 0.60 * 65.0 * {cells['L']} * {cells['tw']}"
    write_limit_state("Rotura Metal Base (Viga)", f_bm_rup_viga)
    
    f_Dmin_col = f'=IF({cells["t_min_col"]}<=0.25, 2, IF({cells["t_min_col"]}<=0.5, 3, IF({cells["t_min_col"]}<=0.75, 4, 5)))'
    write_geom_check("Filete Mínimo a Columna", f_Dmin_col, cells["D_col"])
    
    f_Dmin_viga = f'=IF({cells["t_min_viga"]}<=0.25, 2, IF({cells["t_min_viga"]}<=0.5, 3, IF({cells["t_min_viga"]}<=0.75, 4, 5)))'
    write_geom_check("Filete Mínimo a Viga", f_Dmin_viga, cells["D_viga"])
    
    end_ls_row = current_row
    
    sheet.conditional_format(f'D{start_ls_row+1}:D{end_ls_row}', {'type': 'cell', 'criteria': '==', 'value': '"FALLA"', 'format': gen.fail_fmt})
    sheet.conditional_format(f'D{start_ls_row+1}:D{end_ls_row}', {'type': 'cell', 'criteria': '==', 'value': '"CUMPLE"', 'format': gen.ok_fmt})


def build_moment_bolted_flange(gen, sheet):
    cells = {}
    current_row = 2
    
    def write_header(title):
        nonlocal current_row
        sheet.write(current_row, 0, title, gen.header_fmt)
        if title == "INPUTS" or title == "ESTADO LIMITE":
             sheet.write(current_row, 1, "Valor / Capacidad" if title == "ESTADO LIMITE" else "Valor", gen.header_fmt)
             if title == "ESTADO LIMITE":
                 sheet.write(current_row, 2, "D/C RATIO", gen.header_fmt)
                 sheet.write(current_row, 3, "STATUS", gen.header_fmt)
             else:
                 sheet.write(current_row, 2, "Unidad", gen.header_fmt)
        current_row += 1

    def write_input(key, label, default_val, unit="", dropdown=None):
        nonlocal current_row
        sheet.write(current_row, 0, label)
        sheet.write(current_row, 1, default_val, gen.input_fmt)
        if unit:
            sheet.write(current_row, 2, unit)
        if dropdown:
            sheet.data_validation(current_row, 1, current_row, 1, {'validate': 'list', 'source': f'={dropdown}'})
        cells[key] = f"B{current_row+1}"
        current_row += 1

    def write_calc(key, label, formula):
        nonlocal current_row
        sheet.write(current_row, 0, label)
        sheet.write_formula(current_row, 1, formula, gen.calc_fmt)
        cells[key] = f"B{current_row+1}"
        current_row += 1

    def write_limit_state(label, formula, force_cell=None):
        nonlocal current_row
        sheet.write(current_row, 0, label)
        sheet.write_formula(current_row, 1, formula, gen.calc_fmt)
        fc = force_cell if force_cell else cells['Pf_kips']
        dc_formula = f"={fc}/B{current_row+1}"
        sheet.write_formula(current_row, 2, dc_formula, gen.dc_fmt)
        status_formula = f'=IF(C{current_row+1}<=1.0, "CUMPLE", "FALLA")'
        sheet.write_formula(current_row, 3, status_formula, gen.ok_fmt)
        current_row += 1
        
    def write_geom_check(label, min_val_formula, input_cell):
        nonlocal current_row
        sheet.write(current_row, 0, label)
        sheet.write_formula(current_row, 1, min_val_formula, gen.calc_fmt)
        sheet.write(current_row, 2, "N/A", gen.header_fmt)
        status_formula = f'=IF({input_cell}>=B{current_row+1}, "CUMPLE", "FALLA")'
        sheet.write_formula(current_row, 3, status_formula, gen.ok_fmt)
        current_row += 1

    def add_blank():
        nonlocal current_row
        current_row += 1

    write_header("INPUTS")
    write_input("Mu", "Momento Último (Mu)", 15.0, "Ton-m")
    write_input("W_Profile", "Perfil Viga W", "W16X50", "", gen.w_shapes_range)
    write_input("HSS_Profile", "Perfil Columna HSS", "HSS10X10X5/8", "", gen.hss_shapes_range)
    add_blank()
    write_input("Fy", "Material Placa (Fy)", 2530.0, "kg/cm2")
    write_input("Fu", "Material Placa (Fu)", 4080.0, "kg/cm2")
    write_input("Fnv", "Pernos (Fnv)", 3800.0, "kg/cm2")
    write_input("Fexx", "Soldadura (Fexx)", 4920.0, "kg/cm2")
    add_blank()
    write_input("tp", "Espesor Placa (tp)", 0.75, "in")
    write_input("bp", "Ancho Placa (bp)", 8.0, "in")
    write_input("Lp", "Longitud Placa (Lp)", 12.0, "in")
    write_input("D_col", "Soldadura a Columna (D/16)", 5, "x/16 in")
    add_blank()
    write_input("db", "Diametro Perno (db)", 0.875, "in")
    write_input("n_filas", "Filas de Pernos", 2, "")
    write_input("n_cols", "Columnas de Pernos", 2, "")
    write_input("s", "Espaciamiento (s)", 3.0, "in")
    write_input("Le_p", "Dist. Borde Placa (Le)", 2.0, "in")
    add_blank()
    
    write_header("PROPIEDADES (VLOOKUP & CALCS)")
    db_range = f"AISC_DB!$A$2:$I${gen.db_max_row}"
    write_calc("d_viga", "Viga d", f'=VLOOKUP({cells["W_Profile"]}, {db_range}, 3, FALSE)')
    write_calc("bf_viga", "Viga bf", f'=VLOOKUP({cells["W_Profile"]}, {db_range}, 4, FALSE)')
    write_calc("tf_viga", "Viga tf", f'=VLOOKUP({cells["W_Profile"]}, {db_range}, 6, FALSE)')
    write_calc("B_hss", "HSS B", f'=VLOOKUP({cells["HSS_Profile"]}, {db_range}, 8, FALSE)')
    write_calc("t_hss", "HSS tdes", f'=VLOOKUP({cells["HSS_Profile"]}, {db_range}, 9, FALSE)')
    add_blank()
    
    write_calc("Mu_kipin", "Mu (kip-in)", f'={cells["Mu"]} * 7.233 * 12')
    write_calc("Pf_kips", "Fuerza Patin Pf (kips)", f'={cells["Mu_kipin"]} / {cells["d_viga"]}')
    write_calc("Fy_ksi", "Fy (ksi)", f'={cells["Fy"]} / 70.307')
    write_calc("Fu_ksi", "Fu (ksi)", f'={cells["Fu"]} / 70.307')
    write_calc("Fnv_ksi", "Fnv (ksi)", f'={cells["Fnv"]} / 70.307')
    write_calc("Fexx_ksi", "Fexx (ksi)", f'={cells["Fexx"]} / 70.307')
    add_blank()
    
    write_calc("Ab", "Area Perno (Ab)", f'=3.14159 * ({cells["db"]}^2) / 4')
    write_calc("h", "Diametro Agujero Efec.", f'={cells["db"]} + 0.125')
    write_calc("n_tot", "Pernos Totales (Placa)", f'={cells["n_filas"]} * {cells["n_cols"]}')
    write_calc("Ag_p", "Area Bruta Placa", f'={cells["bp"]} * {cells["tp"]}')
    write_calc("An_p", "Area Neta Placa", f'={cells["Ag_p"]} - {cells["n_filas"]} * {cells["h"]} * {cells["tp"]}')
    write_calc("lc_edge", "lc borde", f'={cells["Le_p"]} - {cells["h"]}/2')
    write_calc("lc_inner", "lc interior", f'={cells["s"]} - {cells["h"]}')
    write_calc("t_min_col", "t min (Columna)", f'=MIN({cells["tp"]}, {cells["t_hss"]})')
    add_blank()
    
    write_header("ESTADO LIMITE")
    start_ls_row = current_row
    
    f_ty = tension_yielding(Ag_cell=cells["Ag_p"], Fy_cell=cells["Fy_ksi"])
    write_limit_state("Fluencia Tension (Placa)", f_ty, force_cell=cells["Pf_kips"])
    
    f_tr = tension_rupture(Ae_cell=cells["An_p"], Fu_cell=cells["Fu_ksi"])
    write_limit_state("Rotura Tension (Placa)", f_tr, force_cell=cells["Pf_kips"])
    
    f_bolt_shear = bolt_shear(Fnv_cell=cells["Fnv_ksi"], Ab_cell=cells["Ab"], n_shear_planes=cells["n_tot"])
    write_limit_state("Corte en Pernos", f_bolt_shear, force_cell=cells["Pf_kips"])
    
    bearing_p = bolt_bearing(d_cell=cells["db"], t_cell=cells["tp"], Fu_cell=cells["Fu_ksi"])
    tearout_edge_p = bolt_tearout(lc_cell=cells["lc_edge"], t_cell=cells["tp"], Fu_cell=cells["Fu_ksi"])
    tearout_inner_p = bolt_tearout(lc_cell=cells["lc_inner"], t_cell=cells["tp"], Fu_cell=cells["Fu_ksi"])
    f_brg_tear_p = f"=({cells['n_filas']} * (MIN({bearing_p[1:]}, {tearout_edge_p[1:]}) + ({cells['n_cols']}-1)*MIN({bearing_p[1:]}, {tearout_inner_p[1:]})))"
    write_limit_state("Aplastamiento/Desgarre (Placa)", f_brg_tear_p, force_cell=cells["Pf_kips"])
    
    bearing_b = bolt_bearing(d_cell=cells["db"], t_cell=cells["tf_viga"], Fu_cell="65.0")
    tearout_edge_b = bolt_tearout(lc_cell=cells["lc_edge"], t_cell=cells["tf_viga"], Fu_cell="65.0")
    tearout_inner_b = bolt_tearout(lc_cell=cells["lc_inner"], t_cell=cells["tf_viga"], Fu_cell="65.0")
    f_brg_tear_b = f"=({cells['n_filas']} * (MIN({bearing_b[1:]}, {tearout_edge_b[1:]}) + ({cells['n_cols']}-1)*MIN({bearing_b[1:]}, {tearout_inner_b[1:]})))"
    write_limit_state("Aplastamiento/Desgarre (Patin Viga)", f_brg_tear_b, force_cell=cells["Pf_kips"])
    
    f_hss_yield = f"=1.00 * 46.0 * ({cells['t_hss']}^2) * (5.5 / MAX(0.01, 1 - {cells['bp']}/{cells['B_hss']}))"
    write_limit_state("Fluencia Local Pared HSS", f_hss_yield, force_cell=cells["Pf_kips"])
    
    f_weld_col = fillet_weld_shear(Fexx_cell=cells["Fexx_ksi"], D_sixteenths_cell=cells["D_col"], length_cell=cells["bp"], n_welds=2)
    write_limit_state("Soldadura a Columna (x2)", f_weld_col, force_cell=cells["Pf_kips"])
    
    f_Dmin_col = f'=IF({cells["t_min_col"]}<=0.25, 2, IF({cells["t_min_col"]}<=0.5, 3, IF({cells["t_min_col"]}<=0.75, 4, 5)))'
    write_geom_check("Filete Mínimo a Columna", f_Dmin_col, cells["D_col"])
    
    end_ls_row = current_row
    sheet.conditional_format(f'D{start_ls_row+1}:D{end_ls_row}', {'type': 'cell', 'criteria': '==', 'value': '"FALLA"', 'format': gen.fail_fmt})
    sheet.conditional_format(f'D{start_ls_row+1}:D{end_ls_row}', {'type': 'cell', 'criteria': '==', 'value': '"CUMPLE"', 'format': gen.ok_fmt})


def build_moment_welded_flange(gen, sheet):
    cells = {}
    current_row = 2
    
    def write_header(title):
        nonlocal current_row
        sheet.write(current_row, 0, title, gen.header_fmt)
        if title == "INPUTS" or title == "ESTADO LIMITE":
             sheet.write(current_row, 1, "Valor / Capacidad" if title == "ESTADO LIMITE" else "Valor", gen.header_fmt)
             if title == "ESTADO LIMITE":
                 sheet.write(current_row, 2, "D/C RATIO", gen.header_fmt)
                 sheet.write(current_row, 3, "STATUS", gen.header_fmt)
             else:
                 sheet.write(current_row, 2, "Unidad", gen.header_fmt)
        current_row += 1

    def write_input(key, label, default_val, unit="", dropdown=None):
        nonlocal current_row
        sheet.write(current_row, 0, label)
        sheet.write(current_row, 1, default_val, gen.input_fmt)
        if unit:
            sheet.write(current_row, 2, unit)
        if dropdown:
            sheet.data_validation(current_row, 1, current_row, 1, {'validate': 'list', 'source': f'={dropdown}'})
        cells[key] = f"B{current_row+1}"
        current_row += 1

    def write_calc(key, label, formula):
        nonlocal current_row
        sheet.write(current_row, 0, label)
        sheet.write_formula(current_row, 1, formula, gen.calc_fmt)
        cells[key] = f"B{current_row+1}"
        current_row += 1

    def write_limit_state(label, formula, force_cell=None):
        nonlocal current_row
        sheet.write(current_row, 0, label)
        sheet.write_formula(current_row, 1, formula, gen.calc_fmt)
        fc = force_cell if force_cell else cells['Pf_kips']
        dc_formula = f"={fc}/B{current_row+1}"
        sheet.write_formula(current_row, 2, dc_formula, gen.dc_fmt)
        status_formula = f'=IF(C{current_row+1}<=1.0, "CUMPLE", "FALLA")'
        sheet.write_formula(current_row, 3, status_formula, gen.ok_fmt)
        current_row += 1
        
    def write_geom_check(label, min_val_formula, input_cell):
        nonlocal current_row
        sheet.write(current_row, 0, label)
        sheet.write_formula(current_row, 1, min_val_formula, gen.calc_fmt)
        sheet.write(current_row, 2, "N/A", gen.header_fmt)
        status_formula = f'=IF({input_cell}>=B{current_row+1}, "CUMPLE", "FALLA")'
        sheet.write_formula(current_row, 3, status_formula, gen.ok_fmt)
        current_row += 1

    def add_blank():
        nonlocal current_row
        current_row += 1

    write_header("INPUTS")
    write_input("Mu", "Momento Último (Mu)", 15.0, "Ton-m")
    write_input("W_Profile", "Perfil Viga W", "W16X50", "", gen.w_shapes_range)
    write_input("HSS_Profile", "Perfil Columna HSS", "HSS10X10X5/8", "", gen.hss_shapes_range)
    add_blank()
    write_input("Fy", "Material Placa (Fy)", 2530.0, "kg/cm2")
    write_input("Fu", "Material Placa (Fu)", 4080.0, "kg/cm2")
    write_input("Fexx", "Soldadura (Fexx)", 4920.0, "kg/cm2")
    add_blank()
    write_input("tp", "Espesor Placa (tp)", 0.75, "in")
    write_input("bp", "Ancho Placa (bp)", 8.0, "in")
    write_input("L_weld", "Long. Soldadura por lado", 10.0, "in")
    write_input("D_viga", "Soldadura a Patin Viga (D/16)", 5, "x/16 in")
    write_input("D_col", "Soldadura a Columna (D/16)", 5, "x/16 in")
    add_blank()
    
    write_header("PROPIEDADES (VLOOKUP & CALCS)")
    db_range = f"AISC_DB!$A$2:$I${gen.db_max_row}"
    write_calc("d_viga", "Viga d", f'=VLOOKUP({cells["W_Profile"]}, {db_range}, 3, FALSE)')
    write_calc("bf_viga", "Viga bf", f'=VLOOKUP({cells["W_Profile"]}, {db_range}, 4, FALSE)')
    write_calc("tf_viga", "Viga tf", f'=VLOOKUP({cells["W_Profile"]}, {db_range}, 6, FALSE)')
    write_calc("B_hss", "HSS B", f'=VLOOKUP({cells["HSS_Profile"]}, {db_range}, 8, FALSE)')
    write_calc("t_hss", "HSS tdes", f'=VLOOKUP({cells["HSS_Profile"]}, {db_range}, 9, FALSE)')
    add_blank()
    
    write_calc("Mu_kipin", "Mu (kip-in)", f'={cells["Mu"]} * 7.233 * 12')
    write_calc("Pf_kips", "Fuerza Patin Pf (kips)", f'={cells["Mu_kipin"]} / {cells["d_viga"]}')
    write_calc("Fy_ksi", "Fy (ksi)", f'={cells["Fy"]} / 70.307')
    write_calc("Fu_ksi", "Fu (ksi)", f'={cells["Fu"]} / 70.307')
    write_calc("Fexx_ksi", "Fexx (ksi)", f'={cells["Fexx"]} / 70.307')
    write_calc("Ag_p", "Area Bruta Placa", f'={cells["bp"]} * {cells["tp"]}')
    write_calc("t_min_col", "t min (Columna)", f'=MIN({cells["tp"]}, {cells["t_hss"]})')
    write_calc("t_min_viga", "t min (Viga)", f'=MIN({cells["tp"]}, {cells["tf_viga"]})')
    add_blank()
    
    write_header("ESTADO LIMITE")
    start_ls_row = current_row
    
    f_ty = tension_yielding(Ag_cell=cells["Ag_p"], Fy_cell=cells["Fy_ksi"])
    write_limit_state("Fluencia Tension (Placa)", f_ty, force_cell=cells["Pf_kips"])
    
    f_tr = tension_rupture(Ae_cell=cells["Ag_p"], Fu_cell=cells["Fu_ksi"])
    write_limit_state("Rotura Tension (Placa)", f_tr, force_cell=cells["Pf_kips"])
    
    f_weld_viga = fillet_weld_shear(Fexx_cell=cells["Fexx_ksi"], D_sixteenths_cell=cells["D_viga"], length_cell=cells["L_weld"], n_welds=2)
    write_limit_state("Soldadura a Patin Viga", f_weld_viga, force_cell=cells["Pf_kips"])
    
    f_bm_yld_viga = f"=1.00 * 0.60 * 50.0 * (2*{cells['L_weld']}) * {cells['tf_viga']}"
    write_limit_state("Fluencia Patin Viga (Base)", f_bm_yld_viga, force_cell=cells["Pf_kips"])
    
    f_hss_yield = f"=1.00 * 46.0 * ({cells['t_hss']}^2) * (5.5 / MAX(0.01, 1 - {cells['bp']}/{cells['B_hss']}))"
    write_limit_state("Fluencia Local Pared HSS", f_hss_yield, force_cell=cells["Pf_kips"])
    
    f_weld_col = fillet_weld_shear(Fexx_cell=cells["Fexx_ksi"], D_sixteenths_cell=cells["D_col"], length_cell=cells["bp"], n_welds=2)
    write_limit_state("Soldadura a Columna (x2)", f_weld_col, force_cell=cells["Pf_kips"])
    
    f_Dmin_col = f'=IF({cells["t_min_col"]}<=0.25, 2, IF({cells["t_min_col"]}<=0.5, 3, IF({cells["t_min_col"]}<=0.75, 4, 5)))'
    write_geom_check("Filete Mínimo a Columna", f_Dmin_col, cells["D_col"])
    
    f_Dmin_viga = f'=IF({cells["t_min_viga"]}<=0.25, 2, IF({cells["t_min_viga"]}<=0.5, 3, IF({cells["t_min_viga"]}<=0.75, 4, 5)))'
    write_geom_check("Filete Mínimo a Viga", f_Dmin_viga, cells["D_viga"])
    
    end_ls_row = current_row
    sheet.conditional_format(f'D{start_ls_row+1}:D{end_ls_row}', {'type': 'cell', 'criteria': '==', 'value': '"FALLA"', 'format': gen.fail_fmt})
    sheet.conditional_format(f'D{start_ls_row+1}:D{end_ls_row}', {'type': 'cell', 'criteria': '==', 'value': '"CUMPLE"', 'format': gen.ok_fmt})
