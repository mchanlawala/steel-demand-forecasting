"""Column-name normalisation for common steel service-centre exports."""
from __future__ import annotations
import re
import pandas as pd

ALIASES = {
 "order_date":("SO CREATE","SO Creation Date","Order Date","Sales Order Date"),
 "customer":("B P Name","BP Name","Customer Name","PP Customer Name","PP_Customer"),
 "customer_code":("B P CODE","BP CODE","Customer Code"),
 "division":("DIVISION","Product Division"),
 "raw_material_grade":("RAW MAT GRADE","Raw Material Grade","RM Grade"),
 "finished_grade":("GRADE","Finished Grade","Customer Grade"),
 "so_material":("SO MATERIAL","Material","Material Code"),
 "thickness":("THICKNESS","Thickness (mm)"),"width":("WIDTH","Width (mm)"),
 "length":("LENGTH","Length (m)"),
 "order_qty":("Order Qty.","Order Qty","Order Quantity","Ordered Quantity","SO Quantity"),
 "open_qty":("Open Qty","Open Quantity","Remaining Quantity"),
 "customer_req_date":("Customer Req date","Customer Required Date","Customer Requested Date"),
 "committed_date":("Committed Date","Commitment Date"),
 "contract_no":("Contract_No","Contract No","Contract"),
 "so_number":("SO NUMBER","Sales Order","Sales Order Number"),
 "so_item":("SO ITEM","Sales Order Item"),
 "fg_stock":("FG STK","FG Stock","Finished Goods Stock"),
 "total_wip":("TOTAL-WIP","Total WIP"),"hr_rolled":("HR rolled","HR Rolled"),
 "crm1_wip":("CRM1 - WIP","CRM1 WIP"),"crm2_wip":("CRM2 - WIP","CRM2 WIP"),
}
def key(value):
 return re.sub(r"[^a-z0-9]+","",str(value).strip().lower())
LOOKUP={key(alias):name for name,aliases in ALIASES.items() for alias in (name,*aliases)}
def normalise_columns(frame:pd.DataFrame)->pd.DataFrame:
 out=frame.copy()
 out=out.rename(columns={c:LOOKUP[key(c)] for c in out.columns if key(c) in LOOKUP})
 for name in set(LOOKUP.values()):
  cols=[c for c in out.columns if c==name]
  if len(cols)>1:
   merged=out[cols].bfill(axis=1).iloc[:,0]
   out=out.drop(columns=cols); out[name]=merged
 return out
def available_dimensions(frame):
 return [c for c in ["customer","division","raw_material_grade","finished_grade","so_material","thickness","width"] if c in frame.columns]
def display_name(c):
 return {"customer":"Customer","division":"Division","raw_material_grade":"Raw Material Grade","finished_grade":"Finished Grade","so_material":"SO Material","thickness":"Thickness","width":"Width"}.get(c,c.replace("_"," ").title())
