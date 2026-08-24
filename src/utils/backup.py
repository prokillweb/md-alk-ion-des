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


def is_drive_mounted():
    """Check whether the Google Drive is mounted in the Google Colab"""
    return Path("/content/drive/MyDrive").exists()


logger = logging.getLogger(__name__)


def drive_backup(local_path: str, drive_path: str, time_interval=300) -> None:
    """
    Spawns a daemon process that periodically synchonises local
    simulation files to Google Drive (executes ONLY in Google Colab)
    Parameters:
    - local_path: The path to local directory (source)
    - drive_path: The path to drive directory (destination)
    - time_interval: The interval between syncs (in seconds)
    """
    if not is_colab_env():
        logger.info("Non-Colab environment, skipping sync")
        return
    if not is_drive_mounted():
        logger.warning("Google Drive is not mounted, skipping sync")
        return

    def syncer():
        src = Path(local_path)
        dst = Path(drive_path)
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
