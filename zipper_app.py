import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinterdnd2 import DND_FILES, TkinterDnD
import zipfile
import os
import sqlite3
import bcrypt
import threading
from PIL import Image, ImageTk
import io
import struct

class ZipperApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Secure File Zipper")
        self.root.geometry("800x600")
        self.root.configure(bg="#f0f0f0")
        
        # Initialize database
        self.init_database()
        
        # Create main container
        self.container = ttk.Frame(root)
        self.container.pack(fill=tk.BOTH, expand=True)
        
        # Configure style
        self.style = ttk.Style()
        self.style.configure("TButton", padding=6, relief="flat", background="#2196F3")
        self.style.configure("TLabel", background="#f0f0f0", font=("Arial", 10))
        
        # Create frames for different pages
        self.frames = {}
        for F in (LoginPage, SignupPage, MainMenu):
            frame = F(self.container, self)
            self.frames[F] = frame
            frame.grid(row=0, column=0, sticky="nsew")
        
        self.show_frame(LoginPage)
        
    def init_database(self):
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS users
                    (username TEXT PRIMARY KEY, password TEXT)''')
        conn.commit()
        conn.close()
        
    def show_frame(self, cont):
        frame = self.frames[cont]
        frame.tkraise()
        
    def login_user(self, username, password):
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute("SELECT password FROM users WHERE username=?", (username,))
        result = c.fetchone()
        conn.close()
        
        if result and bcrypt.checkpw(password.encode(), result[0]):
            self.current_user = username
            self.show_frame(MainMenu)
            return True
        return False
        
    def register_user(self, username, password):
        try:
            hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
            conn = sqlite3.connect('users.db')
            c = conn.cursor()
            c.execute("INSERT INTO users VALUES (?, ?)", (username, hashed))
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            return False

class LoginPage(ttk.Frame):
    def __init__(self, parent, controller):
        ttk.Frame.__init__(self, parent)
        self.controller = controller
        
        # Create login form
        self.login_frame = ttk.Frame(self, padding="20")
        self.login_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(self.login_frame, text="Login", font=("Arial", 20)).pack(pady=20)
        
        # Username
        ttk.Label(self.login_frame, text="Username:").pack()
        self.username_entry = ttk.Entry(self.login_frame)
        self.username_entry.pack(pady=5)
        
        # Password
        ttk.Label(self.login_frame, text="Password:").pack()
        self.password_entry = ttk.Entry(self.login_frame, show="*")
        self.password_entry.pack(pady=5)
        
        # Login button
        ttk.Button(self.login_frame, text="Login", 
                  command=self.login).pack(pady=10)
        
        # Signup link
        ttk.Button(self.login_frame, text="Don't have an account? Sign up",
                  command=lambda: controller.show_frame(SignupPage)).pack(pady=5)
        
    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password")
            return
            
        if self.controller.login_user(username, password):
            messagebox.showinfo("Success", "Login successful!")
        else:
            messagebox.showerror("Error", "Invalid username or password")

class SignupPage(ttk.Frame):
    def __init__(self, parent, controller):
        ttk.Frame.__init__(self, parent)
        self.controller = controller
        
        # Create signup form
        self.signup_frame = ttk.Frame(self, padding="20")
        self.signup_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(self.signup_frame, text="Sign Up", font=("Arial", 20)).pack(pady=20)
        
        # Username
        ttk.Label(self.signup_frame, text="Username:").pack()
        self.username_entry = ttk.Entry(self.signup_frame)
        self.username_entry.pack(pady=5)
        
        # Password
        ttk.Label(self.signup_frame, text="Password:").pack()
        self.password_entry = ttk.Entry(self.signup_frame, show="*")
        self.password_entry.pack(pady=5)
        
        # Confirm Password
        ttk.Label(self.signup_frame, text="Confirm Password:").pack()
        self.confirm_password_entry = ttk.Entry(self.signup_frame, show="*")
        self.confirm_password_entry.pack(pady=5)
        
        # Signup button
        ttk.Button(self.signup_frame, text="Sign Up",
                  command=self.signup).pack(pady=10)
        
        # Login link
        ttk.Button(self.signup_frame, text="Already have an account? Login",
                  command=lambda: controller.show_frame(LoginPage)).pack(pady=5)
        
    def signup(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        confirm_password = self.confirm_password_entry.get()
        
        if not username or not password or not confirm_password:
            messagebox.showerror("Error", "Please fill in all fields")
            return
            
        if password != confirm_password:
            messagebox.showerror("Error", "Passwords do not match")
            return
            
        if self.controller.register_user(username, password):
            messagebox.showinfo("Success", "Account created successfully!")
            self.controller.show_frame(LoginPage)
        else:
            messagebox.showerror("Error", "Username already exists")

class MainMenu(ttk.Frame):
    def __init__(self, parent, controller):
        ttk.Frame.__init__(self, parent)
        self.controller = controller
        
        # Create main menu
        self.menu_frame = ttk.Frame(self, padding="20")
        self.menu_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(self.menu_frame, text="Secure File Zipper", 
                 font=("Arial", 20)).pack(pady=20)
        
        # Create buttons
        ttk.Button(self.menu_frame, text="Create Image-ZIP",
                  command=self.create_image_zip).pack(pady=10)
        ttk.Button(self.menu_frame, text="Extract from Image-ZIP",
                  command=self.extract_from_image).pack(pady=10)
        ttk.Button(self.menu_frame, text="Logout",
                  command=lambda: controller.show_frame(LoginPage)).pack(pady=10)
        
    def create_image_zip(self):
        # First select the cover image
        cover_image = filedialog.askopenfilename(
            title="Select cover image",
            filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.bmp")]
        )
        
        if not cover_image:
            return
            
        # Then select files to zip
        files = filedialog.askopenfilenames(
            title="Select files to hide in the image",
            filetypes=[("All files", "*.*")]
        )
        
        if not files:
            return
            
        password = self.ask_password("Enter password for the hidden files:")
        if not password:
            return
            
        # Create the output image path
        output_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png")],
            title="Save as image"
        )
        
        if output_path:
            def create_hidden_zip():
                try:
                    # Create a ZIP file in memory
                    zip_buffer = io.BytesIO()
                    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zipf:
                        for file in files:
                            arcname = os.path.basename(file)
                            zipf.write(file, arcname)
                        zipf.setpassword(password.encode())
                    
                    # Read the cover image
                    with open(cover_image, 'rb') as f:
                        image_data = f.read()
                    
                    # Combine the image and ZIP data
                    with open(output_path, 'wb') as f:
                        # Write the image data
                        f.write(image_data)
                        # Write a marker
                        f.write(b'ZIPDATA')
                        # Write the ZIP data length
                        f.write(struct.pack('>I', zip_buffer.tell()))
                        # Write the ZIP data
                        f.write(zip_buffer.getvalue())
                    
                    self.controller.root.after(0, lambda: messagebox.showinfo(
                        "Success", "Files hidden in image successfully!"))
                except Exception as e:
                    self.controller.root.after(0, lambda: messagebox.showerror(
                        "Error", f"An error occurred: {str(e)}"))
            
            threading.Thread(target=create_hidden_zip, daemon=True).start()
            
    def extract_from_image(self):
        image_path = filedialog.askopenfilename(
            title="Select image containing hidden files",
            filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.bmp")]
        )
        
        if not image_path:
            return
            
        password = self.ask_password("Enter password for the hidden files:")
        if not password:
            return
            
        extract_path = filedialog.askdirectory(
            title="Select extraction directory"
        )
        
        if extract_path:
            def extract_hidden_files():
                try:
                    with open(image_path, 'rb') as f:
                        # Read the entire file
                        data = f.read()
                    
                    # Find the marker
                    marker_pos = data.find(b'ZIPDATA')
                    if marker_pos == -1:
                        raise ValueError("No hidden data found in the image")
                    
                    # Get the ZIP data length
                    zip_length = struct.unpack('>I', data[marker_pos+7:marker_pos+11])[0]
                    
                    # Extract the ZIP data
                    zip_data = data[marker_pos+11:marker_pos+11+zip_length]
                    
                    # Create a ZIP file from the data
                    zip_buffer = io.BytesIO(zip_data)
                    with zipfile.ZipFile(zip_buffer, 'r') as zipf:
                        zipf.setpassword(password.encode())
                        zipf.extractall(extract_path)
                    
                    self.controller.root.after(0, lambda: messagebox.showinfo(
                        "Success", "Files extracted successfully!"))
                except Exception as e:
                    self.controller.root.after(0, lambda: messagebox.showerror(
                        "Error", f"An error occurred: {str(e)}"))
            
            threading.Thread(target=extract_hidden_files, daemon=True).start()
            
    def ask_password(self, message):
        password = tk.simpledialog.askstring("Password", message, show="*")
        return password

if __name__ == "__main__":
    root = TkinterDnD.Tk()
    app = ZipperApp(root)
    root.mainloop() 