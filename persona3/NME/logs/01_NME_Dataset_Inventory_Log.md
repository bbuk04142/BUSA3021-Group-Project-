# NME Persona 3 Feasibility Audit
## Step 1 — NME Dataset Inventory

### 1. Purpose

The purpose of Step 1 was to establish a verified inventory of the structured datasets already extracted from the National Mutual Economy (NME) Report 2026 before assessing their usefulness for Persona 3.

The feasibility assessment should be based on the data that actually exists in the project repository rather than assumptions about what the NME report may contain.

---

### 2. Why This Step Was Needed

Persona 3 is a CME Workforce Development Adviser whose strategic questions require the integration of CME context with workforce-related information.

Before determining whether the NME data can support those questions, it was necessary to identify:

- which structured NME datasets currently exist;
- how many rows and columns each dataset contains;
- which broad data area each dataset belongs to;
- which analytical dimensions and measures are present;
- which fields may later support joins between datasets; and
- which datasets may be relevant to later feasibility testing.

This inventory therefore establishes the evidence base for the later granularity, coverage and joinability audits.

---

### 3. Input

The inventory used the structured CSV datasets stored under:

`persona3/NME/data/`

The existing structured datasets were treated as read-only inputs.

The original PDF and local debug files were not modified as part of this step.

---

### 4. Method

A Python inventory script recursively inspected the structured CSV files under the NME data directory.

For each CSV, the script recorded information including:

- dataset file name;
- relative file path;
- NME data area;
- number of rows;
- number of columns;
- available column names;
- initial analytical-unit heuristic;
- possible key fields; and
- indicators for the presence of fields relating to organisation, State, Industry, employment, turnover, assets, membership, year/period and source page.

The analytical-unit classification generated at this stage was treated as an initial heuristic only. It was not used as a final judgement of dataset granularity.

Detailed granularity and coverage were intentionally reserved for Step 3 of the feasibility audit.

---

### 5. Script

The inventory was generated using:

`persona3/NME/scripts/20_build_nme_dataset_inventory.py`

The script reads the existing structured NME CSV files and does not alter them.

---

### 6. Output

The resulting inventory was saved as:

`persona3/NME/feasibility/01_nme_dataset_inventory.csv`

The inventory identified 22 structured CSV datasets.

Dataset distribution:

| Data Area | CSV Files |
|---|---:|
| Employment | 6 |
| Industry | 6 |
| State | 5 |
| Superannuation | 2 |
| Top 100 | 3 |
| **Total** | **22** |

---

### 7. Validation

The Step 1 run confirmed:

- 22 CSV files were successfully identified;
- the files were distributed across the five expected NME data areas;
- the inventory output was successfully created; and
- the existing structured NME datasets were not modified.

The inventory is a catalogue of the structured data available for assessment. It does not itself determine whether a Persona 3 requirement is fully supported.

---

### 8. Key Finding

The project already contains a substantial structured NME data base covering employment, industry, State/Territory, Top 100 CME financial information and superannuation information.

However, dataset existence alone does not establish analytical feasibility.

A variable may exist at national level while being unavailable at the Industry × State, occupation or other granularity required by Persona 3.

For this reason, later steps separately assess data requirements, granularity, coverage and joinability.

---

### 9. Limitations of Step 1

Step 1 is an inventory rather than a feasibility judgement.

In particular:

- initial analytical-unit labels are heuristic;
- the presence of a column does not prove that it has the granularity required for a Persona 3 question;
- datasets may have different scopes, such as total CME coverage versus Top 100 coverage;
- similarly named dimensions may use different classifications; and
- dataset joinability has not yet been established.

These issues are addressed in subsequent audit steps.

---

### 10. Next Step

Step 2 defines the data requirements needed to answer Persona 3's three strategic questions independently of what the NME currently provides.

This separates:

- the supply side — what NME data exists; from
- the demand side — what Persona 3 actually needs.

The two sides can then be compared systematically in the later feasibility audit.

---

### Step 1 Status

**COMPLETE**

Output:

`persona3/NME/feasibility/01_nme_dataset_inventory.csv`

Script:

`persona3/NME/scripts/20_build_nme_dataset_inventory.py`
