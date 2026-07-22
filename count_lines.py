import os
from pathlib import Path
from dataclasses import dataclass
from typing import List, Set, Dict

@dataclass
class CodeStats:
    total_files: int = 0
    total_lines: int = 0
    files_by_extension: Dict[str, int] = None
    lines_by_extension: Dict[str, int] = None

    def __post_init__(self):
        self.files_by_extension = {}
        self.lines_by_extension = {}

class CodeCounter:
    def __init__(self, root_dir: str):
        self.root_dir = Path(root_dir)
        
        # Directories to exclude from scanning (Performance and relevance)
        self.exclude_dirs: Set[str] = {
            '.git', '.venv', 'venv', 'env', 'node_modules', 
            '__pycache__', '.pytest_cache', '.mypy_cache',
            'dist', 'build', '.next', '.agents', 'logs', 'tmp'
        }
        
        # File extensions to include in the count
        self.include_extensions: Set[str] = {
            '.py', '.js', '.jsx', '.ts', '.tsx', 
            '.html', '.css', '.scss', 
            '.sql', '.sh', '.bat', '.json', '.yml', '.yaml', '.md',
            '.ini', '.txt', '.env'
        }
        
        self.stats = CodeStats()

    def count(self):
        """Traverses the directory and counts files and lines."""
        for root, dirs, files in os.walk(self.root_dir):
            # Modify dirs in-place to skip excluded directories
            dirs[:] = [d for d in dirs if d not in self.exclude_dirs]

            for file in files:
                file_path = Path(root) / file
                ext = file_path.suffix.lower()
                
                # Check if it's a file we want to count
                # If a file has no extension (e.g. Dockerfile), we handle it explicitly or skip
                if ext in self.include_extensions or file.lower() == 'dockerfile':
                    ext_key = ext if ext else 'Dockerfile'
                    self._process_file(file_path, ext_key)

    def _process_file(self, file_path: Path, ext: str):
        """Reads a file and counts its lines in a memory-efficient way."""
        try:
            # Using generator to count lines without loading the whole file into RAM
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                line_count = sum(1 for _ in f)
                
                self.stats.total_files += 1
                self.stats.total_lines += line_count
                
                self.stats.files_by_extension[ext] = self.stats.files_by_extension.get(ext, 0) + 1
                self.stats.lines_by_extension[ext] = self.stats.lines_by_extension.get(ext, 0) + line_count
        except Exception as e:
            print(f"Warning: Could not read {file_path}: {e}")

    def report(self):
        """Prints a well-formatted summary report to the console."""
        print("="*50)
        print(f"CODE STATISTICS REPORT FOR: {self.root_dir.name}")
        print("="*50)
        print(f"Total Files Analyzed: {self.stats.total_files}")
        print(f"Total Lines of Code:  {self.stats.total_lines:,}")
        print("-" * 50)
        print(f"{'Extension':<15} | {'Files':<10} | {'Lines':<10}")
        print("-" * 50)
        
        # Sort by line count descending for better readability
        sorted_exts = sorted(
            self.stats.lines_by_extension.items(), 
            key=lambda item: item[1], 
            reverse=True
        )
        
        for ext, line_count in sorted_exts:
            file_count = self.stats.files_by_extension[ext]
            print(f"{ext:<15} | {file_count:<10} | {line_count:<10,}")
        print("="*50)

if __name__ == "__main__":
    # Target current directory where the script is executed
    target_dir = os.path.dirname(os.path.abspath(__file__))
    counter = CodeCounter(target_dir)
    counter.count()
    counter.report()
