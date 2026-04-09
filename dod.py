from imports import *
from run_tat_calculation import main as tat_main
import os


def main(final_df, buffer_mapping):
    # print ("Starting DOD calculation...")
    dod_df = tat_main()

    
    buffer_map = dict(zip(buffer_mapping['Stage'], buffer_mapping['Days']))
    override_map = dict(zip(buffer_mapping['Stage'], buffer_mapping['Overrides']))

    dod = pd.read_excel(f'{dod_df}', sheet_name='Final_Timestamps')
    dod_projected_check = pd.read_excel(f'{dod_df}', sheet_name='Precedence_Method')

    # Create override mask based on override_map
    # mask_override = pd.DataFrame(False, index=dod.index, columns=dod.columns)

    # for stage, override_value in override_map.items():
    #     if override_value == 1 and stage in dod.columns:
    #         mask_override[stage] = True

    mask_not_blank = dod.notna()
    mask_projected = dod_projected_check.applymap(lambda x: str(x).strip() == "Projected")
    for stage, override_value in override_map.items():
        if override_value == 1 and stage in dod.columns:
            mask_projected[stage] = False

    mask_to_blank = mask_not_blank & mask_projected


    dod = dod.mask(mask_to_blank, "")

    dod['A. Anti PO Line'] = "Status A"
    dod['B. Compliance Blocked'] = "Status B"
    dod['C. Shipped'] = "Status C"
    dod['D. Master Data Blocker'] = "Status D"

    dod['Current Status'] = dod['PO_ID'].map(final_df.set_index('po_razin_id')['Current Status']).fillna("")

    def xlookup_current_status(row):
        current_status = row["Current Status"]
        if current_status in row:
            return row[current_status]
        else:
            return ""

    dod['Relevant Timestamp'] = dod.apply(xlookup_current_status, axis=1)

    today = pd.to_datetime(datetime.today().date())


    def compute_days(row):
        value = row['Relevant Timestamp']
        status = row['Current Status']
        buffer = buffer_map.get(status, 0)
        # print ("Status and Value",status, value)
        if status in ["A. Anti PO Line", "C. Shipped"]:
            return "On-Track"
        elif status in ["B. Compliance Blocked", "D. Master Data Blocker"]:
            return "Status A/B/C/D"
        elif value == "" or pd.isna(value):
            return "Missing"
        else:
            try:
                date_val = pd.to_datetime(value, errors='coerce')
                if pd.isna(date_val):
                    return None
                return (today - date_val.normalize()).days - buffer
            except:
                return None
    # print ("in DODs compute_days")
    dod['Days'] = dod.apply(compute_days, axis=1)
    dod['Days Bucket'] = dod['Days'].apply(lambda x: "Status A/B/C/D" if x=="Status A/B/C/D" else "Missing" if x=="Missing" else "On-Track" if x=="On-Track" else "On-Track" if x<=0 else "01-03" if x<=3 else "04-08" if x<=8 else "09-15" if x<=15 else "15+")

    final_df['Days'] = final_df['po_razin_id'].map(dod.drop_duplicates(subset="PO_ID", keep="first").set_index('PO_ID')['Days']).fillna("NA")
    final_df['Days Bucket'] = final_df['po_razin_id'].map(dod.drop_duplicates(subset="PO_ID", keep="first").set_index('PO_ID')['Days Bucket']).fillna("NA")

    final_dfx = pd.read_csv('final_df_output.csv')
    final_dfx['Days'] = final_dfx['po_razin_id'].map(dod.drop_duplicates(subset="PO_ID", keep="first").set_index('PO_ID')['Days']).fillna("NA")
    final_dfx['Days Bucket'] = final_dfx['po_razin_id'].map(dod.drop_duplicates(subset="PO_ID", keep="first").set_index('PO_ID')['Days Bucket']).fillna("NA")
    final_dfx['Days Bucket'] = final_dfx['Days Bucket'].apply(lambda x: f"'{x}" if pd.notna(x) else x)
    final_dfx.to_csv('final_df_dod.csv')

    dod = dod[["PO_ID", "Current Status", "Relevant Timestamp", "Days", "Days Bucket"]]
    dod['Days Bucket'] = dod['Days Bucket'].apply(lambda x: f"'{x}" if pd.notna(x) else x)
    dod.to_csv('days_bucket.csv')

    return final_df