#!/usr/bin/env python3
"""Extract table schema from HTML files in db/table folder."""
import os
import re

TABLES_DIR = r"C:\Users\Administrator\Desktop\db\table"
TABLES_TO_PROCESS = [
    "ETAT", "LOCALITE", "MINISTERE", "NATURE", "MOTIF_DEP_RETR", "SITUATION_MATRIMONIALE",
    "GRADE_MILITAIRE", "ETPAYEUR", "ELEMENT", "ELEMENTNAT", "GROUPE_ELEMENT", "PARAMETVAR",
    "PAYS", "PENSIONNE", "PENSPRINC", "PENSIONNE_PARENT", "CONJOINT", "ENFANT", "VEUVE",
    "ORPHELINS", "MANDATS", "ORDRERECET", "REPLEGAL", "PAIECONTROL", "PAIEMOIS",
    "PAIEMOIS_ELEMENT", "PAIEMOIS_NOTE", "MESSAGES", "TMPPENSIONNE", "TMPCONJOINT",
    "TMPMANDATS", "TMPORDRE", "REF_TRIMESTRE", "REF_SENS", "REF_MOIS", "PARAMETRE",
]


def extract_columns_simple(html_content):
    """Extract columns from the first table with COLUMN_NAME, DATA_TYPE, NULLABLE."""
    columns = []
    # Limit to Master.0 section (Colonnes table only)
    start = html_content.find('id="Master.0"')
    if start == -1:
        start = html_content.find("COLUMN_NAME")
    if start == -1:
        return columns
    end = html_content.find('id="Master.1"', start)
    if end == -1:
        end = len(html_content)
    section = html_content[start:end]
    tr_matches = re.findall(r'<tr[^>]*>(.*?)</tr>', section, re.DOTALL)
    for tr_html in tr_matches:
        cells = re.findall(r'<t[dh][^>]*>([^<]*)</t[dh]>', tr_html)
        if len(cells) >= 3:
            col_name = cells[0].strip()
            if col_name == "COLUMN_NAME":
                continue
            data_type = cells[1].strip().replace("\xa0", " ").replace("&nbsp;", " ")
            nullable = cells[2].strip()
            columns.append((col_name, data_type, nullable))
    return columns


def main():
    results = {}
    for table_name in TABLES_TO_PROCESS:
        filepath = os.path.join(TABLES_DIR, f"{table_name}.html")
        if not os.path.exists(filepath):
            results[table_name] = None
            print(f"# {table_name}: FILE NOT FOUND")
            continue
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            html = f.read()
        columns = extract_columns_simple(html)
        results[table_name] = columns
        
    # Output structured format
    print("# Oracle table schemas extracted from HTML - (column_name, data_type, nullable)")
    print("# Use for CREATE TABLE DDL generation")
    print()
    for table_name in TABLES_TO_PROCESS:
        cols = results[table_name]
        if cols is None:
            print(f"# {table_name}: (file not found)")
        else:
            print(f"TABLE: {table_name}")
            for c in cols:
                print(f"  ({c[0]}, {c[1]}, {c[2]})")
            print()


if __name__ == "__main__":
    main()
