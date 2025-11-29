import re
import pandas as pd

LOG_PATTERN = re.compile(
    r'(?P<timestamp>\S+)\s+'
    r'(?P<level>INFO|WARNING|ERROR|CRITICAL|DEBUG)\s+'
    r'\[(?P<service>[^\]]+)\]\s+'
    r'(?P<message>.*?)\s+'
    r'response_time_ms=(?P<response_time>\d+)\s*'
    r'(error_code=(?P<error_code>\S+))?'
)

def parse_log_line(line: str) -> dict | None:
    match = LOG_PATTERN.search(line)
    if match:
        return {
            "timestamp": match.group("timestamp"),
            "level": match.group("level"),
            "service": match.group("service"),
            "message": match.group("message"),
            "response_time_ms": int(match.group("response_time")),
            "error_code": match.group("error_code") or None
        }
    return None


def parse_log_file(file_path: str) -> pd.DataFrame:
    parsed_rows = []

    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            parsed = parse_log_line(line)
            if parsed:
                parsed_rows.append(parsed)

    df = pd.DataFrame(parsed_rows)

    # Convert timestamp into datetime format
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")

    return df


def save_processed(df: pd.DataFrame, output_csv: str, output_parquet: str):
    df.to_csv(output_csv, index=False)
    df.to_parquet(output_parquet, index=False)
    print(f"Saved CSV to {output_csv}")
    print(f"Saved Parquet to {output_parquet}")


if __name__ == "__main__":
    INPUT_FILE = "../../data/raw_logs/cloudwatch_sample.txt"
    OUTPUT_CSV = "../../data/processed/processed_logs.csv"
    OUTPUT_PARQUET = "../../data/processed/processed_logs.parquet"

    df = parse_log_file(INPUT_FILE)
    save_processed(df, OUTPUT_CSV, OUTPUT_PARQUET)

    print(df.head())
