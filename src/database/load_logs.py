import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from src.parser.log_parser import parse_log_file
from src.database.insert_logs import insert_logs

INPUT = "../../data/raw_logs/cloudwatch_sample.txt"

df = parse_log_file(INPUT)
insert_logs(df)

print("Done! logs.db created and populated.")
