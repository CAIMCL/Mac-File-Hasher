import hashlib
import zlib
import os
import tkinter as tk
from tkinter import scrolledtext
from tkinterdnd2 import DND_FILES, TkinterDnD

def calculate_hashes(filepath):
    # macOS drag-and-drop sometimes wraps paths in curly braces { } if they have spaces.
    filepath = filepath.strip('{}')
    
    if not os.path.isfile(filepath):
        return f"Error: '{filepath}' is not a valid file.\n"

    # Initialize our hashers
    md5 = hashlib.md5()
    sha1 = hashlib.sha1()
    sha256 = hashlib.sha256()
    crc32_val = 0

    try:
        # Read file in chunks so we don't crash memory on massive files
        with open(filepath, 'rb') as f:
            while chunk := f.read(8192):
                md5.update(chunk)
                sha1.update(chunk)
                sha256.update(chunk)
                crc32_val = zlib.crc32(chunk, crc32_val)
                
        # Format CRC32 as an unsigned 32-bit hex value
        crc32_hex = f"{crc32_val & 0xFFFFFFFF:08x}"

        # Format the output
        output = (
            f"File: {os.path.basename(filepath)}\n"
            f"Path: {filepath}\n"
            f"Size: {os.path.getsize(filepath):,} bytes\n"
            f"{'-'*50}\n"
            f"MD5:    {md5.hexdigest()}\n"
            f"SHA1:   {sha1.hexdigest()}\n"
            f"SHA256: {sha256.hexdigest()}\n"
            f"CRC32:  {crc32_hex}\n"
            f"{'='*50}\n\n"
        )
        return output
    except Exception as e:
        return f"Error reading file: {e}\n\n"

def on_drop(event):
    # Get the file path from the drop event
    file_path = event.data
    
    # Calculate hashes
    results = calculate_hashes(file_path)
    
    # Insert results into the text area
    text_area.insert(tk.END, results)
    text_area.see(tk.END) # Auto-scroll to the bottom

# --- GUI Setup ---
# Use TkinterDnD.Tk() instead of standard tk.Tk() to enable drag and drop
root = TkinterDnD.Tk()
root.title("Mac File Hasher")
root.geometry("600x400")
root.configure(bg="#2d2d2d")

# Create a prompt label
label = tk.Label(
    root, 
    text="Drop a file anywhere in this window to get its hashes", 
    bg="#2d2d2d", 
    fg="white", 
    font=("Helvetica", 14, "bold"),
    pady=10
)
label.pack(fill=tk.X)

# Create a scrolling text area to display outputs
text_area = scrolledtext.ScrolledText(
    root, 
    wrap=tk.WORD, 
    bg="#1e1e1e", 
    fg="#00ff00", # Terminal green text
    font=("Courier", 12),
    padx=10,
    pady=10
)
text_area.pack(expand=True, fill=tk.BOTH, padx=10, pady=(0, 10))
text_area.insert(tk.END, "Awaiting file drop...\n\n")

# Register the main window as a drop target for files
root.drop_target_register(DND_FILES)
root.dnd_bind('<<Drop>>', on_drop)

# Start the application
root.mainloop()