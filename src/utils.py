"""
Utility functions for Medical NER Model
"""

import json
import yaml
import logging
from pathlib import Path
from typing import Dict, List, Any


def load_config(config_path: str = "config/config.yaml") -> Dict:
    """Load configuration from YAML file"""
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    return config


def load_json(file_path: str) -> Any:
    """Load JSON file"""
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_json(data: Any, file_path: str):
    """Save data to JSON file"""
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def setup_logging(config: Dict):
    """Setup logging configuration"""
    log_config = config.get('logging', {})
    log_level = getattr(logging, log_config.get('level', 'INFO'))
    log_format = log_config.get('format', '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    log_file = log_config.get('file', 'outputs/logs/training.log')
    
    # Create logs directory if it doesn't exist
    Path(log_file).parent.mkdir(parents=True, exist_ok=True)
    
    logging.basicConfig(
        level=log_level,
        format=log_format,
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    
    return logging.getLogger(__name__)


def get_project_root() -> Path:
    """Get project root directory"""
    return Path(__file__).parent.parent


def ensure_dir(directory: str):
    """Ensure directory exists"""
    Path(directory).mkdir(parents=True, exist_ok=True)


def load_training_data(config: Dict) -> List[tuple]:
    """Load all training data files"""
    training_data = []
    data_path = Path(config['paths']['data']['training'])
    
    # Check for final training data (highest priority)
    final_file = data_path / 'final_training_data.json'
    if final_file.exists():
        print(f"📖 Loading from final training file: {final_file}")
        data = load_json(str(final_file))
        for item in data:
            text = item['text']
            # Handle both formats: list of lists or list of dicts
            if isinstance(item['entities'][0], list):
                entities = [(e[0], e[1], e[2]) for e in item['entities']]
            else:
                entities = [(e['start'], e['end'], e['label']) for e in item['entities']]
            training_data.append((text, {"entities": entities}))
        return training_data
    
    # Check if single file exists (new format)
    single_file = data_path / 'all_training_data.json'
    if single_file.exists():
        print(f"📖 Loading from single file: {single_file}")
        data = load_json(str(single_file))
        for item in data:
            text = item['text']
            # Handle both formats: list of lists or list of dicts
            if isinstance(item['entities'][0], list):
                entities = [(e[0], e[1], e[2]) for e in item['entities']]
            else:
                entities = [(e['start'], e['end'], e['label']) for e in item['entities']]
            training_data.append((text, {"entities": entities}))
        return training_data
    
    # Otherwise load from multiple files (legacy)
    for file_name in config['data']['training_files']:
        file_path = data_path / file_name
        if file_path.exists():
            data = load_json(str(file_path))
            for item in data:
                text = item['text']
                entities = [(e['start'], e['end'], e['label']) for e in item['entities']]
                training_data.append((text, {"entities": entities}))
    
    return training_data


def load_drugs_database(config: Dict) -> List[Dict]:
    """Load drugs database"""
    db_path = Path(config['paths']['data']['raw']) / config['data']['drugs_database']
    return load_json(str(db_path))


class Colors:
    """ANSI color codes for terminal output"""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


def print_success(message: str):
    """Print success message in green"""
    print(f"{Colors.OKGREEN}✅ {message}{Colors.ENDC}")


def print_error(message: str):
    """Print error message in red"""
    print(f"{Colors.FAIL}❌ {message}{Colors.ENDC}")


def print_info(message: str):
    """Print info message in blue"""
    print(f"{Colors.OKBLUE}ℹ️  {message}{Colors.ENDC}")


def print_warning(message: str):
    """Print warning message in yellow"""
    print(f"{Colors.WARNING}⚠️  {message}{Colors.ENDC}")
