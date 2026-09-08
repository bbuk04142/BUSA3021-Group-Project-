import pdfplumber
import pandas as pd

pdf_path = "persona3/NME/RAW/NME-Report-2026.pdf"

# Open the PDF and extract the table from page 40
with pdfplumber.open(pdf_path) as pdf:
    page = pdf.pages[39]

    table = page.extract_table({
        "vertical_strategy": "text",
        "horizontal_strategy": "text"
    })

    df = pd.DataFrame(table)

# Keep only the relevant table section
df = df.iloc[6:].reset_index(drop=True)

# Assign meaningful column names
df.columns = [
    "Blank",
    "Rank",
    "Name",
    "State",
    "Gross turnover",
    "EBIT",
    "NPAT",
    "Gross assets"
]

# Remove the unnecessary blank column
df = df.drop(columns=["Blank"])

# Remove completely empty rows
df = df[
    ~df.apply(lambda row: all(str(x).strip() == "" for x in row), axis=1)
].reset_index(drop=True)

# Remove the repeated header row
df = df[df["Rank"] != "Rank"].reset_index(drop=True)

# Merge continuation rows into the previous organisation name
rows_to_drop = []

for i in range(len(df)):
    rank = str(df.loc[i, "Rank"]).strip()
    name = str(df.loc[i, "Name"]).strip()
    state = str(df.loc[i, "State"]).strip()

    if rank == "" and name != "" and state == "":
        if i > 0:
            df.loc[i - 1, "Name"] = (
                str(df.loc[i - 1, "Name"]).strip() + " " + name
            ).strip()

            rows_to_drop.append(i)

# Remove continuation rows after merging
df = df.drop(index=rows_to_drop).reset_index(drop=True)

# Keep only rows with a valid numeric rank
df = df[df["Rank"].str.match(r"^\d+$", na=False)].reset_index(drop=True)

# Convert Rank to integer
df["Rank"] = pd.to_numeric(df["Rank"])

# Convert financial columns from text to numeric values
money_columns = [
    "Gross turnover",
    "EBIT",
    "NPAT",
    "Gross assets"
]

for column in money_columns:
    df[column] = (
        df[column]
        .astype(str)
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.replace("-$", "-", regex=False)
        .str.strip()
        .replace("", pd.NA)
    )

    df[column] = pd.to_numeric(df[column], errors="coerce")

# Display the cleaned numeric dataset
print(df.to_string(index=False))

# Display data types
print("\nData types:")
print(df.dtypes)

# Save the cleaned dataset as CSV and Excel files
output_csv = "persona3/NME/nme_top100_page40.csv"
output_excel = "persona3/NME/nme_top100_page40.xlsx"

df.to_csv(output_csv, index=False)
df.to_excel(output_excel, index=False)

print("\nFiles saved successfully:")
print(output_csv)
print(output_excel)