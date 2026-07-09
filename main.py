import os
from src.excel_generator import AISCExcelGenerator
from src.formulas.connections import build_shear_w_hss, build_shear_welded_w_hss, build_moment_bolted_flange, build_moment_welded_flange

def main():
    print("Iniciando Generador de Calculadora de Conexiones Metálicas (Excel Interactivo)...")
    
    excel_file = "Calculadora_Conexiones_AISC_Full.xlsx"
    db_excel = r"aisc-shapes-database-v150.xlsx"
    
    gen = AISCExcelGenerator(excel_file, db_excel)
    
    # Construir Hoja de Corte Atornillada W a HSS
    print("Construyendo plantilla: Corte Atornillado W a HSS...")
    sheet_shear_bolted = gen.create_connection_sheet("Corte_Atornillado_W_HSS", "Calculadora: Corte Atornillado Viga W a Columna HSS")
    build_shear_w_hss(gen, sheet_shear_bolted)
    
    # Construir Hoja de Corte Soldada W a HSS
    print("Construyendo plantilla: Corte Soldado W a HSS...")
    sheet_shear_welded = gen.create_connection_sheet("Corte_Soldado_W_HSS", "Calculadora: Corte Totalmente Soldada Viga W a Columna HSS")
    build_shear_welded_w_hss(gen, sheet_shear_welded)
    
    # Construir Hoja de Momento con Placas Atornilladas
    print("Construyendo plantilla: Momento Placas Atornilladas...")
    sheet_mom_bolted = gen.create_connection_sheet("Momento_Placa_Atornillada", "Calculadora: Conexión a Momento con Placas (Atornillada a Viga)")
    build_moment_bolted_flange(gen, sheet_mom_bolted)

    # Construir Hoja de Momento con Placas Soldadas
    print("Construyendo plantilla: Momento Placas Soldadas...")
    sheet_mom_welded = gen.create_connection_sheet("Momento_Placa_Soldada", "Calculadora: Conexión a Momento con Placas (Soldada a Viga)")
    build_moment_welded_flange(gen, sheet_mom_welded)
    
    gen.close()
    
    print(f"Plantilla generada exitosamente en: {os.path.abspath(excel_file)}")
    print("Abre el archivo de Excel y modifica las celdas amarillas para ver las fórmulas recalcular automáticamente.")

if __name__ == "__main__":
    main()
