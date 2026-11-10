#!/usr/bin/env python3
"""
System Maintenance Script for Linux VPS.

This script performs routine maintenance tasks including package updates,
log rotation, disk cleanup, and system monitoring.
"""

import subprocess
import logging
import sys
from typing import List, Dict, Any
from datetime import datetime
import argparse


def setup_logging() -> None:
    """Configure logging for the maintenance script."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('/var/log/system_maintenance.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )


def run_command(command: List[str], timeout: int = 60) -> subprocess.CompletedProcess:
    """
    Execute a shell command safely.

    Args:
        command: Command to execute as a list of strings.
        timeout: Maximum time to wait for command completion.

    Returns:
        CompletedProcess object containing command results.

    Raises:
        subprocess.TimeoutExpired: If command exceeds timeout.
        subprocess.CalledProcessError: If command exits with non-zero status.
    """
    logging.info(f"Executing: {' '.join(command)}")
    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=True
    )
    logging.debug(f"Command output: {result.stdout}")
    return result


def update_packages() -> bool:
    """
    Update system packages using apt (Debian/Ubuntu).

    Returns:
        True if successful, False otherwise.
    """
    try:
        # Update package lists
        run_command(['apt-get', 'update'])
        
        # Upgrade packages
        run_command(['apt-get', 'upgrade', '-y'])
        
        # Remove unnecessary packages
        run_command(['apt-get', 'autoremove', '-y'])
        
        # Clean package cache
        run_command(['apt-get', 'clean'])
        
        logging.info("Package updates completed successfully")
        return True
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
        logging.error(f"Package update failed: {e}")
        return False


def rotate_logs() -> bool:
    """
    Rotate system logs using logrotate.

    Returns:
        True if successful, False otherwise.
    """
    try:
        run_command(['logrotate', '-f', '/etc/logrotate.conf'])
        logging.info("Log rotation completed successfully")
        return True
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
        logging.error(f"Log rotation failed: {e}")
        return False


def clean_temp_files() -> bool:
    """
    Clean temporary files and directories.

    Returns:
        True if successful, False otherwise.
    """
    temp_dirs = ['/tmp', '/var/tmp']
    cleaned_count = 0
    
    for directory in temp_dirs:
        try:
            # Find files older than 7 days
            result = run_command(['find', directory, '-type', 'f', '-mtime', '+7'])
            files_to_delete = result.stdout.strip().split('\n') if result.stdout.strip() else []
            
            # Delete old files
            for file_path in files_to_delete:
                if file_path:  # Skip empty strings
                    run_command(['rm', '-f', file_path])
                    cleaned_count += 1
                    
            logging.info(f"Cleaned {cleaned_count} files from {directory}")
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
            logging.error(f"Failed cleaning {directory}: {e}")
            return False
            
    logging.info(f"Temporary file cleanup completed. Removed {cleaned_count} files")
    return True


def check_disk_usage(threshold: int = 80) -> Dict[str, Any]:
    """
    Check disk usage and report if above threshold.

    Args:
        threshold: Disk usage percentage threshold for alerting.

    Returns:
        Dictionary with disk usage information.
    """
    try:
        result = run_command(['df', '-h'])
        lines = result.stdout.strip().split('\n')[1:]  # Skip header
        
        disk_info = {}
        for line in lines:
            parts = line.split()
            if len(parts) >= 5:
                filesystem = parts[0]
                usage_percent = int(parts[4].rstrip('%'))
                mount_point = parts[5]
                
                disk_info[mount_point] = {
                    'filesystem': filesystem,
                    'usage_percent': usage_percent
                }
                
                if usage_percent > threshold:
                    logging.warning(
                        f"Disk usage alert for {mount_point}: "
                        f"{usage_percent}% used on {filesystem}"
                    )
                    
        return disk_info
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
        logging.error(f"Disk usage check failed: {e}")
        return {}


def restart_services(services: List[str]) -> bool:
    """
    Restart specified system services.

    Args:
        services: List of service names to restart.

    Returns:
        True if all services restarted successfully, False otherwise.
    """
    success_count = 0
    
    for service in services:
        try:
            run_command(['systemctl', 'restart', service])
            logging.info(f"Service {service} restarted successfully")
            success_count += 1
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
            logging.error(f"Failed to restart service {service}: {e}")
            
    return success_count == len(services)


def main(cleanup_temp: bool = True, 
         update_pkgs: bool = True, 
         rotate_logs_flag: bool = True,
         restart_svcs: List[str] = None,
         disk_threshold: int = 80) -> int:
    """
    Main function to perform system maintenance tasks.

    Args:
        cleanup_temp: Whether to clean temporary files.
        update_pkgs: Whether to update packages.
        rotate_logs_flag: Whether to rotate logs.
        restart_svcs: List of services to restart.
        disk_threshold: Disk usage percentage threshold.

    Returns:
        Exit code (0 for success, 1 for failure).
    """
    setup_logging()
    logging.info("Starting system maintenance")
    
    start_time = datetime.now()
    results = {}
    
    # Perform maintenance tasks
    if update_pkgs:
        results['package_update'] = update_packages()
    
    if rotate_logs_flag:
        results['log_rotation'] = rotate_logs()
    
    if cleanup_temp:
        results['temp_cleanup'] = clean_temp_files()
    
    # Check disk usage
    disk_info = check_disk_usage(disk_threshold)
    results['disk_check'] = bool(disk_info)
    
    # Restart services if specified
    if restart_svcs:
        results['service_restart'] = restart_services(restart_svcs)
    
    # Calculate execution time
    end_time = datetime.now()
    duration = end_time - start_time
    
    # Log summary
    success_count = sum(1 for result in results.values() if result)
    total_tasks = len(results)
    
    logging.info(
        f"Maintenance completed in {duration}. "
        f"Successful tasks: {success_count}/{total_tasks}"
    )
    
    # Return exit code based on success rate
    if success_count == total_tasks:
        return 0
    elif success_count > 0:
        return 1
    else:
        return 2


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Linux VPS System Maintenance")
    parser.add_argument('--no-cleanup', action='store_true', 
                       help='Skip temporary file cleanup')
    parser.add_argument('--no-update', action='store_true',
                       help='Skip package updates')
    parser.add_argument('--no-logs', action='store_true',
                       help='Skip log rotation')
    parser.add_argument('--restart', nargs='+', default=[],
                       help='Services to restart')
    parser.add_argument('--disk-threshold', type=int, default=80,
                       help='Disk usage alert threshold (%%)')
    
    args = parser.parse_args()
    
    exit_code = main(
        cleanup_temp=not args.no_cleanup,
        update_pkgs=not args.no_update,
        rotate_logs_flag=not args.no_logs,
        restart_svcs=args.restart,
        disk_threshold=args.disk_threshold
    )
    
    sys.exit(exit_code)