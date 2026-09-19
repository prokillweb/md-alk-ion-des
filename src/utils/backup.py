from threading import Thread
from pathlib import Path
import shutil
import time
import logging
import os
import sys


def is_colab_env():
    """Check whether the script is running in the Google Colab"""
    return "COLAB_RELEASE_TAG" in os.environ or "google.colab" in sys.modules


def is_kaggle_env():
    """Check whether the script is running in the Kaggle Notebook"""
    return "KAGGLE_KERNEL_RUN_TYPE" in os.environ


def is_drive_mounted():
    """Check whether the Google Drive is mounted in the Google Colab"""
    return Path("/content/drive/MyDrive").exists()


logger = logging.getLogger(__name__)


def drive_backup(local_path: str, backup_path: str, time_interval=300) -> None:
    """
    Spawn a daemon process that periodically synchonises local
    simulation files to Backup (Google Colab or Kaggle)
    Parameters:
    - local_path: The path to local directory (source)
    - backup_path: The path to backup directory (destination)
    - time_interval: The interval between syncs (in seconds)
    """
    if is_colab_env():
        if not is_drive_mounted():
            logger.warning("Google Drive is not mounted, skipping sync")
            return
        dst = Path(backup_path)
        logger.info(f"Colab Detected. Backup will be synced to Drive {dst}")
    elif is_kaggle_env():
        dst = Path("/kaggle/working/simulation_backup")
        logger.info(f"Kaggle Detected. Backup will be synced to Kaggle working directory {dst}")

    def syncer():
        src = Path(local_path)
        while True:
            time.sleep(time_interval)
            if src.exists():
                try:
                    dst.mkdir(parents=True, exist_ok=True)
                    shutil.copytree(src, dst, dirs_exist_ok=True)
                    logger.info(f"[Auto-Sync] Backup synced to Drive {dst}")
                except Exception as e:
                    logger.warning(f"[Auto-Sync Error] Could not sync: {e}")
    threader = Thread(target=syncer, daemon=True)
    threader.start()
