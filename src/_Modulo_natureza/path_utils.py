import os
from pathlib import Path

def get_path(env_var: str, fallback_dir_name: str) -> Path:
    """
    Utility function that setup ENV_VAR path for the current environment, ensuring directory existence.

    Priority:
    1. If env_var environment variable is set, use that.
    2. On Windows: %LOCALAPPDATA%/fallback_dir_name
    3. On Unix-like: $HOME/fallback_dir_name

    Returns:
        Path: The credentials path as a pathlib.Path object.

    Raises:
        EnvironmentError: If no valid base directory can be determined
        OSError: If directory creation fails
    """
    # First check for explicit environment variable
    cred_path = os.getenv(env_var)
    if cred_path:
        path = Path(cred_path).expanduser().absolute()
    else:
        # Determine platform-specific base directory
        if os.name == 'nt':  # Windows
            base_dir = os.getenv('LOCALAPPDATA')
            if not base_dir:
                raise EnvironmentError(
                    "LOCALAPPDATA environment variable not set; cannot determine credentials path on Windows."
                )
        else:  # Unix-like (macOS, Linux)
            base_dir = os.getenv('HOME')
            if not base_dir:
                raise EnvironmentError(
                    "HOME environment variable not set; cannot determine credentials path on Unix-like system."
                )
        
        path = Path(base_dir) / fallback_dir_name

    # Ensure directory exists if requested
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        raise OSError(f"Failed to create credentials directory at {path.parent}: {str(e)}") from e

    return path


credentials_path =  get_path("CRED_PATH", ".rpas_natureza_creds")

ciclos_path = credentials_path / "ciclos"

data_path = get_path("DATA_PATH", ".rpas_natureza_data")

print(f"Credenciais: {credentials_path}")
print(f"Dados: {data_path}")