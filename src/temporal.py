"""Temporal credit policy resolution for Noventra."""

import pandas as pd


def _normalize_date(value):
    """Convert a valid input into a calendar date."""

    date = pd.Timestamp(value)

    if pd.isna(date):
        raise ValueError("Date cannot be null.")

    if date.tzinfo is not None:
        raise ValueError(
            "Timezone-aware dates are not supported."
        )

    return date.normalize()


def resolve_policy(date, policies):
    """Return the unique policy valid on a given date."""

    date = _normalize_date(date)

    mask = (
        policies["valid_from"].le(date)
        & (
            policies["valid_to"].isna()
            | policies["valid_to"].gt(date)
        )
    )

    matches = policies.loc[mask]

    if len(matches) != 1:
        raise ValueError(
            f"Expected one policy for {date.date()}, "
            f"found {len(matches)}."
        )

    return matches.iloc[0].copy()


def available_conditions(
    date,
    metal,
    policies,
    conditions
):
    """Return enabled conditions for new originations."""

    if metal not in {"gold", "silver"}:
        raise ValueError(f"Unsupported metal: {metal}")

    policy = resolve_policy(date, policies)

    mask = (
        conditions["policy_id"].eq(
            policy["policy_id"]
        )
        & conditions["metal"].eq(metal)
        & conditions["is_enabled"].eq(True)
    )

    matches = conditions.loc[mask]

    if matches.empty:
        raise ValueError(
            "No enabled conditions found."
        )

    return (
        matches
        .sort_values("term_weeks")
        .reset_index(drop=True)
        .copy()
    )


def resolve_condition(
    date,
    metal,
    term_weeks,
    policies,
    conditions
):
    """Return an enabled condition for a new contract."""

    if term_weeks not in {4, 8, 12, 16}:
        raise ValueError(
            f"Unsupported term: {term_weeks}"
        )

    available = available_conditions(
        date,
        metal,
        policies,
        conditions
    )

    matches = available.loc[
        available["term_weeks"].eq(term_weeks)
    ]

    if len(matches) != 1:
        raise ValueError(
            "Expected one enabled condition for "
            f"{metal}, {term_weeks} weeks, "
            f"on {date}. Found {len(matches)}."
        )

    return matches.iloc[0].copy()


def historical_condition(
    condition_id,
    conditions
):
    """Retrieve the original condition of a contract."""

    matches = conditions.loc[
        conditions["condition_id"].eq(condition_id)
    ]

    if len(matches) != 1:
        raise ValueError(
            f"Invalid historical condition: "
            f"{condition_id}"
        )

    condition = matches.iloc[0]

    if not bool(condition["is_enabled"]):
        raise ValueError(
            "Disabled conditions cannot represent "
            "valid historical originations."
        )

    return condition.copy()


def build_policy_calendar(
    start_date,
    end_date,
    policies
):
    """Build an inclusive daily policy calendar."""

    start_date = _normalize_date(start_date)
    end_date = _normalize_date(end_date)

    if start_date > end_date:
        raise ValueError(
            "Start date must not exceed end date."
        )

    records = []

    for date in pd.date_range(
        start=start_date,
        end=end_date,
        freq="D"
    ):

        policy = resolve_policy(
            date,
            policies
        )

        records.append({
            "date": date,
            "policy_id": policy["policy_id"],
            "policy_version": policy["policy_version"],
            "strategy": policy["strategy"]
        })

    return pd.DataFrame(records)
