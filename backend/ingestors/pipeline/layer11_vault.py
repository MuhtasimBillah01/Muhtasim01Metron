import logging
import os
import json
import csv
import zipfile
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

class Layer11ArchiveVault:
    """
    Layer 11: Archive & Zip Compression Engine.
    Converts raw JSONL chunks into highly compressed, easily readable Zipped CSVs.
    This fulfills the user requirement for a 'Data Vault' that saves disk space
    and is instantly readable by Pandas or Excel.
    """
    
    def __init__(self):
        self.raw_dir = os.path.join(os.getcwd(), "data_vault", "raw")
        self.export_dir = os.path.join(os.getcwd(), "data_vault", "exports")
        
        if not os.path.exists(self.export_dir):
            os.makedirs(self.export_dir)

    def create_compressed_export(self, data: list, export_name: str | None = None) -> str | None:
        """
        Takes queried data from Layer 10, converts it to CSV in memory, 
        and writes it directly into a ZIP file.
        """
        if not data:
            logger.warning("No data provided for export.")
            return None
            
        if not export_name:
            export_name = f"export_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
            
        csv_filename = f"{export_name}.csv"
        zip_filepath = os.path.join(self.export_dir, f"{export_name}.zip")
        
        try:
            # We use Python's built-in zipfile with ZIP_DEFLATED for high compression
            with zipfile.ZipFile(zip_filepath, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
                # Write data to a temporary CSV inside the ZIP
                with zf.open(csv_filename, 'w') as f_out:
                    # Determine all possible keys for the CSV header
                    keys = set()
                    for row in data:
                        keys.update(row.keys())
                    header = sorted(list(keys))
                    
                    # Write header
                    header_line = ",".join(header) + "\n"
                    f_out.write(header_line.encode("utf-8"))
                    
                    # Write rows
                    for row in data:
                        line = ",".join(str(row.get(k, "")) for k in header) + "\n"
                        f_out.write(line.encode("utf-8"))
                        
            logger.info(f"Successfully created compressed archive: {zip_filepath}")
            return zip_filepath
            
        except Exception as e:
            logger.error(f"Failed to create compressed export: {e}")
            return None

# Global Instance
archive_vault = Layer11ArchiveVault()
