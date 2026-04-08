import subprocess
import json
import logging

logger = logging.getLogger(__name__)

def get_running_containers_info():
    """
    Fetches inspection details for all currently running Docker containers.
    Returns a list of dictionaries.
    """
    try:
        # Get all running container IDs
        cmd = ["docker", "ps", "-q"]
        output = subprocess.check_output(cmd, stderr=subprocess.DEVNULL).decode('utf-8').strip()
        if not output:
            return []
            
        container_ids = output.split('\n')
        
        # Inspect them to get full JSON config
        inspect_cmd = ["docker", "inspect"] + container_ids
        inspect_output = subprocess.check_output(inspect_cmd, stderr=subprocess.DEVNULL).decode('utf-8')
        
        return json.loads(inspect_output)
    except Exception as e:
        logger.debug(f"Failed to get container info: {e}")
        return []
