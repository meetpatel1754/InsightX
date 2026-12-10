import pandas as pd


def generate_cleaning_preview(
    df,
    missing_strategy="Keep as it is",
    remove_duplicates=False,
    remove_empty_rows=False,
    remove_empty_columns=False
):
    """Generate a cleaned copy without modifying the original dataset."""

    if df is None:
        raise ValueError("No dataset provided.")

    cleaned_df = df.copy(deep=True)

    rows_before = len(cleaned_df)
    columns_before = len(cleaned_df.columns)
    missing_before = int(cleaned_df.isna().sum().sum())
    duplicates_before = int(cleaned_df.duplicated().sum())

    empty_rows_removed = 0
    empty_columns_removed = 0
    duplicates_removed = 0

    if remove_empty_rows:
        empty_rows = cleaned_df.isna().all(axis=1).sum()
        cleaned_df = cleaned_df.dropna(how="all")
        empty_rows_removed = int(empty_rows)

    if remove_empty_columns:
        empty_columns = cleaned_df.isna().all(axis=0)
        empty_columns_removed = int(empty_columns.sum())
        cleaned_df = cleaned_df.dropna(axis=1, how="all")

    if remove_duplicates:
        before = len(cleaned_df)
        cleaned_df = cleaned_df.drop_duplicates()
        duplicates_removed = before - len(cleaned_df)

    if missing_strategy == "Drop rows with missing values":
        cleaned_df = cleaned_df.dropna()

    elif missing_strategy == "Fill numeric with median":
        numeric_columns = cleaned_df.select_dtypes(
            include="number"
        ).columns

        for column in numeric_columns:
            median_value = cleaned_df[column].median()

            if pd.notna(median_value):
                cleaned_df[column] = cleaned_df[column].fillna(
                    median_value
                )

    elif missing_strategy == "Fill numeric with mean":
        numeric_columns = cleaned_df.select_dtypes(
            include="number"
        ).columns

        for column in numeric_columns:
            mean_value = cleaned_df[column].mean()

            if pd.notna(mean_value):
                cleaned_df[column] = cleaned_df[column].fillna(
                    mean_value
                )

    elif missing_strategy == "Fill with mode":
        for column in cleaned_df.columns:
            mode_values = cleaned_df[column].mode(dropna=True)

            if not mode_values.empty:
                cleaned_df[column] = cleaned_df[column].fillna(
                    mode_values.iloc[0]
                )

    elif missing_strategy == "Median + Mode":
        numeric_columns = cleaned_df.select_dtypes(
            include="number"
        ).columns

        for column in numeric_columns:
            median_value = cleaned_df[column].median()

            if pd.notna(median_value):
                cleaned_df[column] = cleaned_df[column].fillna(
                    median_value
                )

        categorical_columns = cleaned_df.select_dtypes(
            exclude="number"
        ).columns

        for column in categorical_columns:
            mode_values = cleaned_df[column].mode(dropna=True)

            if not mode_values.empty:
                cleaned_df[column] = cleaned_df[column].fillna(
                    mode_values.iloc[0]
                )

    missing_after = int(cleaned_df.isna().sum().sum())

    summary = {
        "rows_before": rows_before,
        "rows_after": len(cleaned_df),
        "columns_before": columns_before,
        "columns_after": len(cleaned_df.columns),
        "missing_before": missing_before,
        "missing_after": missing_after,
        "duplicates_before": duplicates_before,
        "duplicates_removed": duplicates_removed,
        "empty_rows_removed": empty_rows_removed,
        "empty_columns_removed": empty_columns_removed,
        "rows_removed": rows_before - len(cleaned_df)
    }

    return cleaned_df, summary


def detect_numeric_text_columns(df):
    """Detect text columns whose values can be converted to numbers."""

    candidates = []

    if df is None:
        return pd.DataFrame(
            columns=["Column", "Current Type", "Suggested Type"]
        )

    for column in df.select_dtypes(
        include=["object", "string"]
    ).columns:

        non_null_values = df[column].dropna()

        if non_null_values.empty:
            continue

        converted = pd.to_numeric(
            non_null_values.astype(str).str.replace(
                ",", "", regex=False
            ).str.strip(),
            errors="coerce"
        )

        if converted.notna().all():
            candidates.append({
                "Column": str(column),
                "Current Type": str(df[column].dtype),
                "Suggested Type": "Numeric"
            })

    return pd.DataFrame(
        candidates,
        columns=["Column", "Current Type", "Suggested Type"]
    )


def preview_numeric_conversion(df, selected_columns):
    """
    Convert selected numeric-text columns in a copy.
    The original dataset remains unchanged.
    """

    if df is None:
        raise ValueError("No dataset provided.")

    if not selected_columns:
        raise ValueError("Please select at least one column.")

    converted_df = df.copy(deep=True)
    conversion_report = []

    eligible_columns = detect_numeric_text_columns(df)["Column"].tolist()

    for column in selected_columns:

        if column not in df.columns:
            raise ValueError(f"Column not found: {column}")

        if str(column) not in eligible_columns:
            raise ValueError(
                f"Column '{column}' is not a valid numeric-text column."
            )

        original_type = str(converted_df[column].dtype)

        original_values = converted_df[column]

        numeric_values = pd.to_numeric(
            original_values.astype("string").str.replace(
                ",", "", regex=False
            ).str.strip(),
            errors="coerce"
        )

        converted_count = int(
            (original_values.notna() & numeric_values.notna()).sum()
        )

        converted_df[column] = numeric_values

        conversion_report.append({
            "Column": str(column),
            "Original Type": original_type,
            "New Type": str(converted_df[column].dtype),
            "Converted Values": converted_count
        })

    return converted_df, pd.DataFrame(conversion_report)


def detect_outliers(df):
    """Detect outliers using the IQR method without removing them."""

    if df is None:
        return pd.DataFrame(
            columns=["Column", "Lower Bound", "Upper Bound", "Outliers"]
        )

    numeric_df = df.select_dtypes(include="number")

    results = []

    for column in numeric_df.columns:

        series = numeric_df[column].dropna()

        if len(series) < 4:
            continue

        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)

        iqr = q3 - q1

        if iqr == 0:
            continue

        lower_bound = q1 - (1.5 * iqr)
        upper_bound = q3 + (1.5 * iqr)

        outlier_count = int(
            ((series < lower_bound) | (series > upper_bound)).sum()
        )

        results.append({
            "Column": str(column),
            "Lower Bound": round(float(lower_bound), 3),
            "Upper Bound": round(float(upper_bound), 3),
            "Outliers": outlier_count
        })

    return pd.DataFrame(
        results,
        columns=["Column", "Lower Bound", "Upper Bound", "Outliers"]
    )


def preview_outlier_handling(df, selected_columns, method="Keep"):
    """
    Preview IQR-based outlier handling on a deep copy of the dataset.

    Methods:
      - Keep: leave all values unchanged.
      - Remove: remove rows containing an outlier in any selected column.
      - Cap: cap selected numeric columns at their IQR lower/upper bounds.

    Returns the preview dataframe and a per-column report.
    """

    if df is None:
        raise ValueError("No dataset provided.")

    if not selected_columns:
        raise ValueError("Please select at least one numeric column.")

    if method not in {"Keep", "Remove", "Cap"}:
        raise ValueError("Unsupported outlier handling method.")

    preview_df = df.copy(deep=True)
    numeric_columns = df.select_dtypes(include="number").columns.tolist()

    for column in selected_columns:
        if column not in numeric_columns:
            raise ValueError(f"'{column}' is not a numeric column.")

    report = []
    rows_to_remove = pd.Series(False, index=df.index)

    for column in selected_columns:
        series = df[column].dropna()

        if len(series) < 4:
            report.append({
                "Column": str(column),
                "Lower Bound": None,
                "Upper Bound": None,
                "Outliers": 0,
                "Action": "Skipped (fewer than 4 non-null values)"
            })
            continue

        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1

        if pd.isna(iqr) or iqr == 0:
            report.append({
                "Column": str(column),
                "Lower Bound": None,
                "Upper Bound": None,
                "Outliers": 0,
                "Action": "Skipped (IQR is zero)"
            })
            continue

        lower_bound = q1 - (1.5 * iqr)
        upper_bound = q3 + (1.5 * iqr)

        mask = (
            (df[column] < lower_bound)
            | (df[column] > upper_bound)
        )

        outlier_count = int(mask.sum())

        if method == "Remove":
            rows_to_remove = rows_to_remove | mask.fillna(False)
            action = "Rows marked for removal"

        elif method == "Cap":
            preview_df[column] = df[column].clip(
                lower=lower_bound,
                upper=upper_bound
            )
            action = "Values capped" if outlier_count else "No change needed"

        else:
            action = "Kept unchanged"

        report.append({
            "Column": str(column),
            "Lower Bound": round(float(lower_bound), 3),
            "Upper Bound": round(float(upper_bound), 3),
            "Outliers": outlier_count,
            "Action": action
        })

    rows_removed = 0

    if method == "Remove":
        rows_removed = int(rows_to_remove.sum())
        preview_df = preview_df.loc[~rows_to_remove].copy()

    report_df = pd.DataFrame(
        report,
        columns=[
            "Column", "Lower Bound", "Upper Bound",
            "Outliers", "Action"
        ]
    )

    summary = {
        "method": method,
        "rows_before": len(df),
        "rows_after": len(preview_df),
        "rows_removed": rows_removed,
        "outliers_detected": int(
            report_df["Outliers"].sum()
        ) if not report_df.empty else 0
    }

    return preview_df, report_df, summary


def preview_data_formatting(
    df,
    operation,
    selected_columns=None,
    rename_map=None,
    target_type=None,
    date_format=None
):
    """
    Apply one formatting operation to a deep copy and return a report.
    The source dataframe is never modified.
    """

    if df is None:
        raise ValueError("No dataset provided.")

    formatted_df = df.copy(deep=True)
    selected_columns = selected_columns or []
    report = []

    if operation == "Rename Column":

        if not rename_map or len(rename_map) != 1:
            raise ValueError("Provide one existing column and a new name.")

        old_name, new_name = next(iter(rename_map.items()))

        if old_name not in formatted_df.columns:
            raise ValueError(f"Column not found: {old_name}")

        if not str(new_name).strip():
            raise ValueError("New column name cannot be empty.")

        new_name = str(new_name).strip()

        if new_name != old_name and new_name in formatted_df.columns:
            raise ValueError(
                f"A column named '{new_name}' already exists."
            )

        formatted_df = formatted_df.rename(
            columns={old_name: new_name}
        )

        report.append({
            "Operation": operation,
            "Column": str(old_name),
            "Details": f"Renamed to '{new_name}'"
        })

    elif operation in {
        "Remove Extra Spaces",
        "Uppercase",
        "Lowercase",
        "Title Case"
    }:

        if not selected_columns:
            raise ValueError("Select at least one column.")

        for column in selected_columns:

            if column not in formatted_df.columns:
                raise ValueError(f"Column not found: {column}")

            if not (
                pd.api.types.is_object_dtype(formatted_df[column])
                or pd.api.types.is_string_dtype(formatted_df[column])
            ):
                raise ValueError(
                    f"'{column}' is not a text column."
                )

            values = formatted_df[column].astype("string")

            if operation == "Remove Extra Spaces":

                # FIXED: Remove leading, trailing and repeated spaces.
                formatted_df[column] = (
                    values.str.strip().str.replace(
                        r"\s+", " ", regex=True
                    )
                )

                details = (
                    "Leading/trailing and repeated spaces removed"
                )

            elif operation == "Uppercase":
                formatted_df[column] = values.str.upper()
                details = "Text converted to uppercase"

            elif operation == "Lowercase":
                formatted_df[column] = values.str.lower()
                details = "Text converted to lowercase"

            else:
                formatted_df[column] = values.str.title()
                details = "Text converted to title case"

            report.append({
                "Operation": operation,
                "Column": str(column),
                "Details": details
            })

    elif operation == "Change Data Type":

        if len(selected_columns) != 1:
            raise ValueError("Select exactly one column.")

        if target_type not in {
            "Integer", "Float", "Text", "Datetime"
        }:
            raise ValueError("Select a supported target data type.")

        column = selected_columns[0]

        if column not in formatted_df.columns:
            raise ValueError(f"Column not found: {column}")

        old_type = str(formatted_df[column].dtype)

        if target_type == "Integer":

            numeric = pd.to_numeric(
                formatted_df[column],
                errors="raise"
            )

            non_null = numeric.dropna()

            if not non_null.empty and not (non_null % 1 == 0).all():
                raise ValueError(
                    "Values contain decimals and cannot safely convert to Integer."
                )

            formatted_df[column] = numeric.astype("Int64")

        elif target_type == "Float":

            formatted_df[column] = pd.to_numeric(
                formatted_df[column],
                errors="raise"
            ).astype("float64")

        elif target_type == "Text":

            formatted_df[column] = formatted_df[column].astype("string")

        else:

            formatted_df[column] = pd.to_datetime(
                formatted_df[column],
                errors="raise"
            )

        report.append({
            "Operation": operation,
            "Column": str(column),
            "Details": (
                f"{old_type} → {formatted_df[column].dtype}"
            )
        })

    elif operation == "Date Formatting":

        if len(selected_columns) != 1:
            raise ValueError("Select exactly one date column.")

        if not date_format:
            raise ValueError("Choose a date format.")

        column = selected_columns[0]

        if column not in formatted_df.columns:
            raise ValueError(f"Column not found: {column}")

        parsed_dates = pd.to_datetime(
            formatted_df[column],
            errors="raise"
        )

        formatted_df[column] = (
            parsed_dates.dt.strftime(date_format).astype("string")
        )

        formatted_df.loc[parsed_dates.isna(), column] = pd.NA

        report.append({
            "Operation": operation,
            "Column": str(column),
            "Details": (
                f"Dates formatted as {date_format} (stored as text)"
            )
        })

    else:
        raise ValueError("Unsupported formatting operation.")

    return formatted_df, pd.DataFrame(report)


def preview_data_transformation(
    df,
    operation,
    selected_columns=None,
    new_column_name=None,
    column_a=None,
    column_b=None,
    operator=None,
    bins=4,
    encoding_method=None,
    drop_first=False,
    scaling_method=None,
    group_columns=None,
    value_columns=None,
    aggregation="sum",
):
    """
    Preview a data transformation on a deep copy.
    The input dataframe is never modified.

    Supported operations:
      - Create Calculated Column
      - Bin Numeric Column
      - Encode Categorical Columns
      - Scale Numeric Columns
      - Group By Aggregation
      - Drop Columns
    """
    if df is None:
        raise ValueError("No dataset provided.")

    transformed_df = df.copy(deep=True)
    selected_columns = selected_columns or []
    group_columns = group_columns or []
    value_columns = value_columns or []
    report = []

    if operation == "Create Calculated Column":
        if column_a not in df.columns or column_b not in df.columns:
            raise ValueError("Select two valid columns.")
        if column_a == column_b and operator in {"+", "-", "*", "/"}:
            # Same-column arithmetic is valid; no special handling required.
            pass
        if not new_column_name or not str(new_column_name).strip():
            raise ValueError("Enter a name for the new column.")

        new_column_name = str(new_column_name).strip()
        if new_column_name in df.columns:
            raise ValueError(f"Column '{new_column_name}' already exists.")

        if not (
            pd.api.types.is_numeric_dtype(df[column_a])
            and pd.api.types.is_numeric_dtype(df[column_b])
        ):
            raise ValueError("Both selected columns must be numeric.")

        if operator == "+":
            result = df[column_a] + df[column_b]
        elif operator == "-":
            result = df[column_a] - df[column_b]
        elif operator == "*":
            result = df[column_a] * df[column_b]
        elif operator == "/":
            denominator = df[column_b].where(df[column_b] != 0)
            result = df[column_a] / denominator
        else:
            raise ValueError("Unsupported mathematical operator.")

        transformed_df[new_column_name] = result
        report.append({
            "Operation": operation,
            "Affected Column(s)": f"{column_a} {operator} {column_b}",
            "Result": new_column_name,
            "Details": "New calculated column created."
        })

    elif operation == "Bin Numeric Column":
        if len(selected_columns) != 1:
            raise ValueError("Select exactly one numeric column.")
        column = selected_columns[0]
        if column not in df.columns:
            raise ValueError(f"Column not found: {column}")
        if not pd.api.types.is_numeric_dtype(df[column]):
            raise ValueError("Binning requires a numeric column.")
        if not isinstance(bins, int) or bins < 2 or bins > 20:
            raise ValueError("Number of bins must be between 2 and 20.")
        new_name = f"{column}_bin"
        if new_name in df.columns:
            raise ValueError(
                f"'{new_name}' already exists. Rename or remove it first."
            )
        binned = pd.cut(df[column], bins=bins, duplicates="drop")
        transformed_df[new_name] = binned.astype("string")
        report.append({
            "Operation": operation,
            "Affected Column(s)": str(column),
            "Result": new_name,
            "Details": f"Numeric values divided into up to {bins} equal-width bins."
        })

    elif operation == "Encode Categorical Columns":
        if not selected_columns:
            raise ValueError("Select at least one categorical column.")
        for column in selected_columns:
            if column not in df.columns:
                raise ValueError(f"Column not found: {column}")
            if not (
                pd.api.types.is_object_dtype(df[column])
                or pd.api.types.is_string_dtype(df[column])
                or isinstance(df[column].dtype, pd.CategoricalDtype)
            ):
                raise ValueError(f"'{column}' is not categorical/text data.")

        if encoding_method == "Label Encoding":
            for column in selected_columns:
                codes = transformed_df[column].astype("category").cat.codes
                codes = codes.where(transformed_df[column].notna(), pd.NA)
                transformed_df[column] = codes.astype("Int64")
                report.append({
                    "Operation": operation,
                    "Affected Column(s)": str(column),
                    "Result": "Encoded in place",
                    "Details": "Categories converted to integer codes; missing values preserved."
                })

        elif encoding_method == "One-Hot Encoding":
            transformed_df = pd.get_dummies(
                transformed_df,
                columns=selected_columns,
                drop_first=bool(drop_first),
                dtype="int64"
            )
            report.append({
                "Operation": operation,
                "Affected Column(s)": ", ".join(map(str, selected_columns)),
                "Result": "New indicator columns",
                "Details": "Categorical columns expanded into 0/1 indicator columns."
            })
        else:
            raise ValueError("Choose Label Encoding or One-Hot Encoding.")

    elif operation == "Scale Numeric Columns":
        if not selected_columns:
            raise ValueError("Select at least one numeric column.")
        for column in selected_columns:
            if column not in df.columns:
                raise ValueError(f"Column not found: {column}")
            if not pd.api.types.is_numeric_dtype(df[column]):
                raise ValueError(f"'{column}' is not numeric.")

        if scaling_method not in {"Min-Max Scaling", "Standard Scaling"}:
            raise ValueError("Choose a supported scaling method.")

        for column in selected_columns:
            numeric = pd.to_numeric(transformed_df[column], errors="coerce")
            if scaling_method == "Min-Max Scaling":
                minimum = numeric.min()
                maximum = numeric.max()
                if pd.isna(minimum) or pd.isna(maximum):
                    transformed_df[column] = numeric
                elif maximum == minimum:
                    transformed_df[column] = numeric.where(numeric.isna(), 0.0)
                else:
                    transformed_df[column] = (numeric - minimum) / (maximum - minimum)
            else:
                mean = numeric.mean()
                std = numeric.std(ddof=0)
                if pd.isna(std) or std == 0:
                    transformed_df[column] = numeric.where(numeric.isna(), 0.0)
                else:
                    transformed_df[column] = (numeric - mean) / std

            report.append({
                "Operation": operation,
                "Affected Column(s)": str(column),
                "Result": str(scaling_method),
                "Details": "Numeric values transformed; missing values preserved."
            })

    elif operation == "Group By Aggregation":
        if not group_columns:
            raise ValueError("Select at least one grouping column.")
        if not value_columns:
            raise ValueError("Select at least one value column.")
        if set(group_columns) & set(value_columns):
            raise ValueError("Grouping and value columns must be different.")
        for column in group_columns + value_columns:
            if column not in df.columns:
                raise ValueError(f"Column not found: {column}.")
        if aggregation not in {"sum", "mean", "median", "min", "max", "count"}:
            raise ValueError("Unsupported aggregation method.")
        if aggregation != "count":
            non_numeric = [
                col for col in value_columns
                if not pd.api.types.is_numeric_dtype(df[col])
            ]
            if non_numeric:
                raise ValueError(
                    "Selected value columns must be numeric for this aggregation: "
                    + ", ".join(map(str, non_numeric))
                )

        transformed_df = (
            df.groupby(group_columns, dropna=False)[value_columns]
            .agg(aggregation)
            .reset_index()
        )
        report.append({
            "Operation": operation,
            "Affected Column(s)": ", ".join(map(str, group_columns + value_columns)),
            "Result": f"{aggregation.title()} by {', '.join(map(str, group_columns))}",
            "Details": f"Dataset aggregated from {len(df):,} rows to {len(transformed_df):,} groups."
        })

    elif operation == "Drop Columns":
        if not selected_columns:
            raise ValueError("Select at least one column to drop.")
        missing = [col for col in selected_columns if col not in df.columns]
        if missing:
            raise ValueError("Unknown column(s): " + ", ".join(map(str, missing)))
        if len(selected_columns) >= len(df.columns):
            raise ValueError("You cannot drop every column in the dataset.")
        transformed_df = transformed_df.drop(columns=selected_columns)
        report.append({
            "Operation": operation,
            "Affected Column(s)": ", ".join(map(str, selected_columns)),
            "Result": "Columns removed",
            "Details": f"{len(selected_columns)} column(s) removed."
        })

    else:
        raise ValueError("Unsupported transformation operation.")

    summary = {
        "rows_before": len(df),
        "rows_after": len(transformed_df),
        "columns_before": len(df.columns),
        "columns_after": len(transformed_df.columns),
        "operation": operation,
    }

    return transformed_df, pd.DataFrame(report), summary


# --------------------------------------------------
# EXPLORATORY DATA ANALYSIS (EDA)
# --------------------------------------------------

def generate_eda_report(df):
    """Build a non-mutating EDA report from a pandas DataFrame.

    Returns a dictionary of DataFrames, metrics and plain-language insights.
    The input DataFrame is never modified.
    """
    if not isinstance(df, pd.DataFrame):
        raise TypeError("EDA requires a pandas DataFrame.")
    if df.empty and len(df.columns) == 0:
        raise ValueError("The dataset has no rows or columns to analyze.")

    rows, columns = df.shape
    missing_total = int(df.isna().sum().sum())
    total_cells = int(rows * columns)
    duplicate_rows = int(df.duplicated().sum()) if rows else 0
    memory_mb = float(df.memory_usage(index=True, deep=True).sum() / (1024 ** 2))

    missing_report = pd.DataFrame({
        "Column": df.columns.astype(str),
        "Missing Values": df.isna().sum().values,
        "Missing Percentage": (df.isna().mean().values * 100).round(2),
    }).sort_values("Missing Percentage", ascending=False).reset_index(drop=True)

    column_profile = pd.DataFrame({
        "Column": df.columns.astype(str),
        "Data Type": df.dtypes.astype(str).values,
        "Non-Null Values": df.notna().sum().values,
        "Missing Values": df.isna().sum().values,
        "Missing Percentage": (df.isna().mean().values * 100).round(2),
        "Unique Values": df.nunique(dropna=True).values,
    })

    numeric_df = df.select_dtypes(include="number")
    if len(numeric_df.columns):
        numeric_summary = numeric_df.describe().transpose().reset_index()
        numeric_summary = numeric_summary.rename(columns={"index": "Column"})
        numeric_summary["Median"] = numeric_df.median().values
        numeric_summary["Skewness"] = numeric_df.skew().values
    else:
        numeric_summary = pd.DataFrame(columns=[
            "Column", "count", "mean", "std", "min", "25%", "50%", "75%", "max", "Median", "Skewness"
        ])

    categorical_columns = [
        col for col in df.columns
        if (pd.api.types.is_object_dtype(df[col])
            or pd.api.types.is_string_dtype(df[col])
            or isinstance(df[col].dtype, pd.CategoricalDtype)
            or pd.api.types.is_bool_dtype(df[col]))
    ]
    categorical_rows = []
    for col in categorical_columns:
        counts = df[col].value_counts(dropna=False)
        top_value = str(counts.index[0]) if len(counts) else "N/A"
        top_count = int(counts.iloc[0]) if len(counts) else 0
        categorical_rows.append({
            "Column": str(col),
            "Unique Values": int(df[col].nunique(dropna=True)),
            "Most Frequent Value": top_value,
            "Most Frequent Count": top_count,
        })
    categorical_summary = pd.DataFrame(categorical_rows, columns=[
        "Column", "Unique Values", "Most Frequent Value", "Most Frequent Count"
    ])

    correlation = numeric_df.corr(numeric_only=True) if len(numeric_df.columns) >= 2 else pd.DataFrame()

    insights = []
    if rows == 0:
        insights.append("The dataset has no records.")
    else:
        insights.append(f"The dataset contains {rows:,} rows and {columns:,} columns.")
    if missing_total:
        missing_pct = (missing_total / total_cells * 100) if total_cells else 0
        worst = missing_report.iloc[0]
        insights.append(
            f"There are {missing_total:,} missing cells ({missing_pct:.2f}% of all cells). "
            f"The column with the most missing data is '{worst['Column']}' ({worst['Missing Percentage']:.2f}%)."
        )
    else:
        insights.append("No missing values were found.")
    if duplicate_rows:
        insights.append(f"{duplicate_rows:,} duplicate rows were found ({duplicate_rows / max(rows, 1) * 100:.2f}% of records).")
    else:
        insights.append("No duplicate rows were found.")
    if len(numeric_df.columns):
        insights.append(f"{len(numeric_df.columns)} numeric column(s) are available for statistical analysis.")
    else:
        insights.append("No numeric columns were detected; numerical statistics and correlation are unavailable.")
    if categorical_columns:
        insights.append(f"{len(categorical_columns)} categorical/text column(s) are available for frequency analysis.")
    else:
        insights.append("No categorical/text columns were detected.")
    if len(correlation.columns) >= 2:
        pairs = []
        cols = list(correlation.columns)
        for i in range(len(cols)):
            for j in range(i + 1, len(cols)):
                value = correlation.iloc[i, j]
                if pd.notna(value):
                    pairs.append((abs(float(value)), float(value), str(cols[i]), str(cols[j])))
        if pairs:
            _, value, col_a, col_b = max(pairs)
            insights.append(f"The strongest absolute numeric correlation is between '{col_a}' and '{col_b}' (r = {value:.2f}). Correlation does not prove causation.")

    metrics = {
        "rows": rows,
        "columns": columns,
        "missing_values": missing_total,
        "missing_percentage": round((missing_total / total_cells * 100), 2) if total_cells else 0.0,
        "duplicate_rows": duplicate_rows,
        "numeric_columns": len(numeric_df.columns),
        "categorical_columns": len(categorical_columns),
        "memory_mb": round(memory_mb, 3),
    }
    return {
        "metrics": metrics,
        "column_profile": column_profile,
        "missing_report": missing_report,
        "numeric_summary": numeric_summary,
        "categorical_summary": categorical_summary,
        "correlation": correlation,
        "insights": insights,
    }
