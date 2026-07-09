import pandas as pd
import xlsxwriter

class AISCExcelGenerator:
    def __init__(self, filename: str, db_excel_path: str):
        self.filename = filename
        self.workbook = xlsxwriter.Workbook(filename)
        self.db_excel_path = db_excel_path
        
        # Formatos
        self.header_fmt = self.workbook.add_format({'bold': True, 'bg_color': '#4F81BD', 'font_color': 'white', 'border': 1})
        self.input_fmt = self.workbook.add_format({'bg_color': '#FFFFCC', 'border': 1})
        self.calc_fmt = self.workbook.add_format({'bg_color': '#EAEAEA', 'border': 1, 'num_format': '0.00'})
        self.title_fmt = self.workbook.add_format({'bold': True, 'font_size': 14, 'bottom': 1})
        
        self.ok_fmt = self.workbook.add_format({'bg_color': '#C6EFCE', 'font_color': '#006100', 'border': 1})
        self.fail_fmt = self.workbook.add_format({'bg_color': '#FFC7CE', 'font_color': '#9C0006', 'border': 1})
        self.dc_fmt = self.workbook.add_format({'border': 1, 'num_format': '0.00'})
        
        self._setup_database()
        
    def _setup_database(self):
        # Leer el Excel oficial
        try:
            df_full = pd.read_excel(self.db_excel_path, sheet_name='Database v15.0')
            # Extraer las columnas de interés y renombrar
            cols = ['AISC_Manual_Label', 'Type', 'd', 'bf', 'tw', 'tf', 'Ht', 'B', 'tdes']
            df = df_full[cols].copy()
            df.rename(columns={'AISC_Manual_Label': 'Name'}, inplace=True)
            df.fillna(0, inplace=True) # Rellenar vacíos con 0
        except Exception as e:
            print(f"Error reading DB: {e}")
            return
            
        self.db_sheet = self.workbook.add_worksheet("AISC_DB")
        
        # Escribir Headers
        for col_num, value in enumerate(df.columns.values):
            self.db_sheet.write(0, col_num, value, self.header_fmt)
            
        # Escribir Datos
        for row_num, row_data in enumerate(df.values):
            for col_num, value in enumerate(row_data):
                self.db_sheet.write(row_num + 1, col_num, value)
                
        # Crear Nombres para validación de datos
        # Asumimos que los W están al principio y luego los HSS (en el mock están así)
        w_shapes = df[df['Type'] == 'W']['Name'].tolist()
        hss_shapes = df[df['Type'] == 'HSS']['Name'].tolist()
        
        # Guardaremos los rangos para los menús desplegables
        # Escribir listas separadas en columnas remotas (ej: Columna K (10) y L (11))
        self.db_sheet.write(0, 10, "W_Shapes", self.header_fmt)
        for i, shape in enumerate(w_shapes):
            self.db_sheet.write(i+1, 10, shape)
        self.w_shapes_range = f"AISC_DB!$K$2:$K${len(w_shapes)+1}"
        
        self.db_sheet.write(0, 11, "HSS_Shapes", self.header_fmt)
        for i, shape in enumerate(hss_shapes):
            self.db_sheet.write(i+1, 11, shape)
        self.hss_shapes_range = f"AISC_DB!$L$2:$L${len(hss_shapes)+1}"
        
        self.db_max_row = len(df) + 1
        
    def create_connection_sheet(self, sheet_name: str, title: str):
        sheet = self.workbook.add_worksheet(sheet_name)
        sheet.write(0, 0, title, self.title_fmt)
        
        # Configurar anchos
        sheet.set_column(0, 0, 35)
        sheet.set_column(1, 1, 15)
        sheet.set_column(2, 2, 20)
        sheet.set_column(3, 3, 15)
        sheet.set_column(4, 4, 15)
        
        return sheet
        
    def close(self):
        self.workbook.close()
