import sys
sys.path.insert(0, '/usr/lib/python3/dist-packages')

import openpyxl
import statistics

# 读取Excel
wb = openpyxl.load_workbook('../source-materials/CUMCM2025Problems/C题/附件.xlsx', data_only=True)

print("="*80)
print("工作表列表:", wb.sheetnames)
print("="*80)

# 男胎数据
sheet_male = wb['男胎检测数据']
print(f"\n男胎数据维度: {sheet_male.max_row} 行 x {sheet_male.max_column} 列")

# 读取表头
headers = [cell.value for cell in sheet_male[2]]
print(f"\n列名 ({len(headers)} 列):")
for i, h in enumerate(headers, 1):
    print(f"  {i}. {h}")

# 读取前5行数据
print("\n男胎数据前5行:")
for row_idx in range(3, 8):
    row = [cell.value for cell in sheet_male[row_idx]]
    print(f"  行{row_idx-2}: 孕妇代码={row[1]}, 年龄={row[2]}, BMI={row[10]}, 孕周={row[9]}, Y浓度={row[21]}")

# 女胎数据
sheet_female = wb['女胎检测数据']
print(f"\n女胎数据维度: {sheet_female.max_row} 行 x {sheet_female.max_column} 列")

# 统计一些关键信息
print("\n男胎Y染色体浓度统计 (前100行样本):")
y_concentrations = []
for row_idx in range(3, min(103, sheet_male.max_row + 1)):
    val = sheet_male.cell(row_idx, 22).value  # Y染色体浓度列
    if val is not None:
        y_concentrations.append(float(val))

if y_concentrations:
    print(f"  样本数: {len(y_concentrations)}")
    print(f"  最小值: {min(y_concentrations):.6f}")
    print(f"  最大值: {max(y_concentrations):.6f}")
    print(f"  平均值: {statistics.mean(y_concentrations):.6f}")
    print(f"  中位数: {statistics.median(y_concentrations):.6f}")

wb.close()
