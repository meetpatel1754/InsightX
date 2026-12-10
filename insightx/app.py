import streamlit as st
import pandas as pd
from pathlib import Path
from io import BytesIO
import hashlib
import plotly.express as px

from src.cleaning_engine import (
    generate_cleaning_preview,
    detect_numeric_text_columns,
    detect_outliers,
    preview_numeric_conversion,
    preview_outlier_handling,
    preview_data_formatting,
    preview_data_transformation,
    generate_eda_report
)

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="InsightX",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

PAGES = [
    "Dashboard",
    "Data Import",
    "Data Overview",
    "Data Cleaning",
    "Data Formatting",
    "Data Transformation",
    "Exploratory Analysis",
    "Visualization",
    "Reports & Export",
    "Settings"
]

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

defaults = {
    "selected_page": "Dashboard",
    "dataset": None,
    "original_dataset": None,
    "dataset_name": None,
    "dataset_file_hash": None,
    "cleaning_preview": None,
    "cleaning_summary": None,
    "conversion_preview": None,
    "conversion_report": None,
    "outlier_preview": None,
    "outlier_report": None,
    "outlier_summary": None,
    "formatting_preview": None,
    "formatting_report": None,
    "formatting_operation": None,
    "transformation_preview": None,
    "transformation_report": None,
    "transformation_summary": None,
    "transformation_operation": None,
    "undo_stack": []
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# Reset navigation values from modules removed from the product menu.
if st.session_state.selected_page not in PAGES:
    st.session_state.selected_page = "Dashboard"


def go_to_import():
    st.session_state.selected_page = "Data Import"


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #F5F7FB;
    color: #172033;
}

section[data-testid="stSidebar"] {
    background-color: #172033;
}

section[data-testid="stSidebar"] * {
    color: #FFFFFF;
}

.sidebar-title {
    font-size: 25px;
    font-weight: 700;
    color: #FFFFFF;
    margin-bottom: 5px;
}

.sidebar-subtitle {
    font-size: 12px;
    color: #AAB4C5;
    margin-bottom: 25px;
}

h1, h2, h3 {
    color: #172033;
}

[data-testid="stMetricLabel"] {
    color: #718096;
    font-size: 14px;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #172033;
    font-size: 30px;
    font-weight: 700;
}

.stButton button {
    border-radius: 8px;
    font-weight: 600;
}

hr {
    border-color: #E5EAF2;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------

def load_dataset(uploaded_file):

    file_bytes = uploaded_file.getvalue()
    extension = Path(uploaded_file.name).suffix.lower()

    if extension == ".csv":

        for encoding in [
            "utf-8",
            "utf-8-sig",
            "cp1252",
            "latin1"
        ]:

            try:
                return pd.read_csv(
                    BytesIO(file_bytes),
                    encoding=encoding
                )

            except UnicodeDecodeError:
                continue

        raise ValueError("Unable to detect CSV encoding.")

    elif extension in [".xlsx", ".xls"]:

        return pd.read_excel(BytesIO(file_bytes))

    raise ValueError("Unsupported file format.")


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown(
        '<div class="sidebar-title">📊 InsightX</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-subtitle">AI-Powered Data Analytics Platform</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.caption("MAIN MENU")

    st.radio(
        "Navigation",
        PAGES,
        key="selected_page",
        label_visibility="collapsed"
    )

    st.divider()

    st.caption("WORKSPACE")

    st.button(
        "＋ Import New Dataset",
        width="stretch",
        on_click=go_to_import
    )

    if st.session_state.dataset is not None:
        st.success("Dataset Loaded")

    st.divider()

    st.caption("InsightX v1.0")
    st.caption("AI-assisted data analytics")


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if st.session_state.selected_page == "Dashboard":

    st.title("Dashboard")

    st.write(
        "Welcome to InsightX. Your intelligent data analytics workspace."
    )

    st.divider()

    df = st.session_state.dataset

    st.subheader("Workspace Overview")

    col1, col2, col3, col4 = st.columns(4, gap="medium")

    if df is not None:

        metrics = [
            ("Total Datasets", "1", "Dataset loaded"),
            ("Total Records", f"{len(df):,}", "Rows available"),
            ("Total Columns", str(len(df.columns)), "Features available"),
            (
                "Missing Values",
                f"{int(df.isna().sum().sum()):,}",
                "Values requiring attention"
            )
        ]

    else:

        metrics = [
            ("Total Datasets", "0", "No datasets yet"),
            ("Total Records", "0", "Awaiting data"),
            ("Analysis Reports", "0", "No reports yet"),
            ("AI Insights", "0", "Ready to generate")
        ]

    for col, (label, value, info) in zip(
        [col1, col2, col3, col4],
        metrics
    ):

        with col:
            with st.container(border=True):
                st.metric(label=label, value=value)
                st.caption(info)

    st.write("")

    left_col, right_col = st.columns([2, 1], gap="large")

    with left_col:

        st.subheader("Recent Activity")

        with st.container(border=True):

            if df is not None:

                st.success(
                    f"Successfully loaded: {st.session_state.dataset_name}"
                )

                st.write(f"Rows: {len(df):,}")
                st.write(f"Columns: {len(df.columns):,}")

            else:

                st.info(
                    "No recent activity. Import a dataset to get started."
                )

    with right_col:

        st.subheader("Quick Actions")

        with st.container(border=True):

            st.write("**Start working with your data**")
            st.write("Import a CSV or Excel dataset.")

            st.button(
                "Import Dataset",
                width="stretch",
                on_click=go_to_import
            )

            st.divider()

            st.write("**Explore InsightX**")
            st.caption("• Data Cleaning")
            st.caption("• Exploratory Analysis")
            st.caption("• Data Visualization")


# --------------------------------------------------
# DATA IMPORT
# --------------------------------------------------

elif st.session_state.selected_page == "Data Import":

    st.title("Data Import")

    st.write(
        "Upload your dataset to start analyzing your data."
    )

    st.divider()

    uploaded_file = st.file_uploader(
        "Choose your dataset",
        type=["csv", "xlsx", "xls"],
        help="Supported formats: CSV, XLSX and XLS"
    )

    if uploaded_file is not None:

        file_bytes = uploaded_file.getvalue()
        file_hash = hashlib.sha256(file_bytes).hexdigest()

        if file_hash != st.session_state.dataset_file_hash:

            try:

                df = load_dataset(uploaded_file)

                st.session_state.original_dataset = df.copy(deep=True)
                st.session_state.dataset = df.copy(deep=True)
                st.session_state.dataset_name = uploaded_file.name
                st.session_state.dataset_file_hash = file_hash

                st.session_state.undo_stack = []
                st.session_state.cleaning_preview = None
                st.session_state.cleaning_summary = None
                st.session_state.conversion_preview = None
                st.session_state.conversion_report = None
                st.session_state.outlier_preview = None
                st.session_state.outlier_report = None
                st.session_state.outlier_summary = None
                st.session_state.formatting_preview = None
                st.session_state.formatting_report = None
                st.session_state.formatting_operation = None
                st.session_state.transformation_preview = None
                st.session_state.transformation_report = None
                st.session_state.transformation_summary = None
                st.session_state.transformation_operation = None

            except Exception as error:
                st.error(f"Unable to read dataset: {error}")

    df = st.session_state.dataset

    if df is not None:

        st.success(
            f"Successfully imported {st.session_state.dataset_name}"
        )

        st.divider()

        st.subheader("Dataset Information")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Rows", f"{len(df):,}")
        col2.metric("Total Columns", f"{len(df.columns):,}")

        col3.metric(
            "Missing Values",
            f"{int(df.isna().sum().sum()):,}"
        )

        col4.metric(
            "Duplicate Rows",
            f"{int(df.duplicated().sum()):,}"
        )

        st.divider()

        st.subheader("Dataset Preview")

        st.dataframe(
            df.head(100),
            width="stretch",
            height=400
        )

        st.divider()

        st.subheader("Column Information")

        column_info = pd.DataFrame({
            "Column Name": df.columns.astype(str),
            "Data Type": df.dtypes.astype(str).values,
            "Missing Values": df.isna().sum().values,
            "Unique Values": df.nunique(dropna=True).values
        })

        st.dataframe(
            column_info,
            width="stretch"
        )


# --------------------------------------------------
# DATA OVERVIEW
# --------------------------------------------------

elif st.session_state.selected_page == "Data Overview":

    st.title("Data Overview")

    df = st.session_state.dataset

    if df is not None:

        st.write(f"Dataset: **{st.session_state.dataset_name}**")

        st.subheader("Dataset Preview")

        st.dataframe(
            df.head(100),
            width="stretch"
        )

        st.subheader("Statistical Summary")

        st.dataframe(
            df.describe(include="all").transpose(),
            width="stretch"
        )

    else:

        st.warning("Please import a dataset first.")


# --------------------------------------------------
# DATA CLEANING
# --------------------------------------------------

elif st.session_state.selected_page == "Data Cleaning":

    st.title("Data Cleaning")

    st.write(
        "Identify and handle missing values, duplicates, "
        "empty rows and other data quality issues."
    )

    st.divider()

    df = st.session_state.dataset

    if df is None:

        st.warning("Please import a dataset first.")

    else:

        # DATA QUALITY OVERVIEW

        st.subheader("Data Quality Overview")

        quality_col1, quality_col2, quality_col3, quality_col4 = (
            st.columns(4)
        )

        quality_col1.metric("Total Rows", f"{len(df):,}")

        quality_col2.metric(
            "Missing Values",
            f"{int(df.isna().sum().sum()):,}"
        )

        quality_col3.metric(
            "Duplicate Rows",
            f"{int(df.duplicated().sum()):,}"
        )

        quality_col4.metric(
            "Empty Columns",
            str(int(df.isna().all(axis=0).sum()))
        )

        st.divider()

        # MISSING VALUE REPORT

        st.subheader("Missing Value Analysis")

        missing_report = pd.DataFrame({
            "Column": df.columns.astype(str),
            "Missing Values": df.isna().sum().values,
            "Missing Percentage": (
                df.isna().mean().values * 100
            ).round(2)
        })

        missing_report = missing_report[
            missing_report["Missing Values"] > 0
        ]

        if not missing_report.empty:

            st.dataframe(
                missing_report,
                width="stretch"
            )

        else:

            st.success("No missing values found.")

        st.divider()

        # DATA TYPE DETECTION

        st.subheader("Data Type Detection")

        type_report = detect_numeric_text_columns(df)

        if not type_report.empty:

            st.info(
                "These text columns appear to contain numeric values."
            )

            st.dataframe(
                type_report,
                width="stretch"
            )

        else:

            st.success(
                "No obvious numeric columns stored as text were detected."
            )

        # NUMERIC TEXT CONVERSION

        st.divider()

        st.subheader("Numeric Text Conversion")

        st.write(
            "Convert numeric values stored as text into actual numeric columns."
        )

        if not type_report.empty:

            available_columns = type_report["Column"].tolist()

            selected_columns = st.multiselect(
                "Select columns to convert",
                options=available_columns,
                default=available_columns,
                key="numeric_conversion_columns"
            )

            if st.button(
                "Preview Type Conversion",
                width="stretch"
            ):

                try:

                    conversion_df, conversion_report = (
                        preview_numeric_conversion(
                            df,
                            selected_columns
                        )
                    )

                    st.session_state.conversion_preview = conversion_df
                    st.session_state.conversion_report = conversion_report

                    st.success(
                        "Type conversion preview generated successfully."
                    )

                except Exception as error:

                    st.error(f"Conversion preview failed: {error}")

            conversion_preview = st.session_state.conversion_preview
            conversion_report = st.session_state.conversion_report

            if (
                conversion_preview is not None
                and conversion_report is not None
            ):

                st.warning(
                    "This is only a preview. Your actual dataset "
                    "has not been modified."
                )

                st.subheader("Conversion Report")

                st.dataframe(
                    conversion_report,
                    width="stretch"
                )

                st.subheader("Converted Dataset Preview")

                st.dataframe(
                    conversion_preview.head(100),
                    width="stretch",
                    height=350
                )

                apply_col, discard_col = st.columns(2)

                with apply_col:

                    if st.button(
                        "Apply Type Conversion",
                        type="primary",
                        width="stretch"
                    ):

                        st.session_state.undo_stack.append(
                            st.session_state.dataset.copy(deep=True)
                        )

                        st.session_state.dataset = (
                            conversion_preview.copy(deep=True)
                        )

                        st.session_state.conversion_preview = None
                        st.session_state.conversion_report = None
                        st.session_state.cleaning_preview = None
                        st.session_state.cleaning_summary = None
                        st.session_state.outlier_preview = None
                        st.session_state.outlier_report = None
                        st.session_state.outlier_summary = None

                        st.success(
                            "Numeric text columns converted successfully!"
                        )

                        st.rerun()

                with discard_col:

                    if st.button(
                        "Discard Conversion Preview",
                        width="stretch"
                    ):

                        st.session_state.conversion_preview = None
                        st.session_state.conversion_report = None

                        st.rerun()

        else:

            st.info(
                "No numeric-text columns available for conversion."
            )

        st.divider()

        # OUTLIER DETECTION

        st.subheader("Outlier Detection")

        outlier_report = detect_outliers(df)

        if not outlier_report.empty:

            st.dataframe(
                outlier_report,
                width="stretch"
            )

            st.caption(
                "Outliers are detected using the IQR method. "
                "They are reported only and are not automatically removed."
            )

        else:

            st.info(
                "No suitable numeric columns were available for outlier analysis."
            )

        st.divider()

        # OUTLIER HANDLING

        st.subheader("Outlier Handling")

        st.write(
            "Choose how InsightX should handle detected outliers. "
            "The original dataset will not change until you apply the preview."
        )

        numeric_columns = df.select_dtypes(include="number").columns.tolist()

        if numeric_columns:

            outlier_columns = st.multiselect(
                "Select numeric columns",
                options=numeric_columns,
                default=numeric_columns,
                key="outlier_columns"
            )

            outlier_method = st.selectbox(
                "Handling Method",
                options=["Keep", "Remove", "Cap"],
                format_func=lambda value: {
                    "Keep": "Keep — leave outliers unchanged",
                    "Remove": "Remove — delete rows containing selected-column outliers",
                    "Cap": "Cap — limit extreme values to IQR boundaries"
                }[value],
                key="outlier_method"
            )

            if st.button(
                "Preview Outlier Handling",
                width="stretch"
            ):

                try:
                    outlier_preview, outlier_report, outlier_summary = (
                        preview_outlier_handling(
                            df=df,
                            selected_columns=outlier_columns,
                            method=outlier_method
                        )
                    )

                    st.session_state.outlier_preview = outlier_preview
                    st.session_state.outlier_report = outlier_report
                    st.session_state.outlier_summary = outlier_summary

                except Exception as error:
                    st.error(f"Unable to generate outlier preview: {error}")

            outlier_preview = st.session_state.outlier_preview
            outlier_report = st.session_state.outlier_report
            outlier_summary = st.session_state.outlier_summary

            if (
                outlier_preview is not None
                and outlier_report is not None
                and outlier_summary is not None
            ):

                st.warning(
                    "Preview only — your actual dataset has not been modified."
                )

                st.subheader("Outlier Handling Report")
                st.dataframe(outlier_report, width="stretch")

                result_col1, result_col2, result_col3 = st.columns(3)
                result_col1.metric(
                    "Rows Before",
                    f"{outlier_summary['rows_before']:,}"
                )
                result_col2.metric(
                    "Rows After",
                    f"{outlier_summary['rows_after']:,}"
                )
                result_col3.metric(
                    "Rows Removed",
                    f"{outlier_summary['rows_removed']:,}"
                )

                st.caption(
                    f"Method: {outlier_summary['method']} | "
                    f"Outlier observations detected across selected columns: "
                    f"{outlier_summary['outliers_detected']:,}"
                )

                st.subheader("Dataset Preview")
                st.dataframe(
                    outlier_preview.head(100),
                    width="stretch",
                    height=350
                )

                outlier_apply_col, outlier_discard_col = st.columns(2)

                with outlier_apply_col:
                    if st.button(
                        "Apply Outlier Handling",
                        type="primary",
                        width="stretch"
                    ):
                        if outlier_method != "Keep":
                            st.session_state.undo_stack.append(
                                st.session_state.dataset.copy(deep=True)
                            )
                            st.session_state.dataset = (
                                outlier_preview.copy(deep=True)
                            )

                        st.session_state.outlier_preview = None
                        st.session_state.outlier_report = None
                        st.session_state.outlier_summary = None
                        st.session_state.cleaning_preview = None
                        st.session_state.cleaning_summary = None
                        st.session_state.conversion_preview = None
                        st.session_state.conversion_report = None

                        st.success(
                            "Outlier handling applied successfully."
                            if outlier_method != "Keep"
                            else "Dataset kept unchanged."
                        )
                        st.rerun()

                with outlier_discard_col:
                    if st.button(
                        "Discard Outlier Preview",
                        width="stretch"
                    ):
                        st.session_state.outlier_preview = None
                        st.session_state.outlier_report = None
                        st.session_state.outlier_summary = None
                        st.rerun()

        else:
            st.info("No numeric columns are available for outlier handling.")

        st.divider()

        # CLEANING OPTIONS

        st.subheader("Cleaning Operations")

        st.write(
            "Select the operations you want to perform. "
            "Your original dataset will remain unchanged until you apply changes."
        )

        with st.form("cleaning_form"):

            missing_strategy = st.selectbox(
                "Missing Values Strategy",
                [
                    "Keep as it is",
                    "Drop rows with missing values",
                    "Fill numeric with median",
                    "Fill numeric with mean",
                    "Fill with mode",
                    "Median + Mode"
                ]
            )

            option_col1, option_col2 = st.columns(2)

            with option_col1:

                remove_duplicates = st.checkbox(
                    "Remove duplicate rows"
                )

                remove_empty_rows = st.checkbox(
                    "Remove completely empty rows"
                )

            with option_col2:

                remove_empty_columns = st.checkbox(
                    "Remove completely empty columns"
                )

            generate_preview = st.form_submit_button(
                "Generate Cleaning Preview",
                width="stretch"
            )

        if generate_preview:

            try:

                preview_df, summary = generate_cleaning_preview(
                    df=df,
                    missing_strategy=missing_strategy,
                    remove_duplicates=remove_duplicates,
                    remove_empty_rows=remove_empty_rows,
                    remove_empty_columns=remove_empty_columns
                )

                st.session_state.cleaning_preview = preview_df
                st.session_state.cleaning_summary = summary

                st.success(
                    "Cleaning preview generated successfully."
                )

            except Exception as error:

                st.error(f"Unable to generate preview: {error}")

        # CLEANING PREVIEW

        preview_df = st.session_state.cleaning_preview
        summary = st.session_state.cleaning_summary

        if preview_df is not None and summary is not None:

            st.divider()

            st.subheader("Cleaning Preview")

            st.warning(
                "These changes are only a preview. "
                "Your actual dataset has not been modified."
            )

            summary_col1, summary_col2, summary_col3, summary_col4 = (
                st.columns(4)
            )

            summary_col1.metric(
                "Rows Before",
                f"{summary['rows_before']:,}"
            )

            summary_col2.metric(
                "Rows After",
                f"{summary['rows_after']:,}"
            )

            summary_col3.metric(
                "Missing Before",
                f"{summary['missing_before']:,}"
            )

            summary_col4.metric(
                "Missing After",
                f"{summary['missing_after']:,}"
            )

            st.write("**Operation Summary**")

            st.write(
                f"- Duplicate rows removed: {summary['duplicates_removed']}"
            )

            st.write(
                f"- Empty rows removed: {summary['empty_rows_removed']}"
            )

            st.write(
                f"- Empty columns removed: {summary['empty_columns_removed']}"
            )

            st.write(
                f"- Total rows removed: {summary['rows_removed']}"
            )

            st.write(
                f"- Remaining missing values: {summary['missing_after']}"
            )

            st.subheader("Preview of Cleaned Dataset")

            st.dataframe(
                preview_df.head(100),
                width="stretch",
                height=400
            )

            apply_col, cancel_col = st.columns(2)

            with apply_col:

                if st.button(
                    "Apply Changes",
                    type="primary",
                    width="stretch"
                ):

                    st.session_state.undo_stack.append(
                        st.session_state.dataset.copy(deep=True)
                    )

                    st.session_state.dataset = preview_df.copy(deep=True)

                    st.session_state.cleaning_preview = None
                    st.session_state.cleaning_summary = None
                    st.session_state.outlier_preview = None
                    st.session_state.outlier_report = None
                    st.session_state.outlier_summary = None

                    st.success(
                        "Cleaning changes applied successfully!"
                    )

                    st.rerun()

            with cancel_col:

                if st.button(
                    "Discard Preview",
                    width="stretch"
                ):

                    st.session_state.cleaning_preview = None
                    st.session_state.cleaning_summary = None

                    st.rerun()

        # UNDO

        st.divider()

        st.subheader("Undo Operations")

        if st.session_state.undo_stack:

            if st.button(
                "↩ Undo Last Operation",
                width="stretch"
            ):

                previous_df = st.session_state.undo_stack.pop()

                st.session_state.dataset = previous_df

                st.session_state.cleaning_preview = None
                st.session_state.cleaning_summary = None
                st.session_state.conversion_preview = None
                st.session_state.conversion_report = None
                st.session_state.outlier_preview = None
                st.session_state.outlier_report = None
                st.session_state.outlier_summary = None
                st.session_state.formatting_preview = None
                st.session_state.formatting_report = None

                st.success("Previous dataset version restored.")

                st.rerun()

        else:

            st.caption(
                "No cleaning operations available to undo."
            )


# --------------------------------------------------
# OTHER MODULES
# --------------------------------------------------

elif st.session_state.selected_page == "Data Formatting":

    st.title("Data Formatting")
    st.write(
        "Standardize column names, text values, data types and date formats."
    )
    st.divider()

    df = st.session_state.dataset

    if df is None:
        st.warning("Please import a dataset first.")
    else:
        st.subheader("Formatting Workspace")
        st.caption(
            "Choose one operation at a time. InsightX creates a preview first; "
            "your active dataset changes only after you click Apply."
        )

        operation = st.selectbox(
            "Select Formatting Operation",
            [
                "Rename Column",
                "Remove Extra Spaces",
                "Uppercase",
                "Lowercase",
                "Title Case",
                "Change Data Type",
                "Date Formatting"
            ],
            key="formatting_operation_selector"
        )

        all_columns = df.columns.tolist()
        text_columns = [
            column for column in all_columns
            if (
                pd.api.types.is_object_dtype(df[column])
                or pd.api.types.is_string_dtype(df[column])
            )
        ]

        selected_columns = []
        rename_map = None
        target_type = None
        date_format = None

        with st.form("formatting_form"):
            if operation == "Rename Column":
                old_column = st.selectbox(
                    "Column to Rename",
                    options=all_columns,
                    format_func=str
                )
                new_column_name = st.text_input(
                    "New Column Name",
                    value=str(old_column)
                )
                rename_map = {old_column: new_column_name}

            elif operation in {
                "Remove Extra Spaces", "Uppercase", "Lowercase", "Title Case"
            }:
                if text_columns:
                    selected_columns = st.multiselect(
                        "Select Text Columns",
                        options=text_columns,
                        default=text_columns
                    )
                else:
                    st.info("No text columns are available in this dataset.")

            elif operation == "Change Data Type":
                type_column = st.selectbox(
                    "Select Column",
                    options=all_columns,
                    format_func=str
                )
                selected_columns = [type_column]
                target_type = st.selectbox(
                    "Convert To",
                    ["Integer", "Float", "Text", "Datetime"]
                )

            elif operation == "Date Formatting":
                date_column = st.selectbox(
                    "Select Date Column",
                    options=all_columns,
                    format_func=str
                )
                selected_columns = [date_column]
                date_format = st.selectbox(
                    "Output Date Format",
                    [
                        "%Y-%m-%d",
                        "%d-%m-%Y",
                        "%m/%d/%Y",
                        "%d/%m/%Y",
                        "%B %d, %Y"
                    ],
                    format_func=lambda value: {
                        "%Y-%m-%d": "YYYY-MM-DD (2026-12-08)",
                        "%d-%m-%Y": "DD-MM-YYYY (08-12-2026)",
                        "%m/%d/%Y": "MM/DD/YYYY (12/08/2026)",
                        "%d/%m/%Y": "DD/MM/YYYY (08/12/2026)",
                        "%B %d, %Y": "Month DD, YYYY (December 08, 2026)"
                    }[value]
                )

            generate_format_preview = st.form_submit_button(
                "Preview Formatting",
                type="primary",
                width="stretch"
            )

        if generate_format_preview:
            try:
                formatting_df, formatting_report = preview_data_formatting(
                    df=df,
                    operation=operation,
                    selected_columns=selected_columns,
                    rename_map=rename_map,
                    target_type=target_type,
                    date_format=date_format
                )
                st.session_state.formatting_preview = formatting_df
                st.session_state.formatting_report = formatting_report
                st.session_state.formatting_operation = operation
                st.success("Formatting preview generated successfully.")
            except Exception as error:
                st.error(f"Unable to generate formatting preview: {error}")

        formatting_preview = st.session_state.formatting_preview
        formatting_report = st.session_state.formatting_report

        if formatting_preview is not None and formatting_report is not None:
            st.divider()
            st.subheader("Formatting Preview")
            st.warning(
                "Preview only — your active dataset has not been modified."
            )

            st.write("**Operation Report**")
            st.dataframe(formatting_report, width="stretch")

            before_col, after_col = st.columns(2)
            with before_col:
                st.caption("Current Dataset")
                st.dataframe(df.head(50), width="stretch", height=300)
            with after_col:
                st.caption("Formatted Preview")
                st.dataframe(
                    formatting_preview.head(50),
                    width="stretch",
                    height=300
                )

            apply_col, discard_col = st.columns(2)

            with apply_col:
                if st.button(
                    "Apply Formatting",
                    type="primary",
                    width="stretch"
                ):
                    st.session_state.undo_stack.append(
                        st.session_state.dataset.copy(deep=True)
                    )
                    st.session_state.dataset = formatting_preview.copy(deep=True)

                    st.session_state.formatting_preview = None
                    st.session_state.formatting_report = None
                    st.session_state.cleaning_preview = None
                    st.session_state.cleaning_summary = None
                    st.session_state.conversion_preview = None
                    st.session_state.conversion_report = None
                    st.session_state.outlier_preview = None
                    st.session_state.outlier_report = None
                    st.session_state.outlier_summary = None

                    st.success("Formatting changes applied successfully.")
                    st.rerun()

            with discard_col:
                if st.button("Discard Preview", width="stretch"):
                    st.session_state.formatting_preview = None
                    st.session_state.formatting_report = None
                    st.rerun()

        st.divider()
        st.subheader("Current Column Information")
        column_report = pd.DataFrame({
            "Column": df.columns.astype(str),
            "Data Type": df.dtypes.astype(str).values,
            "Non-Null Values": df.notna().sum().values
        })
        st.dataframe(column_report, width="stretch")

        st.divider()
        st.subheader("Undo Formatting")
        if st.session_state.undo_stack:
            if st.button("↩ Undo Last Operation", width="stretch"):
                st.session_state.dataset = st.session_state.undo_stack.pop()
                st.session_state.formatting_preview = None
                st.session_state.formatting_report = None
                st.session_state.cleaning_preview = None
                st.session_state.cleaning_summary = None
                st.session_state.conversion_preview = None
                st.session_state.conversion_report = None
                st.session_state.outlier_preview = None
                st.session_state.outlier_report = None
                st.session_state.outlier_summary = None
                st.success("Previous dataset version restored.")
                st.rerun()
        else:
            st.caption("No operations available to undo.")

elif st.session_state.selected_page == "Data Transformation":

    st.title("Data Transformation")
    st.write(
        "Transform your dataset into an analysis-ready format. "
        "Every operation is previewed before it changes the active dataset."
    )
    st.divider()

    df = st.session_state.dataset

    if df is None:
        st.warning("Please import a dataset first.")
    else:
        st.subheader("Transformation Workspace")
        st.caption(
            "Choose one transformation at a time. The original dataset "
            "remains unchanged until you click Apply Transformation."
        )

        operation = st.selectbox(
            "Transformation Type",
            [
                "Create Calculated Column",
                "Bin Numeric Column",
                "Encode Categorical Columns",
                "Scale Numeric Columns",
                "Group By Aggregation",
                "Drop Columns"
            ],
            key="transformation_operation_selector"
        )

        all_columns = df.columns.tolist()
        numeric_columns = df.select_dtypes(include="number").columns.tolist()
        categorical_columns = [
            col for col in all_columns
            if (
                pd.api.types.is_object_dtype(df[col])
                or pd.api.types.is_string_dtype(df[col])
                or isinstance(df[col].dtype, pd.CategoricalDtype)
            )
        ]

        selected_columns = []
        new_column_name = None
        column_a = None
        column_b = None
        operator = None
        bins = 4
        encoding_method = None
        drop_first = False
        scaling_method = None
        group_columns = []
        value_columns = []
        aggregation = "sum"

        with st.form("transformation_form"):
            if operation == "Create Calculated Column":
                if len(numeric_columns) >= 1:
                    calc_col1, calc_col2 = st.columns(2)
                    with calc_col1:
                        column_a = st.selectbox(
                            "First Numeric Column",
                            numeric_columns,
                            key="transform_calc_a"
                        )
                    with calc_col2:
                        column_b = st.selectbox(
                            "Second Numeric Column",
                            numeric_columns,
                            key="transform_calc_b"
                        )
                    operator = st.selectbox(
                        "Mathematical Operation",
                        ["+", "-", "*", "/"],
                        format_func=lambda x: {
                            "+": "Addition (+)",
                            "-": "Subtraction (-)",
                            "*": "Multiplication (×)",
                            "/": "Division (÷)"
                        }[x]
                    )
                    new_column_name = st.text_input(
                        "New Column Name",
                        placeholder="e.g. Total_Sales"
                    )
                else:
                    st.info("At least one numeric column is required.")

            elif operation == "Bin Numeric Column":
                if numeric_columns:
                    selected_columns = [
                        st.selectbox("Numeric Column", numeric_columns)
                    ]
                    bins = st.slider(
                        "Number of bins",
                        min_value=2,
                        max_value=20,
                        value=4
                    )
                    st.caption(
                        "InsightX will create a new column with equal-width value ranges."
                    )
                else:
                    st.info("No numeric columns are available for binning.")

            elif operation == "Encode Categorical Columns":
                if categorical_columns:
                    selected_columns = st.multiselect(
                        "Categorical Columns",
                        categorical_columns,
                        default=categorical_columns
                    )
                    encoding_method = st.selectbox(
                        "Encoding Method",
                        ["One-Hot Encoding", "Label Encoding"]
                    )
                    if encoding_method == "One-Hot Encoding":
                        drop_first = st.checkbox(
                            "Drop first category (avoid redundant dummy column)",
                            value=False
                        )
                else:
                    st.info("No categorical/text columns are available.")

            elif operation == "Scale Numeric Columns":
                if numeric_columns:
                    selected_columns = st.multiselect(
                        "Numeric Columns to Scale",
                        numeric_columns,
                        default=numeric_columns
                    )
                    scaling_method = st.selectbox(
                        "Scaling Method",
                        ["Min-Max Scaling", "Standard Scaling"]
                    )
                    st.caption(
                        "Min-Max maps values to 0–1. Standard Scaling centers "
                        "values around 0 with standard deviation 1."
                    )
                else:
                    st.info("No numeric columns are available for scaling.")

            elif operation == "Group By Aggregation":
                if all_columns and numeric_columns:
                    group_columns = st.multiselect(
                        "Group By Columns",
                        all_columns
                    )
                    value_options = [
                        col for col in all_columns if col not in group_columns
                    ]
                    value_columns = st.multiselect(
                        "Columns to Aggregate",
                        value_options,
                        default=[
                            col for col in numeric_columns
                            if col not in group_columns
                        ]
                    )
                    aggregation = st.selectbox(
                        "Aggregation Function",
                        ["sum", "mean", "median", "min", "max", "count"],
                        format_func=lambda x: x.title()
                    )
                    st.caption(
                        "This creates a grouped summary dataset. "
                        "Choose numeric columns for sum, mean, median, min and max."
                    )
                else:
                    st.info(
                        "Group By requires at least one column and one numeric column."
                    )

            elif operation == "Drop Columns":
                if len(all_columns) > 1:
                    selected_columns = st.multiselect(
                        "Select Columns to Remove",
                        all_columns
                    )
                    st.warning(
                        "The selected columns will be removed only after you apply the preview."
                    )
                else:
                    st.info("At least two columns are required.")

            generate_transformation_preview = st.form_submit_button(
                "Preview Transformation",
                type="primary",
                width="stretch"
            )

        if generate_transformation_preview:
            try:
                transformation_df, transformation_report, transformation_summary = (
                    preview_data_transformation(
                        df=df,
                        operation=operation,
                        selected_columns=selected_columns,
                        new_column_name=new_column_name,
                        column_a=column_a,
                        column_b=column_b,
                        operator=operator,
                        bins=bins,
                        encoding_method=encoding_method,
                        drop_first=drop_first,
                        scaling_method=scaling_method,
                        group_columns=group_columns,
                        value_columns=value_columns,
                        aggregation=aggregation
                    )
                )

                st.session_state.transformation_preview = transformation_df
                st.session_state.transformation_report = transformation_report
                st.session_state.transformation_summary = transformation_summary
                st.session_state.transformation_operation = operation
                st.success("Transformation preview generated successfully.")

            except Exception as error:
                st.error(f"Unable to generate transformation preview: {error}")

        transformation_preview = st.session_state.transformation_preview
        transformation_report = st.session_state.transformation_report
        transformation_summary = st.session_state.transformation_summary

        if (
            transformation_preview is not None
            and transformation_report is not None
            and transformation_summary is not None
        ):
            st.divider()
            st.subheader("Transformation Preview")
            st.warning(
                "Preview only — your active dataset has not been modified."
            )

            metric1, metric2, metric3, metric4 = st.columns(4)
            metric1.metric(
                "Rows",
                f"{transformation_summary['rows_before']:,} → "
                f"{transformation_summary['rows_after']:,}"
            )
            metric2.metric(
                "Columns",
                f"{transformation_summary['columns_before']:,} → "
                f"{transformation_summary['columns_after']:,}"
            )
            metric3.metric(
                "Rows Changed",
                f"{abs(transformation_summary['rows_after'] - transformation_summary['rows_before']):,}"
            )
            metric4.metric(
                "Columns Changed",
                f"{abs(transformation_summary['columns_after'] - transformation_summary['columns_before']):,}"
            )

            st.write("**Transformation Report**")
            st.dataframe(transformation_report, width="stretch")

            before_col, after_col = st.columns(2)
            with before_col:
                st.caption("Current Dataset")
                st.dataframe(df.head(50), width="stretch", height=300)
            with after_col:
                st.caption("Transformed Preview")
                st.dataframe(
                    transformation_preview.head(50),
                    width="stretch",
                    height=300
                )

            apply_col, discard_col = st.columns(2)
            with apply_col:
                if st.button(
                    "Apply Transformation",
                    type="primary",
                    width="stretch"
                ):
                    st.session_state.undo_stack.append(
                        st.session_state.dataset.copy(deep=True)
                    )
                    st.session_state.dataset = transformation_preview.copy(deep=True)

                    st.session_state.transformation_preview = None
                    st.session_state.transformation_report = None
                    st.session_state.transformation_summary = None
                    st.session_state.transformation_operation = None
                    st.session_state.cleaning_preview = None
                    st.session_state.cleaning_summary = None
                    st.session_state.conversion_preview = None
                    st.session_state.conversion_report = None
                    st.session_state.outlier_preview = None
                    st.session_state.outlier_report = None
                    st.session_state.outlier_summary = None
                    st.session_state.formatting_preview = None
                    st.session_state.formatting_report = None

                    st.success("Transformation applied successfully.")
                    st.rerun()

            with discard_col:
                if st.button("Discard Preview", width="stretch"):
                    st.session_state.transformation_preview = None
                    st.session_state.transformation_report = None
                    st.session_state.transformation_summary = None
                    st.session_state.transformation_operation = None
                    st.rerun()

        st.divider()
        st.subheader("Undo Transformation")
        if st.session_state.undo_stack:
            if st.button("↩ Undo Last Operation", width="stretch"):
                st.session_state.dataset = st.session_state.undo_stack.pop()
                st.session_state.transformation_preview = None
                st.session_state.transformation_report = None
                st.session_state.transformation_summary = None
                st.session_state.cleaning_preview = None
                st.session_state.cleaning_summary = None
                st.session_state.conversion_preview = None
                st.session_state.conversion_report = None
                st.session_state.outlier_preview = None
                st.session_state.outlier_report = None
                st.session_state.outlier_summary = None
                st.session_state.formatting_preview = None
                st.session_state.formatting_report = None
                st.success("Previous dataset version restored.")
                st.rerun()
        else:
            st.caption("No operations available to undo.")


elif st.session_state.selected_page == "Exploratory Analysis":

    st.title("Exploratory Data Analysis")
    st.write(
        "Understand your dataset through statistical summaries, distributions, "
        "categorical frequencies, missing-value analysis and automated observations."
    )
    st.divider()

    df = st.session_state.dataset

    if df is None:
        st.warning("Please import a dataset first.")
    else:
        try:
            eda = generate_eda_report(df)
            metrics = eda["metrics"]

            st.subheader("Dataset Profile")
            m1, m2, m3, m4, m5 = st.columns(5)
            m1.metric("Total Records", f"{metrics['rows']:,}")
            m2.metric("Total Columns", f"{metrics['columns']:,}")
            m3.metric("Missing Values", f"{metrics['missing_values']:,}")
            m4.metric("Duplicate Rows", f"{metrics['duplicate_rows']:,}")
            m5.metric("Memory Usage", f"{metrics['memory_mb']:.2f} MB")

            st.caption(
                f"Numeric columns: {metrics['numeric_columns']} | "
                f"Categorical columns: {metrics['categorical_columns']} | "
                f"Missing cells: {metrics['missing_percentage']:.2f}%"
            )

            profile_tab, numeric_tab, category_tab, relationship_tab, insights_tab = st.tabs([
                "Dataset Profile", "Numerical Analysis", "Categorical Analysis",
                "Correlation & Missing Values", "Automated Insights & Export"
            ])

            with profile_tab:
                st.subheader("Column-Level Profile")
                st.dataframe(eda["column_profile"], width="stretch", hide_index=True)
                st.subheader("Statistical Summary")
                st.dataframe(df.describe(include="all").transpose(), width="stretch")

            with numeric_tab:
                numeric_columns = df.select_dtypes(include="number").columns.tolist()
                if numeric_columns:
                    st.subheader("Numerical Statistics")
                    st.dataframe(eda["numeric_summary"], width="stretch", hide_index=True)
                    selected_numeric = st.selectbox(
                        "Choose a numeric column to inspect", numeric_columns,
                        key="eda_numeric_column"
                    )
                    numeric_values = pd.to_numeric(df[selected_numeric], errors="coerce").dropna()
                    if not numeric_values.empty:
                        st.subheader("Value Distribution")
                        bin_count = min(20, max(5, int(numeric_values.nunique())))
                        histogram = numeric_values.value_counts(
                            bins=bin_count, sort=False
                        ).sort_index()
                        histogram.index = histogram.index.astype(str)
                        st.bar_chart(histogram, width="stretch")
                        st.subheader("Five-Number Summary")
                        five_number = pd.DataFrame({
                            "Measure": ["Minimum", "25% (Q1)", "Median", "75% (Q3)", "Maximum"],
                            "Value": [
                                numeric_values.min(), numeric_values.quantile(0.25),
                                numeric_values.median(), numeric_values.quantile(0.75),
                                numeric_values.max()
                            ]
                        })
                        st.dataframe(five_number, width="stretch", hide_index=True)
                    else:
                        st.info("This column does not contain usable numeric values.")
                else:
                    st.info("No numeric columns are available for numerical analysis.")

            with category_tab:
                categorical_columns = [
                    col for col in df.columns
                    if (pd.api.types.is_object_dtype(df[col])
                        or pd.api.types.is_string_dtype(df[col])
                        or isinstance(df[col].dtype, pd.CategoricalDtype)
                        or pd.api.types.is_bool_dtype(df[col]))
                ]
                if categorical_columns:
                    st.subheader("Categorical Column Summary")
                    st.dataframe(eda["categorical_summary"], width="stretch", hide_index=True)
                    selected_category = st.selectbox(
                        "Choose a categorical column", categorical_columns,
                        key="eda_category_column"
                    )
                    top_n = st.slider("Number of categories to display", 5, 30, 10, key="eda_top_n")
                    category_counts = (
                        df[selected_category].astype("string").fillna("<Missing>")
                        .value_counts().head(top_n)
                    )
                    st.bar_chart(category_counts, width="stretch")
                    st.dataframe(
                        category_counts.rename_axis("Category").reset_index(name="Count"),
                        width="stretch", hide_index=True
                    )
                else:
                    st.info("No categorical/text columns are available for frequency analysis.")

            with relationship_tab:
                st.subheader("Missing Value Analysis")
                missing_report = eda["missing_report"]
                missing_nonzero = missing_report[missing_report["Missing Values"] > 0]
                if not missing_nonzero.empty:
                    st.dataframe(missing_nonzero, width="stretch", hide_index=True)
                    missing_chart = missing_nonzero.set_index("Column")["Missing Values"]
                    st.bar_chart(missing_chart, width="stretch")
                else:
                    st.success("No missing values found in this dataset.")

                st.divider()
                st.subheader("Correlation Analysis")
                correlation = eda["correlation"]
                if not correlation.empty:
                    st.dataframe(correlation.round(3), width="stretch")
                    st.caption(
                        "Correlation measures linear association between numeric columns. "
                        "It does not establish cause and effect."
                    )
                else:
                    st.info("Correlation requires at least two numeric columns.")

            with insights_tab:
                st.subheader("Automated Dataset Insights")
                for insight in eda["insights"]:
                    st.write(f"• {insight}")

                st.divider()
                st.subheader("Export EDA Report")
                profile_csv = eda["column_profile"].to_csv(index=False).encode("utf-8-sig")
                numeric_csv = eda["numeric_summary"].to_csv(index=False).encode("utf-8-sig")
                category_csv = eda["categorical_summary"].to_csv(index=False).encode("utf-8-sig")
                missing_csv = eda["missing_report"].to_csv(index=False).encode("utf-8-sig")
                report_text = (
                    "INSIGHTX — EXPLORATORY DATA ANALYSIS REPORT\n"
                    f"Dataset: {st.session_state.dataset_name}\n"
                    f"Rows: {metrics['rows']} | Columns: {metrics['columns']}\n"
                    f"Missing values: {metrics['missing_values']} ({metrics['missing_percentage']}%)\n"
                    f"Duplicate rows: {metrics['duplicate_rows']}\n"
                    f"Memory usage: {metrics['memory_mb']} MB\n\n"
                    "AUTOMATED INSIGHTS\n" + "\n".join(f"- {item}" for item in eda["insights"])
                )
                st.download_button(
                    "Download EDA Summary (TXT)", report_text,
                    file_name="insightx_eda_report.txt", mime="text/plain",
                    width="stretch"
                )
                st.download_button(
                    "Download Column Profile (CSV)", profile_csv,
                    file_name="insightx_column_profile.csv", mime="text/csv",
                    width="stretch"
                )
                export_col1, export_col2 = st.columns(2)
                with export_col1:
                    st.download_button(
                        "Download Numeric Statistics (CSV)", numeric_csv,
                        file_name="insightx_numeric_statistics.csv", mime="text/csv",
                        width="stretch"
                    )
                    st.download_button(
                        "Download Missing Values (CSV)", missing_csv,
                        file_name="insightx_missing_values.csv", mime="text/csv",
                        width="stretch"
                    )
                with export_col2:
                    st.download_button(
                        "Download Category Summary (CSV)", category_csv,
                        file_name="insightx_category_summary.csv", mime="text/csv",
                        width="stretch"
                    )

        except Exception as error:
            st.error(f"Unable to generate EDA report: {error}")


elif st.session_state.selected_page == "Visualization":

    st.title("Data Visualization")
    st.write(
        "Create interactive charts from your active dataset. Choose a chart, "
        "select columns and customize the visual before exporting it."
    )
    st.divider()

    df = st.session_state.dataset

    if df is None:
        st.warning("Please import a dataset first.")
    else:
        st.subheader("Visualization Workspace")
        st.caption(
            "Charts use your current active dataset. Creating a chart does not "
            "modify your data. Apply data changes in the preparation modules first."
        )

        numeric_columns = df.select_dtypes(include="number").columns.tolist()
        all_columns = df.columns.tolist()
        categorical_columns = [
            col for col in all_columns
            if (
                pd.api.types.is_object_dtype(df[col])
                or pd.api.types.is_string_dtype(df[col])
                or isinstance(df[col].dtype, pd.CategoricalDtype)
                or pd.api.types.is_bool_dtype(df[col])
            )
        ]
        datetime_columns = df.select_dtypes(include=["datetime", "datetimetz"]).columns.tolist()

        chart_type = st.selectbox(
            "Choose Visualization Type",
            [
                "Bar Chart", "Line Chart", "Scatter Plot", "Pie Chart",
                "Histogram", "Box Plot", "Area Chart", "Correlation Heatmap"
            ],
            key="visualization_chart_type"
        )

        fig = None
        chart_data = None

        with st.container(border=True):
            st.subheader("Chart Configuration")

            if chart_type == "Bar Chart":
                if not all_columns:
                    st.info("No columns are available in this dataset.")
                else:
                    x_col = st.selectbox("Category / X-axis", all_columns, key="viz_bar_x")
                    y_options = numeric_columns if numeric_columns else all_columns
                    y_col = st.selectbox("Value / Y-axis", y_options, key="viz_bar_y")
                    agg = st.selectbox(
                        "Aggregation", ["sum", "mean", "median", "min", "max", "count"],
                        format_func=str.title, key="viz_bar_agg"
                    )
                    color_options = ["None"] + [c for c in categorical_columns if c != x_col]
                    color_col = st.selectbox("Color by (optional)", color_options, key="viz_bar_color")
                    top_n = st.slider("Maximum categories", 5, 50, 20, key="viz_bar_topn")
                    if st.button("Generate Bar Chart", type="primary", width="stretch"):
                        work = df[[x_col, y_col] + ([color_col] if color_col != "None" else [])].copy()
                        work[x_col] = work[x_col].astype("string").fillna("<Missing>")
                        if agg == "count":
                            chart_data = work.groupby(x_col, dropna=False).size().reset_index(name="Count")
                            y_plot = "Count"
                        else:
                            work[y_col] = pd.to_numeric(work[y_col], errors="coerce")
                            if color_col != "None":
                                chart_data = work.groupby([x_col, color_col], dropna=False)[y_col].agg(agg).reset_index()
                            else:
                                chart_data = work.groupby(x_col, dropna=False)[y_col].agg(agg).reset_index()
                            y_plot = y_col
                        if color_col == "None":
                            chart_data = chart_data.nlargest(top_n, y_plot)
                        else:
                            order = chart_data.groupby(x_col)[y_plot].sum().nlargest(top_n).index
                            chart_data = chart_data[chart_data[x_col].isin(order)]
                        fig = px.bar(chart_data, x=x_col, y=y_plot,
                                     color=None if color_col == "None" else color_col,
                                     title=f"{agg.title()} of {y_col} by {x_col}" if agg != "count" else f"Count by {x_col}")

            elif chart_type == "Line Chart":
                if numeric_columns and (datetime_columns or all_columns):
                    x_options = datetime_columns + [c for c in all_columns if c not in datetime_columns]
                    x_col = st.selectbox("X-axis", x_options, key="viz_line_x")
                    y_col = st.selectbox("Y-axis (numeric)", numeric_columns, key="viz_line_y")
                    agg = st.selectbox("Aggregation", ["sum", "mean", "median", "min", "max"], format_func=str.title, key="viz_line_agg")
                    if st.button("Generate Line Chart", type="primary", width="stretch"):
                        work = df[[x_col, y_col]].copy()
                        work[y_col] = pd.to_numeric(work[y_col], errors="coerce")
                        chart_data = work.groupby(x_col, dropna=False)[y_col].agg(agg).reset_index().dropna(subset=[y_col])
                        try:
                            chart_data = chart_data.sort_values(x_col)
                        except Exception:
                            pass
                        fig = px.line(chart_data, x=x_col, y=y_col, markers=True, title=f"{agg.title()} {y_col} by {x_col}")
                else:
                    st.info("A line chart requires at least one numeric column.")

            elif chart_type == "Scatter Plot":
                if len(numeric_columns) >= 2:
                    x_col, y_col = st.columns(2)
                    with x_col:
                        scatter_x = st.selectbox("X-axis (numeric)", numeric_columns, key="viz_scatter_x")
                    with y_col:
                        scatter_y = st.selectbox("Y-axis (numeric)", numeric_columns, index=1, key="viz_scatter_y")
                    color_options = ["None"] + categorical_columns
                    color_col = st.selectbox("Color by (optional)", color_options, key="viz_scatter_color")
                    if st.button("Generate Scatter Plot", type="primary", width="stretch"):
                        selected = [scatter_x, scatter_y] + ([color_col] if color_col != "None" else [])
                        chart_data = df[selected].copy().dropna(subset=[scatter_x, scatter_y])
                        fig = px.scatter(chart_data, x=scatter_x, y=scatter_y,
                                         color=None if color_col == "None" else color_col,
                                         title=f"{scatter_y} vs {scatter_x}", opacity=0.75)
                else:
                    st.info("A scatter plot requires at least two numeric columns.")

            elif chart_type == "Pie Chart":
                if all_columns:
                    name_col = st.selectbox("Category", categorical_columns or all_columns, key="viz_pie_name")
                    value_options = numeric_columns if numeric_columns else ["Count"]
                    value_col = st.selectbox("Values", value_options, key="viz_pie_value")
                    top_n = st.slider("Maximum slices", 2, 15, 8, key="viz_pie_topn")
                    if st.button("Generate Pie Chart", type="primary", width="stretch"):
                        if value_col == "Count":
                            chart_data = df[name_col].astype("string").fillna("<Missing>").value_counts().head(top_n).rename_axis(name_col).reset_index(name="Count")
                            y_plot = "Count"
                        else:
                            work = df[[name_col, value_col]].copy()
                            work[name_col] = work[name_col].astype("string").fillna("<Missing>")
                            work[value_col] = pd.to_numeric(work[value_col], errors="coerce")
                            chart_data = work.groupby(name_col, dropna=False)[value_col].sum().reset_index().nlargest(top_n, value_col)
                            y_plot = value_col
                        fig = px.pie(chart_data, names=name_col, values=y_plot, title=f"{y_plot} by {name_col}", hole=0.25)

            elif chart_type == "Histogram":
                if numeric_columns:
                    value_col = st.selectbox("Numeric Column", numeric_columns, key="viz_hist_col")
                    bins = st.slider("Number of bins", 5, 100, 20, key="viz_hist_bins")
                    if st.button("Generate Histogram", type="primary", width="stretch"):
                        chart_data = df[[value_col]].dropna().copy()
                        fig = px.histogram(chart_data, x=value_col, nbins=bins, title=f"Distribution of {value_col}")
                else:
                    st.info("A histogram requires at least one numeric column.")

            elif chart_type == "Box Plot":
                if numeric_columns:
                    value_col = st.selectbox("Numeric Column", numeric_columns, key="viz_box_y")
                    group_options = ["None"] + categorical_columns
                    group_col = st.selectbox("Group by (optional)", group_options, key="viz_box_group")
                    if st.button("Generate Box Plot", type="primary", width="stretch"):
                        selected = [value_col] + ([group_col] if group_col != "None" else [])
                        chart_data = df[selected].copy().dropna(subset=[value_col])
                        fig = px.box(chart_data, y=value_col,
                                     x=None if group_col == "None" else group_col,
                                     title=f"Distribution of {value_col}", points="outliers")
                else:
                    st.info("A box plot requires at least one numeric column.")

            elif chart_type == "Area Chart":
                if numeric_columns and all_columns:
                    x_col = st.selectbox("X-axis", all_columns, key="viz_area_x")
                    y_col = st.selectbox("Y-axis (numeric)", numeric_columns, key="viz_area_y")
                    agg = st.selectbox("Aggregation", ["sum", "mean", "median", "min", "max"], format_func=str.title, key="viz_area_agg")
                    if st.button("Generate Area Chart", type="primary", width="stretch"):
                        work = df[[x_col, y_col]].copy()
                        work[y_col] = pd.to_numeric(work[y_col], errors="coerce")
                        chart_data = work.groupby(x_col, dropna=False)[y_col].agg(agg).reset_index().dropna(subset=[y_col])
                        try:
                            chart_data = chart_data.sort_values(x_col)
                        except Exception:
                            pass
                        fig = px.area(chart_data, x=x_col, y=y_col, title=f"{agg.title()} {y_col} by {x_col}")
                else:
                    st.info("An area chart requires a numeric column.")

            elif chart_type == "Correlation Heatmap":
                if len(numeric_columns) >= 2:
                    selected_numeric = st.multiselect(
                        "Numeric Columns", numeric_columns, default=numeric_columns,
                        key="viz_heatmap_columns"
                    )
                    if st.button("Generate Correlation Heatmap", type="primary", width="stretch"):
                        if len(selected_numeric) < 2:
                            st.warning("Select at least two numeric columns.")
                        else:
                            chart_data = df[selected_numeric].corr(numeric_only=True)
                            fig = px.imshow(
                                chart_data, text_auto=".2f", aspect="auto",
                                color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
                                title="Numeric Feature Correlation Heatmap"
                            )
                else:
                    st.info("A correlation heatmap requires at least two numeric columns.")

        if fig is not None:
            st.divider()
            st.subheader("Chart Preview")
            fig.update_layout(
                template="plotly_white", height=520,
                margin=dict(l=20, r=20, t=65, b=30),
                legend_title_text=""
            )
            st.plotly_chart(fig, width="stretch", config={"displaylogo": False, "responsive": True})

            if chart_data is not None and isinstance(chart_data, pd.DataFrame):
                with st.expander("View chart data"):
                    st.dataframe(chart_data, width="stretch", hide_index=True)
                    csv_data = chart_data.to_csv(index=False).encode("utf-8-sig")
                    st.download_button(
                        "Download Chart Data (CSV)", csv_data,
                        file_name="insightx_chart_data.csv", mime="text/csv",
                        width="stretch"
                    )

        st.divider()
        st.subheader("Visualization Tips")
        tip_col1, tip_col2 = st.columns(2)
        with tip_col1:
            st.markdown(
                "- **Bar:** compare categories.\n"
                "- **Line:** show trends over an ordered axis.\n"
                "- **Scatter:** inspect relationships between two numeric variables.\n"
                "- **Pie:** show a small number of parts of one whole."
            )
        with tip_col2:
            st.markdown(
                "- **Histogram:** understand a numeric distribution.\n"
                "- **Box:** compare spread and potential outliers.\n"
                "- **Area:** emphasize magnitude over an ordered axis.\n"
                "- **Heatmap:** inspect correlations across numeric columns."
            )


elif st.session_state.selected_page == "Reports & Export":

    st.title("Reports & Export")
    st.caption("Export your current working dataset and its summary reports.")

    if st.session_state.dataset is None:
        st.warning("Please import a dataset first.")
        if st.button("Go to Data Import", type="primary"):
            go_to_import()
            st.rerun()
    else:
        export_df = st.session_state.dataset.copy(deep=True)

        st.subheader("Dataset Export")
        st.write(
            f"Current dataset: **{st.session_state.dataset_name or 'Uploaded dataset'}**  "
            f"| **{len(export_df):,} rows** | **{len(export_df.columns):,} columns**"
        )

        export_col1, export_col2 = st.columns(2)

        with export_col1:
            csv_bytes = export_df.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                "Download Dataset (CSV)",
                data=csv_bytes,
                file_name="insightx_dataset.csv",
                mime="text/csv",
                width="stretch",
            )

        with export_col2:
            try:
                excel_buffer = BytesIO()
                with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
                    export_df.to_excel(writer, index=False, sheet_name="Dataset")
                st.download_button(
                    "Download Dataset (Excel)",
                    data=excel_buffer.getvalue(),
                    file_name="insightx_dataset.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    width="stretch",
                )
            except ImportError:
                st.warning("Excel export needs openpyxl. Install it using: pip install openpyxl")
            except Exception as exc:
                st.error(f"Excel export could not be prepared: {exc}")

        st.divider()
        st.subheader("Dataset Summary")

        total_cells = int(export_df.shape[0] * export_df.shape[1])
        missing_count = int(export_df.isna().sum().sum())
        summary_df = pd.DataFrame({
            "Metric": [
                "Total Rows",
                "Total Columns",
                "Missing Values",
                "Missing Percentage",
                "Duplicate Rows",
            ],
            "Value": [
                len(export_df),
                len(export_df.columns),
                missing_count,
                round((missing_count / total_cells * 100), 2) if total_cells else 0.0,
                int(export_df.duplicated().sum()) if len(export_df) else 0,
            ],
        })
        st.dataframe(summary_df, hide_index=True, width="stretch")
        st.download_button(
            "Download Dataset Summary (CSV)",
            data=summary_df.to_csv(index=False).encode("utf-8-sig"),
            file_name="insightx_dataset_summary.csv",
            mime="text/csv",
            width="stretch",
        )

        st.divider()
        st.subheader("Column Information")
        column_info = pd.DataFrame({
            "Column": export_df.columns.astype(str),
            "Data Type": export_df.dtypes.astype(str).values,
            "Non-Null Values": export_df.notna().sum().values,
            "Missing Values": export_df.isna().sum().values,
            "Unique Values": [export_df[col].nunique(dropna=True) for col in export_df.columns],
        })
        st.dataframe(column_info, hide_index=True, width="stretch")
        st.download_button(
            "Download Column Information (CSV)",
            data=column_info.to_csv(index=False).encode("utf-8-sig"),
            file_name="insightx_column_information.csv",
            mime="text/csv",
            width="stretch",
        )

        st.divider()
        st.subheader("Exploratory Data Analysis Report")
        if st.button("Generate EDA Report", type="primary", width="stretch"):
            try:
                eda_result = generate_eda_report(export_df)
                st.session_state["reports_eda_text"] = "\n".join(eda_result["insights"])
                st.success("EDA report generated successfully.")
            except Exception as exc:
                st.session_state["reports_eda_text"] = None
                st.error(f"Could not generate the EDA report: {exc}")

        eda_text = st.session_state.get("reports_eda_text")
        if eda_text:
            st.text_area("EDA Report Preview", value=eda_text, height=190, disabled=True)
            st.download_button(
                "Download EDA Report (TXT)",
                data=eda_text.encode("utf-8"),
                file_name="insightx_eda_report.txt",
                mime="text/plain",
                width="stretch",
            )


elif st.session_state.selected_page == "Settings":

    st.title("Settings")
    st.caption("Basic information and current status of your InsightX project.")

    st.subheader("About InsightX")
    st.write(
        "InsightX is a simple data analytics application that helps users "
        "import, understand, clean, format, transform and visualize datasets. "
        "It also provides basic exploratory analysis and downloadable reports."
    )

    st.subheader("Technology Stack")
    tech_col1, tech_col2, tech_col3 = st.columns(3)
    with tech_col1:
        st.markdown("**Programming**")
        st.write("Python")
    with tech_col2:
        st.markdown("**Data Analysis**")
        st.write("Pandas, NumPy")
    with tech_col3:
        st.markdown("**Application & Charts**")
        st.write("Streamlit, Plotly")

    st.divider()
    st.subheader("Available Modules")
    modules = [
        "Dashboard", "Data Import", "Data Overview", "Data Cleaning",
        "Data Formatting", "Data Transformation", "Exploratory Analysis",
        "Visualization", "Reports & Export", "Settings",
    ]
    st.write(" • ".join(modules))

    st.divider()
    st.subheader("Current Session")
    current_df = st.session_state.get("dataset")
    if current_df is None:
        st.info("No dataset is currently loaded. Open Data Import to upload a file.")
    else:
        status_col1, status_col2, status_col3 = st.columns(3)
        with status_col1:
            st.metric("Rows", f"{len(current_df):,}")
        with status_col2:
            st.metric("Columns", f"{len(current_df.columns):,}")
        with status_col3:
            st.metric("Missing Values", f"{int(current_df.isna().sum().sum()):,}")

    st.divider()
    st.caption("InsightX • College Project Version 1.0")