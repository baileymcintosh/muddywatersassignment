from __future__ import annotations

import csv
from pathlib import Path

import yfinance as yf


EVENTS = [
    {
        "ticker": "DLO",
        "company": "DLocal",
        "report_date": "2022-11-16",
        "baseline_date": "2022-11-15",
        "four_weeks_later": "2022-12-14",
        "start": "2022-11-14",
        "end": "2022-12-15",
    },
    {
        "ticker": "GOTU",
        "company": "GSX Techedu / Gaotu",
        "report_date": "2020-05-18",
        "baseline_date": "2020-05-15",
        "four_weeks_later": "2020-06-15",
        "start": "2020-05-14",
        "end": "2020-06-16",
    },
]


def pct_return(end_price: float, start_price: float) -> float:
    return (end_price / start_price - 1.0) * 100.0


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    out_prices = root / "data" / "yahoo_adjusted_close.csv"
    out_returns = root / "data" / "price_returns.csv"

    price_rows: list[dict[str, str]] = []
    return_rows: list[dict[str, str]] = []

    for event in EVENTS:
        df = yf.download(
            event["ticker"],
            start=event["start"],
            end=event["end"],
            auto_adjust=False,
            progress=False,
        )
        adj_close = df["Adj Close"]

        baseline = float(adj_close.loc[event["baseline_date"]].iloc[0])
        report = float(adj_close.loc[event["report_date"]].iloc[0])
        four_weeks = float(adj_close.loc[event["four_weeks_later"]].iloc[0])

        for label, date, price in [
            ("baseline", event["baseline_date"], baseline),
            ("report_day", event["report_date"], report),
            ("four_weeks_later", event["four_weeks_later"], four_weeks),
        ]:
            price_rows.append(
                {
                    "ticker": event["ticker"],
                    "company": event["company"],
                    "label": label,
                    "date": date,
                    "adjusted_close": f"{price:.6f}",
                    "source": "Yahoo Finance via yfinance",
                }
            )

        return_rows.append(
            {
                "ticker": event["ticker"],
                "company": event["company"],
                "report_date": event["report_date"],
                "baseline_date": event["baseline_date"],
                "four_weeks_later": event["four_weeks_later"],
                "day_of_report_return_pct": f"{pct_return(report, baseline):.4f}",
                "one_month_return_pct": f"{pct_return(four_weeks, baseline):.4f}",
                "price_basis": "Adjusted Close",
                "source": "Yahoo Finance via yfinance",
            }
        )

    with out_prices.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "ticker",
                "company",
                "label",
                "date",
                "adjusted_close",
                "source",
            ],
        )
        writer.writeheader()
        writer.writerows(price_rows)

    with out_returns.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "ticker",
                "company",
                "report_date",
                "baseline_date",
                "four_weeks_later",
                "day_of_report_return_pct",
                "one_month_return_pct",
                "price_basis",
                "source",
            ],
        )
        writer.writeheader()
        writer.writerows(return_rows)


if __name__ == "__main__":
    main()
