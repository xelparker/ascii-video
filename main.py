import cv2
from PIL import Image, ImageEnhance
import os
import time
import shutil
print("\033[?25l", end="")

# Karakter ASCII lengkap (70 tingkat gradasi)
CHARS = "$@B%8&WM#*oahkbdpqwmZO0QLCJUYXzcvunxrjft/\|()1{}[]?-_+~<>i!lI;:,\"^`'. "
num_chars = len(CHARS)

def get_ascii_frame(frame, terminal_width):
    # 1. Konversi ke PIL Image
    img = Image.fromarray(frame)
    
    # 2. Hitung ukuran otomatis berdasarkan lebar terminal
    # Dikurangi sedikit agar tidak meluber ke baris baru
    new_width = terminal_width - 1
    width, height = img.size
    aspect_ratio = height / width
    # 0.45 adalah pengali untuk menyeimbangkan tinggi font terminal
    new_height = int(aspect_ratio * new_width * 0.45)
    
    # 3. Resize dan tingkatkan kualitas visual
    img = img.resize((new_width, new_height))
    img = ImageEnhance.Contrast(img).enhance(1.8)  # Pertajam bayangan
    img = ImageEnhance.Brightness(img).enhance(1.2) # Biar warna lebih nyala
    
    # 4. Proses piksel menjadi karakter berwarna
    pixels = list(img.getdata())
    ascii_str = ""
    
    for i, pixel in enumerate(pixels):
        r, g, b = pixel
        # Rumus kecerahan standar (Luminance)
        brightness = int(0.2126*r + 0.7152*g + 0.0722*b)
        char_index = int((brightness / 255) * (num_chars - 1))
        char = CHARS[char_index]
        
        # Gabungkan kode warna ANSI dengan karakter
        ascii_str += f"\033[38;2;{r};{g};{b}m{char}"
        
        # Tambahkan baris baru setiap mencapai ujung lebar terminal
        if (i + 1) % new_width == 0:
            ascii_str += "\033[0m\n"
            
    return ascii_str

# Persiapan Video
video_path = "scofield.mp4"
cap = cv2.VideoCapture(video_path)
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
fps = cap.get(cv2.CAP_PROP_FPS) or 30

# Bersihkan layar sebelum mulai
os.system('cls' if os.name == 'nt' else 'clear')

try:
    frame_count = 0
    while cap.isOpened():
        start_time = time.time()
        
        # Cek ukuran terminal terbaru (agar responsif jika ditarik)
        columns, rows = shutil.get_terminal_size()
        
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_count += 1
        
        # Konversi frame (OpenCV BGR -> RGB)
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        ascii_content = get_ascii_frame(frame_rgb, columns)
        
        # Buat Progress Bar estetik
        progress = int((frame_count / total_frames) * 100)
        bar_length = int(columns / 5)
        filled = int(bar_length * frame_count // total_frames)
        bar = '█' * filled + '░' * (bar_length - filled)
        
        # Gabungkan video dan bar jadi satu string (Anti-Flicker)
        output = f"{ascii_content}\n\033[1;32m|{bar}| {progress}% [{frame_count}/{total_frames}]\033[0m"
        
        # Cetak ke terminal
        print("\033[H", end="") # Pindahkan kursor ke pojok kiri atas
        print(output)
        
        # Kontrol kecepatan agar sesuai durasi asli
        process_time = time.time() - start_time
        time.sleep(max(1/fps - process_time, 0))

except KeyboardInterrupt:
    pass

finally:
    print("\033[?25h", end="")
    cap.release()
    print("\033[0m\nVideo Selesai!")