import xlsxwriter

class ExcelReporter:
    def __init__(self, filename: str):
        self.workbook = xlsxwriter.Workbook(filename)
        # Formats
        self.header_format = self.workbook.add_format({
            'bold': True, 'bg_color': '#4F81BD', 'font_color': 'white', 'border': 1
        })
        self.title_format = self.workbook.add_format({
            'bold': True, 'font_size': 14, 'bottom': 1
        })
        self.ok_format = self.workbook.add_format({
            'bg_color': '#C6EFCE', 'font_color': '#006100', 'border': 1
        })
        self.fail_format = self.workbook.add_format({
            'bg_color': '#FFC7CE', 'font_color': '#9C0006', 'border': 1
        })
        self.cell_format = self.workbook.add_format({'border': 1})
        
        self.add_summary_sheet()

    def add_summary_sheet(self):
        self.summary_sheet = self.workbook.add_worksheet("Summary")
        self.summary_sheet.write(0, 0, "AISC 360-22 Connection Design", self.title_format)
        self.summary_sheet.write(2, 0, "Connection Type", self.header_format)
        self.summary_sheet.write(2, 1, "Max D/C Ratio", self.header_format)
        self.summary_sheet.write(2, 2, "Status", self.header_format)
        self.summary_sheet.set_column(0, 0, 30)
        self.summary_sheet.set_column(1, 1, 15)
        self.summary_sheet.set_column(2, 2, 15)
        self.summary_row = 3

    def add_connection_report(self, sheet_name: str, title: str, input_data: dict, results: list):
        # Truncate sheet name if too long
        sheet = self.workbook.add_worksheet(sheet_name[:31])
        
        # Write title
        sheet.write(0, 0, title, self.title_format)
        
        # Write Inputs
        sheet.write(2, 0, "Input Parameters", self.header_format)
        sheet.write(2, 1, "Value", self.header_format)
        row = 3
        for key, value in input_data.items():
            sheet.write(row, 0, key, self.cell_format)
            sheet.write(row, 1, str(value), self.cell_format)
            row += 1
            
        # Write Results
        row += 2
        sheet.write(row, 0, "Limit State", self.header_format)
        sheet.write(row, 1, "Capacity (kips)", self.header_format)
        sheet.write(row, 2, "Demand (kips)", self.header_format)
        sheet.write(row, 3, "D/C Ratio", self.header_format)
        sheet.write(row, 4, "Status", self.header_format)
        row += 1
        
        max_ratio = 0.0
        for res in results:
            sheet.write(row, 0, res['limit_state'], self.cell_format)
            sheet.write(row, 1, round(res['capacity'], 2), self.cell_format)
            sheet.write(row, 2, round(res['demand'], 2), self.cell_format)
            
            ratio = res['demand'] / res['capacity'] if res['capacity'] > 0 else 999.0
            max_ratio = max(max_ratio, ratio)
            
            sheet.write(row, 3, round(ratio, 3), self.cell_format)
            
            if ratio <= 1.0:
                sheet.write(row, 4, "OK", self.ok_format)
            else:
                sheet.write(row, 4, "FAIL", self.fail_format)
            row += 1
            
        sheet.set_column(0, 0, 35)
        sheet.set_column(1, 4, 15)
        
        # Update summary
        self.summary_sheet.write(self.summary_row, 0, title, self.cell_format)
        self.summary_sheet.write(self.summary_row, 1, round(max_ratio, 3), self.cell_format)
        if max_ratio <= 1.0:
            self.summary_sheet.write(self.summary_row, 2, "OK", self.ok_format)
        else:
            self.summary_sheet.write(self.summary_row, 2, "FAIL", self.fail_format)
        self.summary_row += 1

    def close(self):
        self.workbook.close()
