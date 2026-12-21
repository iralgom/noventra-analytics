import pandas as pd


def validate_primary_key(df, key, table_name):

    keys = [key] if isinstance(key, str) else list(key)

    nulls = int(
        df[keys].isna().any(axis=1).sum()
    )

    duplicates = int(
        df.duplicated(subset=keys).sum()
    )

    return {
        "tabla": table_name,
        "llave_primaria": ", ".join(keys),
        "registros": len(df),
        "nulos": nulls,
        "duplicados": duplicates,
        "resultado": (
            "PASS"
            if nulls == 0 and duplicates == 0
            else "FAIL"
        )
    }


def validate_foreign_key(
    child_df,
    child_key,
    parent_df,
    parent_key,
    relationship,
    nullable=False
):

    child_keys = (
        [child_key]
        if isinstance(child_key, str)
        else list(child_key)
    )

    parent_keys = (
        [parent_key]
        if isinstance(parent_key, str)
        else list(parent_key)
    )

    if len(child_keys) != len(parent_keys):
        raise ValueError("Claves incompatibles.")

    parent = parent_df[parent_keys].copy()

    if parent.isna().any().any():
        raise ValueError("Clave padre nula.")

    if parent.duplicated().any():
        raise ValueError("Clave padre duplicada.")

    parent.columns = child_keys

    child = child_df[child_keys].copy()

    null_mask = child.isna().any(axis=1)

    partial_nulls = int(
        (
            null_mask
            & ~child.isna().all(axis=1)
        ).sum()
    )

    valid_child = child.loc[~null_mask]

    checked = valid_child.merge(
        parent,
        on=child_keys,
        how="left",
        indicator=True,
        validate="many_to_one"
    )

    orphans = int(
        checked["_merge"].eq("left_only").sum()
    )

    nulls = int(null_mask.sum())

    valid = (
        orphans == 0
        and partial_nulls == 0
        and (nullable or nulls == 0)
    )

    return {
        "relacion": relationship,
        "registros_evaluados": len(valid_child),
        "nulos": nulls,
        "nulos_parciales": partial_nulls,
        "huerfanos": orphans,
        "resultado": "PASS" if valid else "FAIL"
    }
