import xml.etree.ElementTree as ET

tree = ET.parse(
    "data/raw/dfsar/ch2_sar_nrxl_20251106t201219233_d_r0b_xx_cp_xx_d18.xml"
)

root = tree.getroot()

for elem in root.iter():
    print(elem.tag, elem.text)