#!/usr/bin/env python3
"""
Enhanced Screen Capture Widget with API Integration
Captures screen and sends to API for analysis (no local saving)
"""

import base64
import json
import tkinter as tk
from tkinter import messagebox, ttk, scrolledtext
from io import BytesIO

# --- Check libraries ---
try:
    from PIL import ImageGrab, Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
except ImportError:
    PYAUTOGUI_AVAILABLE = False

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

# --- Configuration ---
# BASE_URL = "http://localhost:5000/api" 
BASE_URL = "https://mediviewai-backend.onrender.com/api"   

# --- Screen capture functions ---
def capture_screen_pil():
    try:
        screenshot = ImageGrab.grab()
        if screenshot.mode != 'RGB':
            screenshot = screenshot.convert('RGB')
        return screenshot
    except Exception as e:
        messagebox.showerror("Error", f"PIL capture failed:\n{e}")
        return None

def capture_screen_pyautogui():
    try:
        screenshot = pyautogui.screenshot()
        if screenshot.mode != 'RGB':
            screenshot = screenshot.convert('RGB')
        return screenshot
    except Exception as e:
        messagebox.showerror("Error", f"pyautogui capture failed:\n{e}")
        return None

def image_to_base64(image):
    """Convert PIL Image to base64 string"""
    try:
        buffer = BytesIO()
        image.save(buffer, format='JPEG', quality=90)
        buffer.seek(0)
        image_base64 = base64.b64encode(buffer.read()).decode('utf-8')
        return image_base64
    except Exception as e:
        messagebox.showerror("Error", f"Base64 conversion failed:\n{e}")
        return None

def send_to_api(base64_image):
    """Send base64 image to API and return response"""
    if not REQUESTS_AVAILABLE:
        messagebox.showerror("Error", "requests library not available!\nInstall with: pip install requests")
        return None
    
    try:
        endpoint = "/xray/python"
        
        # Prepare request
        url = f"{BASE_URL}{endpoint}"
        headers = {
            "Content-Type": "application/json",
            "Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6IjY4YmZjMWM2Y2IzYjQ5ZjBkN2NkZjM4YiIsIm5hbWUiOiJBZG1pbiIsImlhdCI6MTc1NzY1NzkyNH0.TLVnIU-gJj1iz_W59DtNA_xYkT7W7IvDyZSuA8oGHMg"
        }
        
        payload = {
            "image": base64_image
        }
        
        # Send request
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        
        return response.json()
        
    except requests.exceptions.RequestException as e:
        messagebox.showerror("API Error", f"Failed to send to API:\n{e}")
        return None
    except Exception as e:
        messagebox.showerror("Error", f"Unexpected error:\n{e}")
        return None

def display_results(results, result_text_widget):
    """Display API results in the text widget - show only data content"""
    try:
        if results:
            # Extract only the 'data' field from the response
            if isinstance(results, dict) and 'data' in results:
                data_content = results['data']
                result_text_widget.delete(1.0, tk.END)
                result_text_widget.insert(1.0, data_content)
            else:
                # If no 'data' field, show the full response as fallback
                formatted_results = json.dumps(results, indent=2) if isinstance(results, dict) else str(results)
                result_text_widget.delete(1.0, tk.END)
                result_text_widget.insert(1.0, formatted_results)
        else:
            result_text_widget.delete(1.0, tk.END)
            result_text_widget.insert(1.0, "No results received from API")
    except Exception as e:
        result_text_widget.delete(1.0, tk.END)
        result_text_widget.insert(1.0, f"Error displaying results: {e}")

def copy_results():
    """Copy the content of result_text to clipboard"""
    try:
        content = result_text.get(1.0, tk.END).strip()
        if content:
            root.clipboard_clear()
            root.clipboard_append(content)
            root.update()  # Required for clipboard to work properly
            # Show temporary success message
            original_text = copy_btn.config('text')[-1]
            copy_btn.config(text="Copied!", bg="#45a049")
            root.after(1500, lambda: copy_btn.config(text=original_text, bg="#4CAF50"))
        else:
            messagebox.showinfo("Info", "No content to copy")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to copy: {e}")

# --- Main capture and process function ---
def capture_and_process():
    # Clear previous results
    result_text.delete(1.0, tk.END)
    
    # Update status
    status_label.config(text="Capturing screenshot...", fg="blue")
    root.update()
    
    # Capture screenshot
    screenshot = None
    if PIL_AVAILABLE:
        screenshot = capture_screen_pil()
    elif PYAUTOGUI_AVAILABLE:
        screenshot = capture_screen_pyautogui()
    else:
        messagebox.showerror("Error", "No screen capture library available!\nInstall Pillow or pyautogui.")
        status_label.config(text="Ready", fg="black")
        return
    
    if not screenshot:
        status_label.config(text="Ready", fg="black")
        return
    
    # Convert to base64
    status_label.config(text="Converting to base64...", fg="blue")
    root.update()
    
    base64_image = image_to_base64(screenshot)
    if not base64_image:
        status_label.config(text="Ready", fg="black")
        return
    
    # Send to API
    status_label.config(text="Sending to API...", fg="blue")
    root.update()
    
    api_results = send_to_api(base64_image)
    
    # Display results
    status_label.config(text="Processing results...", fg="blue")
    root.update()
    
    display_results(api_results, result_text)
    
    # Update status
    if api_results:
        status_label.config(text="Analysis completed successfully!", fg="green")
    else:
        status_label.config(text="Failed to get API response", fg="red")

# --- GUI Setup ---
root = tk.Tk()
root.title("Screen Capture & API Analyzer")
root.geometry("500x400")
root.resizable(True, True)
root.attributes("-topmost", True)
root.configure(bg="#f0f0f0")

capture_btn = tk.Button(
    root,
    text="✨ Analyze",
    command=capture_and_process,
    width=20,
    bg="#4CAF50",
    fg="white",
    font=("Arial", 12, "bold")
)
capture_btn.pack(pady=10)

# Status label
status_label = tk.Label(root, text="Ready", bg="#f0f0f0", font=("Arial", 9))
status_label.pack(pady=5)

# Results display
result_frame = tk.Frame(root)
result_frame.pack(pady=10, padx=10, fill="both", expand=True)

# Results header with copy button
header_frame = tk.Frame(result_frame)
header_frame.pack(fill="x", pady=(0, 5))

tk.Label(header_frame, text="AI Analysis:", font=("Arial", 10, "bold")).pack(side="left")

# Copy button
copy_btn = tk.Button(
    header_frame,
    text="📋 Copy",
    command=copy_results,
    bg="#4CAF50",
    fg="white",
    font=("Arial", 8, "bold"),
    relief="flat",
    padx=8,
    pady=2,
    cursor="hand2"
)
copy_btn.pack(side="right")

result_text = scrolledtext.ScrolledText(
    result_frame, 
    height=10, 
    width=50, 
    wrap=tk.WORD,
    font=("Courier", 10),
    bg="#f8f8f8",
    selectbackground="#0078d4",
    selectforeground="white"
)
result_text.pack(fill="both", expand=True, pady=(0, 0))

# Initial instructions
initial_text = """Instructions:
1. Click 'Analyze' to get AI Suggested Analysis
2. Use the Copy button to copy results to clipboard

Note: AI Suggested, Computer-Generated Response"""

result_text.insert(1.0, initial_text)

# Check dependencies on startup
missing_deps = []
if not PIL_AVAILABLE and not PYAUTOGUI_AVAILABLE:
    missing_deps.append("PIL/Pillow or pyautogui")
if not REQUESTS_AVAILABLE:
    missing_deps.append("requests")

if missing_deps:
    messagebox.showwarning("Missing Dependencies", 
                          f"Missing: {', '.join(missing_deps)}\n\n"
                          f"Install with:\n"
                          f"pip install pillow requests")

root.mainloop()