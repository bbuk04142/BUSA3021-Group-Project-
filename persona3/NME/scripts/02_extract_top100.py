import pdfplumber
import pandas as pd

pdf_path = "persona3/NME/RAW/NME-Report-2026.pdf"

table_settings = {
    "vertical_strategy": "text",
    "horizontal_strategy": "text"
}


# ------------------------------------------------------------
# Page 40: Rank 1-29
# ------------------------------------------------------------
def extract_page_40(pdf):
    page = pdf.pages[39]  # PDF page 40
    table = page.extract_table(table_settings)

    cleaned_rows = []
    current_row = None

    for row in table:
        row = ["" if value is None else str(value).strip() for value in row]

        # Page 40 structure:
        # [blank, rank, name, state, turnover, EBIT, NPAT, assets]
        if len(row) < 8:
            continue

        rank = row[1]

        if rank.isdigit():

            if current_row is not None:
                cleaned_rows.append(current_row)

            current_row = {
                "Rank": rank,
                "Name": row[2],
                "State": row[3],
                "Gross turnover": row[4],
                "EBIT": row[5],
                "NPAT": row[6],
                "Gross assets": row[7]
            }

        elif (
            current_row is not None
            and rank == ""
            and row[2] != ""
            and row[3] == ""
            and row[4] == ""
            and row[5] == ""
            and row[6] == ""
            and row[7] == ""
        ):
            current_row["Name"] = (
                current_row["Name"] + " " + row[2]
            ).strip()

    if current_row is not None:
        cleaned_rows.append(current_row)

    df = pd.DataFrame(cleaned_rows)
    df["Rank"] = pd.to_numeric(df["Rank"])

    return df


# ------------------------------------------------------------
# Page 41: Rank 30-62
# ------------------------------------------------------------
def extract_page_41(pdf):
    page = pdf.pages[40]  # PDF page 41
    table = page.extract_table(table_settings)

    cleaned_rows = []
    current_row = None

    for row in table:
        row = ["" if value is None else str(value).strip() for value in row]

        if len(row) < 8:
            continue

        rank = row[0]

        if rank.isdigit():

            if current_row is not None:
                cleaned_rows.append(current_row)

            name = " ".join(
                part for part in [row[1], row[2]]
                if part
            ).strip()

            current_row = {
                "Rank": rank,
                "Name": name,
                "State": row[3],
                "Gross turnover": row[4],
                "EBIT": row[5],
                "NPAT": row[6],
                "Gross assets": row[7]
            }

        elif (
            current_row is not None
            and rank == ""
            and (row[1] != "" or row[2] != "")
            and row[3] == ""
            and row[4] == ""
            and row[5] == ""
            and row[6] == ""
            and row[7] == ""
        ):
            continuation = " ".join(
                part for part in [row[1], row[2]]
                if part
            ).strip()

            current_row["Name"] = (
                current_row["Name"] + " " + continuation
            ).strip()

    if current_row is not None:
        cleaned_rows.append(current_row)

    df = pd.DataFrame(cleaned_rows)
    df["Rank"] = pd.to_numeric(df["Rank"])

    # Correct names damaged by PDF column boundaries
    name_corrections = {
        31: "Westfund Health",
        32: "Almondco Australia",
        33: "National Pharmacies",
        34: "Employers Mutual",
        37: "OZ Group Co-op",
        38: "RAA",
        41: "TUH Health Fund",
        43: "Queensland Country Bank",
        46: "Regional Australia Bank",
        48: "Institute for Urban Indigenous Health",
        49: "Associated Retailers Limited (arl)",
        50: "KU Childrenâ€™s Services",
        53: "National Aboriginal Community Controlled Health Organisation",
        54: "StateCover Mutual",
        55: "Victorian Aboriginal Child and Community Agency Co-op",
        56: "New South Wales Sugar Milling Co-op",
        57: "Capricorn Mutual",
        58: "Arnhem Land Progress Aboriginal Corporation",
        62: "Plumbers Supplies Co-operative"
    }

    for rank, correct_name in name_corrections.items():
        df.loc[df["Rank"] == rank, "Name"] = correct_name

    return df


# ------------------------------------------------------------
# Page 42: Rank 63-89
# ------------------------------------------------------------
def extract_page_42(pdf):
    page = pdf.pages[41]  # PDF page 42
    table = page.extract_table(table_settings)

    cleaned_rows = []
    current_row = None

    for row in table:
        row = ["" if value is None else str(value).strip() for value in row]

        if len(row) < 9:
            continue

        # Page 42 has an extra blank first column
        rank = row[1]

        if rank.isdigit():

            if current_row is not None:
                cleaned_rows.append(current_row)

            name = " ".join(
                part for part in [row[2], row[3]]
                if part
            ).strip()

            current_row = {
                "Rank": rank,
                "Name": name,
                "State": row[4],
                "Gross turnover": row[5],
                "EBIT": row[6],
                "NPAT": row[7],
                "Gross assets": row[8]
            }

        elif (
            current_row is not None
            and rank == ""
            and (row[2] != "" or row[3] != "")
            and row[4] == ""
            and row[5] == ""
            and row[6] == ""
            and row[7] == ""
            and row[8] == ""
        ):
            continuation = " ".join(
                part for part in [row[2], row[3]]
                if part
            ).strip()

            current_row["Name"] = (
                current_row["Name"] + " " + continuation
            ).strip()

    if current_row is not None:
        cleaned_rows.append(current_row)

    df = pd.DataFrame(cleaned_rows)
    df["Rank"] = pd.to_numeric(df["Rank"])

    # Correct names damaged by PDF column boundaries
    name_corrections = {
        63: "Marquis Macadamias",
        65: "Yenda Producers Co-operative",
        66: "Lawcover Insurance",
        67: "Isis Central Sugar Mill Company",
        68: "Tasmanian Independent Retailers Co-op Society",
        69: "Central Australian Aboriginal Congress",
        70: "Australian Military Bank",
        71: "MIGA Insurance",
        72: "Credit Union SA",
        75: "Catholic Church Insurance",
        76: "Master Butchers Co-operative",
        77: "Dairy Farmers Milk Co-operative",
        78: "Bundaberg Friendly Society Medical Institute",
        79: "Futurity Investment Group",
        81: "Community First Bank",
        82: "Australian Mutual Bank",
        85: "UFS Healthcare",
        86: "Medical Indemnity Protection Society (MIPS)",
        88: "Hastings Co-operative",
        89: "Chinese Australian Services Society"
    }

    for rank, correct_name in name_corrections.items():
        df.loc[df["Rank"] == rank, "Name"] = correct_name

    return df


# ------------------------------------------------------------
# Page 43: Rank 90-100
# ------------------------------------------------------------
def extract_page_43(pdf):
    page = pdf.pages[42]  # PDF page 43
    table = page.extract_table(table_settings)

    cleaned_rows = []
    current_row = None

    for row in table:
        row = ["" if value is None else str(value).strip() for value in row]

        if len(row) < 13:
            continue

        rank = row[0]

        if rank.isdigit():

            if current_row is not None:
                cleaned_rows.append(current_row)

            # Reconstruct financial values split across PDF columns
            npat = f"{row[7]}{row[8]}".strip()
            gross_assets = f"{row[10]}{row[11]}{row[12]}".strip()

            current_row = {
                "Rank": rank,
                "Name": row[1],
                "State": row[2],
                "Gross turnover": row[3],
                "EBIT": row[5],
                "NPAT": npat,
                "Gross assets": gross_assets
            }

        elif (
            current_row is not None
            and rank == ""
            and row[1] != ""
            and row[2] == ""
            and row[3] == ""
        ):
            current_row["Name"] = (
                current_row["Name"] + " " + row[1]
            ).strip()

    if current_row is not None:
        cleaned_rows.append(current_row)

    df = pd.DataFrame(cleaned_rows)
    df["Rank"] = pd.to_numeric(df["Rank"])

    # Correct the long organisation name on Rank 97
    df.loc[
        df["Rank"] == 97,
        "Name"
    ] = "Kimberley Aboriginal Medical Services (KAMS)"

    return df


# ------------------------------------------------------------
# Convert financial text into numeric values
# ------------------------------------------------------------
def convert_money_columns(df):
    money_columns = [
        "Gross turnover",
        "EBIT",
        "NPAT",
        "Gross assets"
    ]

    for column in money_columns:

        df[column] = (
            df[column]
            .astype("string")
            .str.replace("$", "", regex=False)
            .str.replace(",", "", regex=False)
            .str.strip()
        )

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        ).astype("Int64")

    return df


# ------------------------------------------------------------
# Run extraction
# ------------------------------------------------------------
with pdfplumber.open(pdf_path) as pdf:

    df_page40 = extract_page_40(pdf)
    df_page41 = extract_page_41(pdf)
    df_page42 = extract_page_42(pdf)
    df_page43 = extract_page_43(pdf)


# ------------------------------------------------------------
# Validate each PDF page
# ------------------------------------------------------------
print("\nPAGE VALIDATION")
print("------------------------------")

print(
    "Page 40:",
    len(df_page40),
    "rows | Rank",
    df_page40["Rank"].min(),
    "-",
    df_page40["Rank"].max()
)

print(
    "Page 41:",
    len(df_page41),
    "rows | Rank",
    df_page41["Rank"].min(),
    "-",
    df_page41["Rank"].max()
)

print(
    "Page 42:",
    len(df_page42),
    "rows | Rank",
    df_page42["Rank"].min(),
    "-",
    df_page42["Rank"].max()
)

print(
    "Page 43:",
    len(df_page43),
    "rows | Rank",
    df_page43["Rank"].min(),
    "-",
    df_page43["Rank"].max()
)


# ------------------------------------------------------------
# Combine all pages
# ------------------------------------------------------------
df = pd.concat(
    [
        df_page40,
        df_page41,
        df_page42,
        df_page43
    ],
    ignore_index=True
)

df = df.sort_values("Rank").reset_index(drop=True)


# ------------------------------------------------------------
# Convert financial columns to numeric values
# ------------------------------------------------------------
df = convert_money_columns(df)


# ------------------------------------------------------------
# Validate complete Rank 1-100 dataset
# ------------------------------------------------------------
expected_ranks = set(range(1, 101))
actual_ranks = set(df["Rank"].astype(int).tolist())

missing_ranks = sorted(expected_ranks - actual_ranks)

duplicate_ranks = sorted(
    df.loc[
        df["Rank"].duplicated(keep=False),
        "Rank"
    ]
    .astype(int)
    .unique()
    .tolist()
)


print("\nFINAL VALIDATION")
print("------------------------------")

print("Total rows:", len(df))
print("Minimum rank:", df["Rank"].min())
print("Maximum rank:", df["Rank"].max())
print("Missing ranks:", missing_ranks)
print("Duplicate ranks:", duplicate_ranks)


if (
    len(df) == 100
    and df["Rank"].min() == 1
    and df["Rank"].max() == 100
    and missing_ranks == []
    and duplicate_ranks == []
):
    print("\nVALIDATION PASSED: Rank 1-100 extracted successfully.")

else:
    print("\nVALIDATION FAILED: Check the extracted data before saving.")


# ------------------------------------------------------------
# Display sample records
# ------------------------------------------------------------
print("\nFIRST 10 ROWS")
print("------------------------------")
print(df.head(10).to_string(index=False))

print("\nLAST 10 ROWS")
print("------------------------------")
print(df.tail(10).to_string(index=False))


# ------------------------------------------------------------
# Save final datasets
# ------------------------------------------------------------
output_csv = "persona3/NME/data/top100/nme_top100_turnover_2024_25.csv"
output_excel = "persona3/NME/data/top100/nme_top100_turnover_2024_25.xlsx"

df.to_csv(
    output_csv,
    index=False
)

df.to_excel(
    output_excel,
    index=False
)


print("\nFILES SAVED")
print("------------------------------")
print(output_csv)
print(output_excel)
