"""Part C: answer plain-English questions from pharma_sales.csv.
ask(question) -> {"answer": ..., "evidence": ..., "answerable": ...}
Simple rule-based idea: (1) refuse if data can't answer, (2) match keywords to a small pandas calculation.
"""
import pandas as pd

df = pd.read_csv("pharma_sales.csv")
df["year"] = df["month"].str[:4].astype(int)

# Things the data does NOT have -> we refuse instead of guessing
MISSING = {"patient": "patient or prescription data", "prescri": "patient or prescription data",
           "profit": "cost / margin data", "margin": "cost / margin data", "competitor": "competitor data"}
YEARS_IN_DATA = [2024, 2025]


def reply(answer, evidence, ok=True):
    return {"answer": answer, "evidence": evidence, "answerable": ok}


def ask(question):
    q = question.lower()

    # Step 1: can the data answer this?
    for word, what in MISSING.items():
        if word in q:
            return reply(f"Cannot answer: the data has no {what}.", {"missing": what}, False)
    for year in range(2000, 2031):
        if str(year) in q and year not in YEARS_IN_DATA:
            return reply(f"Cannot answer: data only covers 2024 and 2025, not {year}.", {"asked_year": year}, False)

    # Step 2: match the question to a calculation
    if "q3" in q and "region" in q:
        d = df[(df.year == 2025) & df.month.isin(["2025-07", "2025-08", "2025-09"])]
        s = d.groupby("region").revenue_inr.sum().sort_values(ascending=False)
        return reply(f"{s.index[0]} had the highest revenue in Q3 2025: Rs {s.iloc[0]:,.0f}.",
                     {"query": "sum revenue_inr by region, Jul-Sep 2025", "totals": s.round(0).to_dict()})

    if "top 3" in q:
        s = df[df.year == 2025].groupby("drug").units_sold.sum().sort_values(ascending=False).head(3)
        return reply("Top 3 drugs by units in 2025: " + ", ".join(f"{k} ({v:,})" for k, v in s.items()) + ".",
                     {"query": "sum units_sold by drug, 2025, top 3", "units": s.to_dict()})

    if "grow" in q:
        r24, r25 = (df[df.year == y].revenue_inr.sum() for y in (2024, 2025))
        return reply(f"Revenue grew {(r25 / r24 - 1):.1%} in 2025 (Rs {r24:,.0f} to Rs {r25:,.0f}).",
                     {"formula": "revenue 2025 / revenue 2024 - 1", "2024": r24, "2025": r25})

    if "return rate" in q:
        g = df[df.year == 2025].groupby("therapy_class")[["returns_units", "units_sold"]].sum()
        rate = (g.returns_units / g.units_sold * 100).sort_values(ascending=False)
        return reply(f"{rate.index[0]} had the highest return rate in 2025: {rate.iloc[0]:.2f}%.",
                     {"formula": "returns_units / units_sold", "rate_pct": rate.round(2).to_dict()})

    if "share" in q:
        s = df[df.year == 2025].groupby("therapy_class").revenue_inr.sum()
        share = (s / s.sum() * 100).round(1).sort_values(ascending=False)
        return reply("2025 revenue share: " + ", ".join(f"{k} {v}%" for k, v in share.items()) + ".",
                     {"formula": "class revenue / total revenue", "share_pct": share.to_dict()})

    if "stock cover" in q:
        d = df[df.month == "2025-12"].groupby("drug")[["stock_on_hand", "units_sold"]].sum()
        cover = (d.stock_on_hand / d.units_sold).sort_values()
        return reply(f"{cover.index[0]} had the lowest stock cover in Dec 2025: {cover.iloc[0]:.2f} months of sales.",
                     {"formula": "stock_on_hand / units_sold", "cover_months": cover.round(2).to_dict()})

    return reply("I don't know how to answer that from this data.", {"columns": list(df.columns)}, False)


QUESTIONS = [
    "Which region had the highest revenue in Q3 2025, and how much was it?",
    "What were the top 3 drugs by units sold in 2025?",
    "How much did total revenue grow in 2025 compared with 2024?",
    "Which therapy class had the highest return rate in 2025?",
    "What share of 2025 revenue came from each therapy class?",
    "Which drug had the lowest stock cover in December 2025?",
    "How many patients were prescribed Metformin in 2025?",
    "What was Paracetamol revenue in the West region in 2023?",
]

if __name__ == "__main__":
    import json
    for i, q in enumerate(QUESTIONS, 1):
        print(f"Q{i}. {q}\n{json.dumps(ask(q), indent=2, default=str)}\n")
