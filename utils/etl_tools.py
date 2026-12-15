import os
import subprocess
import sys
import tempfile

import pandas as pd
import requests

from utils.config import CODE_EXECUTION_TIMEOUT_SEC, HTTP_TIMEOUT_SEC
from utils.logger import get_logger

logger = get_logger(__name__)

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

class ETLTools:

    def __init__(self):
        pass

    def extract_load(self,url:str, output_folder:str, format:str):
        """
        This tool extracts the data from the API (url) and loads it into the
        the desired location (output_folder).

        Args:
            url (str): The API endpoint from which to extract data.
            output_folder (str): The folder where the extracted data will be saved.

        Returns:
            str: A message indicating the success or failure of the operation.

        """

        output_folder = os.path.join(PROJECT_ROOT, output_folder)

        if format not in ("csv", "json", "parquet"):
            return f"Unsupported format: {format}"

        try:
            response = requests.get(url, timeout=HTTP_TIMEOUT_SEC)
            response.raise_for_status()
            data  = response.json()

            filename = os.path.join(output_folder, f"extracted_data.{format}")
            os.makedirs(output_folder, exist_ok=True)

            # Paginated APIs usually wrap records in a "results" key
            if isinstance(data, dict) and isinstance(data.get("results"), list):
                records = data["results"]
            else:
                records = data
            df = pd.json_normalize(records)
            if format == "csv":
                df.to_csv(filename, index=False)
            elif format == "json":
                df.to_json(filename, orient="records", lines=True)
            elif format == "parquet":
                df.to_parquet(filename, index=False)
            else:
                return f"Unsupported format: {format}"

            logger.info(f"Extracted {len(df)} rows from {url} to {filename}")
            return f"Data successfully extracted and saved to {filename}"
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to extract data from {url}: {e}")
            return f"Failed to extract data: {e}"
        except ValueError as e:
            logger.error(f"API did not return valid JSON: {e}")
            return f"Failed to extract data: response is not valid JSON ({e})"


    def transform_load_context(self, file_path:str):
        """
        This tool transforms the data from the specified file and loads it into the
        desired location (output_folder).

        Args:
            file_path (str): The path to the file containing the data to be transformed.
            output_folder (str): The folder where the transformed data will be saved.
            output_format (str): The format in which to save the transformed data (csv, json, parquet).
        Returns:
            str: A message indicating the success or failure of the operation.
        """

        if not os.path.isabs(file_path):
            file_path = os.path.join(PROJECT_ROOT, file_path)

        if not os.path.exists(file_path):
            return f"File not found: {file_path}"

        file_extension = os.path.splitext(file_path)[1].lower()
        if file_extension == ".csv":
            df = pd.read_csv(file_path)
        elif file_extension == ".json":
            df = pd.read_json(file_path, lines=True)
        elif file_extension == ".parquet":
            df = pd.read_parquet(file_path)
        else:
            return f"Unsupported file format: {file_extension}"

        top_3_rows = str(df.head(3))

        return top_3_rows


    def execute_code(self,code:str):
        """
        This tool executes the provided code and returns the output.

        The LLM-generated code runs in a separate Python process (not inside the
        agent's own process via exec), with the project root as the working
        directory and a time limit. A crash, infinite loop or stray variable in
        the generated code therefore cannot take down or corrupt the agent.

        Args:
            code (str): The code to be executed.
        Returns:
            str: The output of the executed code or an error message if execution fails.
        """

        with tempfile.NamedTemporaryFile(
            "w", suffix=".py", delete=False, encoding="utf-8"
        ) as script:
            script.write(code)
            script_path = script.name

        try:
            completed = subprocess.run(
                [sys.executable, "-I", script_path],
                cwd=PROJECT_ROOT,
                capture_output=True,
                text=True,
                timeout=CODE_EXECUTION_TIMEOUT_SEC,
            )
            if completed.returncode == 0:
                output = completed.stdout.strip()
                return "Code executed successfully." + (f"\nOutput:\n{output}" if output else "")
            error = completed.stderr.strip().splitlines()
            logger.error(f"Generated code failed: {error[-1] if error else 'unknown error'}")
            return f"Failed to execute code: {error[-1] if error else 'unknown error'}"
        except subprocess.TimeoutExpired:
            logger.error("Generated code timed out")
            return f"Failed to execute code: timed out after {CODE_EXECUTION_TIMEOUT_SEC} seconds"
        finally:
            os.remove(script_path)


if __name__ == "__main__":
    obj = ETLTools()
    path = os.path.join("data", "extract", "extracted_data.csv")
    print(obj.transform_load_context(path))
