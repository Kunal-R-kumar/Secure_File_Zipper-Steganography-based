# Secure File Zipper Application

A modern and secure application for hiding files within images with password protection.
<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/a17168ed-6330-40d0-86d8-7c8b72651c00" />


## Features

- User authentication (login/signup)
- Hide files within images (steganography)
- Password protection for hidden files
- Extract hidden files from images
- Modern and clean user interface
- Multi-threaded operations
- Progress feedback
- Support for multiple files

## Installation

1. Make sure you have Python 3.7 or higher installed
2. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

## Usage

1. Run the application:
   ```
   python zipper_app.py
   ```

2. Create an account:
   - Click "Sign Up" on the login page
   - Enter your desired username and password
   - Confirm your password
   - Click "Sign Up" to create your account

3. Login:
   - Enter your username and password
   - Click "Login" to access the main menu

4. Main Menu Features:
   - Create Image-ZIP:
     - Select a cover image (the image that will hide your files)
     - Select files to hide within the image
     - Set a password for the hidden files
     - Save the new image (it will look like the original but contain your hidden files)
   - Extract from Image-ZIP:
     - Select an image containing hidden files
     - Enter the password
     - Choose where to extract the hidden files
   - Logout: Return to the login page

## How It Works

1. **Hiding Files in Images**:
   - The application takes a cover image
   - Compresses and encrypts your files
   - Appends the encrypted data to the image
   - The resulting image looks identical to the original but contains your hidden files

2. **Extracting Files**:
   - The application reads the image
   - Locates the hidden data
   - Decrypts it using your password
   - Extracts the original files

## Security Features

- Passwords are securely hashed using bcrypt
- User credentials are stored in a local SQLite database
- Hidden files are password-protected
- Passwords are never stored in plain text
- The hidden data is not visible in the image

## Requirements

- Python 3.7+
- Pillow
- tkinterdnd2
- bcrypt

- sqlite3

