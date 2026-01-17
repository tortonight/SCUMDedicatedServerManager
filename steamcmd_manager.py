"""
SteamCMD Manager - Handle SteamCMD installation and server updates
"""
import os
import subprocess
import zipfile
import shutil
import threading
from pathlib import Path
from typing import Callable, Optional
import requests

from config import STEAMCMD_URL, SCUM_SERVER_APP_ID


class SteamCMDManager:
    """Manages SteamCMD operations for SCUM server"""
    
    def __init__(self, steamcmd_path: str, server_path: str):
        self.steamcmd_path = Path(steamcmd_path)
        self.server_path = Path(server_path)
        self.steamcmd_exe = self.steamcmd_path / "steamcmd.exe"
        self._process: Optional[subprocess.Popen] = None
        self._cancel_flag = False
    
    def is_steamcmd_installed(self) -> bool:
        """Check if SteamCMD is installed"""
        return self.steamcmd_exe.exists()
    
    def is_server_installed(self) -> bool:
        """Check if SCUM server is installed"""
        # Check multiple possible paths for server executable
        possible_paths = [
            self.server_path / "SCUM" / "Binaries" / "Win64" / "SCUMServer.exe",
            self.server_path / "SCUM" / "Binaries" / "Win64" / "SCUMServer.exe",
            self.server_path / "SCUMServer.exe",
            self.server_path / "Binaries" / "Win64" / "SCUMServer.exe",
        ]
        
        for path in possible_paths:
            if path.exists():
                return True
        
        # Also check if the SCUM folder exists with some content
        scum_folder = self.server_path / "SCUM"
        if scum_folder.exists() and any(scum_folder.iterdir()):
            return True
        
        # Check if server_path itself has server files
        if self.server_path.exists():
            for item in self.server_path.iterdir():
                if "scum" in item.name.lower() or "server" in item.name.lower():
                    return True
        
        return False
    
    def get_server_exe_path(self) -> Path:
        """Get the path to the server executable"""
        possible_paths = [
            self.server_path / "SCUM" / "Binaries" / "Win64" / "SCUMServer.exe",
            self.server_path / "SCUM" / "Binaries" / "Win64" / "SCUMServer.exe",
            self.server_path / "SCUMServer.exe",
            self.server_path / "Binaries" / "Win64" / "SCUMServer.exe",
        ]
        
        for path in possible_paths:
            if path.exists():
                return path
        
        # Default path
        return self.server_path / "SCUM" / "Binaries" / "Win64" / "SCUMServer.exe"
    
    def download_steamcmd(self, progress_callback: Optional[Callable[[str, int], None]] = None) -> bool:
        """
        Download and extract SteamCMD
        
        Args:
            progress_callback: Callback function(status_text, progress_percent)
        
        Returns:
            bool: True if successful
        """
        try:
            self._cancel_flag = False
            zip_path = self.steamcmd_path / "steamcmd.zip"
            
            # Create directory
            self.steamcmd_path.mkdir(parents=True, exist_ok=True)
            
            if progress_callback:
                progress_callback("Downloading SteamCMD...", 0)
            
            # Download SteamCMD
            response = requests.get(STEAMCMD_URL, stream=True)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0
            
            with open(zip_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if self._cancel_flag:
                        return False
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total_size and progress_callback:
                        percent = int((downloaded / total_size) * 50)
                        progress_callback(f"Downloading SteamCMD... {downloaded // 1024}KB", percent)
            
            if progress_callback:
                progress_callback("Extracting SteamCMD...", 50)
            
            # Extract
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(self.steamcmd_path)
            
            # Remove zip file
            zip_path.unlink()
            
            if progress_callback:
                progress_callback("Initializing SteamCMD...", 75)
            
            # Initialize SteamCMD (first run)
            self._run_steamcmd(["+quit"], progress_callback, 75, 100)
            
            if progress_callback:
                progress_callback("SteamCMD installed successfully!", 100)
            
            return True
            
        except Exception as e:
            if progress_callback:
                progress_callback(f"Error: {str(e)}", 0)
            return False
    
    def install_server(self, 
                       progress_callback: Optional[Callable[[str, int], None]] = None,
                       output_callback: Optional[Callable[[str], None]] = None) -> bool:
        """
        Install or update SCUM dedicated server
        
        Args:
            progress_callback: Callback for progress updates
            output_callback: Callback for raw output
        
        Returns:
            bool: True if successful
        """
        try:
            self._cancel_flag = False
            
            if not self.is_steamcmd_installed():
                if progress_callback:
                    progress_callback("SteamCMD not installed. Installing...", 0)
                if not self.download_steamcmd(progress_callback):
                    return False
            
            # Create server directory
            self.server_path.mkdir(parents=True, exist_ok=True)
            
            if progress_callback:
                progress_callback("Installing SCUM Server...", 5)
            if output_callback:
                output_callback("Installing SCUM Dedicated Server...")
                output_callback(f"App ID: {SCUM_SERVER_APP_ID}")
                output_callback(f"Install Path: {self.server_path}")
                output_callback("")
            
            # Build command exactly as specified:
            # steamcmd.exe +force_install_dir "path" +login anonymous +app_update 3792580 validate +quit
            cmd_args = [
                f"+force_install_dir \"{self.server_path}\"",
                "+login anonymous",
                f"+app_update {SCUM_SERVER_APP_ID} validate",
                "+quit"
            ]
            
            return self._run_steamcmd(cmd_args, progress_callback, 5, 100, output_callback)
            
        except Exception as e:
            if progress_callback:
                progress_callback(f"Error: {str(e)}", 0)
            if output_callback:
                output_callback(f"Exception: {str(e)}")
            return False
    
    def update_server(self,
                      progress_callback: Optional[Callable[[str, int], None]] = None,
                      output_callback: Optional[Callable[[str], None]] = None) -> bool:
        """Update SCUM dedicated server"""
        return self.install_server(progress_callback, output_callback)
    
    def _run_steamcmd(self, 
                      args: list, 
                      progress_callback: Optional[Callable[[str, int], None]] = None,
                      start_progress: int = 0,
                      end_progress: int = 100,
                      output_callback: Optional[Callable[[str], None]] = None) -> bool:
        """
        Run SteamCMD with arguments
        """
        try:
            # Check if steamcmd.exe exists
            if not self.steamcmd_exe.exists():
                if progress_callback:
                    progress_callback(f"Error: steamcmd.exe not found at {self.steamcmd_exe}", 0)
                return False
            
            # Build command as a single string for shell execution
            args_str = " ".join(args)
            cmd_str = f'"{self.steamcmd_exe}" {args_str}'
            
            if output_callback:
                output_callback(f"Running: {cmd_str}")
            
            # Use shell=True for proper Windows command execution
            # Use encoding with errors='replace' to handle non-UTF8 characters
            self._process = subprocess.Popen(
                cmd_str,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                stdin=subprocess.PIPE,
                shell=True,
                cwd=str(self.steamcmd_path),
                encoding='utf-8',
                errors='replace',
                bufsize=1
            )
            
            progress_range = end_progress - start_progress
            line_count = 0
            
            for line in iter(self._process.stdout.readline, ''):
                if self._cancel_flag:
                    self._process.terminate()
                    return False
                
                line = line.strip()
                if line:
                    # Clean line from problematic characters
                    clean_line = ''.join(c if ord(c) < 128 or c.isprintable() else '?' for c in line)
                    
                    if output_callback:
                        output_callback(clean_line)
                    
                    line_count += 1
                    # Estimate progress based on output
                    if progress_callback:
                        if "Downloading" in clean_line or "downloading" in clean_line:
                            # Parse download progress if available
                            progress = start_progress + int(progress_range * 0.3)
                        elif "Validating" in clean_line or "validating" in clean_line:
                            progress = start_progress + int(progress_range * 0.8)
                        elif "Success" in clean_line or "fully installed" in clean_line:
                            progress = end_progress
                        elif "Update" in clean_line or "update" in clean_line:
                            progress = start_progress + int(progress_range * 0.5)
                        else:
                            # Gradual progress
                            progress = min(start_progress + (line_count * 2), end_progress - 5)
                        
                        # Show shortened status in progress bar
                        short_status = clean_line[:50] if len(clean_line) > 50 else clean_line
                        progress_callback(short_status, progress)
            
            self._process.wait()
            success = self._process.returncode == 0
            
            if progress_callback:
                if success:
                    progress_callback("Operation completed successfully!", end_progress)
                else:
                    progress_callback(f"Operation failed with exit code: {self._process.returncode}", start_progress)
            
            return success
            
        except FileNotFoundError as e:
            if progress_callback:
                progress_callback(f"Error: SteamCMD not found - {str(e)}", start_progress)
            if output_callback:
                output_callback(f"FileNotFoundError: {str(e)}")
            return False
        except Exception as e:
            if progress_callback:
                progress_callback(f"Error: {str(e)}", start_progress)
            if output_callback:
                output_callback(f"Exception: {str(e)}")
            return False
        finally:
            self._process = None
    
    def cancel_operation(self):
        """Cancel current operation"""
        self._cancel_flag = True
        if self._process:
            self._process.terminate()
    
    def verify_server_files(self,
                           progress_callback: Optional[Callable[[str, int], None]] = None,
                           output_callback: Optional[Callable[[str], None]] = None) -> bool:
        """Verify server files integrity"""
        return self.install_server(progress_callback, output_callback)
